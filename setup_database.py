"""
Database Setup and Initialization Script
Run this once to initialize Hermit AI with offline crypto data
"""

import logging
import sys
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def initialize_hermit_ai():
    """Initialize Hermit AI database and load crypto data"""
    
    print("=" * 70)
    print("HERMIT AI - DATABASE INITIALIZATION")
    print("=" * 70)
    print()
    
    try:
        # Import after logging is setup
        from backend.database.db_manager import get_db_manager
        from backend.crypto_data.crypto_loader import get_crypto_data_loader
        
        print("[1/3] Initializing Database Manager...")
        db = get_db_manager()
        print("✓ Database manager initialized")
        print()
        
        print("[2/3] Creating Database Tables...")
        stats = db.get_database_stats()
        print(f"✓ Database tables ready")
        print(f"  Current records:")
        for table, count in stats.items():
            print(f"    - {table}: {count}")
        print()
        
        print("[3/3] Loading Offline Crypto Data...")
        loader = get_crypto_data_loader()
        loaded_count = loader.load_default_cryptos()
        print(f"✓ Loaded {loaded_count} cryptocurrencies")
        print()
        
        # Show final stats
        print("=" * 70)
        print("FINAL DATABASE STATISTICS")
        print("=" * 70)
        final_stats = db.get_database_stats()
        for table, count in final_stats.items():
            print(f"  {table:20}: {count:5} records")
        print()
        
        # Create backup
        print("Creating database backup...")
        if db.backup_database():
            print("✓ Backup created successfully")
        print()
        
        print("=" * 70)
        print("✓ INITIALIZATION COMPLETE!")
        print("=" * 70)
        print()
        print("Next steps:")
        print("1. Make sure Ollama is installed and running")
        print("2. Run: python main.py")
        print("3. Choose CLI or GUI interface")
        print("4. Start chatting with Hermit AI!")
        print()
        
        return True
        
    except Exception as e:
        logger.error(f"Error during initialization: {e}")
        print()
        print("=" * 70)
        print("✗ INITIALIZATION FAILED")
        print("=" * 70)
        print(f"Error: {e}")
        print()
        return False


def check_requirements():
    """Check if all requirements are met"""
    print("=" * 70)
    print("CHECKING SYSTEM REQUIREMENTS")
    print("=" * 70)
    print()
    
    checks_passed = True
    
    # Check Python version
    print("Checking Python version...")
    if sys.version_info >= (3, 10):
        print(f"✓ Python {sys.version.split()[0]}")
    else:
        print(f"✗ Python {sys.version.split()[0]} (requires 3.10+)")
        checks_passed = False
    print()
    
    # Check dependencies
    print("Checking Python dependencies...")
    required_packages = [
        'PyQt5',
        'speech_recognition',
        'pyttsx3',
        'click',
        'fastapi',
        'sqlalchemy',
        'pandas',
    ]
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} (not installed)")
            checks_passed = False
    
    print()
    
    # Check Ollama
    print("Checking Ollama service...")
    try:
        import requests
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        if response.status_code == 200:
            print("✓ Ollama is running")
        else:
            print("✗ Ollama server error (not responding properly)")
            checks_passed = False
    except requests.exceptions.ConnectionError:
        print("⚠ Ollama is not running (will be needed for full functionality)")
        print("  Download from: https://ollama.ai")
    except Exception as e:
        print(f"⚠ Could not check Ollama: {e}")
    
    print()
    
    if checks_passed:
        print("=" * 70)
        print("✓ ALL CHECKS PASSED - Ready to initialize")
        print("=" * 70)
    else:
        print("=" * 70)
        print("⚠ SOME CHECKS FAILED - See above for details")
        print("=" * 70)
    
    print()
    return checks_passed


if __name__ == "__main__":
    print()
    
    # Check requirements first
    if check_requirements():
        # Continue with initialization
        response = input("Continue with database initialization? (y/n): ").lower().strip()
        if response in ['y', 'yes']:
            print()
            success = initialize_hermit_ai()
            sys.exit(0 if success else 1)
        else:
            print("Initialization cancelled.")
            sys.exit(0)
    else:
        print("Cannot proceed - please fix the issues above.")
        print()
        input("Press Enter to continue...")
        sys.exit(1)
