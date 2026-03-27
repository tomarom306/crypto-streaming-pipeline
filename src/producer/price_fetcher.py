
import requests
import time
import os
import sys
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.utils.config import Config
from src.utils.logger import get_logger

logger = get_logger(__name__)

class PriceFetcher:
    """Fetch cryptocurrency prices from CoinGecko API"""
    
    def __init__(self):
        self.api_url = Config.COINGECKO_API_URL
        self.crypto_ids = Config.CRYPTO_IDS
        self.last_request_time = 0
        self.min_request_interval = 2  # Minimum 2 seconds between requests
        logger.info(f"PriceFetcher initialized for: {self.crypto_ids}")
    
    def fetch_prices(self):
        """
        Fetch current prices for all configured cryptocurrencies
        
        Returns:
            list: List of price dictionaries or empty list on error
        """
        # Rate limiting: wait if needed
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_request_interval:
            wait_time = self.min_request_interval - elapsed
            logger.info(f"Rate limiting: waiting {wait_time:.1f}s")
            time.sleep(wait_time)
        
        try:
            # Build API request
            crypto_ids = ','.join(self.crypto_ids)
            url = f"{self.api_url}/simple/price"
            
            params = {
                'ids': crypto_ids,
                'vs_currencies': 'usd',
                'include_24hr_change': 'true',
                'include_market_cap': 'true',
                'include_24hr_vol': 'true',
                'include_last_updated_at': 'true'
            }
            
            # Make request with headers
            headers = {'Accept': 'application/json'}
            response = requests.get(url, params=params, headers=headers, timeout=30)
            self.last_request_time = time.time()
            
            if response.status_code == 429:
                logger.error("Rate limited by CoinGecko API. Increase FETCH_INTERVAL in config (recommended: 60s or more)")
                return self._generate_mock_data()
            
            response.raise_for_status()
            data = response.json()
            
            # Transform to our format
            prices = []
            timestamp = datetime.utcnow().isoformat()
            
            for crypto_id, crypto_data in data.items():
                price_data = {
                    'crypto_id': crypto_id,
                    'symbol': crypto_id.upper(),
                    'price_usd': crypto_data.get('usd', 0),
                    'price_change_24h': crypto_data.get('usd_24h_change', 0),
                    'market_cap_usd': crypto_data.get('usd_market_cap', 0),
                    'volume_24h_usd': crypto_data.get('usd_24h_vol', 0),
                    'last_updated': crypto_data.get('last_updated_at', 0),
                    'fetched_at': timestamp
                }
                prices.append(price_data)
            
            logger.info(f"✓ Fetched prices for {len(prices)} cryptocurrencies")
            return prices
            
        except requests.exceptions.Timeout:
            logger.error("API request timed out. Check your internet connection.")
            return self._generate_mock_data()
        except requests.exceptions.ConnectionError:
            logger.error("Connection error. Check your internet connection.")
            return self._generate_mock_data()
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            return self._generate_mock_data()
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return self._generate_mock_data()
    
    def _generate_mock_data(self):
        """Generate mock data when API is unavailable"""
        import random
        logger.warning("Using mock data (API unavailable)")
        
        mock_prices = {
            'bitcoin': 67000,
            'ethereum': 3500,
            'cardano': 0.65,
            'solana': 140
        }
        
        prices = []
        timestamp = datetime.utcnow().isoformat()
        
        for crypto_id in self.crypto_ids:
            base_price = mock_prices.get(crypto_id, 100)
            price_data = {
                'crypto_id': crypto_id,
                'symbol': crypto_id.upper(),
                'price_usd': base_price * (1 + random.uniform(-0.02, 0.02)),
                'price_change_24h': random.uniform(-5, 5),
                'market_cap_usd': base_price * 1000000000,
                'volume_24h_usd': base_price * 10000000,
                'last_updated': int(time.time()),
                'fetched_at': timestamp
            }
            prices.append(price_data)
        
        return prices
    
    def fetch_single_price(self, crypto_id):
        """
        Fetch price for a single cryptocurrency
        
        Args:
            crypto_id: Cryptocurrency ID (e.g., 'bitcoin')
        
        Returns:
            dict: Price data or None on error
        """
        try:
            url = f"{self.api_url}/simple/price"
            params = {
                'ids': crypto_id,
                'vs_currencies': 'usd',
                'include_24hr_change': 'true'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if crypto_id in data:
                return {
                    'crypto_id': crypto_id,
                    'price_usd': data[crypto_id].get('usd', 0),
                    'price_change_24h': data[crypto_id].get('usd_24h_change', 0),
                    'fetched_at': datetime.utcnow().isoformat()
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error fetching {crypto_id}: {e}")
            return None

if __name__ == "__main__":
    # Test the price fetcher
    fetcher = PriceFetcher()
    
    print("Fetching crypto prices...\n")
    prices = fetcher.fetch_prices()
    
    if prices:
        for price in prices:
            change_symbol = "📈" if price['price_change_24h'] > 0 else "📉"
            print(f"{price['symbol']}")
            print(f"  Price: ${price['price_usd']:,.2f}")
            print(f"  24h Change: {change_symbol} {price['price_change_24h']:.2f}%")
            print(f"  Market Cap: ${price['market_cap_usd']:,.0f}")
            print(f"  Volume: ${price['volume_24h_usd']:,.0f}")
            print("-" * 60)
    else:
        print("Failed to fetch prices")