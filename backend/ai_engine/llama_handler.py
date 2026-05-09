"""
LLAMA3 Handler - Interface with Ollama for LLM responses
This module handles all communication with the local LLAMA3 model running via Ollama
"""

import requests
import json
import os
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class LLAMAHandler:
    """
    Handles communication with LLAMA3 model via Ollama
    
    Ollama must be running locally for this to work.
    Default: http://127.0.0.1:11434
    """
    
    def __init__(self, 
                 ollama_host: str = "http://127.0.0.1:11434",
                 model_name: str = "llama2",
                  temperature: float = 0.7,
                  max_tokens: int = 1024,
                  timeout: int = 60):
        """
        Initialize LLAMA Handler
        
        Args:
            ollama_host: URL of Ollama service
            model_name: Name of the LLAMA model to use
            temperature: Creativity level (0.0-1.0)
            max_tokens: Maximum response length
            timeout: Request timeout in seconds
        """
        self.ollama_host = ollama_host
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.is_available = False
        
        # Check if Ollama is running
        self._check_ollama_status()
    
    def _check_ollama_status(self) -> bool:
        """Check if Ollama service is running and select best available model"""
        try:
            response = requests.get(f"{self.ollama_host}/api/tags", timeout=5)
            if response.status_code == 200:
                self.is_available = True
                logger.info("✓ Ollama service is running and accessible")
                
                # Auto-detect best available model
                data = response.json()
                available = [m['name'] for m in data.get('models', [])]
                
                if available:
                    # Prefer models with 'llama3' or 'llama' in name
                    preferred_order = ['llama3', 'llama3.1', 'llama3.2', 'llama3:8b', 'llama3:70b',
                                       'llama', 'llama2', 'llama2:13b', 'mistral', 'gemma', 'phi3']
                    selected = None
                    for pref in preferred_order:
                        for m in available:
                            if pref in m.lower():
                                selected = m
                                break
                        if selected:
                            break
                    
                    if not selected:
                        selected = available[0]
                    
                    if selected != self.model_name:
                        logger.info(f"Auto-selected model: {selected} (requested: {self.model_name})")
                        self.model_name = selected
                    else:
                        logger.info(f"Using model: {self.model_name}")
                
                return True
        except requests.exceptions.ConnectionError:
            logger.warning(f"✗ Cannot connect to Ollama at {self.ollama_host}")
            logger.warning("Please make sure Ollama is installed and running.")
            logger.warning("Download from: https://ollama.ai")
            self.is_available = False
        except Exception as e:
            logger.error(f"Error checking Ollama status: {e}")
            self.is_available = False
        
        return False
    
    def list_available_models(self) -> list:
        """Get list of available models on Ollama"""
        if not self.is_available:
            return []
        
        try:
            response = requests.get(
                f"{self.ollama_host}/api/tags",
                timeout=self.timeout
            )
            if response.status_code == 200:
                data = response.json()
                models = [model['name'] for model in data.get('models', [])]
                return models
        except Exception as e:
            logger.error(f"Error listing models: {e}")
        
        return []
    
    def pull_model(self, model_name: str = None) -> bool:
        """
        Download a model from Ollama registry
        
        Args:
            model_name: Name of model to pull (default: llama2)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_available:
            logger.error("Ollama is not running. Please start Ollama first.")
            return False
        
        model = model_name or self.model_name
        logger.info(f"Pulling model: {model}")
        
        try:
            response = requests.post(
                f"{self.ollama_host}/api/pull",
                json={"name": model},
                timeout=None  # Model pulling can take time
            )
            
            if response.status_code == 200:
                logger.info(f"✓ Model {model} pulled successfully")
                return True
            else:
                logger.error(f"Failed to pull model: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error pulling model: {e}")
            return False
    
    def generate_response(self, 
                         prompt: str,
                         model: Optional[str] = None) -> Optional[str]:
        """
        Generate a response from LLAMA3 model
        
        Args:
            prompt: Input prompt for the model
            model: Optional model name (uses default if not specified)
            
        Returns:
            Generated text response or None if error
        """
        if not self.is_available:
            logger.error("Ollama is not available. Cannot generate response.")
            return None
        
        model_to_use = model or self.model_name
        
        try:
            payload = {
                "model": model_to_use,
                "prompt": prompt,
                "stream": False,
                "temperature": self.temperature,
                "top_p": 0.9,
                "top_k": 40,
            }
            
            response = requests.post(
                f"{self.ollama_host}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                generated_text = data.get('response', '').strip()
                
                # Log stats if available
                if 'eval_count' in data:
                    logger.debug(f"Tokens generated: {data['eval_count']}")
                
                return generated_text
            else:
                logger.error(f"Error generating response: {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            logger.error("Request timeout - model might be too large or system too slow")
            return None
        except Exception as e:
            logger.error(f"Error during generation: {e}")
            return None
    
    def chat(self, 
             messages: list,
             model: Optional[str] = None) -> Optional[str]:
        """
        Generate a response in a chat format
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
                     e.g., [{"role": "user", "content": "Hello"}]
            model: Optional model name
            
        Returns:
            Generated text response or None if error
        """
        if not self.is_available:
            logger.error("Ollama is not available. Cannot generate response.")
            return None
        
        model_to_use = model or self.model_name
        
        try:
            payload = {
                "model": model_to_use,
                "messages": messages,
                "stream": False,
                "temperature": self.temperature,
            }
            
            response = requests.post(
                f"{self.ollama_host}/api/chat",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                message_content = data.get('message', {}).get('content', '').strip()
                return message_content
            else:
                logger.error(f"Error in chat: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error in chat: {e}")
            return None
    
    def stream_response(self, prompt: str, model: Optional[str] = None):
        """
        Stream a response token by token (useful for real-time display)
        
        Args:
            prompt: Input prompt
            model: Optional model name
            
        Yields:
            Generated text chunks
        """
        if not self.is_available:
            logger.error("Ollama is not available.")
            return
        
        model_to_use = model or self.model_name
        
        try:
            payload = {
                "model": model_to_use,
                "prompt": prompt,
                "stream": True,
                "temperature": self.temperature,
            }
            
            response = requests.post(
                f"{self.ollama_host}/api/generate",
                json=payload,
                stream=True,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        data = json.loads(line)
                        chunk = data.get('response', '')
                        if chunk:
                            yield chunk
            else:
                logger.error(f"Error streaming response: {response.text}")
                
        except Exception as e:
            logger.error(f"Error streaming response: {e}")


# Global instance for easy access
_llama_instance = None


def get_llama_handler(reinitialize: bool = False) -> LLAMAHandler:
    """Get or create a global LLAMA handler instance"""
    global _llama_instance
    
    if _llama_instance is None or reinitialize:
        _llama_instance = LLAMAHandler()
    
    return _llama_instance


if __name__ == "__main__":
    # Test the LLAMA handler
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    handler = get_llama_handler()
    
    if handler.is_available:
        print("\n✓ Ollama is running!")
        print(f"Available models: {handler.list_available_models()}")
        
        # Example: Generate a response
        prompt = "Tell me about Bitcoin in one sentence."
        print(f"\nPrompt: {prompt}")
        response = handler.generate_response(prompt)
        if response:
            print(f"Response: {response}")
    else:
        print("\n✗ Ollama is not running.")
        print("Instructions:")
        print("1. Download Ollama from: https://ollama.ai")
        print("2. Install and run Ollama")
        print("3. In terminal, run: ollama pull llama2")
        print("4. Run: ollama serve")
        print("5. Keep the server running while using Hermit AI")
