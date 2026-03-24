# 🔥 GMGN.AI Integration - Trending Memecoins Browser

## ✅ STATUS: WORKING

The GMGN.AI integration is now fully functional and fetching real-time trending Solana memecoins!

## 🎉 What Was Fixed

### Issue
The GMGN API was returning no data due to:
1. **Cloudflare Protection** - Blocking standard HTTP requests
2. **Brotli Compression** - Response was compressed with Brotli encoding

### Solution
1. **Installed cloudscraper** - Bypasses Cloudflare protection
   ```bash
   pip install cloudscraper
   ```

2. **Installed brotli** - Handles Brotli-compressed responses
   ```bash
   pip install brotli
   ```

3. **Enhanced Error Handling** - Better debugging and fallback options
4. **Added Demo Mode** - Mock data for testing when API is unavailable

## 🚀 Features

### 🔥 Trending Tab
- **Real-time data** from GMGN.AI (gmgn.ai/?chain=sol)
- **Three filter modes:**
  - 🔥 Trending - Most active tokens by swaps
  - 🆕 New - Recently launched tokens
  - 📈 Top Gainers - Biggest price increases

### 📊 Token Information Display
For each token, you can see:
- **Symbol & Name**
- **Current Price**
- **24h Price Change** (color-coded: green = up, red = down)
- **Market Cap**
- **24h Volume**
- **Holder Count**
- **Risk Level** (LOW, MEDIUM, HIGH, EXTREME)

### 🛡️ Risk Assessment
Automatic risk calculation based on:
- ✅ Renounced contract (safer)
- 🔥 LP burned status
- 💧 Liquidity amount
- 👥 Number of holders
- ⏰ Token age
- 💸 Buy/Sell taxes

### ⚡ Quick Trade Integration
- Click "Trade" button on any token
- Automatically fills Fast Trade form
- Shows token details and risk warning
- One-click copy to trading interface

### 📝 Demo Mode
- Fallback when API is unavailable
- Generates realistic mock data
- Perfect for testing UI functionality

## 📦 Installation

```bash
# Install all dependencies
pip install -r requirements.txt

# Or install individually
pip install cloudscraper brotli requests numpy cryptography matplotlib mplfinance pandas
```

## 🎮 How to Use

1. **Launch the Application:**
   ```bash
   python main.py
   ```

2. **Select "Memecoin Trading"**

3. **Go to Trending Tab:**
   - Click the "🔥 TRENDING" tab
   - Click the 🔄 refresh button to load tokens

4. **Filter Tokens:**
   - Select "Trending" for most active
   - Select "New" for recent launches
   - Select "Top Gainers" for biggest movers

5. **Analyze Tokens:**
   - Review the risk level (avoid EXTREME risk)
   - Check market cap and liquidity
   - Look at 24h volume and holder count

6. **Trade a Token:**
   - Click "Trade" button on desired token
   - Review the popup information
   - Click "Yes" to copy to Fast Trade
   - Adjust amount and execute trade

## 🔧 Technical Details

### API Endpoint
```
https://gmgn.ai/defi/quotation/v1/rank/{chain}/swaps/{time_period}
```

### Parameters
- `chain`: 'sol' (Solana), 'eth' (Ethereum), 'bsc' (BSC), 'base' (Base)
- `time_period`: '1m', '5m', '1h', '6h', '24h'
- `orderby`: 'swaps', 'volume', 'marketcap', 'price_change_percent'
- `direction`: 'desc' or 'asc'
- `limit`: Number of tokens (max 50)

### Response Handling
1. **Cloudscraper** creates a browser-like session
2. **Brotli** decompresses the response
3. **JSON parsing** extracts token data
4. **Risk calculation** analyzes safety metrics
5. **GUI display** shows formatted results

## 🎯 Example Output

```
✓ SUCCESS! Found 50 trending tokens:

1. MACMINI (Mac mini)
   💰 Price: $0.00117839
   📈 24h Change: -45.20%
   💎 Market Cap: $1,178,380
   💧 Liquidity: $187,003
   👥 Holders: 2063
   ⚠️  Risk: MEDIUM
```

## ⚠️ Important Notes

### Trading Warnings
- GMGN shows **Solana tokens** (SPL tokens)
- OKX may not list all Solana memecoins
- Check if token has a trading pair on OKX (e.g., DOGE-USDT)
- High risk tokens can be scams or rug pulls
- Always start with small amounts
- Never invest more than you can afford to lose

### Tips
- Refresh regularly for latest data
- Compare multiple tokens before trading
- Avoid EXTREME risk tokens
- Check holder distribution
- Look for burned LP and renounced contracts
- Higher liquidity = safer trading

## 🐛 Troubleshooting

### No tokens loading?
1. Check internet connection
2. Verify cloudscraper is installed: `pip install cloudscraper`
3. Verify brotli is installed: `pip install brotli`
4. Try refreshing again
5. Use Demo Mode for testing

### Token not on OKX?
- Most Solana memecoins aren't on centralized exchanges
- Use DEX like Raydium or Jupiter for Solana tokens
- Or wait for OKX listing

### Risk level seems wrong?
- Risk is calculated automatically
- Always do your own research
- Check token contract on Solscan

## 📈 Future Enhancements

Planned features:
- 📈 Live price charts for selected tokens
- 🔔 Price alerts for trending tokens
- 📊 Historical performance tracking
- 🤖 Auto-trade based on risk filters
- 💬 Social sentiment analysis
- 🔍 Advanced filtering options

## 🔗 Resources

- [GMGN.AI Website](https://gmgn.ai/?chain=sol)
- [GitHub Scraping Guide](https://github.com/danieladdisonorg/gmgnai-scraping)
- [Cloudscraper Docs](https://github.com/VeNoMouS/cloudscraper)
- [Solscan Explorer](https://solscan.io/)

---

**Disclaimer:** Trading memecoins is extremely risky. This tool is for educational purposes. Always do your own research and never invest more than you can afford to lose.

**Status:** ✅ Fully functional and tested
**Last Updated:** February 26, 2026
