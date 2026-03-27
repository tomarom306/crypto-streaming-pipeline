
"""
Main producer script - Fetches crypto prices and sends to Kafka
"""

import time
import signal
import sys
from datetime import datetime
from src.producer.price_fetcher import PriceFetcher
from src.producer.kafka_producer import CryptoKafkaProducer
from src.utils.config import Config
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Global flag for graceful shutdown
running = True

def signal_handler(sig, frame):
    """Handle shutdown signals gracefully"""
    global running
    logger.info("Shutdown signal received. Stopping producer...")
    running = False

def main():
    """Main producer loop"""
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    logger.info("="*60)
    logger.info("Starting Crypto Price Producer")
    logger.info("="*60)
    logger.info(f"Tracking: {Config.CRYPTO_IDS}")
    logger.info(f"Fetch interval: {Config.FETCH_INTERVAL}s")
    logger.info(f"Kafka topic: {Config.KAFKA_TOPIC}")
    logger.info("="*60)
    
    # Initialize components
    try:
        fetcher = PriceFetcher()
        producer = CryptoKafkaProducer()
        logger.info("✓ All components initialized")
    except Exception as e:
        logger.error(f"Failed to initialize: {e}")
        return 1
    
    # Statistics
    total_fetches = 0
    total_sent = 0
    total_failed = 0
    start_time = datetime.now()
    
    # Main loop
    try:
        while running:
            loop_start = time.time()
            
            # Fetch prices
            logger.info("Fetching prices...")
            prices = fetcher.fetch_prices()
            total_fetches += 1
            
            if prices:
                # Send to Kafka
                success, failed = producer.send_batch(prices)
                total_sent += success
                total_failed += failed
                
                # Log summary
                logger.info(f"Sent {success}/{len(prices)} prices to Kafka")
                
                # Show prices
                for price in prices:
                    change_emoji = "📈" if price['price_change_24h'] > 0 else "📉"
                    logger.info(
                        f"  {price['symbol']:6} ${price['price_usd']:>10,.2f} "
                        f"{change_emoji} {price['price_change_24h']:>6.2f}%"
                    )
            else:
                logger.warning("No prices fetched")
            
            # Statistics
            uptime = (datetime.now() - start_time).total_seconds()
            logger.info(f"Stats: {total_sent} sent, {total_failed} failed, {uptime:.0f}s uptime")
            
            # Wait for next fetch
            elapsed = time.time() - loop_start
            sleep_time = max(0, Config.FETCH_INTERVAL - elapsed)
            
            if sleep_time > 0:
                logger.info(f"Sleeping for {sleep_time:.1f}s...")
                time.sleep(sleep_time)
    
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return 1
    finally:
        # Cleanup
        logger.info("Shutting down producer...")
        producer.close()
        
        # Final statistics
        uptime = (datetime.now() - start_time).total_seconds()
        logger.info("="*60)
        logger.info("Producer Statistics")
        logger.info("="*60)
        logger.info(f"Total fetches: {total_fetches}")
        logger.info(f"Messages sent: {total_sent}")
        logger.info(f"Messages failed: {total_failed}")
        logger.info(f"Uptime: {uptime:.0f}s ({uptime/60:.1f} minutes)")
        logger.info("="*60)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())