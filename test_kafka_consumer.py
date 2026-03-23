from kafka import KafkaConsumer
from kafka.errors import KafkaError
import json
from src.utils.config import Config
from src.utils.logger import get_logger

logger = get_logger(__name__)

def test_kafka_consumer():
    """Test Kafka consumer"""
    
    print("="*60)
    print("Testing Kafka Consumer")
    print("="*60)
    print("Listening for messages... (Press Ctrl+C to stop)\n")
    
    try:
        # Create consumer
        consumer = KafkaConsumer(
            Config.KAFKA_TOPIC,
            bootstrap_servers=Config.KAFKA_BOOTSTRAP_SERVERS,
            auto_offset_reset='earliest',
            enable_auto_commit=True,
            group_id='test-consumer-group',
            value_deserializer=lambda x: json.loads(x.decode('utf-8'))
        )
        
        logger.info(f"✓ Connected to Kafka: {Config.KAFKA_BOOTSTRAP_SERVERS}")
        logger.info(f"✓ Subscribed to topic: {Config.KAFKA_TOPIC}")
        
        message_count = 0
        
        for message in consumer:
            message_count += 1
            data = message.value
            
            print(f"Message #{message_count}")
            print(f"  Crypto: {data.get('crypto', 'unknown')}")
            print(f"  Price: ${data.get('price', 0):,.2f}")
            print(f"  Partition: {message.partition}")
            print(f"  Offset: {message.offset}")
            print("-" * 60)
            
            # Stop after receiving 5 messages
            if message_count >= 5:
                print("\n✓ Received 5 messages. Test successful!")
                break
        
        consumer.close()
        return True
        
    except KeyboardInterrupt:
        print("\n\n✓ Consumer stopped by user")
        consumer.close()
        return True
        
    except Exception as e:
        logger.error(f"Consumer error: {e}")
        return False

if __name__ == "__main__":
    test_kafka_consumer()