import numpy as np
import pandas as pd
from config import RSI_PERIOD


class MovingAverageCrossover:
    """
    Moving Average Crossover Strategy based on freqtrade tutorial
    Buy when fast MA crosses above slow MA
    Sell when fast MA crosses below slow MA
    """
    def __init__(self, fast_period=5, slow_period=50):
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.position = None
        self.entry_price = None
        
    def calculate_sma(self, prices, period):
        """Calculate Simple Moving Average"""
        if len(prices) < period:
            return None
        return np.mean(prices[-period:])
    
    def calculate_ema(self, prices, period):
        """Calculate Exponential Moving Average"""
        if len(prices) < period:
            return None
        
        prices_array = np.array(prices)
        ema = pd.Series(prices_array).ewm(span=period, adjust=False).mean()
        return ema.iloc[-1]
    
    def calculate_rsi(self, prices, period=RSI_PERIOD):
        """Calculate RSI indicator"""
        if len(prices) < period + 1:
            return 50
            
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains[:period])
        avg_loss = np.mean(losses[:period])
        
        for i in range(period, len(gains)):
            avg_gain = (avg_gain * (period - 1) + gains[i]) / period
            avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def crossed_above(self, fast_values, slow_values):
        """Check if fast MA crossed above slow MA"""
        if len(fast_values) < 2 or len(slow_values) < 2:
            return False
        
        # Previous: fast was below slow
        # Current: fast is above slow
        return (fast_values[-2] <= slow_values[-2] and 
                fast_values[-1] > slow_values[-1])
    
    def crossed_below(self, fast_values, slow_values):
        """Check if fast MA crossed below slow MA"""
        if len(fast_values) < 2 or len(slow_values) < 2:
            return False
        
        # Previous: fast was above slow
        # Current: fast is below slow
        return (fast_values[-2] >= slow_values[-2] and 
                fast_values[-1] < slow_values[-1])
    
    def generate_signal(self, candles):
        """
        Generate buy/sell signal based on MA crossover
        """
        if len(candles) < self.slow_period + 1:
            return 'HOLD'
        
        prices = [float(candle[4]) for candle in candles]  # Close prices
        
        # Calculate moving averages for all data points
        fast_ma_values = []
        slow_ma_values = []
        
        for i in range(len(prices)):
            if i >= self.fast_period - 1:
                fast_ma = self.calculate_sma(prices[:i+1], self.fast_period)
                fast_ma_values.append(fast_ma)
            
            if i >= self.slow_period - 1:
                slow_ma = self.calculate_sma(prices[:i+1], self.slow_period)
                slow_ma_values.append(slow_ma)
        
        # Need at least 2 values to detect crossover
        if len(fast_ma_values) < 2 or len(slow_ma_values) < 2:
            return 'HOLD'
        
        # Check for crossover
        if self.position != 'LONG' and self.crossed_above(fast_ma_values, slow_ma_values):
            return 'BUY'
        elif self.position == 'LONG' and self.crossed_below(fast_ma_values, slow_ma_values):
            return 'SELL'
        
        return 'HOLD'
    
    def get_indicators(self, candles):
        """Get current indicator values for display"""
        if len(candles) < self.slow_period:
            return None, None, None
        
        prices = [float(candle[4]) for candle in candles]
        
        fast_ma = self.calculate_sma(prices, self.fast_period)
        slow_ma = self.calculate_sma(prices, self.slow_period)
        rsi = self.calculate_rsi(np.array(prices))
        
        return fast_ma, slow_ma, rsi
    
    def update_position(self, action, price=None):
        """Update current position"""
        if action == 'BUY':
            self.position = 'LONG'
            self.entry_price = price
        elif action == 'SELL':
            self.position = None
            self.entry_price = None


class BollingerBandsStrategy:
    """
    Bollinger Bands Strategy
    Buy when price touches lower band
    Sell when price touches upper band
    """
    def __init__(self, period=20, std_dev=2):
        self.period = period
        self.std_dev = std_dev
        self.position = None
        self.entry_price = None
        
    def calculate_bollinger_bands(self, prices):
        """Calculate Bollinger Bands"""
        if len(prices) < self.period:
            return None, None, None
        
        prices_array = np.array(prices[-self.period:])
        sma = np.mean(prices_array)
        std = np.std(prices_array)
        
        upper_band = sma + (self.std_dev * std)
        lower_band = sma - (self.std_dev * std)
        
        return upper_band, sma, lower_band
    
    def generate_signal(self, candles):
        """Generate buy/sell signal based on Bollinger Bands"""
        if len(candles) < self.period + 1:
            return 'HOLD'
        
        prices = [float(candle[4]) for candle in candles]
        current_price = prices[0]
        
        upper, middle, lower = self.calculate_bollinger_bands(prices)
        
        if upper is None:
            return 'HOLD'
        
        # Buy when price touches or goes below lower band
        if self.position != 'LONG' and current_price <= lower:
            return 'BUY'
        
        # Sell when price touches or goes above upper band
        elif self.position == 'LONG' and current_price >= upper:
            return 'SELL'
        
        return 'HOLD'
    
    def get_indicators(self, candles):
        """Get current indicator values for display"""
        if len(candles) < self.period:
            return None, None, None
        
        prices = [float(candle[4]) for candle in candles]
        return self.calculate_bollinger_bands(prices)
    
    def update_position(self, action, price=None):
        """Update current position"""
        if action == 'BUY':
            self.position = 'LONG'
            self.entry_price = price
        elif action == 'SELL':
            self.position = None
            self.entry_price = None
