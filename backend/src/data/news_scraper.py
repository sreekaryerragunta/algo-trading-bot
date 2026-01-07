"""
News Scraper
Fetches financial news from RSS feeds for sentiment analysis
"""
import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Optional
import re


class NewsScraper:
    """Scraper for financial news from various RSS sources"""
    
    # Financial news RSS feeds
    RSS_FEEDS = {
        'yahoo_finance': 'https://feeds.finance.yahoo.com/rss/2.0/headline?s={symbol}&region=US&lang=en-US',
        'seeking_alpha': 'https://seekingalpha.com/api/sa/combined/{symbol}.xml',
        'google_finance': 'https://news.google.com/rss/search?q={symbol}+stock&hl=en-US&gl=US&ceid=US:en',
        'marketwatch': 'https://feeds.marketwatch.com/marketwatch/topstories/',
        'cnbc': 'https://www.cnbc.com/id/100003114/device/rss/rss.html',
        'reuters_business': 'https://news.google.com/rss/search?q=site:reuters.com+business&hl=en-US',
    }
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def get_news_for_symbol(self, symbol: str, limit: int = 10) -> List[Dict]:
        """
        Fetch news articles for a specific stock symbol
        
        Args:
            symbol: Stock ticker
            limit: Max number of articles to return
            
        Returns:
            List of news article dictionaries
        """
        articles = []
        
        # Try Google Finance RSS (most reliable)
        try:
            url = f"https://news.google.com/rss/search?q={symbol}+stock&hl=en-US&gl=US&ceid=US:en"
            feed = feedparser.parse(url)
            
            for entry in feed.entries[:limit]:
                articles.append({
                    'title': entry.get('title', ''),
                    'link': entry.get('link', ''),
                    'published': entry.get('published', ''),
                    'source': 'Google News',
                    'symbol': symbol,
                    'summary': self._clean_text(entry.get('summary', '')),
                })
        except Exception as e:
            print(f"Error fetching Google News for {symbol}: {e}")
        
        return articles[:limit]
    
    def get_market_news(self, limit: int = 20) -> List[Dict]:
        """
        Fetch general market news
        
        Returns:
            List of market news articles
        """
        articles = []
        
        # CNBC Top Stories
        try:
            feed = feedparser.parse(self.RSS_FEEDS['cnbc'])
            for entry in feed.entries[:limit // 2]:
                articles.append({
                    'title': entry.get('title', ''),
                    'link': entry.get('link', ''),
                    'published': entry.get('published', ''),
                    'source': 'CNBC',
                    'symbol': None,
                    'summary': self._clean_text(entry.get('summary', '')),
                })
        except Exception as e:
            print(f"Error fetching CNBC: {e}")
        
        # MarketWatch
        try:
            feed = feedparser.parse(self.RSS_FEEDS['marketwatch'])
            for entry in feed.entries[:limit // 2]:
                articles.append({
                    'title': entry.get('title', ''),
                    'link': entry.get('link', ''),
                    'published': entry.get('published', ''),
                    'source': 'MarketWatch',
                    'symbol': None,
                    'summary': self._clean_text(entry.get('summary', '')),
                })
        except Exception as e:
            print(f"Error fetching MarketWatch: {e}")
        
        return articles[:limit]
    
    def _clean_text(self, text: str) -> str:
        """Clean HTML and extra whitespace from text"""
        if not text:
            return ""
        # Remove HTML tags
        text = BeautifulSoup(text, 'html.parser').get_text()
        # Clean whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text[:500]  # Limit length
    
    def search_news(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for news articles by query
        
        Args:
            query: Search query
            limit: Max articles
            
        Returns:
            List of matching articles
        """
        articles = []
        
        try:
            url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
            feed = feedparser.parse(url)
            
            for entry in feed.entries[:limit]:
                articles.append({
                    'title': entry.get('title', ''),
                    'link': entry.get('link', ''),
                    'published': entry.get('published', ''),
                    'source': 'Google News',
                    'symbol': None,
                    'summary': self._clean_text(entry.get('summary', '')),
                    'query': query
                })
        except Exception as e:
            print(f"Error searching news for '{query}': {e}")
        
        return articles


# For testing
if __name__ == "__main__":
    scraper = NewsScraper()
    
    # Test symbol news
    news = scraper.get_news_for_symbol("AAPL", limit=5)
    print(f"Found {len(news)} articles for AAPL")
    for article in news[:2]:
        print(f"  - {article['title'][:60]}...")
    
    # Test market news
    market = scraper.get_market_news(limit=5)
    print(f"\nFound {len(market)} market news articles")
