import numpy as np
from config import RSI_PERIOD


class MemecoinStrategy:
    """
    Advanced Memecoin Trading Strategy
    Based on "I Built a Bot that Trades Memecoins" article
    
    Key principles:
    - Quick in, quick out (2-10 minute holds)
    - Target 3-10% gains per trade
    - Volume spike detection for momentum
    - Market cap filtering ($100K - $30M sweet spot)
    - Aggressive stop loss to prevent bag holding
    """
    def __init__(self):
        self.position = None
        self.entry_price = None
        self.entry_time = None
        self.hold_duration = 360  # 6 minutes default (in seconds)
        
        # Market cap thresholds (in USD)
        self.min_market_cap = 100000  # $100K - avoid too volatile
        self.max_market_cap = 30000000  # $30M - KOL influence diminishes
        
        # Profit targets
        self.quick_profit_target = 0.03  # 3% quick profit
        self.max_profit_target = 0.10  # 10% max profit
        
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
    
    def calculate_volume_spike(self, volumes):
        """
        Detect volume spikes (memecoin pump indicator)
        Volume spike = current volume > 2x average
        """
        if len(volumes) < 20:
            return False
        
        recent_volume = float(volumes[0])
        avg_volume = np.mean([float(v) for v in volumes[1:20]])
        
        # Volume spike if current volume is 2x average
        return recent_volume > (avg_volume * 2)
    
    def calculate_momentum(self, prices):
        """Calculate price momentum (% change over last 10 periods)"""
        if len(prices) < 10:
            return 0
        
        recent_prices = [float(p) for p in prices[:10]]
        momentum = (recent_prices[0] - recent_prices[-1]) / recent_prices[-1] * 100
        return momentum
    
    def calculate_price_velocity(self, prices):
        """
        Calculate how fast price is moving
        Higher velocity = stronger momentum
        """
        if len(prices) < 5:
            return 0
        
        recent_prices = [float(p) for p in prices[:5]]
        changes = [abs((recent_prices[i] - recent_prices[i+1]) / recent_prices[i+1]) 
                   for i in range(len(recent_prices)-1)]
        return np.mean(changes) * 100
    
    def check_quick_profit(self, current_price):
        """
        Check if we hit quick profit target (3%)
        Take profits early on memecoins
        """
        if self.entry_price and self.position == 'LONG':
            gain_percent = ((current_price - self.entry_price) / self.entry_price) * 100
            if gain_percent >= self.quick_profit_target * 100:
                return True
        return False
    
    def check_max_profit(self, current_price):
        """
        Check if we hit max profit target (10%)
        Sell immediately at 10% gain
        """
        if self.entry_price and self.position == 'LONG':
            gain_percent = ((current_price - self.entry_price) / self.entry_price) * 100
            if gain_percent >= self.max_profit_target * 100:
                return True
        return False
    
    def check_stop_loss(self, current_price):
        """
        Aggressive stop loss at -5%
        Critical: Don't become a bag holder!
        """
        if self.entry_price and self.position == 'LONG':
            loss_percent = ((current_price - self.entry_price) / self.entry_price) * 100
            if loss_percent <= -5:
                return True
        return False
    
    def check_time_exit(self, current_time):
        """
        Time-based exit: sell after hold duration
        Memecoins dump fast - don't hold too long
        """
        if self.entry_time and self.position == 'LONG':
            time_held = (current_time - self.entry_time) / 1000  # Convert to seconds
            if time_held >= self.hold_duration:
                return True
        return False
    
    def generate_signal(self, candles):
        """
        Generate buy/sell signal for memecoins
        
        Entry Strategy (inspired by ISAC bot):
        - Volume spike (2x average) = attention incoming
        - Strong momentum (>5%) = price moving up
        - RSI not overbought (<75) = room to run
        - Price velocity high = fast movers
        
        Exit Strategy:
        - Quick profit (3%) = take it and run
        - Max profit (10%) = definitely take it
        - Stop loss (-5%) = cut losses fast
        - Time exit (6 min) = don't hold bags
        - RSI overbought (>80) = dump incoming
        """
        if len(candles) < 20:
            return 'HOLD'
        
        prices = [float(candle[4]) for candle in candles]  # Close prices
        volumes = [candle[5] for candle in candles]  # Volume
        current_price = prices[0]
        current_time = int(candles[0][0])
        
        # Calculate indicators
        rsi = self.calculate_rsi(np.array(prices))
        volume_spike = self.calculate_volume_spike(volumes)
        momentum = self.calculate_momentum(prices)
        velocity = self.calculate_price_velocity(prices)
        
        # Exit checks (priority order)
        if self.position == 'LONG':
            # 1. Max profit - take it immediately
            if self.check_max_profit(current_price):
                return 'SELL_MAX_PROFIT'
            
            # 2. Stop loss - cut losses fast
            if self.check_stop_loss(current_price):
                return 'SELL_STOP_LOSS'
            
            # 3. Time exit - don't hold bags
            if self.check_time_exit(current_time):
                return 'SELL_TIME_EXIT'
            
            # 4. Quick profit + weakening momentum
            if self.check_quick_profit(current_price) and momentum < 2:
                return 'SELL_QUICK_PROFIT'
            
            # 5. RSI extreme overbought
            if rsi > 80:
                return 'SELL_OVERBOUGHT'
        
        # Entry checks
        if self.position != 'LONG':
            # Aggressive entry: Volume spike + strong momentum + high velocity
            if volume_spike and momentum > 5 and velocity > 2 and rsi < 75:
                return 'BUY_AGGRESSIVE'
            
            # Moderate entry: Volume spike + positive momentum
            elif volume_spike and momentum > 3 and rsi < 70:
                return 'BUY_MODERATE'
            
            # Conservative entry: Strong momentum + not overbought
            elif momentum > 7 and rsi < 65:
                return 'BUY_CONSERVATIVE'
            
            # Dip buy: RSI oversold + volume increasing
            elif rsi < 25 and volume_spike:
                return 'BUY_DIP'
        
        return 'HOLD'
    
    def update_position(self, action, price=None, timestamp=None):
        """Update current position"""
        if action.startswith('BUY'):
            self.position = 'LONG'
            self.entry_price = price
            self.entry_time = timestamp
            
            # Adjust hold duration based on entry type
            if action == 'BUY_AGGRESSIVE':
                self.hold_duration = 240  # 4 minutes - quick flip
            elif action == 'BUY_MODERATE':
                self.hold_duration = 360  # 6 minutes - standard
            elif action == 'BUY_CONSERVATIVE':
                self.hold_duration = 480  # 8 minutes - longer hold
            else:
                self.hold_duration = 360  # 6 minutes default
                
        elif action.startswith('SELL'):
            self.position = None
            self.entry_price = None
            self.entry_time = None
    
    def get_strategy_info(self):
        """Get current strategy parameters"""
        return {
            'hold_duration': self.hold_duration,
            'quick_profit_target': f"{self.quick_profit_target * 100}%",
            'max_profit_target': f"{self.max_profit_target * 100}%",
            'stop_loss': "-5%",
            'min_market_cap': f"${self.min_market_cap:,.0f}",
            'max_market_cap': f"${self.max_market_cap:,.0f}"
        }

