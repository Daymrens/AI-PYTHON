import pandas as pd
import numpy as np
from datetime import datetime


class Backtester:
    """
    Backtest trading strategies on historical data
    Based on freqtrade backtesting approach
    """
    def __init__(self, strategy, initial_balance=1.0, stake_amount=0.1):
        self.strategy = strategy
        self.initial_balance = initial_balance
        self.stake_amount = stake_amount
        self.balance = initial_balance
        self.trades = []
        self.current_trade = None
        
    def run(self, candles):
        """
        Run backtest on historical candle data
        Returns: dict with backtest results
        """
        self.balance = self.initial_balance
        self.trades = []
        self.current_trade = None
        
        # Process each candle
        for i in range(len(candles)):
            # Get candles up to current point
            current_candles = candles[i:][::-1]  # Reverse to get newest first
            
            if len(current_candles) < 2:
                continue
            
            current_price = float(current_candles[0][4])
            timestamp = int(current_candles[0][0])
            
            # Generate signal
            signal = self.strategy.generate_signal(current_candles)
            
            # Execute trades
            if signal == 'BUY' and self.current_trade is None:
                # Open new trade
                self.current_trade = {
                    'entry_time': timestamp,
                    'entry_price': current_price,
                    'stake_amount': self.stake_amount,
                    'amount': self.stake_amount / current_price
                }
                self.strategy.update_position('BUY', current_price)
                
            elif signal == 'SELL' and self.current_trade is not None:
                # Close trade
                exit_value = self.current_trade['amount'] * current_price
                profit = exit_value - self.current_trade['stake_amount']
                profit_percent = (profit / self.current_trade['stake_amount']) * 100
                
                self.current_trade.update({
                    'exit_time': timestamp,
                    'exit_price': current_price,
                    'exit_value': exit_value,
                    'profit': profit,
                    'profit_percent': profit_percent,
                    'duration': timestamp - self.current_trade['entry_time']
                })
                
                self.trades.append(self.current_trade)
                self.balance += profit
                self.current_trade = None
                self.strategy.update_position('SELL')
        
        # Generate report
        return self.generate_report(candles)
    
    def generate_report(self, candles):
        """Generate backtest report similar to freqtrade"""
        if not self.trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_profit': 0,
                'total_profit_percent': 0,
                'avg_profit_percent': 0,
                'best_trade': 0,
                'worst_trade': 0,
                'avg_duration': 0,
                'final_balance': self.initial_balance,
                'market_change': 0
            }
        
        df = pd.DataFrame(self.trades)
        
        winning_trades = len(df[df['profit'] > 0])
        losing_trades = len(df[df['profit'] < 0])
        win_rate = (winning_trades / len(df)) * 100 if len(df) > 0 else 0
        
        total_profit = df['profit'].sum()
        total_profit_percent = (total_profit / self.initial_balance) * 100
        avg_profit_percent = df['profit_percent'].mean()
        
        best_trade = df['profit_percent'].max()
        worst_trade = df['profit_percent'].min()
        
        # Calculate average duration in days
        avg_duration_ms = df['duration'].mean()
        avg_duration_days = avg_duration_ms / (1000 * 60 * 60 * 24)
        
        # Calculate market change
        first_price = float(candles[-1][4])
        last_price = float(candles[0][4])
        market_change = ((last_price - first_price) / first_price) * 100
        
        return {
            'total_trades': len(df),
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'total_profit': total_profit,
            'total_profit_percent': total_profit_percent,
            'avg_profit_percent': avg_profit_percent,
            'best_trade': best_trade,
            'worst_trade': worst_trade,
            'avg_duration_days': avg_duration_days,
            'final_balance': self.balance,
            'initial_balance': self.initial_balance,
            'market_change': market_change,
            'trades': self.trades
        }
    
    def print_report(self, report):
        """Print formatted backtest report"""
        print("\n" + "="*60)
        print("BACKTESTING REPORT")
        print("="*60)
        print(f"Total Trades:        {report['total_trades']}")
        print(f"Winning Trades:      {report['winning_trades']}")
        print(f"Losing Trades:       {report['losing_trades']}")
        print(f"Win Rate:            {report['win_rate']:.2f}%")
        print(f"\nStarting Balance:    {report['initial_balance']:.8f} BTC")
        print(f"Final Balance:       {report['final_balance']:.8f} BTC")
        print(f"Total Profit:        {report['total_profit']:.8f} BTC")
        print(f"Total Profit %:      {report['total_profit_percent']:.2f}%")
        print(f"Avg Profit %:        {report['avg_profit_percent']:.2f}%")
        print(f"\nBest Trade:          {report['best_trade']:.2f}%")
        print(f"Worst Trade:         {report['worst_trade']:.2f}%")
        print(f"Avg Duration:        {report['avg_duration_days']:.2f} days")
        print(f"\nMarket Change:       {report['market_change']:.2f}%")
        print("="*60 + "\n")
