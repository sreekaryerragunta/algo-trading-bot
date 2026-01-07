"""
Backtest Engine
Run backtests on trading strategies
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from ..strategies.base import Signal


class BacktestEngine:
    """Engine for backtesting trading strategies"""
    
    def __init__(
        self, 
        initial_capital: float = 10000,
        commission: float = 0.001,  # 0.1% per trade
        slippage: float = 0.0005  # 0.05% slippage
    ):
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
    
    def run(self, df: pd.DataFrame) -> Dict:
        """
        Run backtest on data with signals
        
        Args:
            df: DataFrame with 'close' and 'signal' columns
            
        Returns:
            Backtest results
        """
        if 'signal' not in df.columns:
            return {'error': 'No signals in data'}
        
        capital = self.initial_capital
        shares = 0
        trades = []
        equity_curve = []
        peak_equity = capital
        max_drawdown = 0
        
        for idx, row in df.iterrows():
            signal = row['signal']
            price = row['close']
            
            # Apply slippage
            buy_price = price * (1 + self.slippage)
            sell_price = price * (1 - self.slippage)
            
            if signal == Signal.BUY and capital > 0:
                # Buy
                cost = capital * self.commission
                shares = (capital - cost) / buy_price
                capital = 0
                trades.append({
                    'type': 'BUY',
                    'price': buy_price,
                    'shares': shares,
                    'date': str(row.get('date', idx))
                })
            
            elif signal == Signal.SELL and shares > 0:
                # Sell
                proceeds = shares * sell_price
                cost = proceeds * self.commission
                capital = proceeds - cost
                trades.append({
                    'type': 'SELL',
                    'price': sell_price,
                    'shares': shares,
                    'capital': capital,
                    'date': str(row.get('date', idx))
                })
                shares = 0
            
            # Track equity
            equity = capital + (shares * price)
            equity_curve.append(equity)
            
            # Track drawdown
            peak_equity = max(peak_equity, equity)
            drawdown = (peak_equity - equity) / peak_equity
            max_drawdown = max(max_drawdown, drawdown)
        
        # Final equity
        final_equity = capital + (shares * df.iloc[-1]['close'])
        returns = [(equity_curve[i] / equity_curve[i-1] - 1) for i in range(1, len(equity_curve))]
        
        return {
            'initial_capital': self.initial_capital,
            'final_equity': round(final_equity, 2),
            'total_return': round((final_equity - self.initial_capital) / self.initial_capital * 100, 2),
            'num_trades': len(trades),
            'max_drawdown': round(max_drawdown * 100, 2),
            'sharpe_ratio': self._calculate_sharpe(returns),
            'win_rate': self._calculate_win_rate(trades),
            'trades': trades[-10:],  # Last 10 trades
            'equity_curve': equity_curve[::max(1, len(equity_curve)//100)]  # Downsample
        }
    
    def _calculate_sharpe(self, returns: List[float], risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        if not returns or len(returns) < 2:
            return 0.0
        
        excess_returns = [r - risk_free_rate/252 for r in returns]  # Daily
        mean_return = np.mean(excess_returns)
        std_return = np.std(excess_returns)
        
        if std_return == 0:
            return 0.0
        
        sharpe = (mean_return / std_return) * np.sqrt(252)  # Annualize
        return round(sharpe, 2)
    
    def _calculate_win_rate(self, trades: List[Dict]) -> float:
        """Calculate win rate from trades"""
        if len(trades) < 2:
            return 0.0
        
        wins = 0
        total = 0
        
        for i in range(1, len(trades), 2):  # pairs of BUY/SELL
            if i < len(trades):
                buy_price = trades[i-1]['price']
                sell_price = trades[i]['price']
                if sell_price > buy_price:
                    wins += 1
                total += 1
        
        return round(wins / total * 100, 2) if total > 0 else 0.0
    
    def compare_strategies(self, results: List[Dict]) -> Dict:
        """Compare multiple strategy results"""
        comparison = {
            'strategies': [],
            'best_return': None,
            'best_sharpe': None
        }
        
        best_return = float('-inf')
        best_sharpe = float('-inf')
        
        for r in results:
            comparison['strategies'].append({
                'name': r.get('strategy', 'Unknown'),
                'total_return': r['total_return'],
                'sharpe_ratio': r['sharpe_ratio'],
                'max_drawdown': r['max_drawdown'],
                'num_trades': r['num_trades']
            })
            
            if r['total_return'] > best_return:
                best_return = r['total_return']
                comparison['best_return'] = r.get('strategy', 'Unknown')
            
            if r['sharpe_ratio'] > best_sharpe:
                best_sharpe = r['sharpe_ratio']
                comparison['best_sharpe'] = r.get('strategy', 'Unknown')
        
        return comparison
