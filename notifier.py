#!/usr/bin/env python3
"""
Sistema de notificaciones nativas de Linux para nuevos tweets
"""

import subprocess
import logging

logger = logging.getLogger(__name__)


class LinuxNotifier:
    """Envía notificaciones del sistema en Linux usando notify-send"""

    @staticmethod
    def is_available():
        """Verifica si notify-send está disponible"""
        try:
            subprocess.run(['which', 'notify-send'],
                         capture_output=True,
                         check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    @staticmethod
    def notify(title: str, message: str, icon: str = "twitter", urgency: str = "normal"):
        """
        Envía una notificación nativa de Linux

        Args:
            title: Título de la notificación
            message: Mensaje de la notificación
            icon: Icono a mostrar (twitter, mail, info, etc)
            urgency: Urgencia (low, normal, critical)
        """
        if not LinuxNotifier.is_available():
            logger.warning("notify-send no está disponible en el sistema")
            return False

        try:
            # Limitar longitud del mensaje
            if len(message) > 200:
                message = message[:197] + "..."

            subprocess.run([
                'notify-send',
                '--app-name=Twitter Monitor',
                '--icon=' + icon,
                '--urgency=' + urgency,
                '--expire-time=5000',  # 5 segundos
                title,
                message
            ], check=True)

            logger.debug(f"Notificación enviada: {title}")
            return True

        except subprocess.CalledProcessError as e:
            logger.error(f"Error enviando notificación: {e}")
            return False

    @staticmethod
    def notify_new_tweet(username: str, text: str, url: str = ""):
        """
        Notificación específica para nuevo tweet

        Args:
            username: Usuario que tweeteó
            text: Texto del tweet
            url: URL del tweet (opcional)
        """
        title = f"🐦 Nuevo tweet de @{username}"

        # Preparar mensaje
        message = text
        if len(message) > 150:
            message = message[:147] + "..."

        if url:
            message += f"\n\n🔗 {url}"

        return LinuxNotifier.notify(
            title=title,
            message=message,
            icon="twitter",
            urgency="normal"
        )


if __name__ == '__main__':
    # Test
    notifier = LinuxNotifier()

    if notifier.is_available():
        print("✓ notify-send disponible")
        notifier.notify_new_tweet(
            username="zerohedge",
            text="This is a test tweet from the Twitter Monitor system!",
            url="https://twitter.com/zerohedge/status/123456789"
        )
        print("✓ Notificación de prueba enviada")
    else:
        print("✗ notify-send no está disponible")
        print("Instala con: sudo apt install libnotify-bin")
