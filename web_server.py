#!/usr/bin/env python3
"""
Servidor web para mostrar tweets en tiempo real
"""

from flask import Flask, render_template, jsonify
from flask_cors import CORS
import sqlite3
from datetime import datetime

app = Flask(__name__)
CORS(app)

DB_PATH = 'tweets.db'


def get_db():
    """Conexión a la base de datos"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')


@app.route('/api/tweets')
def get_tweets():
    """API para obtener los últimos tweets"""
    try:
        limit = 50
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, username, text, created_at, likes, retweets, replies, url, scraped_at
            FROM tweets
            ORDER BY id DESC
            LIMIT ?
        ''', (limit,))

        tweets = []
        for row in cursor.fetchall():
            tweets.append({
                'id': row['id'],
                'username': row['username'],
                'text': row['text'],
                'created_at': row['created_at'],
                'likes': row['likes'],
                'retweets': row['retweets'],
                'replies': row['replies'],
                'url': row['url'],
                'saved_at': row['scraped_at']
            })

        conn.close()

        return jsonify({
            'success': True,
            'tweets': tweets,
            'count': len(tweets)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats')
def get_stats():
    """API para obtener estadísticas"""
    try:
        conn = get_db()
        cursor = conn.cursor()

        # Total de tweets
        cursor.execute('SELECT COUNT(*) as total FROM tweets')
        total = cursor.fetchone()['total']

        # Tweets por usuario
        cursor.execute('''
            SELECT username, COUNT(*) as count
            FROM tweets
            GROUP BY username
            ORDER BY count DESC
        ''')

        by_user = []
        for row in cursor.fetchall():
            by_user.append({
                'username': row['username'],
                'count': row['count']
            })

        conn.close()

        return jsonify({
            'success': True,
            'total_tweets': total,
            'by_user': by_user
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("🌐 Servidor web iniciado en http://localhost:5000")
    print("📊 Abre tu navegador en http://localhost:5000 para ver los tweets")
    app.run(host='0.0.0.0', port=5000, debug=False)
