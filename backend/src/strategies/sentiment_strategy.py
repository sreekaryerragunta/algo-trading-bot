"""
Sentiment-Based Trading Strategy
Trade based on news sentiment analysis
"""
import pandas as pd
from typing import Dict, List, Optional
from .base import BaseStrategy, Signal


class SentimentStrategy(BaseStrategy):
    """
    Sentiment-based trading strategy using FinBERT
    
    Rules:
    - BUY: Sentiment score > positive_threshold
    - SELL: Sentiment score < negative_threshold
    - HOLD: Otherwise
    """
    
    def __init__(self, positive_threshold: float = 0.3, negative_threshold: float = -0.3):
        super().__init__("Sentiment")
        self.positive_threshold = positive_threshold
        self.negative_threshold = negative_threshold
        self.current_sentiment = None
    
    def update_sentiment(self, sentiment_result: Dict):
        """
        Update strategy with latest sentiment analysis
        
        Args:
            sentiment_result: Result from SentimentAnalyzer.get_aggregate_sentiment()
        """
        self.current_sentiment = sentiment_result
    
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate signals based on sentiment"""
        result = df.copy()
        
        # If no sentiment data, hold
        if self.current_sentiment is None:
            result['signal'] = Signal.HOLD
            result['sentiment_score'] = 0.0
            return result
        
        score = self.current_sentiment.get('composite_score', 0)
        result['sentiment_score'] = score
        
        # Generate signals
        if score > self.positive_threshold:
            result['signal'] = Signal.BUY
        elif score < self.negative_threshold:
            result['signal'] = Signal.SELL
        else:
            result['signal'] = Signal.HOLD
        
        return result
    
    def get_current_signal(self, df: pd.DataFrame = None) -> Dict:
        """Get current signal based on sentiment"""
        if self.current_sentiment is None:
            return {
                'strategy': self.name,
                'signal': Signal.HOLD.value,
                'sentiment_score': 0.0,
                'sentiment_label': 'unknown',
                'confidence': 0.0,
                'error': 'No sentiment data available'
            }
        
        score = self.current_sentiment.get('composite_score', 0)
        label = self.current_sentiment.get('sentiment', 'neutral')
        
        if score > self.positive_threshold:
            signal = Signal.BUY
        elif score < self.negative_threshold:
            signal = Signal.SELL
        else:
            signal = Signal.HOLD
        
        return {
            'strategy': self.name,
            'signal': signal.value,
            'sentiment_score': float(score),
            'sentiment_label': label,
            'total_articles': self.current_sentiment.get('total_articles', 0),
            'confidence': min(abs(score), 1.0)
        }
    
    def get_signal_from_sentiment(self, composite_score: float) -> Signal:
        """Convert sentiment score to signal"""
        if composite_score > self.positive_threshold:
            return Signal.BUY
        elif composite_score < self.negative_threshold:
            return Signal.SELL
        return Signal.HOLD
