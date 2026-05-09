"""
Voice Assistant Module - Speech Recognition and Text-to-Speech
Requirement: Voice Assistant functionality
"""

import logging
import pyttsx3
import speech_recognition as sr
from typing import Optional, Tuple
import threading
from pathlib import Path

logger = logging.getLogger(__name__)


class TextToSpeech:
    """Convert text to speech and play audio"""
    
    def __init__(self):
        """Initialize text-to-speech engine"""
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150)  # Speech rate
            self.engine.setProperty('volume', 1.0)  # Volume (0.0 to 1.0)
            logger.info("✓ Text-to-Speech engine initialized")
        except Exception as e:
            logger.error(f"Error initializing TTS: {e}")
            self.engine = None
    
    def speak(self, text: str, wait: bool = True) -> bool:
        """
        Convert text to speech and play
        
        Args:
            text: Text to speak
            wait: Wait for speech to complete
            
        Returns:
            True if successful
        """
        if not self.engine:
            logger.warning("TTS engine not available")
            return False
        
        try:
            self.engine.say(text)
            if wait:
                self.engine.runAndWait()
            else:
                # Run in background thread
                thread = threading.Thread(target=self.engine.runAndWait)
                thread.daemon = True
                thread.start()
            return True
        except Exception as e:
            logger.error(f"Error speaking: {e}")
            return False
    
    def speak_async(self, text: str):
        """Speak asynchronously (non-blocking)"""
        thread = threading.Thread(target=self.speak, args=(text, True))
        thread.daemon = True
        thread.start()
    
    def set_rate(self, rate: int):
        """Set speech rate (words per minute)"""
        if self.engine:
            self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)"""
        if self.engine and 0.0 <= volume <= 1.0:
            self.engine.setProperty('volume', volume)
    
    def get_voices(self) -> list:
        """Get available voices"""
        if not self.engine:
            return []
        
        voices = self.engine.getProperty('voices')
        return [{'id': v.id, 'name': v.name} for v in voices]
    
    def set_voice(self, voice_id: int = 0):
        """Set voice by ID"""
        if self.engine:
            try:
                voices = self.engine.getProperty('voices')
                if 0 <= voice_id < len(voices):
                    self.engine.setProperty('voice', voices[voice_id].id)
            except Exception as e:
                logger.error(f"Error setting voice: {e}")


class SpeechRecognizer:
    """Recognize speech from microphone input"""
    
    def __init__(self):
        """Initialize speech recognizer"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Adjust for ambient noise
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
            logger.info("✓ Speech Recognizer initialized")
        except Exception as e:
            logger.error(f"Error initializing recognizer: {e}")
            self.recognizer = None
            self.microphone = None
    
    def listen_to_speech(self, timeout: int = 10, phrase_time_limit: int = 5) -> Optional[str]:
        """
        Listen for speech from microphone
        
        Args:
            timeout: Time to wait for speech to start (seconds)
            phrase_time_limit: Maximum length of phrase (seconds)
            
        Returns:
            Recognized text or None
        """
        if not self.recognizer or not self.microphone:
            logger.warning("Recognizer not available")
            return None
        
        try:
            with self.microphone as source:
                logger.info("Listening for speech...")
                audio_data = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
            
            logger.info("Processing audio...")
            
            # Try Google Speech Recognition (free, requires internet)
            try:
                text = self.recognizer.recognize_google(audio_data)
                logger.info(f"✓ Recognized: {text}")
                return text
            except sr.UnknownValueError:
                logger.warning("Could not understand audio")
                return None
            except sr.RequestError as e:
                logger.error(f"Speech Recognition API error: {e}")
                return None
        
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Could not request results: {e}")
            return None
        except sr.Timeout:
            logger.warning("No speech detected (timeout)")
            return None
        except Exception as e:
            logger.error(f"Error during speech recognition: {e}")
            return None
    
    def get_microphone_index(self) -> int:
        """Get microphone index for debugging"""
        try:
            mics = sr.Microphone.list_microphone_indexes()
            logger.info(f"Available microphones: {mics}")
            return mics[0] if mics else 0
        except Exception as e:
            logger.error(f"Error getting microphone index: {e}")
            return 0


