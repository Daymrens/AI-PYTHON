# OKX Trading Bot

A Python trading bot for OKX exchange with desktop GUI, secure credential management, multiple trading strategies, and backtesting capabilities.

## Features

- 🖥️ Desktop GUI application with mode selection
- 📊 Multiple Trading Strategies:
  - RSI Strategy (Conservative)
  - Moving Average Crossover (from [LearnDataSci tutorial](https://www.learndatasci.com/tutorials/algo-trading-crypto-bot-python-strategy-backtesting/))
  - Bollinger Bands
  - Memecoin Strategy (Aggressive)
- 🔥 **NEW: Trending Memecoins Browser** - Discover hot Solana tokens from GMGN.AI
  - ✅ **WORKING** - Successfully fetching real-time data
  - Real-time trending tokens with live prices
  - New token launches
  - Top gainers by 24h change
  - Risk assessment (LOW/MEDIUM/HIGH/EXTREME)
  - One-click trade integration
  - Demo mode for testing when API unavailable
  - See [GMGN_INTEGRATION.md](GMGN_INTEGRATION.md) for details
- 🔬 Backtesting Engine - Test strategies on historical data before live trading
- 🔒 Secure encrypted credential storage
- 📈 Real-time candlestick charts with indicators
- 🧪 Testnet and live trading support
- 📝 Live trading logs
- ⚙️ Easy configuration management

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

   Required packages:
   - `cloudscraper` - Bypass Cloudflare protection for GMGN.AI
   - `brotli` - Handle Brotli-compressed API responses
   - `requests`, `numpy`, `pandas` - Core functionality
   - `cryptography` - Secure credential storage
   - `matplotlib`, `mplfinance` - Chart visualization

2. Run the app:
```bash
python main.py
```

   Or use the launcher:
   - Windows: Double-click `run.bat`
   - Mac/Linux: `./run.sh`

## Usage

### Backtesting (Test Before Trading!)

Before risking real money, backtest your strategy:

```bash
python backtest_runner.py
```

This will:
1. Let you choose a trading pair and timeframe
2. Select a strategy to test
3. Fetch historical data from OKX
4. Simulate trades and show performance report
5. Compare strategy vs buy-and-hold

Example backtest output:
```
============================================================
BACKTESTING REPORT
============================================================
Total Trades:        12
Winning Trades:      7
Losing Trades:       5
Win Rate:            58.33%

Starting Balance:    1.00000000 BTC
Final Balance:       1.08500000 BTC
Total Profit:        0.08500000 BTC
Total Profit %:      8.50%

Strategy Profit:     +8.50%
Buy & Hold:          +5.20%
✓ Strategy outperformed buy & hold by 3.30%
============================================================
```

### Live Trading

1. Select your trading mode (Crypto or Memecoin)
2. Enter your OKX API credentials
3. Configure trading pair and amount
4. Click "Start Bot"
5. Monitor the live chart and logs

## Trading Strategies

### 1. RSI Strategy (Conservative)
- Buy when RSI < 30 (oversold)
- Sell when RSI > 70 (overbought)
- Best for: Stable cryptocurrencies

### 2. Moving Average Crossover
Based on the [LearnDataSci freqtrade tutorial](https://www.learndatasci.com/tutorials/algo-trading-crypto-bot-python-strategy-backtesting/)
- Buy when fast MA crosses above slow MA
- Sell when fast MA crosses below slow MA
- Customizable periods (default: 5/50)
- Best for: Trending markets

### 3. Bollinger Bands
- Buy when price touches lower band
- Sell when price touches upper band
- Best for: Range-bound markets

### 4. Memecoin Strategy (Aggressive)
Inspired by the [ISAC memecoin trading bot](https://medium.com/coinmonks/i-built-a-bot-that-trades-memecoins-6d8d39bac56c)
- **Entry Types:**
  - Aggressive: Volume spike + strong momentum (>5%) + high velocity
  - Moderate: Volume spike + positive momentum (>3%)
  - Conservative: Strong momentum (>7%)
  - Dip Buy: RSI oversold + volume spike
- **Exit Strategy:**
  - Max profit: 10% (sell immediately)
  - Quick profit: 3% (take early gains)
  - Stop loss: -5% (cut losses fast)
  - Time exit: 4-8 minutes (don't hold bags)
  - Overbought: RSI > 80
- **Hold Duration:** 4-8 minutes depending on entry type
- **Best for:** High-volatility memecoins (DOGE, SHIB, PEPE)
- **Philosophy:** Quick flips, small consistent gains, never become a bag holder

## Backtesting Best Practices

1. **Test multiple timeframes**: 1H, 4H, 1D
2. **Test different market conditions**: Bull markets, bear markets, sideways
3. **Compare to buy-and-hold**: Your strategy should outperform
4. **Check win rate**: Aim for >50%
5. **Analyze drawdown**: Maximum continuous loss
6. **Start with testnet**: Even after backtesting

## Security

- Credentials are encrypted using Fernet (symmetric encryption)
- API secrets are hidden during input
- Encryption key stored in `.key` file
- Both files are gitignored

## Warning

⚠️ Trading cryptocurrencies carries significant risk
- **Always backtest first** before live trading
- Start with testnet or small amounts
- Past performance doesn't guarantee future results
- Memecoin trading is especially risky
- Never share your API credentials
- Use stop losses and risk management

## Attribution

This project integrates strategies and concepts from multiple sources:

1. **Moving Average Crossover Strategy** - Adapted from the excellent [LearnDataSci tutorial on algorithmic crypto trading with freqtrade](https://www.learndatasci.com/tutorials/algo-trading-crypto-bot-python-strategy-backtesting/). The tutorial's approach to backtesting and strategy development has been rephrased and integrated for compliance with licensing restrictions.

2. **Advanced Memecoin Trading Strategy** - Inspired by the ["I Built a Bot that Trades Memecoins" article](https://medium.com/coinmonks/i-built-a-bot-that-trades-memecoins-6d8d39bac56c) which describes the ISAC bot's approach to memecoin trading. Key concepts include:
   - Quick entry/exit strategy (2-10 minute holds)
   - Volume spike detection for momentum trading
   - Market cap filtering ($100K-$30M range)
   - Multiple profit targets (3% quick, 10% max)
   - Aggressive stop losses to prevent bag holding
   
   Content was adapted and rephrased for compliance with licensing restrictions.

## Strategy

RSI (Relative Strength Index) indicator:
- Buys when RSI < 30 (oversold)
- Sells when RSI > 70 (overbought)
- Adjustable parameters in `config.py`

## Security

- Credentials are encrypted using Fernet (symmetric encryption)
- API secrets are hidden during input
- Encryption key stored in `.key` file
- Both files are gitignored

## Warning

- Start with testnet or small amounts
- This is a basic strategy for educational purposes
- Always test thoroughly before live trading
- Never share your API credentials or encryption key
- Trading cryptocurrencies carries significant risk
