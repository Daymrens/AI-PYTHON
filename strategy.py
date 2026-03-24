import numpy as np
from config import RSI_PERIOD, RSI_OVERSOLD, RSI_OVERBOUGHT


class TradingStrategy:
    def __init__(self):
        self.position = None
        
    def calculate_rsi(self, prices, period=RSI_PERIOD):
        """Calculate RSI indicator"""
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
    
    def generate_signal(self, candles):
        """Generate buy/sell signal based on RSI"""
        prices = [float(candle[4]) for candle in candles]  # Close prices
        
        if len(prices) < RSI_PERIOD + 1:
            return 'HOLD'
        
        rsi = self.calculate_rsi(np.array(prices))
        
        if rsi < RSI_OVERSOLD and self.position != 'LONG':
            return 'BUY'
        elif rsi > RSI_OVERBOUGHT and self.position == 'LONG':
            return 'SELL'
        
        return 'HOLD'
    
    def update_position(self, action):
        """Update current position"""
        if action == 'BUY':
            self.position = 'LONG'
        elif action == 'SELL':
            self.position = None
