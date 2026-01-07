"""
Data module init
"""
from .stock_scraper import StockScraper
from .news_scraper import NewsScraper

__all__ = ['StockScraper', 'NewsScraper']
