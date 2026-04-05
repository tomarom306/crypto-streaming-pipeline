-- Drop tables if they exist (for clean restart)
DROP TABLE IF EXISTS price_history CASCADE;
DROP TABLE IF EXISTS moving_averages CASCADE;
DROP TABLE IF EXISTS price_alerts CASCADE;

-- Main price history table (time-series data)
CREATE TABLE price_history (
    id SERIAL PRIMARY KEY,
    crypto_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    price_usd DECIMAL(20, 8) NOT NULL,
    price_change_24h DECIMAL(10, 4),
    market_cap_usd BIGINT,
    volume_24h_usd BIGINT,
    fetched_at TIMESTAMP NOT NULL,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for better query performance
CREATE INDEX idx_crypto_id ON price_history(crypto_id);
CREATE INDEX idx_symbol ON price_history(symbol);
CREATE INDEX idx_fetched_at ON price_history(fetched_at DESC);
CREATE INDEX idx_crypto_time ON price_history(crypto_id, fetched_at DESC);

-- Moving averages table
CREATE TABLE moving_averages (
    id SERIAL PRIMARY KEY,
    crypto_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    ma_5min DECIMAL(20, 8),
    ma_15min DECIMAL(20, 8),
    ma_1hour DECIMAL(20, 8),
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_ma_crypto ON moving_averages(crypto_id);
CREATE INDEX idx_ma_calculated ON moving_averages(calculated_at DESC);

-- Price alerts table
CREATE TABLE price_alerts (
    id SERIAL PRIMARY KEY,
    crypto_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    alert_type VARCHAR(20) NOT NULL, -- 'spike', 'drop', 'threshold'
    price_before DECIMAL(20, 8),
    price_after DECIMAL(20, 8),
    change_percent DECIMAL(10, 4),
    message TEXT,
    triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_alert_crypto ON price_alerts(crypto_id);
CREATE INDEX idx_alert_time ON price_alerts(triggered_at DESC);

-- View for latest prices
CREATE OR REPLACE VIEW latest_prices AS
SELECT DISTINCT ON (crypto_id)
    crypto_id,
    symbol,
    price_usd,
    price_change_24h,
    market_cap_usd,
    volume_24h_usd,
    fetched_at
FROM price_history
ORDER BY crypto_id, fetched_at DESC;

-- View for recent alerts
CREATE OR REPLACE VIEW recent_alerts AS
SELECT 
    crypto_id,
    symbol,
    alert_type,
    price_before,
    price_after,
    change_percent,
    message,
    triggered_at
FROM price_alerts
ORDER BY triggered_at DESC
LIMIT 100;

COMMENT ON TABLE price_history IS 'Time-series data of cryptocurrency prices';
COMMENT ON TABLE moving_averages IS 'Calculated moving averages for trend analysis';
COMMENT ON TABLE price_alerts IS 'Price change alerts and anomalies';