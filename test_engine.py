"""
Hermit AI - Interactive Test Application
Test the unified AI engine with interactive commands
"""

import logging
from backend.ai_engine.hermit_engine import get_hermit_ai_engine, shutdown_engine

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def print_banner():
    """Print application banner"""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║                          🤖 HERMIT AI - TEST APP 🤖                          ║
║                      Offline Cryptocurrency AI Assistant                    ║
║                                                                              ║
║  An intelligent, voice-enabled crypto advisor that works completely offline ║
║                    with LLAMA3 AI and local data storage                    ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")


def print_menu():
    """Print interactive menu"""
    print("""
┌──────────────────────────────────────────────────────────────────────────────┐
│                              MAIN MENU                                       │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  1. 💬  Text Chat         - Chat with Hermit AI (type your message)         │
│  2. 🎤  Voice Chat         - Use voice to chat (microphone required)        │
│  3. 📊  Crypto Search      - Search for cryptocurrency information         │
│  4. 💡  Get Crypto Tip     - Get cryptocurrency advice                     │
│  5. 📋  Help              - Show help and capabilities                     │
│  6. ⚙️   Settings          - Configure voice and preferences               │
│  7. 📈  System Status      - Check system information                      │
│  8. 💾  Backup Database    - Create database backup                        │
│  9. 📜  View History       - Show conversation history                     │
│  0. ❌  Exit              - Quit the application                            │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
""")


def handle_text_chat(engine):
    """Handle text chat interaction"""
    print("\n" + "="*80)
    print("CHAT MODE - Type 'back' to return to menu")
    print("="*80 + "\n")
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() == 'back':
            break
        
        if not user_input:
            continue
        
        # Process input
        print("\n⏳ Processing...\n")
        response = engine.process_user_input(user_input, use_voice_output=False)
        
        print(f"🤖 Hermit AI:\n{response['response']}\n")
        print(f"[Type: {response['type']}, Confidence: {response['confidence']:.0%}]\n")


def handle_voice_chat(engine):
    """Handle voice chat interaction"""
    print("\n" + "="*80)
    print("VOICE CHAT MODE")
    print("="*80)
    print("\nMake sure your microphone is working.")
    print("Say 'back' or 'exit' to return to menu\n")
    
    while True:
        print("🎤 Listening for voice input...")
        response_obj = engine.get_voice_input_and_respond(use_voice_output=True)
        
        if response_obj:
            print(f"You said: {response_obj['user_input']}")
            print(f"🤖 Response: {response_obj['response'][:150]}...\n")
        else:
            print("⚠ No voice input detected. Try again.\n")


def handle_crypto_search(engine):
    """Handle cryptocurrency search"""
    print("\n" + "="*80)
    print("CRYPTO SEARCH")
    print("="*80 + "\n")
    
    query = input("Search for cryptocurrency (or 'back' to return): ").strip()
    
    if query.lower() == 'back':
        return
    
    if not query:
        print("Please enter a search term.")
        return
    
    print(f"\n🔍 Searching for: {query}\n")
    results = engine.search_crypto(query)
    
    if results:
        for i, crypto in enumerate(results, 1):
            print(f"\n{i}. {crypto['name']} ({crypto['symbol']})")
            print(f"   Price: ${crypto['price']}")
            print(f"   Market Cap: {crypto['market_cap']}")
            print(f"   Description: {crypto['description'][:100]}...")
    else:
        print(f"No cryptocurrencies found matching '{query}'")


def handle_crypto_tip(engine):
    """Handle crypto tip request"""
    print("\n" + "="*80)
    print("CRYPTO TIP")
    print("="*80 + "\n")
    
    response = engine.process_user_input("Give me a crypto tip", use_voice_output=False)
    print(f"💡 Tip: {response['response']}\n")


def handle_help(engine):
    """Handle help request"""
    print("\n" + "="*80)
    print("HELP & CAPABILITIES")
    print("="*80 + "\n")
    
    response = engine.process_user_input("What can you do?", use_voice_output=False)
    print(response['response'])
    print()


