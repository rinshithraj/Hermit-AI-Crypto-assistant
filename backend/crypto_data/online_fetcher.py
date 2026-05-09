"""
Online Crypto Data Fetcher - Fetch live cryptocurrency data from CoinGecko API
Activates when internet is available, gracefully falls back to offline data when not.
"""

import logging
import requests
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

COINGECKO_API_BASE = "https://api.coingecko.com/api/v3"
COIN_MAP = {
    'BTC': 'bitcoin',
    'ETH': 'ethereum',
    'BNB': 'binancecoin',
    'XRP': 'ripple',
    'ADA': 'cardano',
    'SOL': 'solana',
    'DOGE': 'dogecoin',
    'USDT': 'tether',
    'USDC': 'usd-coin',
    'LTC': 'litecoin',
    'DOT': 'polkadot',
    'AVAX': 'avalanche-2',
    'MATIC': 'matic-network',
    'LINK': 'chainlink',
    'SHIB': 'shiba-inu',
}


def is_online() -> bool:
    """Check if internet connection is available"""
    try:
        requests.get("https://api.coingecko.com/api/v3/ping", timeout=5)
        return True
    except (requests.ConnectionError, requests.Timeout):
        return False
    except Exception:
        return False


class OnlineDataFetcher:
    """Fetch live cryptocurrency data from CoinGecko API"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'Accept': 'application/json', 'User-Agent': 'HermitAI/1.0'})
    
    def fetch_single_coin(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Fetch live data for a single cryptocurrency by symbol"""
        coin_id = COIN_MAP.get(symbol.upper())
        if not coin_id:
            logger.warning(f"Unknown symbol: {symbol}")
            return None
        try:
            url = f"{COINGECKO_API_BASE}/coins/{coin_id}"
            params = {'localization': 'false', 'tickers': 'false',
                      'market_data': 'true', 'community_data': 'false',
                      'developer_data': 'false', 'sparkline': 'false'}
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            md = data.get('market_data', {})
            price = md.get('current_price', {}).get('usd')
            market_cap = md.get('market_cap', {}).get('usd')
            volume = md.get('total_volume', {}).get('usd')
            circulating = md.get('circulating_supply')
            max_supply = md.get('max_supply')
            price_change_24h = md.get('price_change_percentage_24h')
            return {
                'symbol': symbol.upper(),
                'name': data.get('name', symbol.upper()),
                'description': data.get('description', {}).get('en', '')[:500] if data.get('description') else '',
                'price': price,
                'market_cap': f"${market_cap:,.0f}" if market_cap else "N/A",
                'volume_24h': f"${volume:,.0f}" if volume else "N/A",
                'circulating_supply': f"{circulating:,.0f}" if circulating else "N/A",
                'max_supply': f"{max_supply:,.0f}" if max_supply else "Unlimited",
                'founded_date': data.get('genesis_date', 'Unknown'),
                'website': data.get('links', {}).get('homepage', [''])[0] if data.get('links') else '',
                'whitepaper': data.get('links', {}).get('whitepaper', ''),
                'price_change_24h': f"{price_change_24h:.2f}%" if price_change_24h else "N/A",
                'ath': md.get('ath', {}).get('usd', 'N/A'),
                'last_updated': datetime.now(timezone.utc).isoformat(),
            }
        except requests.ConnectionError:
            logger.warning("No internet connection for live data fetch")
            return None
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {e}")
            return None
    
    def fetch_top_coins(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch top N coins by market cap"""
        try:
            url = f"{COINGECKO_API_BASE}/coins/markets"
            params = {'vs_currency': 'usd', 'order': 'market_cap_desc',
                      'per_page': limit, 'page': 1, 'sparkline': 'false'}
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            results = []
            for coin in data:
                sym = coin.get('symbol', '').upper()
                mapped_sym = None
                for k, v in COIN_MAP.items():
                    if v == coin.get('id'):
                        mapped_sym = k
                        break
                results.append({
                    'symbol': mapped_sym or sym,
                    'name': coin.get('name', sym),
                    'description': '',
                    'price': coin.get('current_price'),
                    'market_cap': f"${coin.get('market_cap', 0):,.0f}" if coin.get('market_cap') else "N/A",
                    'volume_24h': f"${coin.get('total_volume', 0):,.0f}" if coin.get('total_volume') else "N/A",
                    'circulating_supply': f"{coin.get('circulating_supply', 0):,.0f}" if coin.get('circulating_supply') else "N/A",
                    'max_supply': f"{coin.get('max_supply', 0):,.0f}" if coin.get('max_supply') else "Unlimited",
                    'founded_date': 'Unknown',
                    'website': '',
                    'whitepaper': '',
                    'price_change_24h': f"{coin.get('price_change_percentage_24h', 0):.2f}%",
                    'last_updated': datetime.now(timezone.utc).isoformat(),
                })
            return results
        except requests.ConnectionError:
            logger.warning("No internet connection for top coins fetch")
            return []
        except Exception as e:
            logger.error(f"Error fetching top coins: {e}")
            return []
    
    def search_coins(self, query: str) -> List[Dict[str, Any]]:
        """Search for coins by name or symbol"""
        try:
            url = f"{COINGECKO_API_BASE}/search"
            params = {'query': query}
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            coins = data.get('coins', [])[:10]
            results = []
            for coin in coins:
                sym = coin.get('symbol', '').upper()
                mapped_sym = None
                for k, v in COIN_MAP.items():
                    if v == coin.get('id'):
                        mapped_sym = k
                        break
                results.append({
                    'symbol': mapped_sym or sym,
                    'name': coin.get('name', sym),
                    'description': '',
                    'price': None,
                    'market_cap': 'N/A',
                    'volume_24h': 'N/A',
                    'circulating_supply': 'N/A',
                    'max_supply': 'N/A',
                    'founded_date': 'Unknown',
                    'website': '',
                    'whitepaper': '',
                    'last_updated': datetime.now(timezone.utc).isoformat(),
                })
            return results
        except requests.ConnectionError:
            logger.warning("No internet connection for search")
            return []
        except Exception as e:
            logger.error(f"Error searching coins: {e}")
            return []

    def fetch_by_id(self, coin_id: str) -> Optional[Dict[str, Any]]:
        """Fetch data by CoinGecko ID"""
        try:
            url = f"{COINGECKO_API_BASE}/coins/{coin_id}"
            params = {'localization': 'false', 'tickers': 'false',
                      'market_data': 'true', 'community_data': 'false',
                      'developer_data': 'false', 'sparkline': 'false'}
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            md = data.get('market_data', {})
            price = md.get('current_price', {}).get('usd')
            market_cap = md.get('market_cap', {}).get('usd')
            volume = md.get('total_volume', {}).get('usd')
            circulating = md.get('circulating_supply')
            max_supply = md.get('max_supply')
            price_change_24h = md.get('price_change_percentage_24h')
            symbol = data.get('symbol', '').upper()
            return {
                'symbol': symbol,
                'name': data.get('name', symbol),
                'description': data.get('description', {}).get('en', '')[:500] if data.get('description') else '',
                'price': price,
                'market_cap': f"${market_cap:,.0f}" if market_cap else "N/A",
                'volume_24h': f"${volume:,.0f}" if volume else "N/A",
                'circulating_supply': f"{circulating:,.0f}" if circulating else "N/A",
                'max_supply': f"{max_supply:,.0f}" if max_supply else "Unlimited",
                'founded_date': data.get('genesis_date', 'Unknown'),
                'website': data.get('links', {}).get('homepage', [''])[0] if data.get('links') else '',
                'price_change_24h': f"{price_change_24h:.2f}%" if price_change_24h else "N/A",
                'ath': md.get('ath', {}).get('usd', 'N/A'),
                'last_updated': datetime.now(timezone.utc).isoformat(),
            }
        except Exception as e:
            logger.error(f"Error fetching {coin_id}: {e}")
            return None

    def fetch_exchange_rates(self) -> Optional[Dict[str, float]]:
        """Fetch USD exchange rates for top cryptos and fiat currencies
        Returns a dict mapping currency/crypto IDs to their USD price"""
        rates = {}
        
        # Fetch crypto prices in USD from CoinGecko
        try:
            ids = ','.join(list(COIN_MAP.values())[:30])
            url = f"{COINGECKO_API_BASE}/simple/price"
            params = {'ids': ids, 'vs_currencies': 'usd'}
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            for coin_id, price_data in data.items():
                if 'usd' in price_data:
                    rates[coin_id] = price_data['usd']
        except Exception as e:
            logger.warning(f"Could not fetch crypto rates: {e}")

        # Fetch fiat exchange rates from exchangerate-api (free, no key needed)
        try:
            resp = self.session.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=10)
            resp.raise_for_status()
            data = resp.json().get('rates', {})
            fiats = ['eur', 'gbp', 'jpy', 'cny', 'inr', 'aud', 'cad', 'chf', 'krw', 'sgd', 'hkd', 'nzd', 'sek', 'nok', 'mxn', 'zar', 'try', 'brl', 'rub']
            for fiat in fiats:
                if fiat in data:
                    # data[fiat] = how many units of fiat per 1 USD
                    # We want: 1 unit of fiat = how many USD
                    # rate = 1 / data[fiat]
                    rates[fiat] = 1.0 / data[fiat]
            rates['usd'] = 1.0
            logger.info(f"✓ Fetched fiat rates via exchangerate-api ({len(data)} currencies)")
        except Exception as e:
            logger.warning(f"Could not fetch fiat rates via exchangerate-api: {e}")
            # Use approximate fallback rates (values = 1 unit of currency in USD)
            fallback = {
                'usd': 1.0, 'eur': 1.08, 'gbp': 1.27, 'jpy': 0.0067,
                'cny': 0.138, 'inr': 0.012, 'aud': 0.65, 'cad': 0.74,
                'chf': 1.12, 'krw': 0.00075, 'sgd': 0.74, 'hkd': 0.128,
                'nzd': 0.60, 'sek': 0.096, 'nok': 0.094, 'mxn': 0.058,
                'zar': 0.055, 'try': 0.031, 'brl': 0.20, 'rub': 0.011,
            }
            for k, v in fallback.items():
                if k not in rates:
                    rates[k] = v
        
        logger.info(f"✓ Fetched {len(rates)} exchange rates")
        return rates if rates else None


_fetcher = None


def get_online_fetcher() -> OnlineDataFetcher:
    global _fetcher
    if _fetcher is None:
        _fetcher = OnlineDataFetcher()
    return _fetcher


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    fetcher = get_online_fetcher()
    print(f"Online: {is_online()}")
    if is_online():
        btc = fetcher.fetch_single_coin('BTC')
        if btc:
            print(f"BTC Price: ${btc['price']}")
            print(f"Market Cap: {btc['market_cap']}")
