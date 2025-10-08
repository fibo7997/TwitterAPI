import asyncio
import logging
import random
import re
from typing import List
from datetime import datetime
from playwright.async_api import async_playwright, Browser
from database import TwitterDatabase
from config import Config
from notifier import LinuxNotifier

logger = logging.getLogger(__name__)


class PlaywrightTwitterMonitor:
    """Monitor de tweets usando Playwright con cookies persistentes"""

    def __init__(
        self,
        usernames: List[str],
        polling_interval: int = 60,
        db_path: str = 'tweets.db',
        profile_path: str = None
    ):
        self.usernames = [u.lower().strip() for u in usernames]
        self.polling_interval = polling_interval
        self.db = TwitterDatabase(db_path)
        # Usar home del usuario actual en lugar de hardcoded
        if profile_path is None:
            from pathlib import Path
            profile_path = str(Path.home() / '.twitter_monitor' / 'browser_profile')
        self.profile_path = profile_path
        self.browser = None
        self.context = None
        self.is_running = False
        self.notifier = LinuxNotifier()
        logger.info(f"Monitor Playwright inicializado para {len(self.usernames)} usuarios")

        # Verificar si las notificaciones están disponibles
        if self.notifier.is_available():
            logger.info("✓ Notificaciones nativas de Linux habilitadas")
        else:
            logger.warning("⚠️ notify-send no disponible. Las notificaciones nativas no funcionarán.")

    async def human_delay(self):
        """Delay aleatorio para simular comportamiento humano"""
        if Config.use_stealth_mode():
            delay = random.uniform(Config.get_min_delay(), Config.get_max_delay())
            logger.debug(f"💤 Delay humano: {delay:.1f}s")
            await asyncio.sleep(delay)
        else:
            await asyncio.sleep(random.uniform(2, 4))

    async def start_browser(self):
        """Inicia el navegador con el perfil persistente"""
        try:
            logger.info("🌐 Iniciando navegador Chrome...")
            playwright = await async_playwright().start()

            self.context = await playwright.chromium.launch_persistent_context(
                user_data_dir=self.profile_path,
                headless=True,  # Modo headless para background
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-gpu'
                ],
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )

            logger.info("✓ Navegador iniciado con cookies guardadas")
            return True

        except Exception as e:
            logger.error(f"❌ Error iniciando navegador: {e}")
            return False

    async def check_login(self):
        """Verifica si estamos logueados en Twitter"""
        try:
            page = await self.context.new_page()
            await page.goto('https://twitter.com/home', wait_until='domcontentloaded', timeout=60000)
            await asyncio.sleep(5)

            # Si estamos en /home significa que estamos logueados
            current_url = page.url
            is_logged_in = '/home' in current_url or 'twitter.com/home' in current_url

            await page.close()

            if is_logged_in:
                logger.info("✓ Sesión de Twitter verificada - estamos logueados")
            else:
                logger.warning("⚠️ No estamos logueados en Twitter")
                logger.info("💡 Ejecuta: python3 browser_login_auto.py para loguearte")

            return is_logged_in

        except Exception as e:
            logger.error(f"❌ Error verificando login: {e}")
            # Si hay error, asumimos que estamos logueados y lo intentamos
            logger.warning("⚠️ No se pudo verificar login, continuando de todas formas...")
            return True

    def extract_tweet_id(self, url: str) -> int:
        """Extrae el ID del tweet desde la URL"""
        try:
            match = re.search(r'/status/(\d+)', url)
            if match:
                return int(match.group(1))
        except:
            pass
        return 0

    def parse_number(self, text: str) -> int:
        """Parsea números con K, M, etc"""
        if not text:
            return 0

        text = text.strip().upper()
        multiplier = 1

        if 'K' in text:
            multiplier = 1000
            text = text.replace('K', '')
        elif 'M' in text:
            multiplier = 1000000
            text = text.replace('M', '')

        try:
            return int(float(text) * multiplier)
        except:
            return 0

    async def get_user_tweets(self, username: str) -> List[dict]:
        """Obtiene los últimos tweets de un usuario"""
        tweets = []
        page = None

        try:
            last_id = self.db.get_last_tweet_id(username)

            page = await self.context.new_page()
            url = f'https://twitter.com/{username}'

            logger.debug(f"📄 Navegando a {url}")
            await page.goto(url, wait_until='domcontentloaded', timeout=60000)
            await asyncio.sleep(5)  # Esperar a que cargue el contenido dinámico

            # Scroll para cargar más tweets
            for _ in range(2):
                await page.evaluate('window.scrollBy(0, 500)')
                await asyncio.sleep(1)

            # Extraer tweets usando selectores de Twitter
            tweet_elements = await page.query_selector_all('article[data-testid="tweet"]')

            logger.debug(f"🔍 Encontrados {len(tweet_elements)} elementos de tweet en la página")

            for element in tweet_elements:
                try:
                    # Extraer link del tweet
                    time_link = await element.query_selector('a[href*="/status/"]')
                    if not time_link:
                        continue

                    href = await time_link.get_attribute('href')
                    tweet_id = self.extract_tweet_id(href)

                    # Solo procesar tweets nuevos
                    if tweet_id <= last_id:
                        continue

                    # Extraer texto del tweet
                    text_element = await element.query_selector('[data-testid="tweetText"]')
                    text = await text_element.inner_text() if text_element else ''

                    # Extraer timestamp
                    time_element = await element.query_selector('time')
                    timestamp = await time_element.get_attribute('datetime') if time_element else None

                    # Extraer métricas (likes, RTs, replies)
                    likes = 0
                    retweets = 0
                    replies = 0

                    # Buscar botones de interacción
                    buttons = await element.query_selector_all('[role="group"] [role="button"]')
                    for button in buttons:
                        aria_label = await button.get_attribute('aria-label')
                        if aria_label:
                            if 'like' in aria_label.lower():
                                likes = self.parse_number(aria_label.split()[0])
                            elif 'repost' in aria_label.lower() or 'retweet' in aria_label.lower():
                                retweets = self.parse_number(aria_label.split()[0])
                            elif 'repl' in aria_label.lower():
                                replies = self.parse_number(aria_label.split()[0])

                    tweet_url = f'https://twitter.com{href}' if href.startswith('/') else href

                    tweet_data = {
                        'id': tweet_id,
                        'username': username,
                        'text': text.strip(),
                        'created_at': timestamp,
                        'likes': likes,
                        'retweets': retweets,
                        'replies': replies,
                        'url': tweet_url
                    }

                    tweets.append(tweet_data)
                    logger.debug(f"✓ Tweet extraído: ID={tweet_id}, texto={text[:50]}...")

                except Exception as e:
                    logger.debug(f"⚠️ Error parseando elemento de tweet: {e}")
                    continue

            return tweets

        except Exception as e:
            logger.error(f"❌ Error obteniendo tweets de @{username}: {e}")
            return []

        finally:
            if page:
                await page.close()

    def print_tweet(self, tweet_data: dict):
        """Imprime un tweet en la consola con formato"""
        print("\n" + "=" * 80)
        print(f"🐦 NUEVO TWEET de @{tweet_data['username']}")
        print("-" * 80)
        print(f"📝 {tweet_data['text']}")
        print("-" * 80)
        print(f"⏰ {tweet_data['created_at']}")
        print(f"❤️  {tweet_data['likes']} likes | 🔁 {tweet_data['retweets']} RTs | 💬 {tweet_data['replies']} replies")
        print(f"🔗 {tweet_data['url']}")
        print("=" * 80 + "\n")

    async def monitoring_cycle(self):
        """Un ciclo completo de monitoreo"""
        logger.info(f"🔍 Iniciando ciclo de monitoreo ({len(self.usernames)} usuarios)")

        total_new = 0

        for idx, username in enumerate(self.usernames):
            try:
                logger.info(f"👤 Verificando @{username} ({idx + 1}/{len(self.usernames)})")

                new_tweets = await self.get_user_tweets(username)

                if new_tweets:
                    logger.info(f"📨 Encontrados {len(new_tweets)} tweets nuevos de @{username}")

                    for tweet_data in new_tweets:
                        if self.db.save_tweet(tweet_data):
                            total_new += 1
                            self.print_tweet(tweet_data)

                            # Enviar notificación nativa de Linux
                            self.notifier.notify_new_tweet(
                                username=tweet_data['username'],
                                text=tweet_data['text'],
                                url=tweet_data['url']
                            )

                # Delay humano entre usuarios
                if idx < len(self.usernames) - 1:
                    await self.human_delay()

            except Exception as e:
                logger.error(f"Error procesando @{username}: {e}")
                await asyncio.sleep(random.uniform(10, 20))

        if total_new > 0:
            logger.info(f"✓ Ciclo completado: {total_new} tweets nuevos guardados")
        else:
            logger.info("✓ Ciclo completado: sin tweets nuevos")

        return total_new

    async def run(self):
        """Loop principal de monitoreo"""
        logger.info("🚀 Iniciando Twitter Monitor con Playwright")
        logger.info(f"📊 Monitoreando: {', '.join(['@' + u for u in self.usernames])}")
        logger.info(f"⏱️  Intervalo: {self.polling_interval} segundos")

        # Iniciar navegador
        if not await self.start_browser():
            logger.error("❌ No se pudo iniciar el navegador")
            return

        # Verificar login
        if not await self.check_login():
            logger.error("❌ No estás logueado en Twitter")
            logger.info("💡 Ejecuta: python3 browser_login_auto.py")
            await self.cleanup()
            return

        self.is_running = True

        try:
            while self.is_running:
                try:
                    await self.monitoring_cycle()

                    # Esperar hasta el próximo ciclo
                    logger.info(f"⏳ Esperando {self.polling_interval} segundos hasta el próximo ciclo...")
                    await asyncio.sleep(self.polling_interval)

                except KeyboardInterrupt:
                    logger.info("⛔ Deteniendo monitor (Ctrl+C)")
                    self.is_running = False
                    break
                except Exception as e:
                    logger.error(f"❌ Error inesperado: {e}")
                    logger.info("⏳ Esperando 60 segundos antes de reintentar...")
                    await asyncio.sleep(60)

        finally:
            await self.cleanup()

        logger.info("👋 Monitor detenido")

    async def cleanup(self):
        """Limpia recursos del navegador"""
        try:
            if self.context:
                await self.context.close()
                logger.info("✓ Navegador cerrado")
        except Exception as e:
            logger.error(f"Error cerrando navegador: {e}")

    def stop(self):
        """Detiene el monitor"""
        self.is_running = False
