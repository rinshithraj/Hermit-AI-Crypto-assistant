# Hermit AI - MongoDB Setup Guide

## Overview
Hermit AI uses MongoDB as its primary database for storing crypto data, conversations, and user preferences. If MongoDB is unavailable, it falls back to SQLite automatically.

## Prerequisites
- MongoDB installed locally or accessible via connection string
- Python 3.10+
- pymongo installed (`pip install pymongo`)

## Quick Start

### 1. Install MongoDB
- **Windows**: Download from https://www.mongodb.com/try/download/community
- **Mac**: `brew install mongodb-community`
- **Linux**: `sudo apt install mongodb` or follow https://www.mongodb.com/docs/manual/installation/

### 2. Start MongoDB
```bash
# Windows (if installed as service, auto-starts)
# Mac
brew services start mongodb-community
# Linux
sudo systemctl start mongod
```

### 3. Verify MongoDB is Running
```bash
mongosh
# Should connect to mongodb://localhost:27017
```

### 4. Run Hermit AI
```bash
cd "D:\Hermit AI"
python gui/hermit_gui.py
```

The app will automatically:
1. Connect to MongoDB at `mongodb://localhost:27017`
2. Create the `hermit_ai` database
3. Load offline crypto data if the database is empty
4. Fetch live data from CoinGecko when internet is available

## Configuration

### Custom MongoDB URI
Set the environment variable before running:
```bash
# Windows PowerShell
$env:HERMIT_DB_TYPE="mongodb"
python gui/hermit_gui.py

# Or edit config/config.yaml
```

### SQLite Fallback
If MongoDB is not available, Hermit AI automatically uses SQLite at `./data/hermit_ai.db`. No configuration needed.

## Data Stored in MongoDB
| Collection | Purpose |
|------------|---------|
| `crypto_data` | Cryptocurrency information (offline + live) |
| `conversations` | Chat history |
| `user_preferences` | User settings (name, voice, etc.) |
| `cache` | Cached API responses |
| `search_history` | User search queries |

## Backup
Hermit AI automatically backs up the database on shutdown. You can also manually trigger backups from the System tab in the GUI.

## Troubleshooting
| Issue | Solution |
|-------|----------|
| MongoDB not starting | Check if port 27017 is available |
| Connection refused | Ensure mongod service is running |
| Auth errors | Set `MONGO_URI` with credentials if auth is enabled |
| Falls back to SQLite | MongoDB is unavailable; app works normally with SQLite |
