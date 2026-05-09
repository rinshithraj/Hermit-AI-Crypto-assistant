"""
Hermit AI - Offline Crypto AI Assistant
Main Application Entry Point
"""

import sys
import os
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

def main():
    """Main entry point for Hermit AI"""
    print("=" * 60)
    print("Hermit AI - Offline Crypto AI Assistant")
    print("=" * 60)
    print("\nWelcome to Hermit AI!")
    print("\nPlease choose an interface:")
    print("1. CLI (Command Line Interface)")
    print("2. GUI (Graphical User Interface)")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        from cli.main import run_cli
        run_cli()
    elif choice == "2":
        from gui.main_window import run_gui
        run_gui()
    elif choice == "3":
        print("Goodbye!")
        sys.exit(0)
    else:
        print("Invalid choice. Please try again.")
        main()

if __name__ == "__main__":
    main()
