# Hermit AI - Offline Crypto AI Assistant

## Overview

Hermit AI is a sophisticated AI-powered cryptocurrency assistant with a **Google Gemini-inspired GUI** that works offline while optionally gathering live data online.

## Features

- **LLAMA3 Integration** - Local LLM running via Ollama
- **Voice Assistant** - Speech-to-text (online) and text-to-speech (offline)
- **MongoDB Database** - Primary storage with automatic SQLite fallback
- **Live Crypto Data** - CoinGecko API integration when online, offline fallback when not
- **Basic Greetings** - Time-aware and personalized greeting system
- **Gemini-Style GUI** - Dark theme, sidebar navigation, message bubbles, crypto search panel
- **Cross-Platform** - Windows, Mac, Linux

## Architecture

```
Hermit AI/
├── backend/
│   ├── ai_engine/
│   │   ├── hermit_engine.py      # Main orchestrator (MongoDB + Online Data)
│   │   ├── llama_handler.py      # Ollama LLAMA3 interface
│   │   ├── greetings.py          # Greeting system
│   │   └── response_generator.py # Response generation with context
│   ├── database/
│   │   ├── mongo_db_manager.py   # MongoDB manager (primary)
│   │   └── db_manager.py         # SQLite manager (fallback)
│   ├── crypto_data/
│   │   ├── crypto_loader.py      # Offline crypto data loader
│   │   └── online_fetcher.py     # CoinGecko live data fetcher
│   └── voice/
│       └── voice_assistant.py    # Voice input/output
├── gui/
│   └── hermit_gui.py             # Gemini-style PyQt5 GUI
├── cli/
│   └── hermit_cli.py             # Command-line interface
├── config/
│   └── config.yaml               # Configuration
├── build/
│   └── build_exe.py              # Windows EXE builder (GUI only)
└── docs/
    └── MONGODB_SETUP.md          # MongoDB setup guide
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install MongoDB (recommended)

- Download: https://www.mongodb.com/try/download/community
- Or use SQLite fallback (automatic if MongoDB unavailable)

See [docs/MONGODB_SETUP.md](docs/MONGODB_SETUP.md) for detailed setup.

### 3. Install Ollama (for AI responses)

- Download: https://ollama.ai
- Run: `ollama pull llama3`
- Run: `ollama serve`

### 4. Launch

```bash
python launcher.py
```

Or directly:

```bash
python gui/hermit_gui.py
```

## Build Windows EXE

```bash
python build/build_exe.py
```

The executable will be created in `dist/HermitAI/HermitAI.exe`.

## How It Works

### Database
- **Primary**: MongoDB at `mongodb://localhost:27017`
- **Fallback**: SQLite at `./data/hermit_ai.db` (automatic)
- Set `HERMIT_DB_TYPE=sqlite` to force SQLite

### Online Data
- When internet is available, Hermit AI fetches live data from CoinGecko
- Automatically falls back to offline data when disconnected
- Crypto data is enriched with live prices, market caps, and 24h changes

### Voice
- **Text-to-Speech**: pyttsx3 (fully offline)
- **Speech Recognition**: Google Speech API (requires internet)
- Voice can be toggled on/off in Settings

### Greetings
- Random greetings on startup
- Time-based greetings (morning, afternoon, evening, night)
- Personalized greetings when username is set

## Configuration

Edit `config/config.yaml`:

```yaml
DATABASE:
  TYPE: "mongodb"
  MONGO_URI: "mongodb://localhost:27017"

ONLINE_DATA:
  ENABLED: true
  PROVIDER: "coingecko"

VOICE:
  ENABLED: true
  RATE: 150
  VOLUME: 1.0

AI:
  MODEL: "llama3"
  TEMPERATURE: 0.7
```

## GUI Features

- **Sidebar**: New Chat, Crypto Search, Settings, System Info
- **Chat Area**: Welcome screen, message bubbles, auto-scroll
- **Input Bar**: Text input, voice button, send button
- **Crypto Search**: Search any cryptocurrency with live/offline data
- **Settings**: Voice toggle, speech rate, volume, user profile
- **System Info**: Component status, database stats, backup

## Privacy

- All data stays on your machine
- MongoDB stores data locally
- No tracking or analytics
- Optional internet connection only for live data and voice recognition

## Troubleshooting

| Issue | Solution |
|-------|----------|
| MongoDB not connecting | App falls back to SQLite automatically |
| Ollama not running | AI responses use fallback; install Ollama |
| No voice input | Check microphone; Google STT requires internet |
| No live crypto data | Check internet; offline data is always available |

## License

Private project - All rights reserved
