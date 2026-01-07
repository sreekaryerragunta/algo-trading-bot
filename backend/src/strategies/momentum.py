"""
Momentum Trading Strategy
Buy when price shows upward momentum
"""
import pandas as pd
from typing import Dict
from .base import BaseStrategy, Signal


class MomentumStrategy(BaseStrategy):
    """
    Momentum-based trading strategy
    
    Rules:
    - BUY: Price crosses above SMA and volume is above average
    - SELL: Price crosses below SMA
    - HOLD: Otherwise
    """
    
    def __init__(self, sma_period: int = 20, volume_multiplier: float = 1.2):
        super().__init__("Momentum")
        self.sma_period = sma_period
        self.volume_multiplier = volume_multiplier
    
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate momentum signals"""
        result = df.copy()
        
        # Calculate indicators
        result['sma'] = result['close'].rolling(window=self.sma_period).mean()
        result['volume_sma'] = result['volume'].rolling(window=self.sma_period).mean()
        
        # Price position relative to SMA
        result['above_sma'] = result['close'] > result['sma']
        result['above_sma_prev'] = result['above_sma'].shift(1)
        
        # Volume condition
        result['high_volume'] = result['volume'] > result['volume_sma'] * self.volume_multiplier
        
        # Generate signals
        conditions_buy = (result['above_sma'] & ~result['above_sma_prev'] & result['high_volume'])
        conditions_sell = (~result['above_sma'] & result['above_sma_prev'])
        
        result['signal'] = Signal.HOLD
        result.loc[conditions_buy, 'signal'] = Signal.BUY
        result.loc[conditions_sell, 'signal'] = Signal.SELL
        
        return result
    
    def get_current_signal(self, df: pd.DataFrame) -> Dict:
        """Get current signal"""
        signals = self.generate_signals(df)
        latest = signals.iloc[-1]
        
        return {
            'strategy': self.name,
            'signal': latest['signal'].value,
            'price': float(latest['close']),
            'sma': float(latest['sma']) if pd.notna(latest['sma']) else None,
            'above_sma': bool(latest['above_sma']),
            'high_volume': bool(latest['high_volume']),
            'confidence': 0.7 if latest['signal'] != Signal.HOLD else 0.5
        }
