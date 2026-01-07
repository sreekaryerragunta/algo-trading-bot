# Algo Trading Bot

An intelligent algorithmic trading system with ML-powered sentiment analysis, multiple trading strategies, and a premium interactive dashboard.

---

## Features

### Trading Intelligence
- **FinBERT Sentiment Analysis**: NLP-powered news sentiment scoring
- **Multiple Strategies**: Momentum, Mean Reversion, Sentiment-based
- **Technical Indicators**: RSI, MACD, Bollinger Bands, Moving Averages
- **Backtesting Engine**: Historical strategy testing with realistic metrics

### Interactive Dashboard
- **Real-time Charts**: TradingView-style price visualization
- **Watchlists**: Create and manage stock watchlists
- **Portfolio Tracker**: Track holdings, P&L, allocation
- **News Feed**: Financial news with sentiment scores
- **AI Market Chat**: Gemini-powered market analysis Q&A
- **Mobile Responsive**: Full functionality on all devices

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python, FastAPI |
| ML/NLP | FinBERT (Hugging Face), PyTorch |
| Data | yfinance, RSS feeds |
| Frontend | HTML5, CSS3, JavaScript |
| Charts | Lightweight Charts |
| AI | Gemini API |

---

## Project Structure

```
algo-trading-bot/
├── backend/
│   ├── src/
│   │   ├── data/           # Data scrapers
│   │   ├── models/         # ML models
│   │   ├── strategies/     # Trading strategies
│   │   ├── backtest/       # Backtesting engine
│   │   └── api/            # FastAPI routes
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── css/
│   └── js/
├── data/
└── README.md
```

---

## Quick Start

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
Open `frontend/index.html` in browser or serve with:
```bash
cd frontend
python -m http.server 3000
```

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/stocks/{symbol}` | GET | Get stock data |
| `/api/signals` | GET | Get trading signals |
| `/api/sentiment/{symbol}` | GET | Get news sentiment |
| `/api/backtest` | POST | Run backtest |
| `/api/chat` | POST | AI market chat |

---

## Trading Strategies

### 1. Momentum Strategy
Buy when price crosses above 20-day SMA with increasing volume.

### 2. Mean Reversion Strategy
Buy when RSI < 30 (oversold), sell when RSI > 70 (overbought).

### 3. Sentiment Strategy
Trade based on aggregated news sentiment from FinBERT analysis.

---

## Author

**Sreekar Yerragunta**

Part of the Applied ML Projects portfolio.
