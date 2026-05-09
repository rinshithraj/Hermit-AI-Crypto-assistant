"""
Response Generator - Orchestrates responses from various modules
Combines LLAMA3 responses, greetings, and crypto knowledge
"""

import logging
from typing import Optional, Dict, Any
from backend.ai_engine.llama_handler import get_llama_handler
from backend.ai_engine.greetings import get_greeting_system

logger = logging.getLogger(__name__)


class ResponseGenerator:
    """Generate AI responses with context awareness"""
    
    def __init__(self):
        """Initialize response generator"""
        self.llama_handler = get_llama_handler()
        self.greeting_system = get_greeting_system()
        self.conversation_history = []
        self.max_history = 10  # Keep last 10 messages for context
    
    def generate_greeting_response(self) -> str:
        """Generate a greeting response"""
        return self.greeting_system.get_greeting()
    
    def generate_response(self, user_input: str, use_history: bool = True) -> Dict[str, Any]:
        """
        Generate an AI response to user input
        
        Args:
            user_input: User's input text
            use_history: Whether to use conversation history for context
            
        Returns:
            Dictionary with response data including:
            - response: The generated text
            - source: Where the response came from
            - confidence: Confidence level
        """
        response_data = {
            "response": None,
            "source": "unknown",
            "confidence": 0.0,
            "user_input": user_input
        }
        
        # Add to conversation history
        self._add_to_history("user", user_input)
        
        # Check if it's a greeting trigger
        if self._is_greeting_trigger(user_input):
            response_data["response"] = self.greeting_system.get_greeting()
            response_data["source"] = "greeting_system"
            response_data["confidence"] = 1.0
            return response_data
        
        # Check if it's a help request
        if self._is_help_request(user_input):
            response_data["response"] = self.greeting_system.get_help_message()
            response_data["source"] = "help_system"
            response_data["confidence"] = 1.0
            return response_data
        
        # Build context for LLAMA
        context = self._build_context(user_input, use_history)
        
        # Get response from LLAMA3
        if self.llama_handler.is_available:
            ai_response = self.llama_handler.generate_response(context)
            
            if ai_response:
                response_data["response"] = ai_response
                response_data["source"] = "llama3"
                response_data["confidence"] = 0.85
                self._add_to_history("assistant", ai_response)
                return response_data
        
        # Fallback response if LLAMA is not available
        response_data["response"] = self._get_fallback_response(user_input)
        response_data["source"] = "fallback"
        response_data["confidence"] = 0.5
        
        return response_data
    
    def _is_greeting_trigger(self, text: str) -> bool:
        """Check if text is a greeting trigger"""
        greetings = ["hello", "hi", "hey", "greetings", "howdy", "hey there", "what's up"]
        text_lower = text.lower().strip()
        return any(greeting in text_lower for greeting in greetings)
    
    def _is_help_request(self, text: str) -> bool:
        """Check if text is a help request"""
        help_words = ["help", "what can you do", "what can i ask", "capabilities", "features"]
        text_lower = text.lower().strip()
        return any(word in text_lower for word in help_words)
    
    def _build_context(self, user_input: str, use_history: bool = True) -> str:
        """
        Build context for LLAMA prompt
        
        Args:
            user_input: The user's current input
            use_history: Whether to include conversation history
            
        Returns:
            Formatted prompt for LLAMA
        """
        system_prompt = """You are Hermit AI, an offline cryptocurrency assistant. 
        You provide accurate, helpful information about cryptocurrencies and blockchain technology.
        You are conversational, friendly, and educational.
        You always include relevant disclaimers about financial advice when appropriate.
        You work completely offline and protect user privacy.
        Keep responses concise but informative (2-3 paragraphs max)."""
        
        if use_history and self.conversation_history:
            # Include recent conversation history
            history_text = "\n".join([
                f"{msg['role'].upper()}: {msg['content']}"
                for msg in self.conversation_history[-self.max_history:-1]
            ])
            context = f"{system_prompt}\n\nConversation History:\n{history_text}\n\nUser: {user_input}"
        else:
            context = f"{system_prompt}\n\nUser: {user_input}"
        
        return context
    
    def _add_to_history(self, role: str, content: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": content
        })
        
        # Keep history size manageable
        if len(self.conversation_history) > self.max_history * 2:
            self.conversation_history = self.conversation_history[-self.max_history:]
    
    def _get_fallback_response(self, user_input: str) -> str:
        """Provide a fallback response when LLAMA is unavailable"""
        fallback_responses = {
            "bitcoin": "Bitcoin is a decentralized cryptocurrency launched in 2009. It operates on a peer-to-peer network using blockchain technology. Do you want to know more specifics about Bitcoin?",
            "ethereum": "Ethereum is a blockchain platform that enables smart contracts and decentralized applications. It uses the Ether (ETH) cryptocurrency. Would you like more details?",
            "crypto": "Cryptocurrency is digital money secured by cryptography. It operates on decentralized networks. What specific aspect interests you?",
            "blockchain": "Blockchain is a distributed ledger technology that records transactions across multiple computers. Each 'block' contains data and is linked to the previous one. Any other questions?",
        }
        
        # Check if input contains keywords for fallback responses
        input_lower = user_input.lower()
        for keyword, response in fallback_responses.items():
            if keyword in input_lower:
                return response
        
        # Generic fallback
        return (
            "I appreciate your question! Due to technical limitations, I couldn't generate "
            "a full response right now. Please make sure Ollama is running locally. "
            "For now, feel free to ask about Bitcoin, Ethereum, or other cryptocurrencies!"
        )
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the current conversation"""
        if not self.conversation_history:
            return "No conversation history yet."
        
        summary = "Conversation Summary:\n"
        for i, msg in enumerate(self.conversation_history, 1):
            summary += f"{i}. {msg['role'].upper()}: {msg['content'][:100]}...\n"
        
        return summary


# Global instance
_response_generator = None


def get_response_generator() -> ResponseGenerator:
    """Get or create the global response generator instance"""
    global _response_generator
    
    if _response_generator is None:
        _response_generator = ResponseGenerator()
        logger.info("Response generator initialized")
    
    return _response_generator


if __name__ == "__main__":
    # Test response generator
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    gen = get_response_generator()
    
    print("=" * 60)
    print("HERMIT AI - RESPONSE GENERATOR TEST")
    print("=" * 60)
    
    # Test greeting
    print("\nTest 1: Greeting")
    result = gen.generate_response("Hello!")
    print(f"User: Hello!")
    print(f"Response: {result['response']}")
    print(f"Source: {result['source']}")
    
    # Test question
    print("\nTest 2: Crypto Question")
    result = gen.generate_response("What is Bitcoin?")
    print(f"User: What is Bitcoin?")
    print(f"Response: {result['response']}")
    print(f"Source: {result['source']}")
    
    # Test help
    print("\nTest 3: Help Request")
    result = gen.generate_response("What can you do?")
    print(f"User: What can you do?")
    print(f"Response (truncated): {result['response'][:200]}...")
    print(f"Source: {result['source']}")
