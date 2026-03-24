#!/usr/bin/env python3
"""
Standalone backtesting tool for testing strategies
Usage: python backtest_runner.py
"""

from okx_client import OKXClient
from advanced_strategy import MovingAverageCrossover, BollingerBandsStrategy
from strategy import TradingStrategy
from memecoin_strategy import MemecoinStrategy
from backtester import Backtester
import sys


def main():
    print("="*60)
    print("OKX Trading Bot - Strategy Backtester")
    print("="*60)
    
    # Configuration
    print("\nConfiguration:")
    trading_pair = input("Trading Pair (default: BTC-USDT): ").strip() or "BTC-USDT"
    timeframe = input("Timeframe (1m/5m/15m/1H/4H/1D, default: 1H): ").strip() or "1H"
    limit = int(input("Number of candles (default: 500): ").strip() or "500")
    
    print("\nSelect Strategy:")
    print("1. RSI Strategy (Conservative)")
    print("2. Moving Average Crossover (Tutorial)")
    print("3. Bollinger Bands")
    print("4. Memecoin Strategy (Aggressive)")
    
    strategy_choice = input("\nChoice (1-4): ").strip()
    
    # Initialize strategy
    if strategy_choice == '1':
        strategy = TradingStrategy()
        strategy_name = "RSI Strategy"
    elif strategy_choice == '2':
        fast = int(input("Fast MA period (default: 5): ").strip() or "5")
        slow = int(input("Slow MA period (default: 50): ").strip() or "50")
        strategy = MovingAverageCrossover(fast_period=fast, slow_period=slow)
        strategy_name = f"MA Crossover ({fast}/{slow})"
    elif strategy_choice == '3':
        period = int(input("BB period (default: 20): ").strip() or "20")
        std_dev = float(input("Std deviation (default: 2): ").strip() or "2")
        strategy = BollingerBandsStrategy(period=period, std_dev=std_dev)
        strategy_name = f"Bollinger Bands ({period}, {std_dev})"
    elif strategy_choice == '4':
        strategy = MemecoinStrategy()
        strategy_name = "Memecoin Strategy"
    else:
        print("Invalid choice")
        return
    
    # Backtesting parameters
    initial_balance = float(input("\nInitial balance in BTC (default: 1.0): ").strip() or "1.0")
    stake_amount = float(input("Stake amount per trade (default: 0.1): ").strip() or "0.1")
    
    print(f"\n{'='*60}")
    print(f"Fetching {limit} candles for {trading_pair} ({timeframe})...")
    print(f"Strategy: {strategy_name}")
    print(f"{'='*60}\n")
    
    # Fetch historical data (using dummy credentials for public data)
    client = OKXClient("", "", "", use_testnet=False)
    
    try:
        response = client.get_candles(trading_pair, bar=timeframe, limit=limit)
        
        if response['code'] != '0':
            print(f"Error fetching data: {response['msg']}")
            return
        
        candles = response['data']
        print(f"✓ Fetched {len(candles)} candles")
        
        # Run backtest
        print("\nRunning backtest...")
        backtester = Backtester(strategy, initial_balance=initial_balance, stake_amount=stake_amount)
        report = backtester.run(candles)
        
        # Print report
        backtester.print_report(report)
        
        # Show individual trades
        show_trades = input("Show individual trades? (y/n): ").strip().lower()
        if show_trades == 'y' and report['trades']:
            print("\n" + "="*60)
            print("INDIVIDUAL TRADES")
            print("="*60)
            for i, trade in enumerate(report['trades'], 1):
                from datetime import datetime
                entry_time = datetime.fromtimestamp(trade['entry_time']/1000).strftime('%Y-%m-%d %H:%M')
                exit_time = datetime.fromtimestamp(trade['exit_time']/1000).strftime('%Y-%m-%d %H:%M')
                duration_days = trade['duration'] / (1000 * 60 * 60 * 24)
                
                print(f"\nTrade #{i}:")
                print(f"  Entry:    {entry_time} @ ${trade['entry_price']:.4f}")
                print(f"  Exit:     {exit_time} @ ${trade['exit_price']:.4f}")
                print(f"  Duration: {duration_days:.2f} days")
                print(f"  Profit:   {trade['profit']:.8f} BTC ({trade['profit_percent']:+.2f}%)")
        
        # Compare to buy and hold
        print("\n" + "="*60)
        print("COMPARISON")
        print("="*60)
        print(f"Strategy Profit:     {report['total_profit_percent']:+.2f}%")
        print(f"Buy & Hold:          {report['market_change']:+.2f}%")
        
        if report['total_profit_percent'] > report['market_change']:
            print(f"✓ Strategy outperformed buy & hold by {report['total_profit_percent'] - report['market_change']:.2f}%")
        else:
            print(f"✗ Strategy underperformed buy & hold by {report['market_change'] - report['total_profit_percent']:.2f}%")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nBacktest cancelled by user")
        sys.exit(0)
