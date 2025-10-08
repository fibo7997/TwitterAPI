import sqlite3
import logging
from datetime import datetime
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class TwitterDatabase:
    """Maneja el almacenamiento de tweets en SQLite"""

    def __init__(self, db_path: str = 'tweets.db'):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        """Crea las tablas si no existen"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tweets (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                text TEXT,
                created_at TEXT,
                likes INTEGER DEFAULT 0,
                retweets INTEGER DEFAULT 0,
                replies INTEGER DEFAULT 0,
                url TEXT,
                scraped_at TEXT
            )
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_username
            ON tweets(username)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_created_at
            ON tweets(created_at DESC)
        ''')

        conn.commit()
        conn.close()
        logger.info(f"Base de datos inicializada: {self.db_path}")

    def save_tweet(self, tweet_data: Dict) -> bool:
        """Guarda un tweet en la base de datos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT OR IGNORE INTO tweets
                (id, username, text, created_at, likes, retweets, replies, url, scraped_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                tweet_data['id'],
                tweet_data['username'],
                tweet_data['text'],
                tweet_data['created_at'],
                tweet_data.get('likes', 0),
                tweet_data.get('retweets', 0),
                tweet_data.get('replies', 0),
                tweet_data['url'],
                datetime.now().isoformat()
            ))
            conn.commit()

            # Si rowcount es 0, el tweet ya existía
            was_new = cursor.rowcount > 0
            return was_new

        except Exception as e:
            logger.error(f"Error guardando tweet {tweet_data.get('id')}: {e}")
            return False
        finally:
            conn.close()

    def get_last_tweet_id(self, username: str) -> int:
        """Obtiene el ID del último tweet visto de un usuario"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT MAX(id) FROM tweets WHERE username = ?
        ''', (username,))

        result = cursor.fetchone()[0]
        conn.close()

        return result if result else 0

    def get_tweet_count(self, username: Optional[str] = None) -> int:
        """Obtiene el total de tweets almacenados"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        if username:
            cursor.execute('SELECT COUNT(*) FROM tweets WHERE username = ?', (username,))
        else:
            cursor.execute('SELECT COUNT(*) FROM tweets')

        count = cursor.fetchone()[0]
        conn.close()

        return count

    def get_recent_tweets(self, limit: int = 10) -> list:
        """Obtiene los tweets más recientes"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, username, text, created_at, likes, retweets, url
            FROM tweets
            ORDER BY created_at DESC
            LIMIT ?
        ''', (limit,))

        tweets = cursor.fetchall()
        conn.close()

        return tweets
