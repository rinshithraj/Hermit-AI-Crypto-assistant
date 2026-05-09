"""
Hermit AI - Application Launcher
Main entry point - launches Gemini-style GUI by default
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

import logging
from config.logging_config import setup_logging

logger = setup_logging("hermit_ai_launcher", level=logging.INFO)


def print_startup_banner():
    banner = """
+------------------------------------------------------------------------+
|                         HERMIT AI                                      |
|              Offline Cryptocurrency AI Assistant                       |
|                                                                        |
|  Powered by LLAMA3 | MongoDB | Voice | Live Crypto Data               |
+------------------------------------------------------------------------+
"""
    print(banner)


def check_requirements():
    print("\n" + "="*80)
    print("CHECKING SYSTEM REQUIREMENTS")
    print("="*80 + "\n")
    
    checks = []
    
    print(f"  Python {sys.version.split()[0]}")
    checks.append(sys.version_info >= (3, 10))
    
    print("\n  Checking dependencies...")
    required = {
        'PyQt5': 'GUI',
        'speech_recognition': 'Voice',
        'pyttsx3': 'Voice Output',
        'requests': 'Web',
        'pymongo': 'MongoDB',
    }
    
    for package, purpose in required.items():
        try:
            __import__(package.replace('-', '_'))
            print(f"    {package:20} ({purpose})")
            checks.append(True)
        except ImportError:
            print(f"    {package:20} ({purpose}) - MISSING")
            checks.append(False)
    
    print("\n  Checking Ollama...")
    try:
        import requests
        response = requests.get('http://localhost:11434/api/tags', timeout=2)
        if response.status_code == 200:
            print("    Ollama is running")
            checks.append(True)
        else:
            print("    Ollama detected but not responding")
            checks.append(False)
    except Exception:
        print("    Ollama not running (optional - needed for AI responses)")
        checks.append(False)
    
    print("\n" + "="*80)
    return all(checks[:len(required) + 1])


def launch_gui():
    print("\nLaunching Hermit AI GUI...")
    try:
        from gui.hermit_gui import run_gui
        run_gui()
    except Exception as e:
        logger.error(f"Error launching GUI: {e}")
        print(f"Error: {e}")


def main():
    try:
        print_startup_banner()
        check_requirements()
        launch_gui()
        logger.info("Hermit AI shut down gracefully")
    except KeyboardInterrupt:
        print("\nExiting Hermit AI.")
    except Exception as e:
        logger.error(f"Launcher error: {e}")
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
