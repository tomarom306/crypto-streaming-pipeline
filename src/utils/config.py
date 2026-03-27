import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration management"""
    
    # Kafka
    KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    KAFKA_TOPIC = os.getenv('KAFKA_TOPIC', 'crypto-prices')
    
    # PostgreSQL
    POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = int(os.getenv('POSTGRES_PORT', 5432))
    POSTGRES_DB = os.getenv('POSTGRES_DB', 'crypto_streaming')
    POSTGRES_USER = os.getenv('POSTGRES_USER', 'crypto_user')
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'crypto_pass')
    
    # CoinGecko API
    COINGECKO_API_URL = os.getenv('COINGECKO_API_URL', 'https://api.coingecko.com/api/v3')
    
    # Cryptos to track
    CRYPTO_IDS = os.getenv('CRYPTO_IDS', 'bitcoin,ethereum').split(',')
    
    # Settings
    FETCH_INTERVAL = int(os.getenv('FETCH_INTERVAL', 60))  # Changed from 10 to 60 seconds
    PRICE_CHANGE_ALERT_PERCENT = float(os.getenv('PRICE_CHANGE_ALERT_PERCENT', 5.0))
    DASHBOARD_REFRESH_SECONDS = int(os.getenv('DASHBOARD_REFRESH_SECONDS', 10))
    
    @staticmethod
    def get_postgres_connection_string():
        """Get PostgreSQL connection string"""
        return f"postgresql://{Config.POSTGRES_USER}:{Config.POSTGRES_PASSWORD}@{Config.POSTGRES_HOST}:{Config.POSTGRES_PORT}/{Config.POSTGRES_DB}"
    
    @staticmethod
    def validate():
        """Validate configuration"""
        print("✓ Configuration loaded successfully")
        print(f"Kafka: {Config.KAFKA_BOOTSTRAP_SERVERS}")
        print(f"Topic: {Config.KAFKA_TOPIC}")
        print(f"Tracking: {Config.CRYPTO_IDS}")
        print(f"Fetch interval: {Config.FETCH_INTERVAL}s")
        return True

if __name__ == "__main__":
    Config.validate()