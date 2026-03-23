from kafka import KafkaProducer
from kafka.errors import KafkaError
import json
import time
from src.utils.config import Config
from src.utils.logger import get_logger

logger = get_logger(__name__)

def test_kafka_producer():
    """Test Kafka producer"""
    
    print("="*60)
    print("Testing Kafka Producer")
    print("="*60)
    
    try:
        # Create producer
        producer = KafkaProducer(
            bootstrap_servers=Config.KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        
        logger.info(f"✓ Connected to Kafka: {Config.KAFKA_BOOTSTRAP_SERVERS}")
        logger.info(f"✓ Topic: {Config.KAFKA_TOPIC}")
        
        # Send test messages
        test_messages = [
            {"crypto": "bitcoin", "price": 67234.12, "timestamp": time.time()},
            {"crypto": "ethereum", "price": 3521.45, "timestamp": time.time()},
            {"crypto": "solana", "price": 142.67, "timestamp": time.time()},
        ]
        
        print("\nSending test messages...")
        
        for msg in test_messages:
            future = producer.send(Config.KAFKA_TOPIC, value=msg)
            
            try:
                record_metadata = future.get(timeout=10)
                logger.success(f"✓ Sent: {msg['crypto']} @ ${msg['price']}")
                logger.debug(f"  Topic: {record_metadata.topic}")
                logger.debug(f"  Partition: {record_metadata.partition}")
                logger.debug(f"  Offset: {record_metadata.offset}")
            except KafkaError as e:
                logger.error(f"✗ Failed to send message: {e}")
        
        producer.flush()
        producer.close()
        
        print("\n" + "="*60)
        print("✓ Kafka Producer Test Successful!")
        print("="*60)
        
        return True
        
    except Exception as e:
        logger.error(f"Kafka connection failed: {e}")
        print("\n✗ Make sure Kafka is running:")
        print("  cd docker && docker-compose up -d")
        return False

if __name__ == "__main__":
    test_kafka_producer()