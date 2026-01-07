"""
Technical Indicators and Feature Engineering
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional


class TechnicalIndicators:
    """Calculate technical indicators for trading strategies"""
    
    @staticmethod
    def sma(df: pd.DataFrame, period: int = 20, column: str = 'close') -> pd.Series:
        """Simple Moving Average"""
        return df[column].rolling(window=period).mean()
    
    @staticmethod
    def ema(df: pd.DataFrame, period: int = 20, column: str = 'close') -> pd.Series:
        """Exponential Moving Average"""
        return df[column].ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def rsi(df: pd.DataFrame, period: int = 14, column: str = 'close') -> pd.Series:
        """Relative Strength Index"""
        delta = df[column].diff()
        gain = delta.where(delta > 0, 0).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    @staticmethod
    def macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9, 
             column: str = 'close') -> Dict[str, pd.Series]:
        """Moving Average Convergence Divergence"""
        exp1 = df[column].ewm(span=fast, adjust=False).mean()
        exp2 = df[column].ewm(span=slow, adjust=False).mean()
        macd_line = exp1 - exp2
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        }
    
    @staticmethod
    def bollinger_bands(df: pd.DataFrame, period: int = 20, std: int = 2,
                        column: str = 'close') -> Dict[str, pd.Series]:
        """Bollinger Bands"""
        sma = df[column].rolling(window=period).mean()
        std_dev = df[column].rolling(window=period).std()
        
        return {
            'middle': sma,
            'upper': sma + (std_dev * std),
            'lower': sma - (std_dev * std)
        }
    
    @staticmethod
    def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Average True Range"""
        high = df['high']
        low = df['low']
        close = df['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        return tr.rolling(window=period).mean()
    
    @staticmethod
    def volume_sma(df: pd.DataFrame, period: int = 20) -> pd.Series:
        """Volume Simple Moving Average"""
        return df['volume'].rolling(window=period).mean()
    
    @staticmethod
    def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """Add all technical indicators to dataframe"""
        result = df.copy()
        
        # Moving averages
        result['sma_20'] = TechnicalIndicators.sma(df, 20)
        result['sma_50'] = TechnicalIndicators.sma(df, 50)
        result['ema_12'] = TechnicalIndicators.ema(df, 12)
        result['ema_26'] = TechnicalIndicators.ema(df, 26)
        
        # RSI
        result['rsi'] = TechnicalIndicators.rsi(df)
        
        # MACD
        macd = TechnicalIndicators.macd(df)
        result['macd'] = macd['macd']
        result['macd_signal'] = macd['signal']
        result['macd_histogram'] = macd['histogram']
        
        # Bollinger Bands
        bb = TechnicalIndicators.bollinger_bands(df)
        result['bb_middle'] = bb['middle']
        result['bb_upper'] = bb['upper']
        result['bb_lower'] = bb['lower']
        
        # ATR
        result['atr'] = TechnicalIndicators.atr(df)
        
        # Volume
        result['volume_sma'] = TechnicalIndicators.volume_sma(df)
        
        # Price changes
        result['returns'] = df['close'].pct_change()
        result['returns_5d'] = df['close'].pct_change(5)
        
        return result


class FeatureEngineer:
    """Feature engineering for ML models"""
    
    @staticmethod
    def create_features(df: pd.DataFrame) -> pd.DataFrame:
        """Create features for prediction"""
        features = df.copy()
        
        # Add technical indicators
        features = TechnicalIndicators.add_all_indicators(features)
        
        # Price-based features
        features['close_to_high'] = features['close'] / features['high']
        features['close_to_low'] = features['close'] / features['low']
        features['high_low_range'] = (features['high'] - features['low']) / features['close']
        
        # Trend features
        features['above_sma_20'] = (features['close'] > features['sma_20']).astype(int)
        features['above_sma_50'] = (features['close'] > features['sma_50']).astype(int)
        
        # Momentum
        features['rsi_oversold'] = (features['rsi'] < 30).astype(int)
        features['rsi_overbought'] = (features['rsi'] > 70).astype(int)
        
        # MACD crossover
        features['macd_bullish'] = (features['macd'] > features['macd_signal']).astype(int)
        
        # Volume features
        features['volume_spike'] = (features['volume'] > features['volume_sma'] * 1.5).astype(int)
        
        return features
    
    @staticmethod
    def get_latest_signals(df: pd.DataFrame) -> Dict:
        """Get latest trading signals from features"""
        if df.empty:
            return {}
        
        latest = df.iloc[-1]
        
        signals = {
            'price': float(latest['close']),
            'rsi': float(latest.get('rsi', 50)),
            'rsi_signal': 'oversold' if latest.get('rsi', 50) < 30 else 'overbought' if latest.get('rsi', 50) > 70 else 'neutral',
            'trend': 'bullish' if latest.get('above_sma_20', 0) else 'bearish',
            'macd_signal': 'bullish' if latest.get('macd_bullish', 0) else 'bearish',
            'volume_signal': 'high' if latest.get('volume_spike', 0) else 'normal'
        }
        
        return signals


# For testing
if __name__ == "__main__":
    # Create sample data
    dates = pd.date_range('2024-01-01', periods=100, freq='D')
    np.random.seed(42)
    
    df = pd.DataFrame({
        'date': dates,
        'open': 100 + np.cumsum(np.random.randn(100) * 0.5),
        'high': 100 + np.cumsum(np.random.randn(100) * 0.5) + 1,
        'low': 100 + np.cumsum(np.random.randn(100) * 0.5) - 1,
        'close': 100 + np.cumsum(np.random.randn(100) * 0.5),
        'volume': np.random.randint(1000000, 5000000, 100)
    })
    
    # Add indicators
    result = TechnicalIndicators.add_all_indicators(df)
    print(f"Added indicators. Columns: {result.columns.tolist()}")
    
    # Create features
    features = FeatureEngineer.create_features(df)
    print(f"\nFeature columns: {len(features.columns)}")
    
    # Get signals
    signals = FeatureEngineer.get_latest_signals(features)
    print(f"\nLatest signals: {signals}")
