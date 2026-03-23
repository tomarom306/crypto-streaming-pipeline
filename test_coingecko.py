import requests
from src.utils.config import Config
from src.utils.logger import get_logger

logger = get_logger(__name__)

def test_coingecko_api():
    """Test CoinGecko API connection"""
    
    print("="*60)
    print("Testing CoinGecko API")
    print("="*60)
    
    # Build API URL
    crypto_ids = ','.join(Config.CRYPTO_IDS)
    url = f"{Config.COINGECKO_API_URL}/simple/price"
    
    params = {
        'ids': crypto_ids,
        'vs_currencies': 'usd',
        'include_24hr_change': 'true',
        'include_market_cap': 'true',
        'include_24hr_vol': 'true'
    }
    
    logger.info(f"Fetching prices for: {Config.CRYPTO_IDS}")
    logger.info(f"API URL: {url}")
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        print("\n✓ API Connection Successful!\n")
        print("Current Prices:")
        print("-" * 60)
        
        for crypto_id, crypto_data in data.items():
            price = crypto_data.get('usd', 0)
            change_24h = crypto_data.get('usd_24h_change', 0)
            market_cap = crypto_data.get('usd_market_cap', 0)
            volume = crypto_data.get('usd_24h_vol', 0)
            
            change_symbol = "📈" if change_24h > 0 else "📉"
            
            print(f"{crypto_id.upper()}")
            print(f"  Price: ${price:,.2f}")
            print(f"  24h Change: {change_symbol} {change_24h:.2f}%")
            print(f"  Market Cap: ${market_cap:,.0f}")
            print(f"  24h Volume: ${volume:,.0f}")
            print("-" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"API Error: {e}")
        return False

if __name__ == "__main__":
    test_coingecko_api()