import os
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuración del monitor desde variables de entorno"""

    @staticmethod
    def get_twitter_accounts() -> List[Dict[str, str]]:
        """Obtiene las cuentas de Twitter configuradas"""
        accounts = []

        for i in range(1, 11):  # Soporta hasta 10 cuentas
            username = os.getenv(f'TWITTER_USER_{i}')
            password = os.getenv(f'TWITTER_PASS_{i}')
            email = os.getenv(f'TWITTER_EMAIL_{i}')
            email_pass = os.getenv(f'TWITTER_EMAIL_PASS_{i}')

            if username and password:
                accounts.append({
                    'username': username,
                    'password': password,
                    'email': email or '',
                    'email_password': email_pass or ''
                })

        return accounts

    @staticmethod
    def get_track_usernames() -> List[str]:
        """Obtiene la lista de usuarios a seguir"""
        usernames_str = os.getenv('TRACK_USERNAMES', '')
        usernames = [u.strip() for u in usernames_str.split(',') if u.strip()]

        if not usernames:
            raise ValueError("No hay usuarios configurados en TRACK_USERNAMES")

        return usernames

    @staticmethod
    def get_polling_interval() -> int:
        """Obtiene el intervalo de polling en segundos"""
        return int(os.getenv('POLLING_INTERVAL', '60'))

    @staticmethod
    def get_proxy() -> str:
        """Obtiene el proxy si está configurado"""
        return os.getenv('PROXY', '')

    @staticmethod
    def get_min_delay() -> int:
        """Delay mínimo entre requests (segundos)"""
        return int(os.getenv('MIN_DELAY', '3'))

    @staticmethod
    def get_max_delay() -> int:
        """Delay máximo entre requests (segundos)"""
        return int(os.getenv('MAX_DELAY', '8'))

    @staticmethod
    def get_max_retries() -> int:
        """Máximo de reintentos en caso de error"""
        return int(os.getenv('MAX_RETRIES', '5'))

    @staticmethod
    def use_stealth_mode() -> bool:
        """Si se debe usar modo stealth (más delays, más humano)"""
        return os.getenv('STEALTH_MODE', 'true').lower() == 'true'

    @staticmethod
    def validate():
        """Valida que la configuración sea correcta"""
        usernames = Config.get_track_usernames()
        if not usernames:
            raise ValueError(
                "No hay usuarios para seguir. "
                "Configura TRACK_USERNAMES en el archivo .env"
            )

        return True
