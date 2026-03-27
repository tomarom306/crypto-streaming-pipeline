import os
import sys
from kafka import KafkaProducer
from kafka.errors import KafkaError
import json
import time

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.utils.config import Config
from src.utils.logger import get_logger

logger = get_logger(__name__)

class CryptoKafkaProducer:
    """Kafka producer for cryptocurrency prices"""
    
    def __init__(self):
        self.bootstrap_servers = Config.KAFKA_BOOTSTRAP_SERVERS
        self.topic = Config.KAFKA_TOPIC
        self.producer = None
        self._connect()
    
    def _connect(self):
        """Connect to Kafka broker with retry logic"""
        max_retries = 5
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                self.producer = KafkaProducer(
                    bootstrap_servers=self.bootstrap_servers,
                    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                    compression_type='gzip',
                    linger_ms=10,
                    batch_size=16384,
                    acks='all',
                    retries=3,
                    request_timeout_ms=30000,
                    api_version_auto_timeout_ms=10000
                )
                logger.info(f"✓ Connected to Kafka: {self.bootstrap_servers}")
                logger.info(f"✓ Publishing to topic: {self.topic}")
                return
                
            except Exception as e:
                logger.warning(f"Connection attempt {attempt + 1}/{max_retries} failed: {e}")
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                else:
                    logger.error(f"Failed to connect to Kafka after {max_retries} attempts")
                    logger.error("Make sure Kafka is running: docker-compose -f docker/docker-compose.yml up -d")
                    raise
    
    def send_price(self, price_data):
        """
        Send a single price event to Kafka
        
        Args:
            price_data: Dictionary with price information
        
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.producer:
            logger.error("Producer not connected")
            return False
        
        try:
            # Send message
            future = self.producer.send(self.topic, value=price_data)
            
            # Wait for confirmation (with timeout)
            record_metadata = future.get(timeout=10)
            
            logger.debug(f"✓ Sent {price_data.get('symbol', 'unknown')} @ ${price_data.get('price_usd', 0):,.2f}")
            logger.debug(f"  Partition: {record_metadata.partition}, Offset: {record_metadata.offset}")
            
            return True
            
        except KafkaError as e:
            logger.error(f"Kafka error: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending message: {e}")
            return False
    
    def send_batch(self, prices):
        """
        Send multiple price events to Kafka
        
        Args:
            prices: List of price dictionaries
        
        Returns:
            tuple: (success_count, fail_count)
        """
        success_count = 0
        fail_count = 0
        
        for price in prices:
            if self.send_price(price):
                success_count += 1
            else:
                fail_count += 1
        
        logger.info(f"Batch sent: {success_count} success, {fail_count} failed")
        return success_count, fail_count
    
    def flush(self):
        """Flush any pending messages"""
        if self.producer:
            self.producer.flush()
            logger.debug("Producer flushed")
    
    def close(self):
        """Close the producer connection"""
        if self.producer:
            self.producer.flush()
            self.producer.close()
            logger.info("Producer closed")

if __name__ == "__main__":
    # Test the Kafka producer
    producer = CryptoKafkaProducer()
    
    # Test message
    test_price = {
        'crypto_id': 'bitcoin',
        'symbol': 'BTC',
        'price_usd': 67234.12,
        'price_change_24h': 2.45,
        'fetched_at': '2024-03-22T10:30:00'
    }
    
    print("Sending test message...")
    success = producer.send_price(test_price)
    
    if success:
        print("✓ Message sent successfully!")
    else:
        print("✗ Failed to send message")
    
    producer.close()