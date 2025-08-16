# 📈 StockAI Agent

An intelligent stock analysis system that combines real-time market data, news sentiment analysis, and AI-powered recommendations for Indian stock markets.

## 🚀 Features

- **Real-time Stock Data**: Fetch live stock prices and historical data from Yahoo Finance
- **News Sentiment Analysis**: Analyze news articles for market sentiment using OpenAI GPT-4
- **Technical Analysis**: Calculate technical indicators (SMA, RSI) and provide signals
- **AI-Powered Recommendations**: Generate investment recommendations based on multiple factors
- **Automated Scheduling**: Run daily/weekly analysis automatically
- **Web Dashboard**: Streamlit-based dashboard for visualization
- **REST API**: API endpoints for integration with other applications

## 🏗️ Architecture

```
StockAIAgent/
├── ai_engine/           # AI analysis components
│   ├── openai_analyzer.py
│   └── stock_ai_agent.py
├── data_collectors/     # Data collection modules
│   ├── news_scraper.py
│   └── stock_data.py
├── automation/          # Scheduling and automation
│   └── scheduler.py
├── dashboard/           # Web dashboard
│   └── streamlit_app.py
├── api/                 # REST API
│   └── main.py
├── main.py             # Main application entry point
└── requirements.txt    # Python dependencies
```

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- OpenAI API key
- Internet connection for data fetching

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd StockAIAgent
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Create .env file
   echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
   ```

## 🚀 Usage

### Quick Start

Analyze a single stock:
```bash
python main.py --stock RELIANCE.NS --days 7
```

### Available Commands

```bash
# Analyze specific stock
python main.py --stock TCS.NS --days 3

# Run automated scheduler
python automation/scheduler.py

# Start web dashboard
streamlit run dashboard/streamlit_app.py

# Start API server
python api/main.py

# Run system tests
python test_system.py
```

### Stock Symbols

Use NSE (National Stock Exchange) symbols with `.NS` suffix:
- `RELIANCE.NS` - Reliance Industries
- `TCS.NS` - Tata Consultancy Services
- `HDFCBANK.NS` - HDFC Bank
- `INFY.NS` - Infosys

## 📊 Analysis Components

### 1. Stock Data Collection
- Real-time price data from Yahoo Finance
- Historical data for technical analysis
- Company information and fundamentals

### 2. News Sentiment Analysis
- Scrapes news from multiple sources:
  - Google News RSS
  - Economic Times
  - MoneyControl
  - Yahoo Finance
- Analyzes sentiment using OpenAI GPT-4
- Provides confidence scores and outlook

### 3. Technical Analysis
- Moving Averages (20-day, 50-day SMA)
- Relative Strength Index (RSI)
- Support and resistance levels
- Price targets and stop-loss recommendations

### 4. AI Recommendations
- Overall rating (Strong Buy/Buy/Hold/Sell/Strong Sell)
- Time horizon recommendations (Short/Mid/Long term)
- Risk assessment and portfolio allocation
- Confidence scores and disclaimers

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
LOG_LEVEL=INFO
DATABASE_PATH=stock_analysis.db
```

### Scheduler Configuration

The automated scheduler runs:
- **Daily Analysis**: 10:00 AM - Analyzes watchlist stocks
- **Weekly Analysis**: Sunday 9:00 AM - Comprehensive portfolio analysis

Default watchlist:
```python
watchlist = [
    'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS',
    'HINDUNILVR.NS', 'ICICIBANK.NS', 'SBIN.NS', 'ITC.NS'
]
```

## 📈 API Endpoints

### REST API (api/main.py)

- `GET /health` - Health check
- `POST /analyze` - Analyze a stock
- `GET /portfolio/{symbols}` - Portfolio analysis
- `GET /news/{symbol}` - Get news for a stock

### Example API Usage

```bash
# Analyze a stock
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"symbol": "RELIANCE.NS", "days": 7}'

# Get portfolio analysis
curl http://localhost:8000/portfolio/RELIANCE.NS,TCS.NS,HDFCBANK.NS
```

## 🎯 Dashboard

Start the Streamlit dashboard:
```bash
streamlit run dashboard/streamlit_app.py
```

Features:
- Real-time stock data visualization
- Interactive charts and graphs
- News sentiment display
- Portfolio performance tracking
- Export analysis reports

## 🧪 Testing

Run comprehensive system tests:
```bash
python test_system.py
```

Tests include:
- Module imports
- Stock data collection
- News scraping
- AI analysis functionality

## 📁 Project Structure

```
StockAIAgent/
├── ai_engine/              # AI analysis engine
│   ├── __init__.py
│   ├── openai_analyzer.py  # OpenAI integration
│   └── stock_ai_agent.py   # Main AI agent
├── data_collectors/        # Data collection
│   ├── __init__.py
│   ├── news_scraper.py     # News scraping
│   └── stock_data.py       # Stock data fetching
├── automation/             # Automation tools
│   ├── __init__.py
│   └── scheduler.py        # Automated scheduling
├── dashboard/              # Web dashboard
│   ├── __init__.py
│   └── streamlit_app.py    # Streamlit dashboard
├── api/                    # REST API
│   ├── __init__.py
│   └── main.py            # FastAPI server
├── venv/                   # Virtual environment
├── .env                    # Environment variables
├── .gitignore             # Git ignore rules
├── main.py                # Main application
├── test_system.py         # System tests
├── requirements.txt       # Dependencies
├── README.md              # This file
├── Dockerfile             # Docker configuration
└── docker-compose.yml     # Docker compose
```

## 🔒 Security & Privacy

- **API Keys**: Store OpenAI API keys in environment variables
- **Data Privacy**: No personal data is stored or transmitted
- **Rate Limiting**: Built-in delays to respect API limits
- **Error Handling**: Comprehensive error handling and logging

## 🚨 Disclaimer

**Important**: This tool is for educational and research purposes only. 

- Investment decisions should be based on thorough research
- Past performance does not guarantee future results
- Always consult with financial advisors before investing
- The authors are not responsible for any financial losses

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Create an issue in the GitHub repository
- Check the documentation in this README
- Review the test files for usage examples



## 📊 Performance

- **Response Time**: < 30 seconds for complete analysis
- **Accuracy**: Based on real market data and news
- **Reliability**: Multiple fallback mechanisms
- **Scalability**: Modular architecture for easy expansion

---

**Made with ❤️ for the Indian Stock Market Community**
