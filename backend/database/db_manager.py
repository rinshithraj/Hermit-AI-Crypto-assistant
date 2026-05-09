"""
Database Manager - Handle SQLite database operations for Hermit AI
Stores crypto data, user preferences, and conversation logs locally
"""

import sqlite3
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# Default database path
DEFAULT_DB_PATH = "./data/hermit_ai.db"


class DatabaseManager:
    """Manages SQLite database for Hermit AI"""
    
    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        """
        Initialize database manager
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_directory()
        self._initialize_database()
    
    def _ensure_db_directory(self):
        """Ensure database directory exists"""
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Database directory: {db_dir.absolute()}")
    
    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections
        
        Yields:
            Database connection
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Access columns by name
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    def _initialize_database(self):
        """Create database tables if they don't exist"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Crypto Data Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS crypto_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT,
                    price REAL,
                    market_cap TEXT,
                    volume_24h TEXT,
                    circulating_supply TEXT,
                    max_supply TEXT,
                    founded_date TEXT,
                    website TEXT,
                    whitepaper TEXT,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    data_json TEXT
                )
            """)
            
            # Conversations Table (for storing chat history)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_message TEXT NOT NULL,
                    ai_response TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    source TEXT,
                    confidence REAL
                )
            """)
            
            # Chat Sessions Table (session-based chat grouping)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chat_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS session_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    metadata TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id)
                )
            """)
            
            # Exchange Rates Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS exchange_rates (
                    id INTEGER PRIMARY KEY,
                    rates_json TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # User Preferences Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE NOT NULL,
                    value TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Cache Table (for API responses)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cache_key TEXT UNIQUE NOT NULL,
                    cache_value TEXT,
                    expires_at TIMESTAMP
                )
            """)
            
            # Search History Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS search_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    results_count INTEGER
                )
            """)
            
            conn.commit()
            logger.info("✓ Database initialized successfully")
    
    # CRYPTO DATA METHODS
    
    def add_crypto(self, crypto_data: Dict[str, Any]) -> bool:
        """
        Add or update cryptocurrency data
        
        Args:
            crypto_data: Dictionary with crypto information
                        Must include: symbol, name, description
                        
        Returns:
            True if successful, False otherwise
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO crypto_data 
                    (symbol, name, description, price, market_cap, volume_24h,
                     circulating_supply, max_supply, founded_date, website,
                     whitepaper, last_updated, data_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    crypto_data.get('symbol'),
                    crypto_data.get('name'),
                    crypto_data.get('description'),
                    crypto_data.get('price'),
                    crypto_data.get('market_cap'),
                    crypto_data.get('volume_24h'),
                    crypto_data.get('circulating_supply'),
                    crypto_data.get('max_supply'),
                    crypto_data.get('founded_date'),
                    crypto_data.get('website'),
                    crypto_data.get('whitepaper'),
                    datetime.now().isoformat(),
                    json.dumps(crypto_data)
                ))
                conn.commit()
                logger.info(f"✓ Added/Updated: {crypto_data.get('name')}")
                return True
        except Exception as e:
            logger.error(f"Error adding crypto: {e}")
            return False
    
    def get_crypto(self, symbol: str) -> Optional[Dict]:
        """
        Get cryptocurrency data by symbol
        
        Args:
            symbol: Crypto symbol (e.g., 'BTC', 'ETH')
            
        Returns:
            Dictionary with crypto data or None
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT * FROM crypto_data WHERE symbol = ?",
                    (symbol.upper(),)
                )
                row = cursor.fetchone()
                
                if row:
                    return dict(row)
                return None
        except Exception as e:
            logger.error(f"Error getting crypto: {e}")
            return None
    
    def search_crypto(self, query: str) -> List[Dict]:
        """
        Search cryptocurrencies by name or symbol
        
        Args:
            query: Search term
            
        Returns:
            List of matching crypto records
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                search_term = f"%{query}%"
                cursor.execute("""
                    SELECT * FROM crypto_data 
                    WHERE symbol LIKE ? OR name LIKE ?
                    LIMIT 10
                """, (search_term, search_term))
                
                results = [dict(row) for row in cursor.fetchall()]
                
                # Log search
                self.add_search_history(query, len(results))
                
                return results
        except Exception as e:
            logger.error(f"Error searching crypto: {e}")
            return []
    
    def get_all_cryptos(self, limit: int = 100) -> List[Dict]:
        """
        Get all cryptocurrencies in database
        
        Args:
            limit: Maximum number of records to return
            
        Returns:
            List of all crypto records
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT * FROM crypto_data ORDER BY name LIMIT ?",
                    (limit,)
                )
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error getting all cryptos: {e}")
            return []
    
    def get_all_crypto_prices(self) -> List[Dict]:
        """Get current prices for all stored cryptos (lightweight)"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT symbol, name, price, last_updated FROM crypto_data ORDER BY name"
                )
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error getting crypto prices: {e}")
            return []
    
    # CONVERSATION METHODS
    
    def save_conversation(self, user_msg: str, ai_response: str, 
                         source: str = "llama3", confidence: float = 0.85) -> bool:
        """
        Save conversation to database
        
        Args:
            user_msg: User's message
            ai_response: AI's response
            source: Source of response
            confidence: Confidence level of response
            
        Returns:
            True if successful
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO conversations 
                    (user_message, ai_response, source, confidence)
                    VALUES (?, ?, ?, ?)
                """, (user_msg, ai_response, source, confidence))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Error saving conversation: {e}")
            return False
    
    def get_conversation_history(self, limit: int = 20) -> List[Dict]:
        """
        Get recent conversation history
        
        Args:
            limit: Number of messages to retrieve
            
        Returns:
            List of conversation records
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM conversations 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (limit,))
                return [dict(row) for row in reversed(cursor.fetchall())]
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
    
    def delete_conversation(self, conv_id: int) -> bool:
        """Delete a specific conversation record or session"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                # Try to delete from chat_sessions first
                cursor.execute("DELETE FROM chat_sessions WHERE session_id = ?", (str(conv_id),))
                if cursor.rowcount > 0:
                    cursor.execute("DELETE FROM session_messages WHERE session_id = ?", (str(conv_id),))
                    conn.commit()
                    return True
                # Fallback to old conversations table
                cursor.execute("DELETE FROM conversations WHERE id = ?", (conv_id,))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Error deleting conversation: {e}")
            return False

    def create_session(self, title: str = "New Chat") -> Optional[str]:
        """Create a new chat session, return session_id"""
        try:
            import time
            session_id = str(int(time.time() * 1000))
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO chat_sessions (session_id, title) VALUES (?, ?)",
                    (session_id, title)
                )
                conn.commit()
                return session_id
        except Exception as e:
            logger.error(f"Error creating session: {e}")
            return None

    def add_message_to_session(self, session_id: str, role: str, content: str, metadata: Dict = None) -> bool:
        """Add a message to an existing session"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                meta_json = json.dumps(metadata) if metadata else None
                cursor.execute(
                    "INSERT INTO session_messages (session_id, role, content, metadata) VALUES (?, ?, ?, ?)",
                    (session_id, role, content, meta_json)
                )
                cursor.execute(
                    "UPDATE chat_sessions SET updated_at = CURRENT_TIMESTAMP WHERE session_id = ?",
                    (session_id,)
                )
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Error adding message to session: {e}")
            return False

    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get a full session with all messages"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,))
                session = cursor.fetchone()
                if not session:
                    return None
                session = dict(session)
                cursor.execute(
                    "SELECT * FROM session_messages WHERE session_id = ? ORDER BY timestamp ASC",
                    (session_id,)
                )
                session['messages'] = [dict(row) for row in cursor.fetchall()]
                return session
        except Exception as e:
            logger.error(f"Error getting session: {e}")
            return None

    def get_session_list(self, limit: int = 20) -> List[Dict]:
        """Get list of sessions (for sidebar)"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT cs.*, COUNT(sm.id) as message_count 
                    FROM chat_sessions cs 
                    LEFT JOIN session_messages sm ON cs.session_id = sm.session_id 
                    GROUP BY cs.session_id 
                    ORDER BY cs.updated_at DESC 
                    LIMIT ?
                """, (limit,))
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error getting session list: {e}")
            return []

    def update_session_title(self, session_id: str, title: str) -> bool:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE chat_sessions SET title = ? WHERE session_id = ?",
                    (title, session_id)
                )
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Error updating session title: {e}")
            return False

    def get_exchange_rates(self) -> Optional[Dict]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT rates_json FROM exchange_rates ORDER BY updated_at DESC LIMIT 1")
                row = cursor.fetchone()
                if row:
                    return json.loads(row['rates_json'])
                return None
        except Exception as e:
            logger.error(f"Error getting exchange rates: {e}")
            return None

    def save_exchange_rates(self, rates: Dict) -> bool:
        try:
            rates_json = json.dumps(rates)
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM exchange_rates LIMIT 1")
                row = cursor.fetchone()
                if row:
                    cursor.execute("UPDATE exchange_rates SET rates_json = ?, updated_at = CURRENT_TIMESTAMP WHERE id = 1", (rates_json,))
                else:
                    cursor.execute("INSERT INTO exchange_rates (id, rates_json) VALUES (1, ?)", (rates_json,))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Error saving exchange rates: {e}")
            return False
    
    # PREFERENCE METHODS
    
    def set_preference(self, key: str, value: str) -> bool:
        """Set user preference"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO user_preferences (key, value)
                    VALUES (?, ?)
                """, (key, value))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Error setting preference: {e}")
            return False
    
    def get_preference(self, key: str, default: str = None) -> Optional[str]:
        """Get user preference"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT value FROM user_preferences WHERE key = ?",
                    (key,)
                )
                row = cursor.fetchone()
                return row['value'] if row else default
        except Exception as e:
            logger.error(f"Error getting preference: {e}")
            return default
    
    # SEARCH HISTORY METHODS
    
    def add_search_history(self, query: str, results_count: int = 0) -> bool:
        """Add search to history"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO search_history (query, results_count)
                    VALUES (?, ?)
                """, (query, results_count))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Error adding search history: {e}")
            return False
    
    # DATABASE MAINTENANCE
    
    def get_database_stats(self) -> Dict[str, int]:
        """Get database statistics"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                stats = {}
                
                tables = ['crypto_data', 'conversations', 'user_preferences', 'cache', 'search_history']
                for table in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    stats[table] = count
                
                return stats
        except Exception as e:
            logger.error(f"Error getting database stats: {e}")
            return {}
    
    def backup_database(self, backup_path: str = None) -> bool:
        """
        Create a backup of the database
        
        Args:
            backup_path: Path to save backup (auto-generated if None)
            
        Returns:
            True if successful
        """
        try:
            import shutil
            
            if backup_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_dir = Path(self.db_path).parent / "backups"
                backup_dir.mkdir(exist_ok=True)
                backup_path = backup_dir / f"hermit_ai_{timestamp}.db"
            
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"✓ Database backed up to: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Error backing up database: {e}")
            return False
    
    def clear_cache(self, days: int = 7) -> int:
        """Clear old cache entries"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    DELETE FROM cache 
                    WHERE expires_at < datetime('now', '-' || ? || ' days')
                """, (days,))
                conn.commit()
                logger.info(f"Cleared cache entries older than {days} days")
                return cursor.rowcount
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return 0


# Global instance
_db_manager = None


def get_db_manager(db_path: str = DEFAULT_DB_PATH) -> DatabaseManager:
    """Get or create global database manager"""
    global _db_manager
    
    if _db_manager is None:
        _db_manager = DatabaseManager(db_path)
    
    return _db_manager


if __name__ == "__main__":
    # Test database
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    db = get_db_manager()
    
    # Test data
    test_cryptos = [
        {
            'symbol': 'BTC',
            'name': 'Bitcoin',
            'description': 'First cryptocurrency, decentralized digital currency',
            'price': 42500.00,
            'market_cap': '850B',
            'founded_date': '2009',
            'website': 'https://bitcoin.org'
        },
        {
            'symbol': 'ETH',
            'name': 'Ethereum',
            'description': 'Smart contract platform',
            'price': 2200.00,
            'market_cap': '270B',
            'founded_date': '2015',
            'website': 'https://ethereum.org'
        }
    ]
    
    print("Adding test cryptos...")
    for crypto in test_cryptos:
        db.add_crypto(crypto)
    
    print("\nSearching for Bitcoin...")
    results = db.search_crypto('Bitcoin')
    print(f"Found: {results}")
    
    print("\nDatabase stats:")
    stats = db.get_database_stats()
    for table, count in stats.items():
        print(f"  {table}: {count} records")
