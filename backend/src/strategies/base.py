"""
Base Strategy Class
Abstract base for all trading strategies
"""
from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, List, Optional
from enum import Enum


class Signal(Enum):
    """Trading signal types"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class BaseStrategy(ABC):
    """Abstract base class for trading strategies"""
    
    def __init__(self, name: str):
        self.name = name
        self.positions = {}
    
    @abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals for the data
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            DataFrame with 'signal' column added
        """
        pass
    
    @abstractmethod
    def get_current_signal(self, df: pd.DataFrame) -> Dict:
        """
        Get the current trading signal
        
        Args:
            df: DataFrame with latest data
            
        Returns:
            Dict with signal info
        """
        pass
    
    def backtest(self, df: pd.DataFrame, initial_capital: float = 10000) -> Dict:
        """
        Run backtest on historical data
        
        Args:
            df: DataFrame with signals
            initial_capital: Starting capital
            
        Returns:
            Backtest results
        """
        capital = initial_capital
        shares = 0
        trades = []
        equity_curve = []
        
        for idx, row in df.iterrows():
            signal = row.get('signal', Signal.HOLD)
            price = row['close']
            
            if signal == Signal.BUY and capital > 0:
                shares = capital / price
                capital = 0
                trades.append({'type': 'BUY', 'price': price, 'date': row.get('date', idx)})
            
            elif signal == Signal.SELL and shares > 0:
                capital = shares * price
                shares = 0
                trades.append({'type': 'SELL', 'price': price, 'date': row.get('date', idx)})
            
            # Track equity
            equity = capital + (shares * price)
            equity_curve.append(equity)
        
        # Final equity
        final_equity = capital + (shares * df.iloc[-1]['close'])
        
        return {
            'strategy': self.name,
            'initial_capital': initial_capital,
            'final_equity': final_equity,
            'total_return': (final_equity - initial_capital) / initial_capital * 100,
            'num_trades': len(trades),
            'trades': trades,
            'equity_curve': equity_curve
        }
