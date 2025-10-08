# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Real-time Twitter monitoring system that scrapes tweets from specified users using Playwright, stores them in SQLite, and sends native Linux notifications. Includes a Flask web dashboard for viewing tweets.

## Essential Commands

### First-Time Setup
```bash
# Install dependencies
pip3 install --break-system-packages playwright flask flask-cors python-dotenv
python3 -m playwright install chromium

# Configure users to monitor
# Create .env file and set TRACK_USERNAMES=username1,username2

# Perform initial Twitter login (opens browser for manual authentication)
python3 browser_login_auto.py
```

### Running the System
```bash
# Start both monitor and web server
./start.sh

# Check status of running processes
./status.sh

# Stop all processes
./stop.sh

# View logs in real-time
tail -f twitter_monitor.log
```

### Development/Testing
```bash
# Run monitor directly (foreground)
python3 main.py

# Run web server directly
python3 web_server.py

# Test notifications
python3 notifier.py

# Query database directly
sqlite3 tweets.db "SELECT * FROM tweets ORDER BY id DESC LIMIT 10;"
```

## Architecture

### Core Components

**main.py** - Entry point that orchestrates the monitoring loop:
- Validates .env configuration via config.py
- Initializes PlaywrightTwitterMonitor with configured usernames
- Runs async monitoring loop until interrupted

**monitor_playwright.py** - Heart of the system (PlaywrightTwitterMonitor class):
- Uses persistent browser context stored in `/home/raffi-tele/.twitter_monitor/browser_profile`
- Scrapes tweet data from user profile pages (article[data-testid="tweet"] elements)
- Tracks last seen tweet ID per user to detect new tweets only
- Implements human-like delays between requests if STEALTH_MODE=true
- Sends notifications via LinuxNotifier for each new tweet
- Runs headless by default for background operation

**web_server.py** - Flask REST API and dashboard:
- Serves HTML dashboard at http://localhost:5000
- `/api/tweets` - Returns last 50 tweets from database
- `/api/stats` - Returns statistics (total count, breakdown by user)
- Frontend auto-refreshes every 3 seconds

**database.py** - SQLite persistence layer (TwitterDatabase class):
- Stores tweets with metrics (likes, retweets, replies) in tweets.db
- `get_last_tweet_id(username)` - Critical for determining what's new
- Uses INSERT OR IGNORE to prevent duplicates

**config.py** - Environment variable configuration:
- `TRACK_USERNAMES` - Comma-separated list of users to monitor (required)
- `POLLING_INTERVAL` - Seconds between scraping cycles (default: 60)
- `STEALTH_MODE` - Enable random delays (default: true)
- `MIN_DELAY`/`MAX_DELAY` - Range for random delays (3-8 seconds)

**notifier.py** - Linux desktop notifications:
- Uses `notify-send` command (requires libnotify-bin package)
- Displays tweet preview with username and link

**browser_login_auto.py** - One-time authentication setup:
- Opens non-headless Chrome browser
- User manually logs into Twitter
- Saves session cookies to persistent profile directory
- Cookies persist for future headless scraping sessions

### Data Flow

1. Monitor reads usernames from .env via Config
2. For each user, browser navigates to twitter.com/{username}
3. Scrapes article elements, extracts tweet data via DOM selectors
4. Compares tweet IDs against database to find new tweets
5. Saves new tweets to SQLite
6. Sends Linux notification for each new tweet
7. Web server independently queries database to serve API

### Authentication

The system relies on **persistent browser sessions** rather than Twitter API credentials:
- Initial login: User authenticates manually via browser_login_auto.py
- Cookies stored in persistent Chromium profile directory
- Subsequent runs: Playwright launches with saved profile (headless)
- If login fails, re-run browser_login_auto.py

### Process Management

start.sh launches two background processes:
- `python3 main.py` - Monitoring loop
- `python3 web_server.py` - Flask server on port 5000

Both redirect output to twitter_monitor.log. PIDs are not tracked, so stop.sh uses `pkill -f` to terminate by process name.

## Important Implementation Details

- Tweet IDs are extracted from URLs using regex: `/status/(\d+)`
- Numbers with K/M suffixes (e.g., "1.2K likes") are parsed in parse_number()
- Browser profile path is hardcoded to `/home/raffi-tele/.twitter_monitor/browser_profile` (monitor_playwright.py:23)
- Web dashboard expects tweets.db in current working directory
- All components use Python logging to twitter_monitor.log

## Configuration Notes

The .env file is **required** - system validates TRACK_USERNAMES at startup and exits if missing. Twitter account credentials (TWITTER_USER_1, etc.) are read by config.py but only used by browser_login_auto.py.
