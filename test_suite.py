"""
Hermit AI - Comprehensive Test Suite
Tests all major functionality and components
Usage: python test_suite.py
"""

import sys
from pathlib import Path
import logging
import time
from typing import Tuple, List

# Add project to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import components
from backend.ai_engine.hermit_engine import get_hermit_ai_engine, shutdown_engine
from backend.database.db_manager import get_db_manager

# Test results storage
test_results = []

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_test_header(test_name: str):
    """Print test header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}")
    print(f"TEST: {test_name}")
    print(f"{'='*60}{Colors.END}")

def print_result(test_name: str, passed: bool, message: str = ""):
    """Print test result"""
    status = f"{Colors.GREEN}✓ PASS{Colors.END}" if passed else f"{Colors.RED}✗ FAIL{Colors.END}"
    print(f"{status} - {test_name}")
    if message:
        print(f"  {message}")
    test_results.append((test_name, passed))

# Test suite functions

def test_system_initialization() -> bool:
    """Test 1: System Initialization"""
    print_test_header("System Initialization")
    
    try:
        engine = get_hermit_ai_engine(enable_voice=True)
        assert engine is not None, "Engine not initialized"
        assert engine.is_initialized, "Engine initialization flag not set"
        print_result("System Initialization", True, "Engine created and initialized")
        return True
    except Exception as e:
        print_result("System Initialization", False, str(e))
        return False

def test_database_connectivity() -> bool:
    """Test 2: Database Connectivity"""
    print_test_header("Database Connectivity")
    
    try:
        db = get_db_manager()
        stats = db.get_database_stats()
        assert stats is not None, "Database stats not retrieved"
        assert 'crypto_data' in stats, "Crypto data table not found"
        assert stats['crypto_data'] >= 10, f"Expected 10+ cryptos, found {stats['crypto_data']}"
        print_result("Database Connectivity", True, f"Database connected, found {stats['crypto_data']} cryptocurrencies")
        return True
    except Exception as e:
        print_result("Database Connectivity", False, str(e))
        return False

def test_crypto_data_loading() -> bool:
    """Test 3: Cryptocurrency Data Loading"""
    print_test_header("Cryptocurrency Data Loading")
    
    try:
        db = get_db_manager()
        
        # Test specific cryptos
        cryptos = ['BTC', 'ETH', 'BNB']
        for symbol in cryptos:
            crypto = db.get_crypto(symbol)
            assert crypto is not None, f"Crypto {symbol} not found"
            assert 'name' in crypto, f"Crypto {symbol} missing name"
            assert 'price' in crypto, f"Crypto {symbol} missing price"
        
        print_result("Crypto Data Loading", True, f"Successfully loaded {len(cryptos)} cryptocurrencies")
        return True
    except Exception as e:
        print_result("Crypto Data Loading", False, str(e))
        return False

def test_ai_response_generation() -> bool:
    """Test 4: AI Response Generation"""
    print_test_header("AI Response Generation")
    
    try:
        engine = get_hermit_ai_engine(enable_voice=False)
        
        # Test simple query
        response = engine.process_user_input("What is Bitcoin?", use_voice_output=False)
        assert response is not None, "No response generated"
        assert 'response' in response, "Response missing response field"
        assert len(response['response']) > 0, "Response is empty"
        
        print_result("AI Response Generation", True, f"Generated response ({len(response['response'])} chars)")
        return True
    except Exception as e:
        print_result("AI Response Generation", False, str(e))
        return False

def test_greeting_system() -> bool:
    """Test 5: Greeting System"""
    print_test_header("Greeting System")
    
    try:
        engine = get_hermit_ai_engine(enable_voice=False)
        
        # Test greeting
        greeting = engine.greeting_system.get_greeting()
        assert greeting is not None, "No greeting generated"
        assert len(greeting) > 0, "Greeting is empty"
        
        # Test custom greeting
        custom = engine.greeting_system.get_custom_greeting("John")
        assert "John" in custom, "Custom greeting doesn't contain name"
        
        print_result("Greeting System", True, "Greetings generated successfully")
        return True
    except Exception as e:
        print_result("Greeting System", False, str(e))
        return False

def test_crypto_search() -> bool:
    """Test 6: Cryptocurrency Search"""
    print_test_header("Cryptocurrency Search")
    
    try:
        engine = get_hermit_ai_engine(enable_voice=False)
        
        # Test search
        results = engine.search_crypto("ethereum")
        assert results is not None, "Search returned None"
        assert len(results) > 0, "Search returned no results"
        assert 'name' in results[0], "Result missing name field"
        
        print_result("Crypto Search", True, f"Found {len(results)} result(s)")
        return True
    except Exception as e:
        print_result("Crypto Search", False, str(e))
        return False

def test_user_preferences() -> bool:
    """Test 7: User Preferences Management"""
    print_test_header("User Preferences Management")
    
    try:
        engine = get_hermit_ai_engine(enable_voice=False)
        
        # Test setting preferences
        engine.set_username("TestUser")
        assert engine.username == "TestUser", "Username not set correctly"
        
        engine.set_voice_rate(150)
        # Note: actual rate stored in voice_assistant
        
        engine.set_voice_volume(0.8)
        # Note: actual volume stored in voice_assistant
        
        print_result("User Preferences", True, "Preferences set successfully")
        return True
    except Exception as e:
        print_result("User Preferences", False, str(e))
        return False

def test_conversation_logging() -> bool:
    """Test 8: Conversation Logging"""
    print_test_header("Conversation Logging")
    
    try:
        db = get_db_manager()
        
        # Save a conversation
        db.save_conversation(
            user_message="Test message",
            ai_response="Test response",
            source="test",
            confidence=0.95
        )
        
        # Retrieve history
        history = db.get_conversation_history(limit=5)
        assert history is not None, "No history retrieved"
        
        print_result("Conversation Logging", True, f"Logged conversation, history length: {len(history)}")
        return True
    except Exception as e:
        print_result("Conversation Logging", False, str(e))
        return False

def test_database_backup() -> bool:
    """Test 9: Database Backup"""
    print_test_header("Database Backup")
    
    try:
        engine = get_hermit_ai_engine(enable_voice=False)
        
        # Create backup
        backup_created = engine.create_backup()
        assert backup_created, "Backup not created"
        
        print_result("Database Backup", True, "Backup created successfully")
        return True
    except Exception as e:
        print_result("Database Backup", False, str(e))
        return False

def test_system_status() -> bool:
    """Test 10: System Status Monitoring"""
    print_test_header("System Status Monitoring")
    
    try:
        engine = get_hermit_ai_engine(enable_voice=False)
        
        # Get status
        status = engine.get_status()
        assert status is not None, "No status returned"
        assert 'healthy' in status, "Status missing healthy field"
        assert 'components' in status, "Status missing components field"
        
        print_result("System Status", True, f"System health: {'Healthy' if status['healthy'] else 'Issues detected'}")
        return True
    except Exception as e:
        print_result("System Status", False, str(e))
        return False

def run_all_tests() -> Tuple[int, int]:
    """Run all tests and return (passed, failed) counts"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("╔════════════════════════════════════════════╗")
    print("║  🤖 HERMIT AI - COMPREHENSIVE TEST SUITE 🤖 ║")
    print("╚════════════════════════════════════════════╝")
    print(f"{Colors.END}")
    
    tests = [
        test_system_initialization,
        test_database_connectivity,
        test_crypto_data_loading,
        test_ai_response_generation,
        test_greeting_system,
        test_crypto_search,
        test_user_preferences,
        test_conversation_logging,
        test_database_backup,
        test_system_status,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print_result(test.__name__, False, str(e))
            failed += 1
        
        time.sleep(0.5)  # Brief pause between tests
    
    return passed, failed

def print_test_summary(passed: int, failed: int):
    """Print test summary"""
    total = passed + failed
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}{Colors.END}")
    
    print(f"\nTotal Tests: {total}")
    print(f"{Colors.GREEN}✓ Passed: {passed}{Colors.END}")
    print(f"{Colors.RED}✗ Failed: {failed}{Colors.END}")
    print(f"Success Rate: {percentage:.1f}%\n")
    
    if failed == 0:
        print(f"{Colors.GREEN}{Colors.BOLD}✓ ALL TESTS PASSED!{Colors.END}\n")
        return True
    else:
        print(f"{Colors.RED}{Colors.BOLD}✗ SOME TESTS FAILED{Colors.END}\n")
        print("Failed tests:")
        for name, result in test_results:
            if not result:
                print(f"  - {name}")
        print()
        return False

def main():
    """Main test runner"""
    try:
        passed, failed = run_all_tests()
        success = print_test_summary(passed, failed)
        shutdown_engine()
        return 0 if success else 1
    except Exception as e:
        logger.error(f"Test suite error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
