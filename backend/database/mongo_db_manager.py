"""
MongoDB Manager - Handle MongoDB database operations for Hermit AI
Stores crypto data, user preferences, and conversation logs
"""

import json
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, PyMongoError

logger = logging.getLogger(__name__)

DEFAULT_MONGO_URI = "mongodb://localhost:27017"
DEFAULT_DB_NAME = "hermit_ai"


class MongoDBManager:
    """Manages MongoDB for Hermit AI"""
    
    def __init__(self, uri: str = DEFAULT_MONGO_URI, db_name: str = DEFAULT_DB_NAME):
        self.uri = uri
        self.db_name = db_name
        self.client = None
        self.db = None
        self._connect()
    
    def _connect(self):
        """Connect to MongoDB"""
        try:
            # Parse and enhance URI with Atlas-required parameters
            uri = self.uri
            if 'mongodb+srv://' in uri:
                # Add Atlas-required parameters if not present
                if '?' not in uri:
                    uri += '?retryWrites=true&w=majority&appName=Cluster0'
                elif 'retryWrites' not in uri:
                    uri += '&retryWrites=true&w=majority'
            
            self.client = MongoClient(
                uri,
                serverSelectionTimeoutMS=10000,
                connectTimeoutMS=10000,
                socketTimeoutMS=45000,
                tls=True,
            )
            self.client.admin.command('ping')
            self.db = self.client[self.db_name]
            self._ensure_collections()
            logger.info("✓ MongoDB connected successfully")
        except ConnectionFailure as e:
            logger.warning(f"⚠ MongoDB connection failed: {e}, falling back to offline mode")
            self.client = None
            self.db = None
        except Exception as e:
            logger.error(f"MongoDB connection error: {e}")
            self.client = None
            self.db = None
    
    def _ensure_collections(self):
        """Create collections if they don't exist"""
        if self.db is None:
            return
        collections = ['crypto_data', 'chat_sessions', 'conversations', 'user_preferences', 'cache', 'search_history']
        for col in collections:
            if col not in self.db.list_collection_names():
                self.db.create_collection(col)
                logger.info(f"Created collection: {col}")
    
    @property
    def is_connected(self) -> bool:
        return self.client is not None and self.db is not None
    
    def _get_collection(self, name):
        if self.db is None:
            return None
        return self.db[name]
    
    def add_crypto(self, crypto_data: Dict[str, Any]) -> bool:
        try:
            col = self._get_collection('crypto_data')
            if col is None:
                return False
            crypto_data['last_updated'] = datetime.now(timezone.utc).isoformat()
            col.replace_one(
                {'symbol': crypto_data.get('symbol')},
                crypto_data,
                upsert=True
            )
            logger.info(f"✓ Added/Updated: {crypto_data.get('name')}")
            return True
        except Exception as e:
            logger.error(f"Error adding crypto: {e}")
            return False
    
    def get_crypto(self, symbol: str) -> Optional[Dict]:
        try:
            col = self._get_collection('crypto_data')
            if col is None:
                return None
            row = col.find_one({'symbol': symbol.upper()})
            if row:
                row.pop('_id', None)
                return row
            return None
        except Exception as e:
            logger.error(f"Error getting crypto: {e}")
            return None
    
    def search_crypto(self, query: str) -> List[Dict]:
        try:
            col = self._get_collection('crypto_data')
            if col is None:
                return []
            search_term = query.lower()
            results = list(col.find({
                '$or': [
                    {'symbol': {'$regex': search_term, '$options': 'i'}},
                    {'name': {'$regex': search_term, '$options': 'i'}},
                ]
            }).limit(10))
            for r in results:
                r.pop('_id', None)
            self.add_search_history(query, len(results))
            return results
        except Exception as e:
            logger.error(f"Error searching crypto: {e}")
            return []
    
    def get_all_cryptos(self, limit: int = 100) -> List[Dict]:
        try:
            col = self._get_collection('crypto_data')
            if col is None:
                return []
            results = list(col.find().sort('name', 1).limit(limit))
            for r in results:
                r.pop('_id', None)
            return results
        except Exception as e:
            logger.error(f"Error getting all cryptos: {e}")
            return []
    
    def save_conversation(self, user_msg: str, ai_response: str,
                         source: str = "llama3", confidence: float = 0.85) -> bool:
        try:
            col = self._get_collection('conversations')
            if col is None:
                return False
            col.insert_one({
                'user_message': user_msg,
                'ai_response': ai_response,
                'source': source,
                'confidence': confidence,
                'timestamp': datetime.now(timezone.utc).isoformat()
            })
            return True
        except Exception as e:
            logger.error(f"Error saving conversation: {e}")
            return False
    
    def get_conversation_history(self, limit: int = 20) -> List[Dict]:
        try:
            col = self._get_collection('conversations')
            if col is None:
                return []
            results = list(col.find().sort('timestamp', -1).limit(limit))
            for r in results:
                r['id'] = str(r.pop('_id'))
            return list(reversed(results))
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
    
    def delete_conversation(self, conv_id: str) -> bool:
        try:
            col = self._get_collection('chat_sessions')
            if col is None:
                return False
            # session_id is stored as a field, not as _id
            result = col.delete_one({'session_id': conv_id})
            if result.deleted_count > 0:
                return True
        except Exception as e:
            logger.error(f"Error deleting from chat_sessions: {e}")
        # Fallback to old collection
        try:
            col = self._get_collection('conversations')
            if col is None:
                return False
            from bson.objectid import ObjectId
            result = col.delete_one({'_id': ObjectId(conv_id)})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error deleting conversation: {e}")
            return False

    def create_session(self, title: str = "New Chat") -> Optional[str]:
        """Create a new chat session, return session_id"""
        try:
            col = self._get_collection('chat_sessions')
            if col is None: return None
            session_id = str(datetime.now(timezone.utc).timestamp()).replace('.', '')
            doc = {
                'session_id': session_id,
                'title': title,
                'created_at': datetime.now(timezone.utc).isoformat(),
                'updated_at': datetime.now(timezone.utc).isoformat(),
                'messages': []
            }
            col.insert_one(doc)
            return session_id
        except Exception as e:
            logger.error(f"Error creating session: {e}")
            return None

    def add_message_to_session(self, session_id: str, role: str, content: str, metadata: Dict = None) -> bool:
        """Add a message to an existing session"""
        try:
            col = self._get_collection('chat_sessions')
            if col is None: return False
            msg = {
                'role': role,
                'content': content,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
            if metadata:
                msg['metadata'] = metadata
            col.update_one(
                {'session_id': session_id},
                {
                    '$push': {'messages': msg},
                    '$set': {'updated_at': datetime.now(timezone.utc).isoformat()}
                }
            )
            return True
        except Exception as e:
            logger.error(f"Error adding message to session: {e}")
            return False

    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get a full session with all messages"""
        try:
            col = self._get_collection('chat_sessions')
            if col is None: return None
            doc = col.find_one({'session_id': session_id})
            if doc:
                doc['id'] = str(doc.pop('_id'))
                return doc
            return None
        except Exception as e:
            logger.error(f"Error getting session: {e}")
            return None

    def get_session_list(self, limit: int = 20) -> List[Dict]:
        """Get list of sessions (for sidebar)"""
        try:
            col = self._get_collection('chat_sessions')
            if col is None: return []
            results = list(col.find({}, {'messages': 0}).sort('updated_at', -1).limit(limit))
            for r in results:
                r['id'] = str(r.pop('_id'))
            return results
        except Exception as e:
            logger.error(f"Error getting session list: {e}")
            return []

    def update_session_title(self, session_id: str, title: str) -> bool:
        try:
            col = self._get_collection('chat_sessions')
            if col is None: return False
            col.update_one({'session_id': session_id}, {'$set': {'title': title}})
            return True
        except Exception as e:
            logger.error(f"Error updating session title: {e}")
            return False

    def refresh_all_crypto_data(self, fetcher_func) -> int:
        """Fetch live data for all tracked cryptos and update"""
        try:
            col = self._get_collection('crypto_data')
            if col is None: return 0
            existing = list(col.find({}, {'symbol': 1}))
            symbols = [doc.get('symbol', '').upper() for doc in existing]
            updated = 0
            for sym in symbols:
                data = fetcher_func(sym)
                if data:
                    self.add_crypto(data)
                    updated += 1
            logger.info(f"✓ Refreshed {updated} crypto entries from live data")
            return updated
        except Exception as e:
            logger.error(f"Error refreshing crypto data: {e}")
            return 0

    def get_all_crypto_prices(self) -> List[Dict]:
        """Get current prices for all stored cryptos"""
        try:
            col = self._get_collection('crypto_data')
            if col is None: return []
            results = list(col.find({}, {'symbol': 1, 'name': 1, 'price': 1, 'price_change_24h': 1, 'last_updated': 1}))
            for r in results:
                r.pop('_id', None)
            return results
        except Exception as e:
            logger.error(f"Error getting crypto prices: {e}")
            return []

    def get_exchange_rates(self) -> Optional[Dict]:
        """Get current exchange rates for currency conversion"""
        try:
            col = self._get_collection('exchange_rates')
            if col is None: return None
            doc = col.find_one()
            if doc:
                doc.pop('_id', None)
                return doc.get('rates')
            return None
        except Exception as e:
            logger.error(f"Error getting exchange rates: {e}")
            return None

    def save_exchange_rates(self, rates: Dict) -> bool:
        try:
            col = self._get_collection('exchange_rates')
            if col is None: return False
            col.replace_one(
                {},
                {'rates': rates, 'updated_at': datetime.now(timezone.utc).isoformat()},
                upsert=True
            )
            return True
        except Exception as e:
            logger.error(f"Error saving exchange rates: {e}")
            return False
    
    def set_preference(self, key: str, value: str) -> bool:
        try:
            col = self._get_collection('user_preferences')
            if col is None:
                return False
            col.replace_one(
                {'key': key},
                {'key': key, 'value': value, 'updated_at': datetime.now(timezone.utc).isoformat()},
                upsert=True
            )
            return True
        except Exception as e:
            logger.error(f"Error setting preference: {e}")
            return False
    
    def get_preference(self, key: str, default: str = None) -> Optional[str]:
        try:
            col = self._get_collection('user_preferences')
            if col is None:
                return default
            row = col.find_one({'key': key})
            return row['value'] if row else default
        except Exception as e:
            logger.error(f"Error getting preference: {e}")
            return default
    
    def add_search_history(self, query: str, results_count: int = 0) -> bool:
        try:
            col = self._get_collection('search_history')
            if col is None:
                return False
            col.insert_one({
                'query': query,
                'results_count': results_count,
                'timestamp': datetime.now(timezone.utc).isoformat()
            })
            return True
        except Exception as e:
            logger.error(f"Error adding search history: {e}")
            return False
    
    def get_database_stats(self) -> Dict[str, int]:
        try:
            if self.db is None:
                return {}
            stats = {}
            for col_name in ['crypto_data', 'conversations', 'user_preferences', 'cache', 'search_history']:
                stats[col_name] = self.db[col_name].count_documents({})
            return stats
        except Exception as e:
            logger.error(f"Error getting database stats: {e}")
            return {}
    
    def backup_database(self, backup_path: str = None) -> bool:
        try:
            import shutil
            from pathlib import Path
            if backup_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_dir = Path("./data/backups")
                backup_dir.mkdir(parents=True, exist_ok=True)
                backup_path = str(backup_dir / f"hermit_ai_mongo_{timestamp}.json")
            data = {}
            for col_name in self.db.list_collection_names():
                data[col_name] = list(self.db[col_name].find())
                for item in data[col_name]:
                    item.pop('_id', None)
            with open(backup_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            logger.info(f"✓ Database backed up to: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Error backing up database: {e}")
            return False
    
    def clear_cache(self, days: int = 7) -> int:
        try:
            col = self._get_collection('cache')
            if col is None:
                return 0
            from datetime import timedelta
            cutoff = datetime.now(timezone.utc) - timedelta(days=days)
            result = col.delete_many({'expires_at': {'$lt': cutoff.isoformat()}})
            logger.info(f"Cleared {result.deleted_count} cache entries")
            return result.deleted_count
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return 0


_db_manager = None


def get_db_manager(uri: str = DEFAULT_MONGO_URI, db_name: str = DEFAULT_DB_NAME) -> MongoDBManager:
    global _db_manager
    if _db_manager is None:
        _db_manager = MongoDBManager(uri, db_name)
    return _db_manager


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    db = get_db_manager()
    if db.is_connected:
        print("✓ MongoDB connected")
        print(f"Stats: {db.get_database_stats()}")
    else:
        print("✗ MongoDB not available")
