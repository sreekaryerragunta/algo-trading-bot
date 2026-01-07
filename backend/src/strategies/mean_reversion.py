"""
Mean Reversion Trading Strategy
Buy oversold, sell overbought based on RSI
"""
import pandas as pd
from typing import Dict
from .base import BaseStrategy, Signal


class MeanReversionStrategy(BaseStrategy):
    """
    Mean Reversion strategy using RSI
    
    Rules:
    - BUY: RSI < oversold_threshold (default 30)
    - SELL: RSI > overbought_threshold (default 70)
    - HOLD: Otherwise
    """
    
    def __init__(self, rsi_period: int = 14, oversold: int = 30, overbought: int = 70):
        super().__init__("Mean Reversion")
        self.rsi_period = rsi_period
        self.oversold = oversold
        self.overbought = overbought
    
    def _calculate_rsi(self, df: pd.DataFrame) -> pd.Series:
        """Calculate RSI"""
        delta = df['close'].diff()
        gain = delta.where(delta > 0, 0).rolling(window=self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
        
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate mean reversion signals"""
        result = df.copy()
        
        # Calculate RSI
        result['rsi'] = self._calculate_rsi(result)
        
        # Generate signals
        result['signal'] = Signal.HOLD
        result.loc[result['rsi'] < self.oversold, 'signal'] = Signal.BUY
        result.loc[result['rsi'] > self.overbought, 'signal'] = Signal.SELL
        
        return result
    
    def get_current_signal(self, df: pd.DataFrame) -> Dict:
        """Get current signal"""
        signals = self.generate_signals(df)
        latest = signals.iloc[-1]
        
        rsi = float(latest['rsi']) if pd.notna(latest['rsi']) else 50
        
        return {
            'strategy': self.name,
            'signal': latest['signal'].value,
            'price': float(latest['close']),
            'rsi': rsi,
            'rsi_status': 'oversold' if rsi < self.oversold else 'overbought' if rsi > self.overbought else 'neutral',
            'confidence': abs(50 - rsi) / 50  # Higher confidence at extremes
        }
