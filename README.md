# Twitter Monitor - Live Feed

Monitor de Twitter en tiempo real que rastrea tweets de usuarios específicos y muestra notificaciones instantáneas.

## 🚀 Características

- ✅ Monitoreo en tiempo real de cuentas de Twitter
- 🔔 Notificaciones nativas de Linux
- 🌐 Notificaciones del navegador
- 📊 Dashboard web con auto-actualización
- 💾 Base de datos SQLite para almacenar tweets
- 🎨 Interfaz moderna estilo Twitter

## 📁 Estructura del Proyecto

```
TwitterAPI/
├── main.py                    # Script principal del monitor
├── monitor_playwright.py      # Motor de scraping con Playwright
├── web_server.py             # Servidor web Flask
├── notifier.py               # Sistema de notificaciones
├── database.py               # Manejo de base de datos SQLite
├── config.py                 # Configuración desde .env
├── browser_login_auto.py     # Login automático en Twitter
├── .env                      # Configuración (credenciales, usuarios)
├── templates/
│   └── index.html           # Interfaz web
├── tweets.db                # Base de datos de tweets
└── twitter_monitor.log      # Logs del sistema
```

## 🔧 Archivos Principales

### `main.py`
Monitor principal que:
- Lee configuración del `.env`
- Inicia Playwright con cookies guardadas
- Escanea tweets cada 60 segundos
- Guarda en base de datos
- Envía notificaciones

### `web_server.py`
Servidor Flask que:
- Sirve dashboard en http://localhost:5000
- API REST para consultar tweets
- Auto-actualización cada 3 segundos

### `notifier.py`
Sistema de notificaciones:
- Notificaciones nativas de Linux (notify-send)
- Popup con título y preview del tweet

### `monitor_playwright.py`
Motor de scraping:
- Usa cookies de sesión guardadas
- Extrae tweets de perfiles públicos
- Parsea likes, RTs, replies

## ⚙️ Configuración

Edita el archivo `.env`:

```bash
# Usuario de Twitter a monitorear
TRACK_USERNAMES=zerohedge

# Intervalo de polling (segundos)
POLLING_INTERVAL=60

# Delays para simular comportamiento humano
STEALTH_MODE=true
MIN_DELAY=5
MAX_DELAY=12
```

## 🏃 Uso Rápido

### Primera vez (Login en Twitter)
```bash
python3 browser_login_auto.py
```
Se abre Chrome, loguéate manualmente y cierra el navegador cuando termines.

### Iniciar el sistema
```bash
./start.sh
```
Esto inicia automáticamente:
- Monitor de Twitter (scrapeando cada 60s)
- Servidor web en http://localhost:5000

### Ver estado
```bash
./status.sh
```

### Detener todo
```bash
./stop.sh
```

### Ver logs en vivo
```bash
tail -f twitter_monitor.log
```

## 📊 Procesos en Background

- **Monitor**: Scrapeando tweets cada 60 segundos
- **Web Server**: Sirviendo dashboard en puerto 5000

Para ver logs en tiempo real:
```bash
tail -f twitter_monitor.log
```

## 🔔 Notificaciones

### Navegador
Al abrir http://localhost:5000, el navegador pedirá permiso para notificaciones. Dale "Permitir".

### Linux
Las notificaciones nativas aparecen automáticamente usando `notify-send`.

## 📦 Base de Datos

SQLite almacena todos los tweets en `tweets.db`:

```sql
-- Ver últimos tweets
SELECT * FROM tweets ORDER BY id DESC LIMIT 10;

-- Contar tweets por usuario
SELECT username, COUNT(*) FROM tweets GROUP BY username;
```

## 🛠️ Dependencias

- playwright
- flask
- flask-cors
- python-dotenv
- notify-send (Linux)

## 📝 Logs

Todos los eventos se registran en `twitter_monitor.log`:
- Tweets encontrados
- Errores de scraping
- Notificaciones enviadas

## ⚡ Tips

- El navegador corre en modo headless (invisible)
- Las cookies se guardan en `/home/raffi-tele/.twitter_monitor/browser_profile`
- Si dejas de recibir tweets, vuelve a hacer login con `browser_login_auto.py`
