import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime, timedelta
import time

from src.storage.db_client import DatabaseClient
from src.utils.config import Config

# Page config
st.set_page_config(
    page_title="Crypto Live Tracker",
    page_icon="₿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #f7931a;
        text-align: center;
        margin-bottom: 1rem;
    }
    .crypto-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        color: white;
        margin: 0.5rem 0;
    }
    .price-up {
        color: #00ff00;
        font-weight: bold;
    }
    .price-down {
        color: #ff0000;
        font-weight: bold;
    }
    .alert-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #f7931a;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database
@st.cache_resource
def get_database():
    return DatabaseClient()

db = get_database()

# Auto-refresh
refresh_interval = Config.DASHBOARD_REFRESH_SECONDS

# Header
st.markdown('<p class="main-header">₿ Real-Time Crypto Price Tracker</p>', unsafe_allow_html=True)
st.markdown(f"<p style='text-align: center; color: gray;'>Live updates every {refresh_interval} seconds</p>", unsafe_allow_html=True)

# Sidebar
st.sidebar.header("⚙️ Settings")
selected_crypto = st.sidebar.selectbox(
    "Select Cryptocurrency",
    ["All"] + [crypto.upper() for crypto in Config.CRYPTO_IDS]
)

time_window = st.sidebar.selectbox(
    "Time Window",
    ["Last Hour", "Last 6 Hours", "Last 24 Hours"]
)

hours_map = {
    "Last Hour": 1,
    "Last 6 Hours": 6,
    "Last 24 Hours": 24
}
hours = hours_map[time_window]

show_ma = st.sidebar.checkbox("Show Moving Averages", value=True)
show_alerts = st.sidebar.checkbox("Show Alerts", value=True)

# Auto-refresh toggle
auto_refresh = st.sidebar.checkbox("Auto-refresh", value=True)

if auto_refresh:
    st.sidebar.info(f"Refreshing every {refresh_interval}s")
    # This causes the app to rerun
    time.sleep(refresh_interval)
    st.rerun()

# Refresh button
if st.sidebar.button("🔄 Refresh Now"):
    st.rerun()

