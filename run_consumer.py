#!/usr/bin/env python
"""
Main consumer script - Consumes price events and stores in database
"""

import signal
import sys
from datetime import datetime
from src.consumer.kafka_consumer import CryptoKafkaConsumer
from src.consumer.processor import DataProcessor
from src.storage.db_client import DatabaseClient
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Global flag for graceful shutdown
running = True

def signal_handler(sig, frame):
    """Handle shutdown signals gracefully"""
    global running
    logger.info("Shutdown signal received. Stopping consumer...")
    running = False

def main():
    """Main consumer loop"""
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    logger.info("="*60)
    logger.info("Starting Crypto Price Consumer")
    logger.info("="*60)
    
    # Initialize components
    try:
        # Connect to database
        db = DatabaseClient()
        
        # Initialize schema (safe to run multiple times)
        db.initialize_schema()
        
        # Create processor
        processor = DataProcessor(db)
        
        # Create consumer
        consumer = CryptoKafkaConsumer()
        
        logger.info("✓ All components initialized")
        
    except Exception as e:
        logger.error(f"Failed to initialize: {e}")
        return 1
    
    # Statistics
    total_processed = 0
    total_failed = 0
    start_time = datetime.now()
    
    # Define message callback
    def process_message(price_data):
        nonlocal total_processed, total_failed
        
        try:
            # Process the price data
            success = processor.process_price(price_data)
            
            if success:
                total_processed += 1
                logger.info(
                    f"✓ Processed {price_data['symbol']}: "
                    f"${price_data['price_usd']:,.2f} "
                    f"(Total: {total_processed})"
                )
            else:
                total_failed += 1
                logger.warning(f"Failed to process {price_data['symbol']}")
                
        except Exception as e:
            total_failed += 1
            logger.error(f"Processing error: {e}")
    
    # Start consuming
    try:
        logger.info("Waiting for messages...")
        consumer.consume_messages(process_message)
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return 1
    finally:
        # Cleanup
        logger.info("Shutting down consumer...")
        
        # Final statistics
        uptime = (datetime.now() - start_time).total_seconds()
        total_records = db.get_total_records()
        
        logger.info("="*60)
        logger.info("Consumer Statistics")
        logger.info("="*60)
        logger.info(f"Messages processed: {total_processed}")
        logger.info(f"Messages failed: {total_failed}")
        logger.info(f"Total DB records: {total_records}")
        logger.info(f"Uptime: {uptime:.0f}s ({uptime/60:.1f} minutes)")
        logger.info("="*60)
        
        db.close()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())