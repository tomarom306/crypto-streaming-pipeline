# 🚀 Real-Time Cryptocurrency Streaming Pipeline

A production-grade real-time data pipeline that streams cryptocurrency prices using Apache Kafka, processes data with Python, stores in PostgreSQL, and visualizes with an interactive Streamlit dashboard.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Kafka](https://img.shields.io/badge/Apache%20Kafka-3.5+-red.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.29+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Features](#-features)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Usage](#-usage)
- [Dashboard](#-dashboard)
- [Skills Demonstrated](#-skills-demonstrated)
- [Screenshots](#-screenshots)
- [Future Enhancements](#-future-enhancements)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

This project demonstrates a complete **event-driven data pipeline** for real-time cryptocurrency price tracking. The system fetches live prices from CoinGecko API, streams them through Apache Kafka, processes and stores in PostgreSQL, and visualizes trends through an interactive dashboard.

**Key Highlights:**
- ⚡ **Real-time streaming** - Data flows continuously with <10 second latency
- 🔄 **Event-driven architecture** - Built on Apache Kafka for scalability
- 📊 **Live dashboard** - Auto-updating visualizations with Streamlit
- 🎯 **Smart alerts** - Automated price change detection
- 📈 **Technical indicators** - Moving averages and trend analysis
- 🐳 **Containerized** - Everything runs in Docker

---

## 🏗️ Architecture

```
┌─────────────────┐
│  CoinGecko API  │  Free cryptocurrency price data
└────────┬────────┘
         │ Fetch every 60s
         ▼
┌─────────────────┐
│    Producer     │  Python + Kafka Producer
│   (Collector)   │  • Fetches prices
└────────┬────────┘  • Formats data
         │           • Publishes to Kafka
         │
         ▼
┌─────────────────┐
│  Apache Kafka   │  Message streaming platform
│   (Event Bus)   │  • Topic: crypto-prices
└────────┬────────┘  • Guarantees delivery
         │           • Handles backpressure
         │
         ▼
┌─────────────────┐
│    Consumer     │  Python + Kafka Consumer
│   (Processor)   │  • Reads from Kafka
└────────┬────────┘  • Calculates metrics
         │           • Detects anomalies
         │           • Triggers alerts
         ▼
┌─────────────────┐
│   PostgreSQL    │  Time-series database
│   (Storage)     │  • Price history
└────────┬────────┘  • Moving averages
         │           • Price alerts
         │
         ▼
┌─────────────────┐
│   Streamlit     │  Interactive dashboard
│  (Visualization)│  • Live price charts
└─────────────────┘  • Technical analysis
                     • Alert feed
                     • Performance metrics
```

---

## ✨ Features

### Data Collection
- 🔄 **Continuous streaming** from CoinGecko API
- 📊 **Multi-asset tracking** (Bitcoin, Ethereum, Solana, BNB, Cardano)
- ⏱️ **Configurable intervals** (default: 60 seconds)
- 🛡️ **Rate limit handling** with automatic backoff
- 📝 **Comprehensive logging** for monitoring

### Stream Processing
- ⚡ **Real-time ingestion** via Apache Kafka
- 🔄 **Event-driven architecture** for scalability
- 📈 **Moving average calculations** (5min, 15min, 1hour)
- 🔔 **Automated alerts** for price changes >5%
- 💾 **Persistent storage** in PostgreSQL

### Analytics & Visualization
- 📊 **Interactive dashboard** with 4 comprehensive tabs
- 📈 **Live price charts** with technical indicators
- 🔔 **Real-time alerts feed** for price spikes/drops
- 📉 **Performance tracking** with 24h comparisons
- 📊 **Market cap analysis** across assets
- 🎨 **Auto-refresh** every 10 seconds

---

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Language** | Python 3.9+ | Core application logic |
| **Message Broker** | Apache Kafka 3.5+ | Event streaming platform |
| **Database** | PostgreSQL 15 | Time-series data storage |
| **Data Source** | CoinGecko API | Cryptocurrency price data |
| **Visualization** | Streamlit 1.29+ | Interactive dashboard |
| **Containerization** | Docker & Docker Compose | Service orchestration |
| **Data Processing** | Pandas, NumPy | Data manipulation |
| **Charting** | Plotly | Interactive visualizations |
| **Database Driver** | psycopg2 | PostgreSQL connectivity |
| **Kafka Client** | kafka-python | Kafka integration |

---

## 📁 Project Structure

```
crypto-streaming-pipeline/
├── src/
│   ├── producer/
│   │   ├── price_fetcher.py       # CoinGecko API integration
│   │   └── kafka_producer.py      # Kafka message publishing
│   ├── consumer/
│   │   ├── kafka_consumer.py      # Kafka message consumption
│   │   ├── processor.py           # Data processing logic
│   │   └── alert_manager.py       # Alert detection (future)
│   ├── storage/
│   │   └── db_client.py           # PostgreSQL operations
│   └── utils/
│       ├── config.py               # Configuration management
│       └── logger.py               # Logging setup
├── dashboard/
│   └── streamlit_app.py           # Complete dashboard
├── docker/
│   └── docker-compose.yml         # Service definitions
├── sql/
│   └── schema.sql                 # Database schema
├── logs/                          # Application logs
├── data/                          # Data cache (gitignored)
├── run_producer.py                # Producer entry point
├── run_consumer.py                # Consumer entry point
├── check_database.py              # Database verification script
├── requirements.txt               # Python dependencies
├── .env                           # Environment variables
├── .gitignore
└── README.md
```

---

## 🚀 Installation

### Prerequisites

- **Python 3.9+**
- **Docker Desktop** (running)
- **Git**

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/crypto-streaming-pipeline.git
cd crypto-streaming-pipeline
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env if needed (default values work fine)
```

### Step 5: Start Services

```bash
# Start Kafka, Zookeeper, PostgreSQL
cd docker
docker-compose up -d
cd ..

# Wait 30 seconds for services to initialize
```

### Step 6: Initialize Database

```bash
# Create database schema
python -m src.storage.db_client
```

**Expected output:**
```
✓ Connected to PostgreSQL
✓ Database schema initialized
✓ Inserted record ID: 1
```

---

## 💻 Usage

### Running the Pipeline

You need **3 terminals** running simultaneously:

#### Terminal 1: Start Producer

```bash
cd crypto-streaming-pipeline
venv\Scripts\activate  # Windows
python run_producer.py
```

**What it does:**
- Fetches crypto prices every 60 seconds
- Sends data to Kafka topic `crypto-prices`
- Logs each fetch operation

**Expected output:**
```
Starting Crypto Price Producer
====================================
✓ All components initialized

Fetching prices...
✓ Sent 5/5 prices to Kafka
  BTC     $67,234.12 📈  +2.45%
  ETH      $3,521.45 📉  -1.23%
  ...
Sleeping for 60s...
```

#### Terminal 2: Start Consumer

```bash
cd crypto-streaming-pipeline
venv\Scripts\activate  # Windows
python run_consumer.py
```

**What it does:**
- Consumes messages from Kafka
- Stores prices in PostgreSQL
- Calculates moving averages
- Detects and logs price alerts

**Expected output:**
```
Starting Crypto Price Consumer
====================================
✓ All components initialized
Waiting for messages...

✓ Processed BTC: $67,234.12 (Total: 1)
✓ Processed ETH: $3,521.45 (Total: 2)
🔔 ALERT: BTC price UP 6.2%: $66,955 → $67,234
```

#### Terminal 3: Start Dashboard

```bash
cd crypto-streaming-pipeline
venv\Scripts\activate  # Windows
streamlit run dashboard/streamlit_app.py
```

**What it does:**
- Opens dashboard at http://localhost:8501
- Displays live price charts
- Shows alerts and statistics
- Auto-refreshes every 10 seconds

---

## 📊 Dashboard

### Access

Open browser: **http://localhost:8501**

### Features

#### Tab 1: Overview 📊
- **Latest Prices** - Real-time price cards with 24h change
- **Price Comparison** - Multi-asset % change chart
- **Market Cap** - Bar chart and ranking

#### Tab 2: Technical Analysis 📈
- **Price History** - Interactive line chart with zoom/pan
- **Moving Averages** - 5min, 15min, 1hour indicators
- **Volume Chart** - 24h trading volume
- **Statistics** - High, low, average, volatility

#### Tab 3: Alerts & Performance 🔔
- **Alert Feed** - Recent price spikes/drops (>5%)
- **Performance Table** - 24h summary per crypto
- **Change Chart** - Visual comparison bar chart

#### Tab 4: Statistics 📉
- **Pipeline Metrics** - Total records, alert count
- **Collection Rate** - Records per hour
- **System Info** - Configuration details

### Controls

**Sidebar:**
- 🔄 **Auto-refresh toggle** - Enable/disable auto-updates
- 📊 **Crypto selection** - View all or individual assets
- ⏰ **Time window** - 1 hour, 6 hours, or 24 hours
- 🎛️ **Display options** - Toggle MA, volume, alerts

---

## 🎓 Skills Demonstrated

### Data Engineering
- ✅ **Real-time streaming** with Apache Kafka
- ✅ **Event-driven architecture** design
- ✅ **Stream processing** and transformation
- ✅ **Time-series database** design (PostgreSQL)
- ✅ **ETL pipeline** implementation
- ✅ **Data quality** validation

### Software Engineering
- ✅ **Clean code architecture** with separation of concerns
- ✅ **Configuration management** via environment variables
- ✅ **Comprehensive logging** for debugging
- ✅ **Error handling** and retry logic
- ✅ **Graceful shutdown** with signal handling

### DevOps
- ✅ **Docker containerization** for all services
- ✅ **Docker Compose** orchestration
- ✅ **Service dependencies** management
- ✅ **Volume persistence** for data

### Data Science
- ✅ **Time-series analysis** and forecasting
- ✅ **Moving average** calculations
- ✅ **Anomaly detection** for alerts
- ✅ **Statistical metrics** computation

### Visualization
- ✅ **Interactive dashboards** with Streamlit
- ✅ **Real-time updates** without page refresh
- ✅ **Responsive design** for different screens
- ✅ **Multi-tab interface** for organization

---

## 📸 Screenshots

### Dashboard Overview
![Dashboard Overview](screenshots/dashboard_overview.png)
*Real-time cryptocurrency prices with live updates*

### Technical Analysis
![Technical Analysis](screenshots/technical_analysis.png)
*Price charts with moving averages and volume*

### Alert Feed
![Alert Feed](screenshots/alert_feed.png)
*Real-time price change notifications*

### Performance Metrics
![Performance](screenshots/performance_metrics.png)
*24-hour performance comparison across assets*

### Producer Output
![Producer](screenshots/producer_terminal.png)
*Producer fetching and sending data to Kafka*

### Consumer Output
![Consumer](screenshots/consumer_terminal.png)
*Consumer processing messages and storing data*

---

## 🔮 Future Enhancements

### Phase 5 (Planned)
- [ ] **Machine Learning** - Price prediction models
- [ ] **Email/SMS Alerts** - Notification system via Twilio
- [ ] **More Technical Indicators** - RSI, MACD, Bollinger Bands
- [ ] **Multi-Exchange Support** - Aggregate from Binance, Coinbase
- [ ] **Historical Backtesting** - Test strategies on past data
- [ ] **REST API** - Expose data via FastAPI
- [ ] **WebSocket Updates** - Push real-time data to clients

### Scalability Improvements
- [ ] **Kafka partitioning** for parallel processing
- [ ] **Consumer groups** for load balancing
- [ ] **TimescaleDB** for better time-series performance
- [ ] **Redis caching** for frequently accessed data
- [ ] **Cloud deployment** (AWS/GCP/Azure)

### Analytics Enhancements
- [ ] **Correlation analysis** between assets
- [ ] **Volatility tracking** and risk metrics
- [ ] **Portfolio simulation** and tracking
- [ ] **Order book depth** visualization
- [ ] **Sentiment analysis** from social media

---

## 🐛 Troubleshooting

### Kafka Connection Issues

```bash
# Check if Kafka is running
docker ps | grep kafka

# Restart Kafka
cd docker
docker-compose restart kafka
```

### PostgreSQL Connection Failed

```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Recreate database
cd docker
docker-compose down -v
docker-compose up -d
```

### Producer Rate Limited

```
ERROR: Rate limited by CoinGecko API
```

**Solution:** Increase `FETCH_INTERVAL` in `.env` to 120 seconds

### No Data in Dashboard

**Checklist:**
1. ✅ Producer is running
2. ✅ Consumer is running
3. ✅ Check database: `python check_database.py`
4. ✅ Wait 2-3 minutes for data collection

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Your Name**
- GitHub: [@tomarom306](https://github.com/tomarom306)
- LinkedIn: [Om Tomar](linkedin.com/in/om-tomar-6a5631226/)
- Email: tomarom306@gmail.com

---

## 🙏 Acknowledgments

- [CoinGecko](https://www.coingecko.com/) for providing free cryptocurrency API
- [Apache Kafka](https://kafka.apache.org/) for streaming platform
- [Streamlit](https://streamlit.io/) for dashboard framework
- [PostgreSQL](https://www.postgresql.org/) for database
- [Plotly](https://plotly.com/) for interactive charts

---

## ⭐ Show Your Support

Give a ⭐️ if this project helped you learn real-time data engineering!

---

## 📚 Related Projects

- [News Sentiment Analysis Pipeline](https://github.com/tomarom306/news-sentiment-analysis) - NLP + MongoDB + Real-time Dashboard
- [E-Commerce Data Warehouse](https://github.com/tomarom306/ecommerce-data-warehouse) - PostgreSQL + dbt + Star Schema

---

**Built with ❤️ using Apache Kafka, Python, and PostgreSQL**
