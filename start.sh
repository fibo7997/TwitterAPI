#!/bin/bash
# Script para iniciar el Twitter Monitor

echo "🐦 Iniciando Twitter Monitor..."
echo ""

# Verificar que estamos en el directorio correcto
cd "$(dirname "$0")"

# Verificar dependencias
if ! python3 -c "import playwright" 2>/dev/null; then
    echo "❌ Playwright no está instalado"
    echo "Instalando dependencias..."
    pip3 install --break-system-packages playwright flask flask-cors python-dotenv
    python3 -m playwright install chromium
fi

# Verificar notify-send
if ! command -v notify-send &> /dev/null; then
    echo "⚠️  notify-send no está instalado (las notificaciones no funcionarán)"
    echo "Instala con: sudo apt install libnotify-bin"
fi

# Verificar que existe .env
if [ ! -f .env ]; then
    echo "❌ No existe el archivo .env"
    echo "Copia .env.example y configura tus credenciales"
    exit 1
fi

# Matar procesos previos si existen
echo "🔄 Limpiando procesos previos..."
pkill -f "python3 main.py" 2>/dev/null
pkill -f "python3 web_server.py" 2>/dev/null
lsof -ti:5000 | xargs kill -9 2>/dev/null || true
sleep 2

# Iniciar monitor en background
echo "🚀 Iniciando monitor de Twitter..."
nohup python3 main.py > /dev/null 2>&1 &
MONITOR_PID=$!
echo "   Monitor PID: $MONITOR_PID"

# Esperar un poco
sleep 2

# Iniciar servidor web en background
echo "🌐 Iniciando servidor web..."
nohup python3 web_server.py > /dev/null 2>&1 &
WEB_PID=$!
echo "   Servidor PID: $WEB_PID"

# Esperar a que el servidor inicie
sleep 3

echo ""
echo "✅ Twitter Monitor iniciado correctamente!"
echo ""
echo "📊 Dashboard: http://localhost:5000"
echo "📝 Logs:      tail -f twitter_monitor.log"
echo ""
echo "Para detener:"
echo "   ./stop.sh"
echo ""
echo "Procesos en ejecución:"
ps aux | grep -E "python3 (main|web_server)" | grep -v grep
