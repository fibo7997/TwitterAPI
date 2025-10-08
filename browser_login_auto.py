#!/usr/bin/env python3
"""
Browser Login Automático - Abre navegador directamente
"""

import asyncio
import sys
import json
from pathlib import Path

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("❌ ERROR: playwright no está instalado")
    sys.exit(1)

from config import Config


async def open_browser_for_login():
    """Abre navegador para login manual"""
    print("\n" + "=" * 80)
    print("🌐 ABRIENDO NAVEGADOR CHROME PARA LOGIN")
    print("=" * 80)
    print()

    accounts = Config.get_twitter_accounts()
    if not accounts:
        print("❌ No hay cuentas configuradas")
        return False

    account = accounts[0]
    username = account['username']

    print(f"🔑 Cuenta: @{username}")
    print(f"🔐 Contraseña: {account['password']}")
    print()
    print("📋 INSTRUCCIONES:")
    print("   1. El navegador se abrirá en 3 segundos")
    print("   2. Ve a twitter.com y haz login manualmente")
    print("   3. Navega un poco (scrollea, dale likes)")
    print("   4. Cierra el navegador cuando termines")
    print("   5. Las cookies se guardarán automáticamente")
    print()
    print("⏳ Abriendo navegador en 3 segundos...")
    await asyncio.sleep(3)

    async with async_playwright() as p:
        user_data_dir = Path.home() / ".twitter_monitor" / "browser_profile"
        user_data_dir.mkdir(parents=True, exist_ok=True)

        print("🚀 Navegador Chrome abierto!")
        print("👆 Ahora haz login en Twitter...")
        print()

        browser = await p.chromium.launch_persistent_context(
            user_data_dir=str(user_data_dir),
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
            ],
            viewport={'width': 1280, 'height': 720},
        )

        page = await browser.new_page()

        print("🌍 Navegando a twitter.com...")
        try:
            await page.goto('https://twitter.com/login', wait_until='domcontentloaded', timeout=30000)
        except:
            await page.goto('https://x.com/login', wait_until='domcontentloaded', timeout=30000)

        print()
        print("=" * 80)
        print("✋ AHORA HAZLO TÚ:")
        print("=" * 80)
        print(f"   Usuario: {username}")
        print(f"   Contraseña: (la que está en .env)")
        print()
        print("   1. Completa el login en el navegador")
        print("   2. Navega un poco (scrollea, dale likes)")
        print("   3. DÉJALO ABIERTO por al menos 30 segundos")
        print("   4. Luego CIERRA EL NAVEGADOR cuando termines")
        print()
        print("⏳ El navegador se mantendrá abierto...")
        print("⏳ Tómate tu tiempo - NO hay prisa")
        print("=" * 80)

        # Esperar a que el usuario cierre el navegador
        # Verificar cada 3 segundos en lugar de 2 para dar más tiempo
        try:
            elapsed = 0
            while True:
                await asyncio.sleep(3)
                elapsed += 3

                # Mostrar progreso cada 15 segundos
                if elapsed % 15 == 0:
                    print(f"⏳ Esperando... ({elapsed}s transcurridos - tómate tu tiempo)")

                # Verificar si las páginas del navegador siguen abiertas
                try:
                    pages = browser.pages
                    if not pages:
                        print("🔍 Navegador cerrado detectado")
                        break
                except:
                    print("🔍 Navegador cerrado detectado")
                    break
        except Exception as e:
            print(f"⚠️ Excepción al esperar: {e}")
            pass

        # Extraer cookies antes de cerrar
        print()
        print("🍪 Extrayendo cookies...")
        try:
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
                print("✅ Login exitoso - Cookies válidas detectadas")
                print()
                print("=" * 80)
                print("🎉 ¡COMPLETADO!")
                print("=" * 80)
                print()
                print("Ahora ejecuta el monitor:")
                print("   ./start.sh")
                return True
            else:
                print("⚠️ No se detectaron cookies de login")
                print("   Asegúrate de haber hecho login correctamente")
                return False

        except Exception as e:
            print(f"❌ Error extrayendo cookies: {e}")
            return False
        finally:
            try:
                await browser.close()
            except:
                pass


if __name__ == '__main__':
    try:
        success = asyncio.run(open_browser_for_login())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⛔ Cancelado")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