class VoiceAssistant:
    """Main voice assistant combining TTS and speech recognition"""
    
    def __init__(self, enable_voice: bool = True):
        """
        Initialize voice assistant
        
        Args:
            enable_voice: Enable voice functionality
        """
        self.enabled = enable_voice
        
        if self.enabled:
            self.tts = TextToSpeech()
            self.recognizer = SpeechRecognizer()
            logger.info("✓ Voice Assistant initialized")
        else:
            self.tts = None
            self.recognizer = None
            logger.info("Voice Assistant disabled")
    
    def speak_response(self, text: str, async_mode: bool = False) -> bool:
        """Speak an AI response"""
        if not self.enabled or not self.tts:
            return False
        
        if async_mode:
            self.tts.speak_async(text)
            return True
        else:
            return self.tts.speak(text, wait=True)
    
    def get_voice_input(self) -> Optional[str]:
        """Get input from user via voice"""
        if not self.enabled or not self.recognizer:
            logger.warning("Voice input not available")
            return None
        
        return self.recognizer.listen_to_speech()
    
    def voice_conversation_loop(self):
        """Run interactive voice conversation loop"""
        if not self.enabled:
            print("Voice mode disabled")
            return
        
        print("\n" + "=" * 60)
        print("VOICE ASSISTANT MODE")
        print("=" * 60)
        print("\nSay 'help' for commands")
        print("Say 'exit' or 'quit' to stop\n")
        
        try:
            self.speak_response("Voice assistant ready. Say something!")
            
            while True:
                print("Listening...")
                user_input = self.get_voice_input()
                
                if not user_input:
                    print("(No input detected)")
                    continue
                
                print(f"You: {user_input}")
                
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    self.speak_response("Goodbye!")
                    break
                elif user_input.lower() == 'help':
                    help_text = "I can answer questions about cryptocurrencies. Just ask away!"
                    print(f"AI: {help_text}")
                    self.speak_response(help_text)
                else:
                    # This would normally call the AI engine
                    response = f"You said: {user_input}"
                    print(f"AI: {response}")
                    self.speak_response(response)
        
        except KeyboardInterrupt:
            print("\nVoice assistant stopped.")


# Global instances
_tts_instance = None
_recognizer_instance = None
_voice_assistant_instance = None


def get_text_to_speech() -> TextToSpeech:
    """Get or create global TTS instance"""
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = TextToSpeech()
    return _tts_instance


def get_speech_recognizer() -> SpeechRecognizer:
    """Get or create global recognizer instance"""
    global _recognizer_instance
    if _recognizer_instance is None:
        _recognizer_instance = SpeechRecognizer()
    return _recognizer_instance


def get_voice_assistant(enable_voice: bool = True) -> VoiceAssistant:
    """Get or create global voice assistant instance"""
    global _voice_assistant_instance
    if _voice_assistant_instance is None:
        _voice_assistant_instance = VoiceAssistant(enable_voice=enable_voice)
    return _voice_assistant_instance


if __name__ == "__main__":
    # Test voice assistant
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 60)
    print("HERMIT AI - VOICE ASSISTANT TEST")
    print("=" * 60)
    print()
    
    # Initialize
    tts = get_text_to_speech()
    recognizer = get_speech_recognizer()
    
    # Test TTS
    print("Test 1: Text-to-Speech")
    tts.speak("Hello! I am Hermit AI, your cryptocurrency assistant.")
    print("✓ TTS test complete\n")
    
    # Show available voices
    print("Test 2: Available Voices")
    voices = tts.get_voices()
    for i, voice in enumerate(voices):
        print(f"  {i}: {voice['name']}")
    print()
    
    # Test speech recognition
    print("Test 3: Speech Recognition")
    print("(This requires a microphone and will listen for 5 seconds)")
    response = input("Enable speech test? (y/n): ").lower()
    
    if response == 'y':
        text = recognizer.listen_to_speech(timeout=5, phrase_time_limit=5)
        if text:
            print(f"You said: {text}")
        else:
            print("No speech recognized")
    
    print("\n✓ Voice tests complete")
