"""
Crypto Data Loader - Load offline cryptocurrency data into database
Provides initial crypto knowledge base for Hermit AI
"""

import json
import logging
from pathlib import Path
from backend.database.db_manager import get_db_manager

logger = logging.getLogger(__name__)


class CryptoDataLoader:
    """Load and manage offline cryptocurrency data"""
    
    def __init__(self):
        """Initialize crypto data loader"""
        self.db = get_db_manager()
        self.data_dir = Path("./data/crypto")
        self._ensure_data_directory()
    
    def _ensure_data_directory(self):
        """Ensure crypto data directory exists"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def load_default_cryptos(self) -> int:
        """
        Load default cryptocurrency data into database
        
        Returns:
            Number of cryptos loaded
        """
        # Comprehensive offline crypto database
        cryptos = [
            {
                'symbol': 'BTC',
                'name': 'Bitcoin',
                'description': 'Bitcoin is the first and most well-known cryptocurrency. It operates on a peer-to-peer network using blockchain technology. Bitcoin transactions are verified through proof-of-work mining.',
                'price': 42500.00,
                'market_cap': '$850 Billion',
                'volume_24h': '$30 Billion',
                'circulating_supply': '21 Million',
                'max_supply': '21 Million',
                'founded_date': 'January 2009',
                'website': 'https://bitcoin.org',
                'whitepaper': 'Bitcoin: A Peer-to-Peer Electronic Cash System',
                'key_features': [
                    'First cryptocurrency',
                    'Proof-of-Work consensus',
                    'Fixed supply cap',
                    'Pseudonymous transactions',
                    'Longest blockchain history'
                ]
            },
            {
                'symbol': 'ETH',
                'name': 'Ethereum',
                'description': 'Ethereum is a smart contract platform that enables decentralized applications (dApps). It uses the Ether (ETH) cryptocurrency and runs on a Proof-of-Stake consensus mechanism since The Merge (2022).',
                'price': 2200.00,
                'market_cap': '$270 Billion',
                'volume_24h': '$15 Billion',
                'circulating_supply': '120 Million',
                'max_supply': 'Unlimited',
                'founded_date': 'July 2015',
                'website': 'https://ethereum.org',
                'whitepaper': 'Ethereum: A Next-Generation Smart Contract and Decentralized Application Platform',
                'key_features': [
                    'Smart contracts',
                    'Decentralized applications',
                    'Proof-of-Stake',
                    'Gas system for transactions',
                    'Largest dApp ecosystem'
                ]
            },
            {
                'symbol': 'BNB',
                'name': 'Binance Coin',
                'description': 'BNB is the native cryptocurrency of the Binance Chain and Binance Smart Chain. Initially launched as an ERC-20 token, it moved to its own blockchain. BNB is used for trading fees, staking, and governance.',
                'price': 600.00,
                'market_cap': '$90 Billion',
                'volume_24h': '$2 Billion',
                'circulating_supply': '168 Million',
                'max_supply': '200 Million',
                'founded_date': 'July 2017',
                'website': 'https://www.binance.com',
                'whitepaper': 'Binance Whitepaper',
                'key_features': [
                    'Exchange utility token',
                    'Binance Smart Chain validator',
                    'Deflationary (regular burns)',
                    'Trading fee discounts',
                    'Staking rewards'
                ]
            },
            {
                'symbol': 'XRP',
                'name': 'Ripple',
                'description': 'XRP is the native token of the XRP Ledger, designed for fast, low-cost international payments. Unlike Bitcoin, XRP uses a consensus algorithm instead of proof-of-work mining.',
                'price': 2.50,
                'market_cap': '$135 Billion',
                'volume_24h': '$2.5 Billion',
                'circulating_supply': '54 Billion',
                'max_supply': '100 Billion',
                'founded_date': 'September 2012',
                'website': 'https://xrpl.org',
                'whitepaper': 'The Ripple Protocol Consensus Algorithm',
                'key_features': [
                    'Fast settlements',
                    'XRPL consensus',
                    'Used by banks/payment providers',
                    'Lower energy than PoW',
                    'Cross-currency transactions'
                ]
            },
            {
                'symbol': 'ADA',
                'name': 'Cardano',
                'description': 'Cardano is a blockchain platform built with a research-first approach. It uses Proof-of-Stake consensus and focuses on sustainability, scalability, and governance.',
                'price': 0.98,
                'market_cap': '$35 Billion',
                'volume_24h': '$500 Million',
                'circulating_supply': '35 Billion',
                'max_supply': '45 Billion',
                'founded_date': 'September 2017',
                'website': 'https://cardano.org',
                'whitepaper': 'Cardano: A Layered Approach to Chain and Consensus',
                'key_features': [
                    'Research-driven development',
                    'Proof-of-Stake (Ouroboros)',
                    'Formal verification',
                    'Hydra for scaling',
                    'Community governance'
                ]
            },
            {
                'symbol': 'SOL',
                'name': 'Solana',
                'description': 'Solana is a high-performance blockchain designed for scalability. It uses Proof-of-History (PoH) consensus combined with Proof-of-Stake, enabling fast transactions with low fees.',
                'price': 185.00,
                'market_cap': '$80 Billion',
                'volume_24h': '$3 Billion',
                'circulating_supply': '431 Million',
                'max_supply': 'Unlimited',
                'founded_date': 'March 2020',
                'website': 'https://solana.com',
                'whitepaper': 'Solana: A New Architecture for Fast, Secure, and Scalable Blockchain',
                'key_features': [
                    'High throughput',
                    'Proof-of-History',
                    'Low transaction costs',
                    'Fast finality',
                    'Growing ecosystem'
                ]
            },
            {
                'symbol': 'DOGE',
                'name': 'Dogecoin',
                'description': 'Dogecoin started as a humorous alternative to Bitcoin but has become a legitimate cryptocurrency. It uses Proof-of-Work consensus and has an unlimited supply. Community-driven and popular on social media.',
                'price': 0.28,
                'market_cap': '$40 Billion',
                'volume_24h': '$800 Million',
                'circulating_supply': '140 Billion',
                'max_supply': 'Unlimited',
                'founded_date': 'December 2013',
                'website': 'https://dogecoin.com',
                'whitepaper': 'Dogecoin: The Memecoin That Became Real',
                'key_features': [
                    'Community-driven',
                    'Proof-of-Work',
                    'Unlimited supply',
                    'Low transaction costs',
                    'Tipping/payments'
                ]
            },
            {
                'symbol': 'USDT',
                'name': 'Tether',
                'description': 'Tether is a stablecoin pegged to the US Dollar. It maintains a 1:1 value with USD through collateral reserves. USDT exists on multiple blockchains (Ethereum, Tron, etc.)',
                'price': 1.00,
                'market_cap': '$110 Billion',
                'volume_24h': '$80 Billion',
                'circulating_supply': '110 Billion',
                'max_supply': 'Unlimited',
                'founded_date': 'October 2014',
                'website': 'https://tether.to',
                'whitepaper': 'Tether: Fiat Collateralized Stablecoin',
                'key_features': [
                    'USD stablecoin',
                    'Multi-chain',
                    'Trading pairs',
                    '1:1 USD backing',
                    'Regulated collateral'
                ]
            },
            {
                'symbol': 'USDC',
                'name': 'USD Coin',
                'description': 'USDC is a regulated stablecoin issued by Coinbase and Circle. It\'s pegged 1:1 to the US Dollar and is considered more transparent than competitors with regular audits.',
                'price': 1.00,
                'market_cap': '$35 Billion',
                'volume_24h': '$2 Billion',
                'circulating_supply': '35 Billion',
                'max_supply': 'Unlimited',
                'founded_date': 'September 2018',
                'website': 'https://www.circle.com/usdc',
                'whitepaper': 'USDC: A Fully Collateralized US Dollar Stablecoin',
                'key_features': [
                    'Regulated stablecoin',
                    'Audited reserves',
                    '1:1 USD backing',
                    'Multi-chain support',
                    'Enterprise-friendly'
                ]
            },
            {
                'symbol': 'LTC',
                'name': 'Litecoin',
                'description': 'Litecoin is a peer-to-peer cryptocurrency created as a "lighter" version of Bitcoin. It uses Proof-of-Work but with different parameters for faster block times and lower transaction costs.',
                'price': 200.00,
                'market_cap': '$30 Billion',
                'volume_24h': '$800 Million',
                'circulating_supply': '84 Million',
                'max_supply': '84 Million',
                'founded_date': 'October 2011',
                'website': 'https://litecoin.org',
                'whitepaper': 'Litecoin: A Lite Version of Bitcoin',
                'key_features': [
                    'Faster blocks (2.5 min)',
                    'Proof-of-Work (Scrypt)',
                    'Lower fees than Bitcoin',
                    'Larger supply',
                    'Established network'
                ]
            }
        ]
        
        count = 0
        for crypto in cryptos:
            if self.db.add_crypto(crypto):
                count += 1
        
        logger.info(f"✓ Loaded {count} cryptocurrencies into database")
        return count
    
    def export_cryptos_to_json(self, filename: str = "cryptos.json") -> bool:
        """Export all cryptos to JSON file"""
        try:
            cryptos = self.db.get_all_cryptos(limit=1000)
            
            json_file = self.data_dir / filename
            with open(json_file, 'w') as f:
                json.dump(cryptos, f, indent=2)
            
            logger.info(f"✓ Exported {len(cryptos)} cryptos to {json_file}")
            return True
        except Exception as e:
            logger.error(f"Error exporting cryptos: {e}")
            return False
    
    def import_cryptos_from_json(self, filename: str = "cryptos.json") -> int:
        """Import cryptos from JSON file"""
        try:
            json_file = self.data_dir / filename
            
            if not json_file.exists():
                logger.warning(f"File not found: {json_file}")
                return 0
            
            with open(json_file, 'r') as f:
                cryptos = json.load(f)
            
            count = 0
            for crypto in cryptos:
                if self.db.add_crypto(crypto):
                    count += 1
            
            logger.info(f"✓ Imported {count} cryptos from {filename}")
            return count
        except Exception as e:
            logger.error(f"Error importing cryptos: {e}")
            return 0


# Global instance
_loader = None


def get_crypto_data_loader() -> CryptoDataLoader:
    """Get or create global crypto data loader"""
    global _loader
    
    if _loader is None:
        _loader = CryptoDataLoader()
    
    return _loader


if __name__ == "__main__":
    # Test loader
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    loader = get_crypto_data_loader()
    
    print("=" * 60)
    print("CRYPTO DATA LOADER TEST")
    print("=" * 60)
    
    print("\nLoading default cryptocurrencies...")
    count = loader.load_default_cryptos()
    print(f"Loaded: {count} cryptos")
    
    print("\nDatabase statistics:")
    stats = loader.db.get_database_stats()
    for table, count in stats.items():
        print(f"  {table}: {count} records")
    
    print("\nSearching for Ethereum...")
    results = loader.db.search_crypto('Ethereum')
    if results:
        eth = results[0]
        print(f"  Symbol: {eth['symbol']}")
        print(f"  Name: {eth['name']}")
        print(f"  Price: ${eth['price']}")
