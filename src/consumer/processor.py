import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from datetime import datetime
from src.utils.logger import get_logger

logger = get_logger(__name__)

class DataProcessor:
    """Process cryptocurrency price data"""
    
    def __init__(self, db_client):
        self.db = db_client
        self.previous_prices = {}  # Track previous prices for alerts
    
    def process_price(self, price_data):
        """
        Process a single price event
        
        Args:
            price_data: Price dictionary from Kafka
        
        Returns:
            bool: True if processed successfully
        """
        try:
            crypto_id = price_data['crypto_id']
            symbol = price_data['symbol']
            current_price = price_data['price_usd']
            
            # Store price in database
            record_id = self.db.insert_price(price_data)
            
            if not record_id:
                return False
            
            # Check for price alerts
            self._check_price_alerts(price_data)
            
            # Calculate and store moving averages (every 5 minutes)
            self._update_moving_averages(crypto_id, symbol)
            
            # Update previous price
            self.previous_prices[crypto_id] = current_price
            
            return True
            
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return False
    
    def _check_price_alerts(self, price_data):
        """Check if price change triggers an alert"""
        crypto_id = price_data['crypto_id']
        symbol = price_data['symbol']
        current_price = price_data['price_usd']
        
        # Check if we have a previous price
        if crypto_id not in self.previous_prices:
            return
        
        previous_price = self.previous_prices[crypto_id]
        
        # Calculate percentage change
        change_percent = ((current_price - previous_price) / previous_price) * 100
        
        # Check if change exceeds threshold (from config)
        from src.utils.config import Config
        threshold = Config.PRICE_CHANGE_ALERT_PERCENT
        
        if abs(change_percent) >= threshold:
            alert_type = 'spike' if change_percent > 0 else 'drop'
            direction = "📈 UP" if change_percent > 0 else "📉 DOWN"
            
            message = (
                f"{symbol} price {direction} {abs(change_percent):.2f}%: "
                f"${previous_price:,.2f} → ${current_price:,.2f}"
            )
            
            # Store alert
            self.db.insert_alert(
                crypto_id, symbol, alert_type,
                previous_price, current_price, change_percent, message
            )
    
    def _update_moving_averages(self, crypto_id, symbol):
        """Calculate and store moving averages"""
        try:
            # Calculate moving averages
            ma_5min = self.db.calculate_moving_average(crypto_id, 5)
            ma_15min = self.db.calculate_moving_average(crypto_id, 15)
            ma_1hour = self.db.calculate_moving_average(crypto_id, 60)
            
            # Store if we have data
            if ma_5min:
                self.db.insert_moving_averages(
                    crypto_id, symbol,
                    ma_5min, ma_15min, ma_1hour
                )
                ma_15_str = f"${ma_15min:.2f}" if ma_15min else "$0.00"
                ma_1h_str = f"${ma_1hour:.2f}" if ma_1hour else "$0.00"

                
                logger.debug(
                    f"{symbol} MAs: 5min=${ma_5min:.2f}, "
                    f"15min={ma_15_str}, 1hr={ma_1h_str}"
                )
            
        except Exception as e:
            logger.error(f"MA update failed: {e}")