# Main dashboard
def main():
    # Get latest prices
    latest_prices = db.get_latest_prices()
    
    if not latest_prices:
        st.warning("⚠️ No data available. Make sure producer and consumer are running!")
        st.info("Run: `python run_producer.py` and `python run_consumer.py`")
        return
    
    # Convert to DataFrame
    df_latest = pd.DataFrame(latest_prices)
    
    # Latest prices section
    st.header("💹 Latest Prices")
    
    cols = st.columns(len(latest_prices))
    
    for idx, price in enumerate(latest_prices):
        with cols[idx]:
            symbol = price['symbol']
            price_usd = price['price_usd']
            change_24h = price.get('price_change_24h', 0)
            
            # Color based on change
            change_color = "price-up" if change_24h > 0 else "price-down"
            arrow = "📈" if change_24h > 0 else "📉"
            
            st.metric(
                label=f"{arrow} {symbol}",
                value=f"${price_usd:,.2f}",
                delta=f"{change_24h:.2f}%"
            )
    
    st.markdown("---")
    
    # Price charts
    st.header("📊 Price History")
    
    if selected_crypto != "All":
        # Single crypto detailed view
        crypto_id = selected_crypto.lower()
        history = db.get_price_history(crypto_id, hours=hours)
        
        if history:
            df_history = pd.DataFrame(history)
            df_history['fetched_at'] = pd.to_datetime(df_history['fetched_at'])
            df_history = df_history.sort_values('fetched_at')
            
            # Create price chart
            fig = go.Figure()
            
            # Price line
            fig.add_trace(go.Scatter(
                x=df_history['fetched_at'],
                y=df_history['price_usd'],
                mode='lines+markers',
                name='Price',
                line=dict(color='#f7931a', width=3),
                marker=dict(size=6)
            ))
            
            # Moving averages (if available and enabled)
            if show_ma:
                # Get MA data
                ma_query = f"""
                    SELECT * FROM moving_averages 
                    WHERE crypto_id = '{crypto_id}'
                    AND calculated_at >= NOW() - INTERVAL '{hours} hours'
                    ORDER BY calculated_at
                """
                
                try:
                    with db.connection.cursor() as cursor:
                        cursor.execute(ma_query)
                        ma_results = cursor.fetchall()
                    
                    if ma_results:
                        ma_data = []
                        for row in ma_results:
                            ma_data.append({
                                'calculated_at': row[6],
                                'ma_5min': row[3],
                                'ma_15min': row[4],
                                'ma_1hour': row[5]
                            })
                        
                        df_ma = pd.DataFrame(ma_data)
                        df_ma['calculated_at'] = pd.to_datetime(df_ma['calculated_at'])
                        
                        # Add MA lines
                        if 'ma_5min' in df_ma.columns and df_ma['ma_5min'].notna().any():
                            fig.add_trace(go.Scatter(
                                x=df_ma['calculated_at'],
                                y=df_ma['ma_5min'],
                                mode='lines',
                                name='MA 5min',
                                line=dict(color='cyan', width=2, dash='dash')
                            ))
                        
                        if 'ma_15min' in df_ma.columns and df_ma['ma_15min'].notna().any():
                            fig.add_trace(go.Scatter(
                                x=df_ma['calculated_at'],
                                y=df_ma['ma_15min'],
                                mode='lines',
                                name='MA 15min',
                                line=dict(color='yellow', width=2, dash='dash')
                            ))
                        
                        if 'ma_1hour' in df_ma.columns and df_ma['ma_1hour'].notna().any():
                            fig.add_trace(go.Scatter(
                                x=df_ma['calculated_at'],
                                y=df_ma['ma_1hour'],
                                mode='lines',
                                name='MA 1hour',
                                line=dict(color='magenta', width=2, dash='dot')
                            ))
                except Exception as e:
                    st.warning(f"Could not load moving averages: {e}")
            
            fig.update_layout(
                title=f"{selected_crypto} Price - {time_window}",
                xaxis_title="Time",
                yaxis_title="Price (USD)",
                height=500,
                hovermode='x unified',
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Statistics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Current Price", f"${df_history['price_usd'].iloc[-1]:,.2f}")
            with col2:
                highest = df_history['price_usd'].max()
                st.metric(f"Highest ({time_window})", f"${highest:,.2f}")
            with col3:
                lowest = df_history['price_usd'].min()
                st.metric(f"Lowest ({time_window})", f"${lowest:,.2f}")
            with col4:
                avg_price = df_history['price_usd'].mean()
                st.metric("Average", f"${avg_price:,.2f}")
            
        else:
            st.info(f"No historical data available for {selected_crypto}")
    
    else:
        # Multi-crypto comparison
        fig = go.Figure()
        
        for crypto_id in Config.CRYPTO_IDS:
            history = db.get_price_history(crypto_id, hours=hours)
            
            if history:
                df_history = pd.DataFrame(history)
                df_history['fetched_at'] = pd.to_datetime(df_history['fetched_at'])
                df_history = df_history.sort_values('fetched_at')
                
                # Normalize prices to percentage change
                first_price = df_history['price_usd'].iloc[0]
                df_history['pct_change'] = ((df_history['price_usd'] - first_price) / first_price) * 100
                
                fig.add_trace(go.Scatter(
                    x=df_history['fetched_at'],
                    y=df_history['pct_change'],
                    mode='lines',
                    name=crypto_id.upper(),
                    line=dict(width=2)
                ))
        
        fig.update_layout(
            title=f"Price Comparison (% Change) - {time_window}",
            xaxis_title="Time",
            yaxis_title="% Change from Start",
            height=500,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Alerts section
    if show_alerts:
        st.header("🔔 Recent Alerts")
        
        # Get recent alerts
        alerts_query = """
            SELECT * FROM price_alerts 
            ORDER BY triggered_at DESC 
            LIMIT 10
        """
        
        try:
            with db.connection.cursor() as cursor:
                cursor.execute(alerts_query)
                alerts = cursor.fetchall()
            
            if alerts:
                for alert in alerts:
                    alert_id, crypto_id, symbol, alert_type, price_before, price_after, change_pct, message, triggered_at, created_at = alert
                    
                    # Color based on type
                    if alert_type == 'spike':
                        emoji = "🚀"
                        color = "#00ff00"
                    else:
                        emoji = "📉"
                        color = "#ff0000"
                    
                    with st.container():
                        st.markdown(f"""
                        <div class="alert-box" style="border-left-color: {color};">
                            <h4>{emoji} {message}</h4>
                            <p style="color: gray; font-size: 0.9rem;">
                                {triggered_at.strftime('%Y-%m-%d %H:%M:%S')}
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.info("No alerts triggered yet. Wait for significant price changes!")
                
        except Exception as e:
            st.error(f"Could not load alerts: {e}")
    
    st.markdown("---")
    
    # Statistics
    st.header("📈 Statistics")
    
    total_records = db.get_total_records()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Price Records", f"{total_records:,}")
    
    with col2:
        # Count by crypto
        crypto_counts = {}
        for crypto_id in Config.CRYPTO_IDS:
            history = db.get_price_history(crypto_id, hours=24)
            crypto_counts[crypto_id.upper()] = len(history)
        
        most_tracked = max(crypto_counts, key=crypto_counts.get) if crypto_counts else "N/A"
        st.metric("Most Tracked (24h)", most_tracked)
    
    with col3:
        # Data collection rate
        if total_records > 0:
            rate = total_records / max(1, hours)
            st.metric("Avg Records/Hour", f"{rate:.1f}")
        else:
            st.metric("Avg Records/Hour", "0")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: gray;'>"
        "💡 Data Source: CoinGecko API | Powered by Apache Kafka + PostgreSQL"
        "</p>",
        unsafe_allow_html=True
    )
    
    # Last update time
    st.markdown(
        f"<p style='text-align: center; color: gray; font-size: 0.8rem;'>"
        f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        f"</p>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()