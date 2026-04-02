import psycopg2
from psycopg2.extras import execute_values, RealDictCursor
from datetime import datetime, timedelta
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from src.utils.config import Config
from src.utils.logger import get_logger

logger = get_logger(__name__)

class DatabaseClient:
    """PostgreSQL client for storing cryptocurrency data"""
    
    def __init__(self):
        self.connection = None
        self.connect()
    
    def connect(self):
        """Connect to PostgreSQL database"""
        try:
            self.connection = psycopg2.connect(
                host=Config.POSTGRES_HOST,
                port=Config.POSTGRES_PORT,
                database=Config.POSTGRES_DB,
                user=Config.POSTGRES_USER,
                password=Config.POSTGRES_PASSWORD
            )
            logger.info("✓ Connected to PostgreSQL")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    def initialize_schema(self):
        """Initialize database schema from SQL file"""
        try:
            with open('sql/schema.sql', 'r') as f:
                schema_sql = f.read()
            
            with self.connection.cursor() as cursor:
                cursor.execute(schema_sql)
                self.connection.commit()
            
            logger.info("✓ Database schema initialized")
            return True
            
        except Exception as e:
            logger.error(f"Schema initialization failed: {e}")
            self.connection.rollback()
            return False
    
    def insert_price(self, price_data):
        """
        Insert a single price record
        
        Args:
            price_data: Dictionary with price information
        
        Returns:
            int: Inserted record ID or None
        """
        try:
            sql = """
                INSERT INTO price_history 
                (crypto_id, symbol, price_usd, price_change_24h, 
                 market_cap_usd, volume_24h_usd, fetched_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """
            
            with self.connection.cursor() as cursor:
                cursor.execute(sql, (
                    price_data['crypto_id'],
                    price_data['symbol'],
                    price_data['price_usd'],
                    price_data.get('price_change_24h'),
                    price_data.get('market_cap_usd'),
                    price_data.get('volume_24h_usd'),
                    price_data['fetched_at']
                ))
                
                record_id = cursor.fetchone()[0]
                self.connection.commit()
                
                logger.debug(f"✓ Inserted {price_data['symbol']} price: ${price_data['price_usd']}")
                return record_id
                
        except Exception as e:
            logger.error(f"Insert failed: {e}")
            self.connection.rollback()
            return None
    
    def insert_prices_batch(self, prices):
        """
        Insert multiple price records efficiently
        
        Args:
            prices: List of price dictionaries
        
        Returns:
            int: Number of records inserted
        """
        if not prices:
            return 0
        
        try:
            sql = """
                INSERT INTO price_history 
                (crypto_id, symbol, price_usd, price_change_24h, 
                 market_cap_usd, volume_24h_usd, fetched_at)
                VALUES %s
            """
            
            values = [
                (
                    p['crypto_id'],
                    p['symbol'],
                    p['price_usd'],
                    p.get('price_change_24h'),
                    p.get('market_cap_usd'),
                    p.get('volume_24h_usd'),
                    p['fetched_at']
                )
                for p in prices
            ]
            
            with self.connection.cursor() as cursor:
                execute_values(cursor, sql, values)
                self.connection.commit()
            
            logger.info(f"✓ Inserted {len(prices)} price records")
            return len(prices)
            
        except Exception as e:
            logger.error(f"Batch insert failed: {e}")
            self.connection.rollback()
            return 0
    
    def get_latest_prices(self):
        """Get latest price for each cryptocurrency"""
        try:
            sql = "SELECT * FROM latest_prices"
            
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(sql)
                results = cursor.fetchall()
            
            return [dict(row) for row in results]
            
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return []
    
    def get_price_history(self, crypto_id, hours=24):
        """
        Get price history for a cryptocurrency
        
        Args:
            crypto_id: Cryptocurrency ID
            hours: Number of hours to look back
        
        Returns:
            list: Price records
        """
        try:
            sql = """
                SELECT * FROM price_history
                WHERE crypto_id = %s
                AND fetched_at >= NOW() - INTERVAL '%s hours'
                ORDER BY fetched_at DESC
            """
            
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(sql, (crypto_id, hours))
                results = cursor.fetchall()
            
            return [dict(row) for row in results]
            
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return []
    
    def calculate_moving_average(self, crypto_id, minutes):
        """
        Calculate moving average for a cryptocurrency
        
        Args:
            crypto_id: Cryptocurrency ID
            minutes: Time window in minutes
        
        Returns:
            float: Moving average or None
        """
        try:
            sql = """
                SELECT AVG(price_usd) as ma
                FROM price_history
                WHERE crypto_id = %s
                AND fetched_at >= NOW() - INTERVAL '%s minutes'
            """
            
            with self.connection.cursor() as cursor:
                cursor.execute(sql, (crypto_id, minutes))
                result = cursor.fetchone()
            
            return float(result[0]) if result[0] else None
            
        except Exception as e:
            logger.error(f"MA calculation failed: {e}")
            return None
    
    def insert_moving_averages(self, crypto_id, symbol, ma_5min, ma_15min, ma_1hour):
        """Insert calculated moving averages"""
        try:
            sql = """
                INSERT INTO moving_averages
                (crypto_id, symbol, ma_5min, ma_15min, ma_1hour)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            """
            
            with self.connection.cursor() as cursor:
                cursor.execute(sql, (crypto_id, symbol, ma_5min, ma_15min, ma_1hour))
                record_id = cursor.fetchone()[0]
                self.connection.commit()
            
            logger.debug(f"✓ Inserted moving averages for {symbol}")
            return record_id
            
        except Exception as e:
            logger.error(f"MA insert failed: {e}")
            self.connection.rollback()
            return None
    
    def insert_alert(self, crypto_id, symbol, alert_type, price_before, price_after, change_percent, message):
        """Insert a price alert"""
        try:
            sql = """
                INSERT INTO price_alerts
                (crypto_id, symbol, alert_type, price_before, price_after, change_percent, message)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """
            
            with self.connection.cursor() as cursor:
                cursor.execute(sql, (
                    crypto_id, symbol, alert_type, 
                    price_before, price_after, change_percent, message
                ))
                alert_id = cursor.fetchone()[0]
                self.connection.commit()
            
            logger.warning(f"🔔 ALERT: {message}")
            return alert_id
            
        except Exception as e:
            logger.error(f"Alert insert failed: {e}")
            self.connection.rollback()
            return None
    
    def get_total_records(self):
        """Get total number of price records"""
        try:
            sql = "SELECT COUNT(*) FROM price_history"
            
            with self.connection.cursor() as cursor:
                cursor.execute(sql)
                count = cursor.fetchone()[0]
            
            return count
            
        except Exception as e:
            logger.error(f"Count query failed: {e}")
            return 0
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")

if __name__ == "__main__":
    # Test database client
    db = DatabaseClient()
    
    # Initialize schema
    print("Initializing database schema...")
    db.initialize_schema()
    
    # Test insert
    test_price = {
        'crypto_id': 'bitcoin',
        'symbol': 'BTC',
        'price_usd': 67234.12,
        'price_change_24h': 2.45,
        'market_cap_usd': 1320000000000,
        'volume_24h_usd': 28000000000,
        'fetched_at': datetime.now().isoformat()
    }
    
    print("\nInserting test price...")
    record_id = db.insert_price(test_price)
    print(f"✓ Inserted record ID: {record_id}")
    
    # Test query
    print("\nQuerying latest prices...")
    latest = db.get_latest_prices()
    for price in latest:
        print(f"  {price['symbol']}: ${price['price_usd']}")
    
    print(f"\nTotal records: {db.get_total_records()}")
    
    db.close()