def handle_settings(engine):
    """Handle settings configuration"""
    print("\n" + "="*80)
    print("SETTINGS")
    print("="*80 + "\n")
    
    print("1. Set your name")
    print("2. Toggle voice")
    print("3. Set voice rate (WPM)")
    print("4. Set voice volume (0.0-1.0)")
    print("5. Back to menu")
    
    choice = input("\nChoice: ").strip()
    
    if choice == '1':
        name = input("Enter your name: ").strip()
        if name:
            engine.set_username(name)
            print(f"✓ Name set to: {name}\n")
    
    elif choice == '2':
        status = engine.enable_voice
        engine.set_voice_enabled(not status)
        print(f"✓ Voice {'enabled' if not status else 'disabled'}\n")
    
    elif choice == '3':
        try:
            rate = int(input("Enter voice rate (50-300 WPM): ").strip())
            engine.set_voice_rate(rate)
            print(f"✓ Voice rate set to {rate} WPM\n")
        except ValueError:
            print("Invalid input\n")
    
    elif choice == '4':
        try:
            volume = float(input("Enter volume (0.0-1.0): ").strip())
            engine.set_voice_volume(volume)
            print(f"✓ Voice volume set to {volume}\n")
        except ValueError:
            print("Invalid input\n")


def handle_system_status(engine):
    """Handle system status display"""
    print("\n" + "="*80)
    print("SYSTEM STATUS")
    print("="*80 + "\n")
    
    status = engine.get_status()
    
    print("Component Status:")
    print(f"  LLAMA Handler:  {'✓ Running' if status['components']['llama'] else '✗ Not Available'}")
    print(f"  Database:       {'✓ Ready' if status['components']['database'] else '✗ Error'}")
    print(f"  Voice:          {'✓ Enabled' if status['components']['voice'] else '✗ Disabled'}")
    print(f"  Overall:        {'✓ Healthy' if status['healthy'] else '⚠ Issues Detected'}")
    
    print(f"\nOllama Status: {status['ollama_status']}")
    print(f"Conversations: {status['conversation_count']}")
    print(f"Username: {engine.username or 'Not set'}")
    
    print("\nDatabase Statistics:")
    for table, count in status['database_stats'].items():
        print(f"  {table:20}: {count:5} records")
    
    print()


def handle_backup(engine):
    """Handle database backup"""
    print("\n" + "="*80)
    print("DATABASE BACKUP")
    print("="*80 + "\n")
    
    print("Creating backup...")
    if engine.create_backup():
        print("✓ Backup created successfully!\n")
    else:
        print("✗ Backup failed\n")


def handle_view_history(engine):
    """Handle conversation history viewing"""
    print("\n" + "="*80)
    print("CONVERSATION HISTORY")
    print("="*80 + "\n")
    
    history = engine.get_conversation_history(limit=10)
    
    if not history:
        print("No conversation history yet.\n")
        return
    
    print(f"Last {len(history)} conversations:\n")
    
    for i, conv in enumerate(history, 1):
        print(f"{i}. User: {conv['user_message'][:60]}...")
        print(f"   AI:   {conv['ai_response'][:60]}...")
        print(f"   Time: {conv['timestamp']}\n")


def main():
    """Main application loop"""
    print_banner()
    
    # Initialize engine
    print("Initializing Hermit AI Engine...")
    engine = get_hermit_ai_engine(enable_voice=True)
    
    # Check system status
    status = engine.get_status()
    if not status['healthy']:
        print("\n⚠️  WARNING: Some components are not available")
        print("   Make sure Ollama is running: https://ollama.ai")
        print()
    else:
        print("✓ All systems operational!\n")
    
    # Main loop
    while True:
        try:
            print_menu()
            choice = input("Select option: ").strip()
            
            if choice == '1':
                handle_text_chat(engine)
            
            elif choice == '2':
                handle_voice_chat(engine)
            
            elif choice == '3':
                handle_crypto_search(engine)
            
            elif choice == '4':
                handle_crypto_tip(engine)
            
            elif choice == '5':
                handle_help(engine)
            
            elif choice == '6':
                handle_settings(engine)
            
            elif choice == '7':
                handle_system_status(engine)
            
            elif choice == '8':
                handle_backup(engine)
            
            elif choice == '9':
                handle_view_history(engine)
            
            elif choice == '0':
                print("\n" + "="*80)
                print("Thank you for using Hermit AI!")
                print("Shutting down...")
                print("="*80)
                shutdown_engine()
                break
            
            else:
                print("Invalid option. Please try again.\n")
        
        except KeyboardInterrupt:
            print("\n\nInterrupted by user.")
            print("Shutting down Hermit AI...")
            shutdown_engine()
            break
        
        except Exception as e:
            logger.error(f"Error: {e}")
            print(f"\n✗ Error: {e}\n")


if __name__ == "__main__":
    main()
