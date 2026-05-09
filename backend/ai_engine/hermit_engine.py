"""
Unified AI Engine - Core system that orchestrates all Hermit AI functionality
Integrates LLAMA3, greetings, voice, database (SQLite/MongoDB), crypto knowledge, online data,
currency conversion, and session-based chat management
"""

import logging
import os
import time
import json
import yaml
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
from enum import Enum
from backend.ai_engine.llama_handler import get_llama_handler
from backend.ai_engine.greetings import get_greeting_system
from backend.ai_engine.response_generator import get_response_generator
from backend.voice.voice_assistant import get_voice_assistant, get_text_to_speech
from backend.database.db_manager import get_db_manager
from backend.database.mongo_db_manager import get_db_manager as get_mongo_manager
from backend.crypto_data.crypto_loader import get_crypto_data_loader
from backend.crypto_data.online_fetcher import get_online_fetcher, is_online

logger = logging.getLogger(__name__)

# Load configuration
CONFIG_PATH = Path(__file__).parent.parent.parent / "config" / "config.yaml"
_config = {}
if CONFIG_PATH.exists():
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        _config = yaml.safe_load(f) or {}
_db_config = _config.get('DATABASE', {})

# Fiat currency symbols for conversion
FIAT_CURRENCIES = {'usd', 'eur', 'gbp', 'jpy', 'cny', 'inr', 'aud', 'cad', 'chf', 'krw', 'rub', 'brl', 'sgd', 'hkd', 'nzd', 'sek', 'nok', 'mxn', 'zar', 'try'}

# Crypto symbols mapped to CoinGecko IDs
CRYPTO_IDS = {
    'btc': 'bitcoin', 'eth': 'ethereum', 'bnb': 'binancecoin', 'xrp': 'ripple',
    'ada': 'cardano', 'sol': 'solana', 'doge': 'dogecoin', 'usdt': 'tether',
    'usdc': 'usd-coin', 'ltc': 'litecoin', 'dot': 'polkadot', 'avax': 'avalanche-2',
    'matic': 'matic-network', 'link': 'chainlink', 'shib': 'shiba-inu',
    'bch': 'bitcoin-cash', 'xlm': 'stellar', 'near': 'near', 'atom': 'cosmos',
    'uni': 'uniswap', 'etc': 'ethereum-classic', 'fil': 'filecoin',
}


class ResponseType(Enum):
    GREETING = "greeting"
    CRYPTO_INFO = "crypto_info"
    CURRENCY_CONVERT = "currency_convert"
    GENERAL_CHAT = "general_chat"
    HELP = "help"
    ERROR = "error"


