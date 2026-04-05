import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from kafka import KafkaConsumer
from kafka.errors import KafkaError
import json
from src.utils.config import Config
from src.utils.logger import get_logger

logger = get_logger(__name__)

class CryptoKafkaConsumer:
    """Kafka consumer for cryptocurrency prices"""
    
    def __init__(self, group_id='crypto-consumer-group'):
        self.bootstrap_servers = Config.KAFKA_BOOTSTRAP_SERVERS
        self.topic = Config.KAFKA_TOPIC
        self.group_id = group_id
        self.consumer = None
        self._connect()
    
    def _connect(self):
        """Connect to Kafka broker"""
        try:
            self.consumer = KafkaConsumer(
                self.topic,
                bootstrap_servers=self.bootstrap_servers,
                auto_offset_reset='latest',  # Start from latest messages
                enable_auto_commit=True,
                group_id=self.group_id,
                value_deserializer=lambda x: json.loads(x.decode('utf-8')),
                # Performance settings
                max_poll_records=100,
                session_timeout_ms=30000
            )
            
            logger.info(f"✓ Connected to Kafka: {self.bootstrap_servers}")
            logger.info(f"✓ Subscribed to topic: {self.topic}")
            logger.info(f"✓ Consumer group: {self.group_id}")
            
        except Exception as e:
            logger.error(f"Failed to connect to Kafka: {e}")
            raise
    
    def consume_messages(self, callback):
        """
        Consume messages from Kafka and process with callback
        
        Args:
            callback: Function to call for each message
        """
        logger.info("Starting to consume messages...")
        
        try:
            for message in self.consumer:
                try:
                    # Get message data
                    price_data = message.value
                    
                    # Process with callback
                    callback(price_data)
                    
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
                    continue
                    
        except KeyboardInterrupt:
            logger.info("Consumer interrupted by user")
        except Exception as e:
            logger.error(f"Consumer error: {e}")
        finally:
            self.close()
    
    def close(self):
        """Close consumer connection"""
        if self.consumer:
            self.consumer.close()
            logger.info("Consumer closed")

if __name__ == "__main__":
    # Test consumer
    def test_callback(data):
        print(f"Received: {data['symbol']} @ ${data['price_usd']}")
    
    consumer = CryptoKafkaConsumer()
    consumer.consume_messages(test_callback)