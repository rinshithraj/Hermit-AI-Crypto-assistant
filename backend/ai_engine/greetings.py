"""
Greetings Module - Handle welcome messages and greetings
Requirement: Application should contain basic greetings
"""

import random
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class GreetingSystem:
    """System for handling greetings and welcome messages"""
    
    def __init__(self):
        """Initialize greeting system with predefined responses"""
        self.greetings = [
            "Hello! I'm Hermit AI, your offline crypto assistant. How can I help you?",
            "Hi there! Welcome to Hermit AI. Ready to discuss cryptocurrencies?",
            "Greetings! I'm Hermit AI. What crypto topic interests you today?",
            "Hello! I'm here to help with crypto information. What would you like to know?",
            "Welcome to Hermit AI! Your personal offline crypto guide. What's on your mind?",
            "Hey! Hermit AI at your service. Ask me anything about crypto!",
            "Good to see you! I'm Hermit AI. Let's talk about cryptocurrencies.",
            "Hello! I work completely offline so your privacy is guaranteed. How can I assist?",
        ]
        
        self.context_greetings = {
            "morning": [
                "Good morning! Let's explore the crypto market today.",
                "Good morning! Ready for some crypto insights?",
                "Morning! What cryptocurrency would you like to learn about?",
            ],
            "afternoon": [
                "Good afternoon! Let's discuss some crypto topics.",
                "Afternoon! Any crypto questions for me?",
                "Good afternoon! What can I help you with?",
            ],
            "evening": [
                "Good evening! Let's wrap up some crypto research.",
                "Evening! Any last-minute crypto questions?",
                "Good evening! What's on your mind about crypto?",
            ],
            "night": [
                "Good night! Final crypto thoughts before bed?",
                "Night owl? Let me help with your crypto queries!",
                "Late night crypto discussion? I'm here for it!",
            ]
        }
        
        self.closing_messages = [
            "Thanks for chatting! Feel free to ask anytime.",
            "Goodbye! Come back whenever you need crypto insights.",
            "See you later! Happy investing!",
            "Take care! Remember: always DYOR (Do Your Own Research)!",
            "Bye! Stay informed about crypto!",
        ]
    
    def get_greeting(self) -> str:
        """
        Get a random greeting message
        
        Returns:
            A greeting string
        """
        greeting = random.choice(self.greetings)
        logger.info(f"Greeting: {greeting}")
        return greeting
    
    def get_time_based_greeting(self, hour: Optional[int] = None) -> str:
        """
        Get a greeting based on time of day
        
        Args:
            hour: Hour in 24-hour format (0-23). If None, uses current hour.
            
        Returns:
            A time-appropriate greeting string
        """
        if hour is None:
            from datetime import datetime
            hour = datetime.now().hour
        
        if 5 <= hour < 12:
            time_period = "morning"
        elif 12 <= hour < 17:
            time_period = "afternoon"
        elif 17 <= hour < 21:
            time_period = "evening"
        else:
            time_period = "night"
        
        greeting = random.choice(self.context_greetings.get(time_period, self.greetings))
        logger.info(f"Time-based greeting ({time_period}): {greeting}")
        return greeting
    
    def get_custom_greeting(self, name: Optional[str] = None) -> str:
        """
        Get a personalized greeting
        
        Args:
            name: User's name
            
        Returns:
            A personalized greeting string
        """
        if name:
            custom_greetings = [
                f"Hello {name}! Welcome to Hermit AI. Ready to learn about crypto?",
                f"Hi {name}! I'm Hermit AI. What can I help you with today?",
                f"Welcome back, {name}! Let's dive into some crypto topics.",
                f"Hey {name}! Great to see you. Any crypto questions?",
            ]
            greeting = random.choice(custom_greetings)
        else:
            greeting = self.get_greeting()
        
        logger.info(f"Custom greeting: {greeting}")
        return greeting
    
    def get_closing_message(self) -> str:
        """
        Get a closing/goodbye message
        
        Returns:
            A closing message string
        """
        message = random.choice(self.closing_messages)
        logger.info(f"Closing message: {message}")
        return message
    
    def get_help_message(self) -> str:
        """Get a help message showing what the AI can do"""
        help_text = """
╔════════════════════════════════════════════════════════════╗
║          HERMIT AI - WHAT CAN I HELP WITH?                ║
╚════════════════════════════════════════════════════════════╝

I'm your offline cryptocurrency assistant! I can help you with:

💰 CRYPTOCURRENCY INFORMATION
   • Ask about specific coins (Bitcoin, Ethereum, etc.)
   • Learn about blockchain technology
   • Understand market concepts

📊 CRYPTO DATA
   • Price information (from last update)
   • Market capitalization
   • Trading volume
   • Historical data

📚 EDUCATIONAL
   • How cryptocurrencies work
   • Blockchain explained
   • DeFi concepts
   • Security best practices

🔒 PRIVACY
   • All conversations are local
   • No data sent online
   • Your privacy is guaranteed
   • Optional internet connection for live data

💡 GENERAL CHAT
   • Just ask me anything about crypto!
   • I can engage in natural conversations
   • Feel free to ask follow-up questions

Type your question or command below:
"""
        return help_text
    
    def get_crypto_tips(self) -> str:
        """Get some helpful crypto tips"""
        tips = [
            "💡 Always verify information from multiple sources before investing.",
            "🔐 Never share your private keys or seed phrases with anyone.",
            "📊 Research the tokenomics before investing in a new project.",
            "⚠️ Be cautious of too-good-to-be-true promises in crypto.",
            "🔄 Dollar-cost averaging can help reduce investment risk.",
            "💾 Always backup your wallet private keys securely.",
            "🎓 Education is crucial in crypto - keep learning!",
            "⏰ Cryptocurrency markets are volatile - invest what you can afford to lose.",
        ]
        tip = random.choice(tips)
        return tip
    
    def get_disclaimer(self) -> str:
        """Get the legal disclaimer"""
        disclaimer = """
⚠️  IMPORTANT DISCLAIMER ⚠️

Hermit AI is an informational tool and does NOT provide:
- Financial advice
- Investment recommendations
- Professional trading guidance

All information provided is for educational purposes only.
Do Your Own Research (DYOR) before making investment decisions.

Cryptocurrency investments involve high risks.
Always consult with a financial advisor if needed.

Use Hermit AI at your own risk.
"""
        return disclaimer


# Global instance
_greeting_system = None


def get_greeting_system() -> GreetingSystem:
    """Get or create the global greeting system instance"""
    global _greeting_system
    
    if _greeting_system is None:
        _greeting_system = GreetingSystem()
        logger.info("Greeting system initialized")
    
    return _greeting_system


if __name__ == "__main__":
    # Test greetings
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    gs = get_greeting_system()
    
    print("=" * 60)
    print("HERMIT AI - GREETING SYSTEM TEST")
    print("=" * 60)
    
    print("\n1. Random Greeting:")
    print(f"   {gs.get_greeting()}")
    
    print("\n2. Time-based Greeting (Morning):")
    print(f"   {gs.get_time_based_greeting(hour=9)}")
    
    print("\n3. Personalized Greeting:")
    print(f"   {gs.get_custom_greeting('Alex')}")
    
    print("\n4. Help Message:")
    print(gs.get_help_message())
    
    print("\n5. Crypto Tip:")
    print(f"   {gs.get_crypto_tips()}")
    
    print("\n6. Closing Message:")
    print(f"   {gs.get_closing_message()}")
    
    print("\n7. Disclaimer:")
    print(gs.get_disclaimer())
