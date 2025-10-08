#!/bin/bash
# Script para ver el estado del Twitter Monitor

echo "📊 Estado del Twitter Monitor"
echo "================================"
echo ""

# Verificar monitor
if pgrep -f "python3 main.py" > /dev/null; then
    MONITOR_PID=$(pgrep -f "python3 main.py")
    echo "✅ Monitor:        ACTIVO (PID: $MONITOR_PID)"
else
    echo "❌ Monitor:        DETENIDO"
fi

# Verificar servidor web
if pgrep -f "python3 web_server.py" > /dev/null; then
    WEB_PID=$(pgrep -f "python3 web_server.py")
    echo "✅ Servidor Web:   ACTIVO (PID: $WEB_PID)"
    echo "   URL: http://localhost:5000"
else
    echo "❌ Servidor Web:   DETENIDO"
fi

echo ""
echo "📝 Últimas 10 líneas del log:"
echo "================================"
tail -10 twitter_monitor.log 2>/dev/null || echo "No hay logs disponibles"

echo ""
echo "💾 Base de datos:"
echo "================================"
if [ -f tweets.db ]; then
    TWEET_COUNT=$(python3 -c "import sqlite3; conn = sqlite3.connect('tweets.db'); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM tweets'); print(cursor.fetchone()[0])" 2>/dev/null)
    echo "📊 Total de tweets: $TWEET_COUNT"

    echo ""
    echo "Últimos 3 tweets:"
    python3 -c "
import sqlite3
conn = sqlite3.connect('tweets.db')
cursor = conn.cursor()
cursor.execute('SELECT username, substr(text, 1, 60), scraped_at FROM tweets ORDER BY id DESC LIMIT 3')
for row in cursor.fetchall():
    print(f'  @{row[0]}: {row[1]}... ({row[2]})')
" 2>/dev/null || echo "Error leyendo tweets"
else
    echo "❌ Base de datos no encontrada"
fi
