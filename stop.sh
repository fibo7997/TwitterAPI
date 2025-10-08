#!/bin/bash
# Script para detener el Twitter Monitor

echo "⏹️  Deteniendo Twitter Monitor..."
echo ""

# Matar proceso del monitor
echo "🔴 Deteniendo monitor de Twitter..."
pkill -f "python3 main.py"

# Matar proceso del servidor web
echo "🔴 Deteniendo servidor web..."
pkill -f "python3 web_server.py"
lsof -ti:5000 | xargs kill -9 2>/dev/null || true

# Esperar un poco
sleep 2

# Verificar que se detuvieron
if pgrep -f "python3 main.py" > /dev/null || pgrep -f "python3 web_server.py" > /dev/null; then
    echo ""
    echo "⚠️  Algunos procesos siguen activos:"
    ps aux | grep -E "python3 (main|web_server)" | grep -v grep
else
    echo ""
    echo "✅ Twitter Monitor detenido correctamente"
fi
