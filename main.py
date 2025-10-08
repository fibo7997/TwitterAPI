#!/usr/bin/env python3
"""
Twitter Tracker - Monitor de tweets en tiempo real
Monitorea cuentas de Twitter y muestra nuevos tweets instantáneamente
"""

import asyncio
import logging
import sys
from monitor_playwright import PlaywrightTwitterMonitor
from config import Config

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('twitter_monitor.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


async def main():
    """Función principal"""
    try:
        # Validar configuración
        logger.info("📋 Validando configuración...")
        Config.validate()

        # Obtener configuración
        usernames = Config.get_track_usernames()
        polling_interval = Config.get_polling_interval()

        logger.info(f"✓ {len(usernames)} usuario(s) a monitorear")

        # Crear monitor con Playwright (usa cookies guardadas)
        monitor = PlaywrightTwitterMonitor(
            usernames=usernames,
            polling_interval=polling_interval
        )

        # Iniciar monitoreo
        await monitor.run()

    except ValueError as e:
        logger.error(f"❌ Error de configuración: {e}")
        logger.error("💡 Asegúrate de crear un archivo .env basado en .env.example")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("\n⛔ Monitor detenido por el usuario")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Error fatal: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Adiós!")
