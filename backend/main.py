"""
Algo Trading Bot - FastAPI Backend
Main application with all API endpoints
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Initialize FastAPI
app = FastAPI(
    title="Algo Trading Bot API",
    description="ML-powered algorithmic trading system with sentiment analysis",
    version="1.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import modules
from src.data import StockScraper, NewsScraper
from src.models import SentimentAnalyzer, TechnicalIndicators, FeatureEngineer
from src.strategies import MomentumStrategy, MeanReversionStrategy, SentimentStrategy, Signal
from src.backtest import BacktestEngine

# Initialize components
stock_scraper = StockScraper()
news_scraper = NewsScraper()
sentiment_analyzer = None  # Lazy load to avoid slow startup
momentum_strategy = MomentumStrategy()
mean_reversion_strategy = MeanReversionStrategy()
sentiment_strategy = SentimentStrategy()
backtest_engine = BacktestEngine()

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


# Pydantic models
class ChatRequest(BaseModel):
    message: str
    context: Optional[str] = None

class BacktestRequest(BaseModel):
    symbol: str
    strategy: str = "momentum"
    period: str = "6mo"
    initial_capital: float = 10000

class WatchlistItem(BaseModel):
    symbol: str


# In-memory storage
watchlists: Dict[str, List[str]] = {
    "default": ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]
}
portfolio: Dict[str, Dict] = {}


# ============ API ENDPOINTS ============

@app.get("/")
async def root():
    return {
        "name": "Algo Trading Bot API",
        "version": "1.0.0",
        "status": "running"
    }


# ---- Stock Data ----

@app.get("/api/stocks/{symbol}")
async def get_stock_data(
    symbol: str, 
    period: str = Query("1mo", description="1d, 5d, 1mo, 3mo, 6mo, 1y"),
    interval: str = Query("1d", description="1m, 5m, 15m, 1h, 1d")
):
    """Get historical stock data"""
    df = stock_scraper.get_stock_data(symbol.upper(), period, interval)
    if df.empty:
        raise HTTPException(status_code=404, detail=f"No data for {symbol}")
    
    # Convert to JSON-friendly format
    df['date'] = df['date'].astype(str)
    return {
        "symbol": symbol.upper(),
        "period": period,
        "data": df.to_dict(orient="records")
    }


@app.get("/api/stocks/{symbol}/quote")
async def get_stock_quote(symbol: str):
    """Get real-time quote"""
    quote = stock_scraper.get_realtime_quote(symbol.upper())
    return quote


@app.get("/api/stocks/{symbol}/info")
async def get_stock_info(symbol: str):
    """Get company information"""
    info = stock_scraper.get_stock_info(symbol.upper())
    return info


# ---- News & Sentiment ----

@app.get("/api/news/{symbol}")
async def get_news(symbol: str, limit: int = 10):
    """Get news for a symbol"""
    news = news_scraper.get_news_for_symbol(symbol.upper(), limit)
    return {"symbol": symbol.upper(), "articles": news}


@app.get("/api/news")
async def get_market_news(limit: int = 20):
    """Get market news"""
    news = news_scraper.get_market_news(limit)
    return {"articles": news}


@app.get("/api/sentiment/{symbol}")
async def get_sentiment(symbol: str, limit: int = 5):
    """Get sentiment analysis for a symbol"""
    global sentiment_analyzer
    
    # Lazy load model
    if sentiment_analyzer is None:
        sentiment_analyzer = SentimentAnalyzer()
    
    # Get news
    news = news_scraper.get_news_for_symbol(symbol.upper(), limit)
    if not news:
        return {"symbol": symbol.upper(), "sentiment": "neutral", "error": "No news found"}
    
    # Analyze sentiment
    texts = [f"{n['title']}. {n['summary']}" for n in news]
    results = sentiment_analyzer.analyze_batch(texts)
    aggregate = sentiment_analyzer.get_aggregate_sentiment(results)
    
    # Add results to news
    for i, n in enumerate(news):
        n['sentiment'] = results[i]['sentiment'] if i < len(results) else 'neutral'
        n['sentiment_score'] = results[i]['confidence'] if i < len(results) else 0.5
    
    return {
        "symbol": symbol.upper(),
        "aggregate": aggregate,
        "articles": news
    }


# ---- Trading Signals ----

@app.get("/api/signals/{symbol}")
async def get_trading_signals(symbol: str, period: str = "3mo"):
    """Get trading signals from all strategies"""
    df = stock_scraper.get_stock_data(symbol.upper(), period)
    if df.empty:
        raise HTTPException(status_code=404, detail=f"No data for {symbol}")
    
    # Get signals from each strategy
    momentum_signal = momentum_strategy.get_current_signal(df)
    mean_reversion_signal = mean_reversion_strategy.get_current_signal(df)
    
    # Get sentiment signal
    global sentiment_analyzer
    if sentiment_analyzer is None:
        sentiment_analyzer = SentimentAnalyzer()
    
    news = news_scraper.get_news_for_symbol(symbol.upper(), 5)
    if news:
        texts = [f"{n['title']}. {n['summary']}" for n in news]
        results = sentiment_analyzer.analyze_batch(texts)
        aggregate = sentiment_analyzer.get_aggregate_sentiment(results)
        sentiment_strategy.update_sentiment(aggregate)
    
    sentiment_signal = sentiment_strategy.get_current_signal()
    
    # Combine signals
    signals = [momentum_signal, mean_reversion_signal, sentiment_signal]
    buy_count = sum(1 for s in signals if s['signal'] == 'BUY')
    sell_count = sum(1 for s in signals if s['signal'] == 'SELL')
    
    if buy_count >= 2:
        combined = 'BUY'
    elif sell_count >= 2:
        combined = 'SELL'
    else:
        combined = 'HOLD'
    
    return {
        "symbol": symbol.upper(),
        "combined_signal": combined,
        "strategies": {
            "momentum": momentum_signal,
            "mean_reversion": mean_reversion_signal,
            "sentiment": sentiment_signal
        }
    }


# ---- Backtest ----

@app.post("/api/backtest")
async def run_backtest(request: BacktestRequest):
    """Run backtest for a strategy"""
    df = stock_scraper.get_stock_data(request.symbol.upper(), request.period)
    if df.empty:
        raise HTTPException(status_code=404, detail=f"No data for {request.symbol}")
    
    # Select strategy
    if request.strategy == "momentum":
        strategy = momentum_strategy
    elif request.strategy == "mean_reversion":
        strategy = mean_reversion_strategy
    else:
        raise HTTPException(status_code=400, detail=f"Unknown strategy: {request.strategy}")
    
    # Generate signals and run backtest
    df_signals = strategy.generate_signals(df)
    
    engine = BacktestEngine(initial_capital=request.initial_capital)
    results = engine.run(df_signals)
    results['strategy'] = request.strategy
    results['symbol'] = request.symbol.upper()
    
    return results


# ---- Watchlist ----

@app.get("/api/watchlist")
async def get_watchlist(name: str = "default"):
    """Get watchlist"""
    if name not in watchlists:
        watchlists[name] = []
    
    quotes = []
    for symbol in watchlists[name]:
        quote = stock_scraper.get_realtime_quote(symbol)
        quotes.append(quote)
    
    return {"name": name, "stocks": quotes}


@app.post("/api/watchlist/add")
async def add_to_watchlist(item: WatchlistItem, name: str = "default"):
    """Add symbol to watchlist"""
    if name not in watchlists:
        watchlists[name] = []
    
    symbol = item.symbol.upper()
    if symbol not in watchlists[name]:
        watchlists[name].append(symbol)
    
    return {"success": True, "watchlist": watchlists[name]}


@app.delete("/api/watchlist/{symbol}")
async def remove_from_watchlist(symbol: str, name: str = "default"):
    """Remove symbol from watchlist"""
    if name in watchlists and symbol.upper() in watchlists[name]:
        watchlists[name].remove(symbol.upper())
    
    return {"success": True, "watchlist": watchlists.get(name, [])}


# ---- AI Chat ----

@app.post("/api/chat")
async def chat_with_ai(request: ChatRequest):
    """Chat with Gemini AI about markets"""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Gemini API key not configured")
    
    try:
        model = genai.GenerativeModel('gemini-pro')
        
        prompt = f"""You are a helpful financial market analyst assistant. 
