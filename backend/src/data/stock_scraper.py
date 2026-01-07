"""
Stock Data Scraper
Fetches historical and real-time stock data using yfinance
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import json


class StockScraper:
    """Scraper for stock market data using yfinance"""
    
    def __init__(self):
        self.cache = {}
    
    def get_stock_data(
        self, 
        symbol: str, 
        period: str = "1mo",
        interval: str = "1d"
    ) -> pd.DataFrame:
        """
        Fetch stock data for a given symbol
        
        Args:
            symbol: Stock ticker (e.g., 'AAPL')
            period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo)
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                return pd.DataFrame()
            
            # Clean column names
            df.columns = [col.lower().replace(' ', '_') for col in df.columns]
            df.index.name = 'date'
            df = df.reset_index()
            
            return df
            
        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
            return pd.DataFrame()
    
    def get_stock_info(self, symbol: str) -> Dict:
        """Get company information"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            return {
                'symbol': symbol,
                'name': info.get('longName', symbol),
                'sector': info.get('sector', 'Unknown'),
                'industry': info.get('industry', 'Unknown'),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', None),
                'dividend_yield': info.get('dividendYield', None),
                'fifty_two_week_high': info.get('fiftyTwoWeekHigh', None),
                'fifty_two_week_low': info.get('fiftyTwoWeekLow', None),
                'description': info.get('longBusinessSummary', '')[:500]
            }
        except Exception as e:
            return {'symbol': symbol, 'error': str(e)}
    
    def get_multiple_stocks(
        self, 
        symbols: List[str], 
        period: str = "1mo"
    ) -> Dict[str, pd.DataFrame]:
        """Fetch data for multiple stocks"""
        results = {}
        for symbol in symbols:
            results[symbol] = self.get_stock_data(symbol, period)
        return results
    
    def get_realtime_quote(self, symbol: str) -> Dict:
        """Get real-time quote data"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            return {
                'symbol': symbol,
                'price': info.get('currentPrice', info.get('regularMarketPrice', 0)),
                'change': info.get('regularMarketChange', 0),
                'change_percent': info.get('regularMarketChangePercent', 0),
                'volume': info.get('regularMarketVolume', 0),
                'open': info.get('regularMarketOpen', 0),
                'high': info.get('regularMarketDayHigh', 0),
                'low': info.get('regularMarketDayLow', 0),
                'previous_close': info.get('regularMarketPreviousClose', 0),
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {'symbol': symbol, 'error': str(e)}
    
    def get_popular_stocks(self) -> List[str]:
        """Get list of popular stocks to track"""
        return [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META',
            'NVDA', 'TSLA', 'JPM', 'V', 'JNJ',
            'WMT', 'PG', 'MA', 'UNH', 'HD'
        ]


# For testing
if __name__ == "__main__":
    scraper = StockScraper()
    
    # Test stock data
    df = scraper.get_stock_data("AAPL", period="1mo")
    print(f"AAPL data shape: {df.shape}")
    print(df.head())
    
    # Test quote
    quote = scraper.get_realtime_quote("AAPL")
    print(f"\nAAPL quote: {quote}")
