Hermit AI - Deploying Offline Crypto Data and Local AI on Linux

Overview
- This guide describes setting up a Linux server (Ubuntu/Debian) to host Hermit AI's local data (offline crypto data) and AI runtime. It uses an embedded SQLite database for minimal cost and ease of setup. Postgres or other DBs can be added later, but SQLite is sufficient for a zero-cost local server.

Prerequisites
- A clean Linux server (Ubuntu 22.04+ recommended) with SSH access
- Python 3.10+ installed
- Ollama installed and running locally if you want offline LLAMA3 model support
- Internet access for initial data fetch or updates (optional)

1) Install required software
- Update and upgrade:
  sudo apt update && sudo apt upgrade -y
- Install Python 3.10+/pip:
  sudo apt install -y python3.10 python3.10-venv python3.10-dev python3-pip
- Install Ollama (offline LLM runtime): follow instructions at https://ollama.ai
- Install PyQt5 and dependencies (for GUI):
  python3.10 -m pip install PyQt5 pyqt5-tools
- Install PyInstaller for packaging executables (optional on server, used for local builds):
  python3.10 -m pip install pyinstaller

2) Setup Hermit AI project on server
- Clone or copy the Hermit AI repository to the server
- Ensure the virtual env is prepared and dependencies installed
  python3.10 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt

3) Configure offline crypto data (SQLite)
- By default, Hermit AI uses SQLite at ./data/hermit_ai.db with offline crypto data loaded via CryptoDataLoader.
- If the DB is empty, the system will auto-load a small offline crypto dataset on initialization (adjust via code if needed).
- To pre-populate data from the server, you can run the Python loader:
  python -c "from backend.crypto_data.crypto_loader import get_crypto_data_loader; loader = get_crypto_data_loader(); loader.load_default_cryptos()"

4) Run the Hermit AI service locally on server
- Start Ollama (if using LLAMA3 locally): ollama serve
- Run the Hermit AI backend (CLI or GUI binaries if packaged on Linux):
  # CLI example (if you have hermit_cli.py or a packaged binary)
  python cli/hermit_cli.py
  # Or start the GUI (requires X11/wayland environment): python gui/hermit_gui.py

Notes
- The Linux server hosts only local data (SQLite) for zero-cost storage. If you later migrate to PostgreSQL, you will need to implement a DB adapter switch in the code to connect to PostgreSQL using psycopg2 and adjust SQL placeholders accordingly.
- If you want to serve the GUI remotely, you can consider a VNC/RDP setup, but this guide focuses on local display for a secure, offline-first workflow.

Security considerations
- Keep Ollama and Hermit AI within the server network. Do not expose the GUI/CLI directly to untrusted networks.
- Regular backups of the SQLite database can be done via Hermit AI's backup function.
