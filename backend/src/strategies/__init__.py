"""
Strategies module init
"""
from .base import BaseStrategy, Signal
from .momentum import MomentumStrategy
from .mean_reversion import MeanReversionStrategy
from .sentiment_strategy import SentimentStrategy

__all__ = [
    'BaseStrategy', 
    'Signal',
    'MomentumStrategy', 
    'MeanReversionStrategy', 
    'SentimentStrategy'
]