class HermitAIEngine:
    """Central AI engine for Hermit AI with session management"""
    
    def __init__(self, enable_voice: bool = True):
        logger.info("Initializing Hermit AI Engine...")
        
        self.llama_handler = get_llama_handler()
        self.greeting_system = get_greeting_system()
        self.response_generator = get_response_generator()
        self.voice_assistant = get_voice_assistant(enable_voice=enable_voice)
        self.tts = get_text_to_speech()
        self.crypto_loader = get_crypto_data_loader()
        self.online_fetcher = get_online_fetcher()
        
        db_type = os.environ.get("HERMIT_DB_TYPE", _db_config.get('TYPE', 'mongodb')).lower()
        if db_type == "mongodb":
            try:
                mongo_uri = _db_config.get('MONGO_URI', 'mongodb://localhost:27017')
                mongo_db = _db_config.get('MONGO_DB_NAME', 'hermit_ai')
                self.db = get_mongo_manager(uri=mongo_uri, db_name=mongo_db)
                if not self.db.is_connected:
                    logger.warning("MongoDB unavailable, falling back to SQLite")
                    self.db = get_db_manager()
                    self.db_type = "sqlite"
                else:
                    self.db_type = "mongodb"
            except Exception:
                logger.warning("MongoDB fallback to SQLite")
                self.db = get_db_manager()
                self.db_type = "sqlite"
        else:
            self.db = get_db_manager()
            self.db_type = "sqlite"
        
        self.enable_voice = enable_voice
        self.username = None
        self.conversation_count = 0
        self.current_session_id = None
        self._exchange_rates = {}
        self.is_initialized = True
        
        # Load saved preferences
        saved_name = self.db.get_preference('username')
        if saved_name: self.username = saved_name
        
        # Check system and refresh data if online
        self.system_status = self._check_system_status()
        if is_online():
            self._refresh_online_data()
        
        if self.system_status['healthy']:
            logger.info("✓ Hermit AI Engine fully initialized")
        else:
            logger.warning("⚠ Some components may not be available")
    
    def _check_system_status(self) -> Dict[str, Any]:
        status = {'healthy': True, 'components': {}}
        status['components']['llama'] = self.llama_handler.is_available
        if not self.llama_handler.is_available:
            status['healthy'] = False
        try:
            db_stats = self.db.get_database_stats()
            status['components']['database'] = len(db_stats) > 0
        except Exception:
            status['components']['database'] = False
            status['healthy'] = False
        status['components']['voice'] = self.enable_voice
        status['components']['online'] = is_online()
        return status
    
    def _refresh_online_data(self):
        """Fetch and cache live crypto data and exchange rates when online"""
        try:
            # Fetch exchange rates (using USDT as base)
            rates_data = self.online_fetcher.fetch_exchange_rates()
            if rates_data:
                # Merge with existing cached rates to preserve crypto data if CoinGecko failed
                cached = self.db.get_exchange_rates()
                if cached:
                    for k, v in cached.items():
                        if k not in rates_data:
                            rates_data[k] = v
                self._exchange_rates = rates_data
                self.db.save_exchange_rates(rates_data)
                logger.info(f"✓ Exchange rates updated ({len(rates_data)} currencies)")
            
            # Refresh stored crypto prices
            if hasattr(self.db, 'refresh_all_crypto_data'):
                updated = self.db.refresh_all_crypto_data(self.online_fetcher.fetch_single_coin)
                if updated:
                    logger.info(f"✓ Updated {updated} crypto prices from live data")
            
            # If no crypto data stored, seed with top coins
            try:
                existing = self.db.get_all_cryptos()
                if not existing:
                    top = ['bitcoin', 'ethereum', 'solana', 'binancecoin', 'cardano', 'ripple', 'dogecoin']
                    for cid in top:
                        data = self.online_fetcher.fetch_by_id(cid)
                        if data:
                            self.db.add_crypto(data)
                    logger.info("✓ Seeded database with top crypto data")
            except Exception:
                pass
        except Exception as e:
            logger.warning(f"Could not refresh online data: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        return {
            'healthy': self.system_status['healthy'],
            'components': self.system_status['components'],
            'conversation_count': self.conversation_count,
            'database_stats': self.db.get_database_stats(),
            'ollama_status': 'Running' if self.llama_handler.is_available else 'Not Available',
            'voice_enabled': self.enable_voice,
            'db_type': self.db_type,
            'online': is_online(),
            'current_session': self.current_session_id,
        }
    
    def _ensure_session(self, title: str = None) -> str:
        """Ensure there's a current session, create one if not"""
        if not self.current_session_id:
            self.current_session_id = self.db.create_session(title or "New Chat")
            if not self.current_session_id:
                logger.error("Failed to create session")
                self.current_session_id = "default"
        return self.current_session_id
    
    def new_session(self, title: str = None) -> str:
        """Start a new chat session"""
        self.current_session_id = None
        return self._ensure_session(title)
    
    def process_user_input(self, user_input: str, use_voice_output: bool = False, session_id: str = None) -> Dict[str, Any]:
        self.conversation_count += 1
        logger.info(f"Processing user input: {user_input[:50]}...")
        
        # Set or use provided session
        if session_id:
            self.current_session_id = session_id
        sid = self._ensure_session()
        
        response_type = self._detect_response_type(user_input)
        
        if response_type == ResponseType.GREETING:
            response_text = self._handle_greeting()
            confidence = 0.95
            crypto_data = None
        elif response_type == ResponseType.HELP:
            response_text = self._handle_help_request(user_input)
            confidence = 0.90
            crypto_data = None
        elif response_type == ResponseType.CURRENCY_CONVERT:
            response_text, crypto_data = self._handle_currency_conversion(user_input)
            confidence = 0.90
        elif response_type == ResponseType.CRYPTO_INFO:
            response_text, crypto_data = self._handle_crypto_query(user_input)
            confidence = 0.85
        else:
            response_text = self._handle_general_query(user_input)
            confidence = 0.80
            crypto_data = None
        
        response = {
            'user_input': user_input,
            'response': response_text,
            'type': response_type.value,
            'confidence': confidence,
            'has_voice': use_voice_output,
            'conversation_number': self.conversation_count,
            'session_id': sid,
            'crypto_data': crypto_data,
        }
        
        # Save messages to session
        self.db.add_message_to_session(sid, 'user', user_input)
        self.db.add_message_to_session(sid, 'ai', response_text, metadata={'type': response_type.value, 'confidence': confidence})
        
        # Update session title from first message
        try:
            sess = self.db.get_session(sid)
            if sess and sess.get('title', '').startswith('New Chat'):
                title = (user_input[:40] + '…') if len(user_input) > 42 else user_input
                self.db.update_session_title(sid, title)
        except Exception:
            pass
        
        if use_voice_output and self.enable_voice:
            self.tts.speak_async(response_text)
        
        logger.info(f"Generated response (type={response_type.value}, confidence={confidence})")
        return response
    
    def get_session_messages(self, session_id: str) -> list:
        """Get all messages in a session"""
        session = self.db.get_session(session_id)
        if session and 'messages' in session:
            return session['messages']
        return []
    
    def get_voice_input_and_respond(self, use_voice_output: bool = True) -> Optional[Dict[str, Any]]:
        if not self.enable_voice:
            logger.warning("Voice not enabled")
            return None
        user_input = self.voice_assistant.get_voice_input()
        if not user_input:
            logger.warning("No voice input detected")
            return None
        logger.info(f"Voice input recognized: {user_input}")
        return self.process_user_input(user_input, use_voice_output=use_voice_output)
    
    def _detect_response_type(self, user_input: str) -> ResponseType:
        input_lower = user_input.lower().strip()
        greeting_keywords = ['hello', 'hi', 'hey', 'greetings', 'howdy', "what's up", 'startup']
        if any(keyword in input_lower for keyword in greeting_keywords):
            return ResponseType.GREETING
        help_keywords = ['help', 'what can you do', 'capabilities', 'features', 'how does', 'how do i']
        if any(keyword in input_lower for keyword in help_keywords):
            return ResponseType.HELP
        
        # Currency conversion detection
        convert_patterns = ['convert', 'exchange', 'how much is', 'price of', 'value of', 'to usd', 'to eur', 'to inr', 'to gbp']
        has_convert = any(p in input_lower for p in convert_patterns)
        has_amount = any(c.isdigit() for c in input_lower.split()[:3])
        if has_convert and has_amount:
            return ResponseType.CURRENCY_CONVERT
        
        crypto_keywords = ['bitcoin', 'ethereum', 'btc', 'eth', 'crypto', 'cryptocurrency', 'blockchain',
                          'coin', 'token', 'defi', 'nft', 'price', 'market', 'altcoin',
                          'binance', 'ripple', 'cardano', 'solana', 'dogecoin', 'tether', 'litecoin',
                          'polkadot', 'avalanche', 'matic', 'chainlink', 'shiba']
        if any(keyword in input_lower for keyword in crypto_keywords):
            return ResponseType.CRYPTO_INFO
        return ResponseType.GENERAL_CHAT
    
    def _handle_greeting(self) -> str:
        return self.greeting_system.get_custom_greeting(self.username)
    
    def _handle_help_request(self, user_input: str) -> str:
        if 'tip' in user_input.lower() or 'advice' in user_input.lower():
            return self.greeting_system.get_crypto_tips()
        if 'disclaimer' in user_input.lower():
            return self.greeting_system.get_disclaimer()
        return self.greeting_system.get_help_message()
    
    def _handle_crypto_query(self, user_input: str) -> Tuple[str, Optional[Dict]]:
        coin_name = self._extract_coin_name(user_input)
        crypto_data = None
        
        if coin_name and is_online():
            live_data = self.online_fetcher.fetch_single_coin(coin_name)
            if live_data:
                self.db.add_crypto(live_data)
                crypto_data = self._build_crypto_card(live_data)
                return self._format_crypto_info(live_data), crypto_data
        
        if coin_name:
            crypto = self.db.get_crypto(coin_name)
            if crypto:
                crypto_data = self._build_crypto_card(crypto)
                return self._format_crypto_info(crypto), crypto_data
        
        if self.llama_handler.is_available:
            prompt = f"You are Hermit AI, a crypto expert. Answer this crypto question concisely:\n{user_input}"
            response = self.llama_handler.generate_response(prompt)
            return response if response else self._get_fallback_crypto_response(), None
        
        return self._get_fallback_crypto_response(), None
    
    def _handle_currency_conversion(self, user_input: str) -> Tuple[str, Optional[Dict]]:
        """Parse and handle currency conversion requests"""
        parsed = self._parse_conversion(user_input)
        if not parsed:
            return "I couldn't understand the conversion. Try: 'Convert 100 USD to BTC' or 'How much is 1 ETH in EUR?'", None
        
        amount = parsed['amount']
        from_cur = parsed['from']
        to_cur = parsed['to']
        
        # Get exchange rates
        rates = self._get_rates()
        if not rates:
            return "Exchange rates are not available right now. Please check your internet connection.", None
        
        from_cur_lower = from_cur.lower()
        to_cur_lower = to_cur.lower()
        
        # Resolve to CoinGecko IDs if crypto
        from_id = self._resolve_currency_id(from_cur_lower, rates)
        to_id = self._resolve_currency_id(to_cur_lower, rates)
        
        if from_id is None:
            return f"I don't have exchange rate data for {from_cur}. Try a different currency.", None
        if to_id is None:
            return f"I don't have exchange rate data for {to_cur}. Try a different currency.", None
        
        # Convert: amount * (from_rate / to_rate)
        from_rate = rates.get(from_id)
        to_rate = rates.get(to_id)
        
        if not from_rate or not to_rate:
            return f"Rate data missing for {from_cur} or {to_cur}. Try again later.", None
        
        result = amount * (from_rate / to_rate)
        
        # Format result
        if result < 1:
            result_str = f"{result:.8f}"
        elif result < 100:
            result_str = f"{result:.4f}"
        else:
            result_str = f"{result:,.2f}"
        
        # Build response
        from_symbol = self._currency_symbol(from_cur_lower)
        to_symbol = self._currency_symbol(to_cur_lower)
        
        response = f"💱 **Currency Conversion**\n\n"
        response += f"**{from_symbol}{amount:,.2f} {from_cur.upper()}** = **{to_symbol}{result_str} {to_cur.upper()}**\n\n"
        
        # Show rate info
        rate = from_rate / to_rate
        response += f"📊 Rate: 1 {from_cur.upper()} = {rate:.6f} {to_cur.upper()}\n"
        response += f"📊 Rate: 1 {to_cur.upper()} = {1/rate:.6f} {from_cur.upper()}"
        
        if is_online():
            response += "\n\n🌐 Live rates from CoinGecko"
        else:
            response += "\n\n📴 Using cached rates (last updated)"
        
        # Build card data for UI
        card = {
            'type': 'conversion',
            'from': f"{from_symbol}{amount:,.2f} {from_cur.upper()}",
            'to': f"{to_symbol}{result_str} {to_cur.upper()}",
            'rate': f"1 {from_cur.upper()} = {rate:.6f} {to_cur.upper()}",
        }
        
        return response, card
    
    def _parse_conversion(self, text: str) -> Optional[Dict]:
        """Parse conversion request like 'convert 100 usd to btc' or 'how much is 1 eth in eur'"""
        import re
        text_lower = text.lower()
        
        # Pattern: convert/price/value X CUR to/in CUR
        patterns = [
            r'(?:convert|exchange)\s+([0-9.]+)\s+(\w+)\s+(?:to|in)\s+(\w+)',
            r'(?:how\s+much\s+is|what\s+is)\s+([0-9.]+)\s+(\w+)\s+(?:in|to)\s+(\w+)',
            r'([0-9.]+)\s+(\w+)\s+(?:to|in)\s+(\w+)',
            r'price\s+of\s+([0-9.]+)\s+(\w+)\s+(?:in|to)\s+(\w+)',
        ]
        for pat in patterns:
            match = re.search(pat, text_lower)
            if match:
                amount = float(match.group(1))
                from_cur = match.group(2)
                to_cur = match.group(3)
                return {'amount': amount, 'from': from_cur, 'to': to_cur}
        return None
    
    def _get_rates(self) -> Optional[Dict]:
        """Get current exchange rates, fetch live if online"""
        # Try cache first
        cached = self.db.get_exchange_rates()
        if cached:
            self._exchange_rates = cached
        
        # Fetch live if online
        if is_online():
            try:
                rates = self.online_fetcher.fetch_exchange_rates()
                if rates:
                    # Merge with existing cached rates to preserve crypto rates if CoinGecko failed
                    if self._exchange_rates:
                        for k, v in self._exchange_rates.items():
                            if k not in rates:
                                rates[k] = v
                    self._exchange_rates = rates
                    self.db.save_exchange_rates(rates)
                    logger.info("✓ Exchange rates refreshed")
            except Exception as e:
                logger.warning(f"Could not refresh rates: {e}")
        
        return self._exchange_rates if self._exchange_rates else None
    
    def _resolve_currency_id(self, currency: str, rates: Dict) -> Optional[str]:
        """Resolve currency to a rate key"""
        c = currency.lower()
        if c in rates:
            return c
        # Try crypto mapping
        if c in CRYPTO_IDS:
            crypto_id = CRYPTO_IDS[c]
            if crypto_id in rates:
                return crypto_id
        # Try reverse mapping
        for sym, cid in CRYPTO_IDS.items():
            if c == cid or c == sym:
                if cid in rates:
                    return cid
        return None
    
    def _currency_symbol(self, currency: str) -> str:
        symbols = {
            'usd': '$', 'eur': '€', 'gbp': '£', 'jpy': '¥', 'cny': '¥', 'inr': '₹',
            'btc': '₿', 'eth': 'Ξ', 'sol': '◎', 'bnb': 'B', 'ada': '₳',
            'xrp': '✕', 'doge': 'Ð', 'ltc': 'Ł',
        }
        return symbols.get(currency.lower(), '')
    
    def _build_crypto_card(self, data: Dict) -> Dict:
        """Build crypto card data for UI display"""
        return {
            'type': 'crypto',
            'name': data.get('name', ''),
            'symbol': data.get('symbol', ''),
            'price': data.get('price', 'N/A'),
            'change': data.get('price_change_24h', ''),
            'marketCap': data.get('market_cap', 'N/A'),
            'volume': data.get('volume_24h', 'N/A'),
            'supply': data.get('circulating_supply', 'N/A'),
            'ath': data.get('ath', 'N/A'),
            'desc': data.get('description', '')[:200],
        }
    
    def _extract_coin_name(self, text: str) -> Optional[str]:
        text_upper = text.upper()
        symbols = ['BTC', 'ETH', 'BNB', 'XRP', 'ADA', 'SOL', 'DOGE', 'USDT', 'USDC', 'LTC',
                   'DOT', 'AVAX', 'MATIC', 'LINK', 'SHIB']
        for symbol in symbols:
            if symbol in text_upper:
                return symbol
        for word in text.split():
            results = self.db.search_crypto(word)
            if results:
                return results[0]['symbol']
        return None
    
    def _format_crypto_info(self, crypto: Dict[str, Any]) -> str:
        price_change = crypto.get('price_change_24h', 'N/A')
        ath = crypto.get('ath', 'N/A')
        info = f"""
💰 **{crypto.get('name', 'N/A').upper()}** ({crypto.get('symbol', 'N/A')})

📊 Market Data
  Price: ${crypto.get('price', 'N/A')}
  24h Change: {price_change}
  Market Cap: {crypto.get('market_cap', 'N/A')}
  Volume (24h): {crypto.get('volume_24h', 'N/A')}
  All-Time High: ${ath}
  Circulating Supply: {crypto.get('circulating_supply', 'N/A')}
  Max Supply: {crypto.get('max_supply', 'N/A')}

📋 About
  {crypto.get('description', 'No description available.')[:300]}

📅 Founded: {crypto.get('founded_date', 'Unknown')}
🔗 Website: {crypto.get('website', 'N/A')}
"""
        if is_online():
            info += "\n🌐 Data fetched from live sources (CoinGecko)"
        else:
            info += "\n📴 Offline data (last stored update)"
        return info.strip()
    
    def _handle_general_query(self, user_input: str) -> str:
        if not self.llama_handler.is_available:
            return self._get_fallback_response()
        result = self.response_generator.generate_response(user_input, use_history=True)
        return result['response'] or self._get_fallback_response()
    
    def _get_fallback_response(self) -> str:
        return """I'm currently unable to generate a detailed response. However, you can:

1. Ask about cryptocurrencies (Bitcoin, Ethereum, etc.)
2. Convert currencies ("Convert 100 USD to BTC")
3. Request crypto tips or information
4. Say "help" to see my capabilities

Make sure Ollama is running: https://ollama.ai""".strip()
    
    def _get_fallback_crypto_response(self) -> str:
        return """I can help with cryptocurrency information! I have details about:
- Bitcoin (BTC), Ethereum (ETH), Binance Coin (BNB)
- Ripple (XRP), Cardano (ADA), Solana (SOL)
- Dogecoin (DOGE), Tether (USDT), USD Coin (USDC)
- Litecoin (LTC), Polkadot (DOT), Avalanche (AVAX)
- Polygon (MATIC), Chainlink (LINK), Shiba Inu (SHIB)

Ask me about any of these cryptocurrencies, or "What is Bitcoin?" for more info!""".strip()
    
    def set_username(self, name: str):
        self.username = name
        self.db.set_preference('username', name)
        logger.info(f"Username set to: {name}")
    
    def set_voice_enabled(self, enabled: bool):
        self.enable_voice = enabled
        self.db.set_preference('voice_enabled', str(enabled))
        logger.info(f"Voice enabled: {enabled}")
    
    def set_voice_rate(self, rate: int):
        if 50 <= rate <= 300:
            self.tts.set_rate(rate)
            self.db.set_preference('voice_rate', str(rate))
            logger.info(f"Voice rate set to: {rate} WPM")
    
    def set_voice_volume(self, volume: float):
        if 0.0 <= volume <= 1.0:
            self.tts.set_volume(volume)
            self.db.set_preference('voice_volume', str(volume))
            logger.info(f"Voice volume set to: {volume}")
    
    def search_crypto(self, query: str) -> list:
        results = self.db.search_crypto(query)
        if not results and is_online():
            results = self.online_fetcher.search_coins(query)
        logger.info(f"Crypto search for '{query}': {len(results)} results")
        return results
    
    def get_conversation_history(self, limit: int = 20) -> list:
        # Return session list for sidebar
        if hasattr(self.db, 'get_session_list'):
            return self.db.get_session_list(limit=limit)
        return self.db.get_conversation_history(limit=limit)
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        return self.db.get_session(session_id)
    
    def clear_conversation_history(self):
        self.response_generator.clear_history()
        logger.info("Conversation history cleared")
    
    def export_conversations(self, filename: str = "conversations.json") -> bool:
        try:
            import json
            from pathlib import Path
            history = self.get_conversation_history(limit=1000)
            export_file = Path("./data") / filename
            with open(export_file, 'w') as f:
                json.dump(history, f, indent=2)
            logger.info(f"Exported {len(history)} conversations to {export_file}")
            return True
        except Exception as e:
            logger.error(f"Error exporting conversations: {e}")
            return False
    
    def get_system_info(self) -> Dict[str, Any]:
        return {
            'status': self.get_status(),
            'username': self.username,
            'voice_enabled': self.enable_voice,
            'conversation_count': self.conversation_count,
            'database': self.db.get_database_stats(),
            'cryptos_available': self.db.get_all_cryptos(limit=100),
        }
    
    def create_backup(self) -> bool:
        return self.db.backup_database()
    
    def shutdown(self):
        logger.info("Shutting down Hermit AI Engine...")
        self.db.backup_database()
        logger.info("✓ Shutdown complete")


_engine_instance = None


def get_hermit_ai_engine(enable_voice: bool = True) -> HermitAIEngine:
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = HermitAIEngine(enable_voice=enable_voice)
    return _engine_instance


def shutdown_engine():
    global _engine_instance
    if _engine_instance:
        _engine_instance.shutdown()
        _engine_instance = None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    print("=" * 70)
    print("HERMIT AI - UNIFIED ENGINE TEST")
    print("=" * 70)
    engine = get_hermit_ai_engine(enable_voice=True)
    print(f"System Status: {engine.get_status()}")
