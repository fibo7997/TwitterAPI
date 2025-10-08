#!/usr/bin/env python3
"""
Browser Login Automático - Login completamente automatizado con credenciales
"""

import asyncio
import sys
import json
from pathlib import Path

try:
    from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("❌ ERROR: playwright no está instalado")
    sys.exit(1)

from config import Config


async def automated_twitter_login():
    """Login automático usando credenciales del .env"""
    print("\n" + "=" * 80)
    print("🤖 LOGIN AUTOMÁTICO EN TWITTER")
    print("=" * 80)
    print()

    accounts = Config.get_twitter_accounts()
    if not accounts:
        print("❌ No hay cuentas configuradas en el .env")
        print("💡 Configura TWITTER_USER_1, TWITTER_PASS_1, TWITTER_EMAIL_1")
        return False

    account = accounts[0]
    username = account['username']
    password = account['password']
    email = account.get('email', '')

    print(f"🔑 Cuenta: @{username}")
    print(f"📧 Email: {email}")
    print()

    async with async_playwright() as p:
        user_data_dir = Path.home() / ".twitter_monitor" / "browser_profile"
        user_data_dir.mkdir(parents=True, exist_ok=True)

        print("🚀 Iniciando navegador...")
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=str(user_data_dir),
            headless=False,  # Cambiar a True si quieres que sea invisible
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
            ],
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        try:
            page = await browser.new_page()

            print("🌍 Navegando a Twitter login...")
            try:
                await page.goto('https://twitter.com/i/flow/login', wait_until='domcontentloaded', timeout=30000)
            except:
                await page.goto('https://x.com/i/flow/login', wait_until='domcontentloaded', timeout=30000)

            await asyncio.sleep(3)

            # Paso 1: Ingresar username/email
            print("📝 Ingresando usuario...")
            try:
                # Buscar el campo de input por varios selectores posibles
                username_input = None
                selectors = [
                    'input[autocomplete="username"]',
                    'input[name="text"]',
                    'input[type="text"]'
                ]

                for selector in selectors:
                    try:
                        username_input = await page.wait_for_selector(selector, timeout=5000)
                        if username_input:
                            break
                    except:
                        continue

                if not username_input:
                    print("❌ No se encontró el campo de usuario")
                    return False

                await username_input.fill(username)
                await asyncio.sleep(1)

                # Hacer clic en "Next"
                next_button = await page.wait_for_selector('text="Next"', timeout=5000)
                await next_button.click()
                await asyncio.sleep(3)

            except Exception as e:
                print(f"❌ Error ingresando usuario: {e}")
                return False

            # Paso 2: Manejar verificación adicional (email o teléfono)
            print("🔍 Verificando si hay verificación adicional...")
            try:
                # Twitter a veces pide verificar email o teléfono
                verification_input = await page.wait_for_selector(
                    'input[data-testid="ocfEnterTextTextInput"]',
                    timeout=3000
                )

                if verification_input and email:
                    print("📧 Se requiere verificación de email...")
                    await verification_input.fill(email)
                    await asyncio.sleep(1)

                    next_button = await page.wait_for_selector('text="Next"', timeout=5000)
                    await next_button.click()
                    await asyncio.sleep(3)
            except PlaywrightTimeout:
                print("✓ No se requiere verificación adicional")
            except Exception as e:
                print(f"⚠️ Error en verificación (continuando): {e}")

            # Paso 3: Ingresar contraseña
            print("🔐 Ingresando contraseña...")
            try:
                password_input = await page.wait_for_selector(
                    'input[name="password"]',
                    timeout=10000
                )
                await password_input.fill(password)
                await asyncio.sleep(1)

                # Hacer clic en "Log in"
                login_button = await page.wait_for_selector('text="Log in"', timeout=5000)
                await login_button.click()

                print("⏳ Esperando a que se complete el login...")
                await asyncio.sleep(8)

            except Exception as e:
                print(f"❌ Error ingresando contraseña: {e}")
                return False

            # Verificar si el login fue exitoso
            print("✅ Verificando login...")
            current_url = page.url

            if '/home' in current_url or '/explore' in current_url:
                print("✅ Login exitoso!")

                # Navegar un poco para simular actividad humana
                print("🌐 Navegando para activar la sesión...")
                try:
                    await page.goto('https://twitter.com/home', wait_until='domcontentloaded', timeout=15000)
                    await asyncio.sleep(3)

                    # Scroll un poco
                    await page.evaluate('window.scrollBy(0, 500)')
                    await asyncio.sleep(2)
                except:
                    pass

                # Extraer y guardar cookies
                print("🍪 Guardando cookies...")
                cookies = await browser.cookies()

                cookies_file = Path("twitter_cookies.json")
                with open(cookies_file, 'w') as f:
                    json.dump(cookies, f, indent=2)

                print(f"✅ Cookies guardadas: {cookies_file}")

                # Verificar auth_token
                auth_token = None
                ct0 = None
                for cookie in cookies:
                    if cookie['name'] == 'auth_token':
                        auth_token = cookie['value']
                    if cookie['name'] == 'ct0':
                        ct0 = cookie['value']

                if auth_token and ct0:
                    print("✅ Cookies de autenticación válidas detectadas")
                    print()
                    print("=" * 80)
                    print("🎉 ¡LOGIN COMPLETADO!")
                    print("=" * 80)
                    print()
                    print("Ahora puedes iniciar el monitor:")
                    print("   ./start.sh")
                    print()
                    return True
                else:
                    print("⚠️ No se detectaron cookies de autenticación completas")
                    return False
            else:
                print(f"❌ Login falló - URL actual: {current_url}")
                print("💡 Verifica tus credenciales en el .env")
                return False

        except Exception as e:
            print(f"❌ Error durante el proceso de login: {e}")
            import traceback
            traceback.print_exc()
            return False

        finally:
            print("🔒 Cerrando navegador...")
            await asyncio.sleep(2)
            try:
                await browser.close()
            except:
                pass


if __name__ == '__main__':
    try:
        success = asyncio.run(automated_twitter_login())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⛔ Cancelado")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