Be concise and informative. Focus on providing actionable insights.

User query: {request.message}

{f"Additional context: {request.context}" if request.context else ""}

Provide a helpful response about markets, trading, or financial analysis."""

        response = model.generate_content(prompt)
        
        return {
            "response": response.text,
            "model": "gemini-pro"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---- Technical Indicators ----

@app.get("/api/indicators/{symbol}")
async def get_indicators(symbol: str, period: str = "3mo"):
    """Get technical indicators for a symbol"""
    df = stock_scraper.get_stock_data(symbol.upper(), period)
    if df.empty:
        raise HTTPException(status_code=404, detail=f"No data for {symbol}")
    
    features = FeatureEngineer.create_features(df)
    signals = FeatureEngineer.get_latest_signals(features)
    
    # Get latest indicator values
    latest = features.iloc[-1]
    
    return {
        "symbol": symbol.upper(),
        "signals": signals,
        "indicators": {
            "sma_20": float(latest.get('sma_20', 0)) if latest.get('sma_20') else None,
            "sma_50": float(latest.get('sma_50', 0)) if latest.get('sma_50') else None,
            "rsi": float(latest.get('rsi', 50)) if latest.get('rsi') else None,
            "macd": float(latest.get('macd', 0)) if latest.get('macd') else None,
            "macd_signal": float(latest.get('macd_signal', 0)) if latest.get('macd_signal') else None,
            "bb_upper": float(latest.get('bb_upper', 0)) if latest.get('bb_upper') else None,
            "bb_lower": float(latest.get('bb_lower', 0)) if latest.get('bb_lower') else None,
        }
    }


# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
