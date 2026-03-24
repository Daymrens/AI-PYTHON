# Troubleshooting Guide

## GMGN.AI Integration Issues

### Problem: No tokens loading from GMGN.AI

**Symptoms:**
- Trending tab shows "Unable to fetch live data"
- Console shows "403 Forbidden" or "Cloudflare blocking"
- No tokens appear after clicking refresh

**Solution:**
1. Install cloudscraper to bypass Cloudflare:
   ```bash
   pip install cloudscraper
   ```

2. Install brotli for response decompression:
   ```bash
   pip install brotli
   ```

3. Restart the application

**Why this happens:**
- GMGN.AI uses Cloudflare protection to prevent scraping
- Responses are compressed with Brotli encoding
- Standard HTTP requests are blocked

### Problem: "JSON decode error" or garbled response

**Symptoms:**
- Status code 200 but no data
- Console shows binary/garbled text
- Error: "Expecting value: line 1 column 1"

**Solution:**
Install brotli package:
```bash
pip install brotli
```

**Why this happens:**
- GMGN.AI compresses responses with Brotli
- Without brotli package, Python can't decompress the response

### Problem: Rate limiting / 429 errors

**Symptoms:**
- "429 Too Many Requests" error
- Tokens load sometimes but not always

**Solution:**
- Wait 30-60 seconds between refreshes
- Use Demo Mode for testing
- The API has built-in delays to prevent rate limiting

### Problem: Tokens show but can't trade on OKX

**Symptoms:**
- Token appears in trending list
- "Trade" button copies to Fast Trade
- OKX shows "Invalid trading pair" error

**Solution:**
- Most Solana memecoins aren't listed on OKX
- Check if token has a trading pair (e.g., DOGE-USDT)
- Use Solana DEX (Raydium, Jupiter) for unlisted tokens
- Or wait for OKX to list the token

## Installation Issues

### Problem: pip install fails

**Symptoms:**
- "Could not find a version that satisfies the requirement"
- "No matching distribution found"

**Solution:**
1. Update pip:
   ```bash
   python -m pip install --upgrade pip
   ```

2. Install packages one by one:
   ```bash
   pip install cloudscraper
   pip install brotli
   pip install requests numpy pandas
   pip install cryptography
   pip install matplotlib mplfinance
   ```

### Problem: Import errors

**Symptoms:**
- "ModuleNotFoundError: No module named 'cloudscraper'"
- "ModuleNotFoundError: No module named 'brotli'"

**Solution:**
Make sure you're using the correct Python environment:
```bash
# Activate virtual environment (if using one)
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Mac/Linux

# Install in correct environment
pip install -r requirements.txt
```

## OKX API Issues

### Problem: Invalid API credentials

**Symptoms:**
- "Authentication failed" error
- "Invalid API key" message

**Solution:**
1. Verify credentials on OKX website
2. Check if API key has trading permissions
3. Ensure passphrase is correct
4. Try testnet first before live trading

### Problem: Insufficient balance

**Symptoms:**
- "Insufficient balance" error
- Orders fail to execute

**Solution:**
1. Check account balance on OKX
2. Reduce trade amount
3. Ensure you have enough for fees
4. Use testnet for testing

## GUI Issues

### Problem: Window doesn't open

**Symptoms:**
- Script runs but no window appears
- Console shows no errors

**Solution:**
1. Check if tkinter is installed:
   ```bash
   python -c "import tkinter"
   ```

2. Install tkinter if missing:
   - Windows: Included with Python
   - Mac: `brew install python-tk`
   - Linux: `sudo apt-get install python3-tk`

### Problem: Charts not displaying

**Symptoms:**
- Chart area is blank
- "No data available" message

**Solution:**
1. Verify matplotlib is installed:
   ```bash
   pip install matplotlib mplfinance
   ```

2. Check if trading pair is valid
3. Ensure bot is started and connected

## Demo Mode

If you can't get the live API working, use Demo Mode:

1. Click "🔥 TRENDING" tab
2. Click refresh button
3. When error appears, click "📝 Use Demo Data"
4. Test the UI with simulated tokens

Demo mode is perfect for:
- Testing the interface
- Learning how to use the app
- Developing without API access
- Demonstrating features

## Getting Help

If you're still having issues:

1. Check the console output for detailed error messages
2. Verify all dependencies are installed: `pip list`
3. Try running the test script: `python gmgn_api.py`
4. Check [GMGN_INTEGRATION.md](GMGN_INTEGRATION.md) for more details
5. Make sure you're using Python 3.8 or higher

## Common Error Messages

### "Cloudflare blocking detected"
→ Install cloudscraper: `pip install cloudscraper`

### "Not a gzipped file"
→ Install brotli: `pip install brotli`

### "No module named 'cloudscraper'"
→ Install in correct environment: `pip install cloudscraper`

### "Invalid trading pair"
→ Token not listed on OKX, use Solana DEX instead

### "Rate limited"
→ Wait 60 seconds and try again

### "Authentication failed"
→ Check API credentials and permissions

## Testing Checklist

Before reporting an issue, verify:

- [ ] Python 3.8+ installed
- [ ] All dependencies installed: `pip install -r requirements.txt`
- [ ] Virtual environment activated (if using one)
- [ ] Internet connection working
- [ ] Firewall not blocking connections
- [ ] API credentials valid (for OKX trading)
- [ ] Tried Demo Mode for GMGN features

## Success Indicators

You'll know it's working when:

✅ Console shows: "✓ Using cloudscraper to bypass Cloudflare"
✅ Console shows: "✓ Found X tokens"
✅ Trending tab displays token list
✅ Prices and data are visible
✅ Risk levels are calculated
✅ Trade button works

## Still Not Working?

Try the standalone test:
```bash
python gmgn_api.py
```

This will:
- Test the GMGN API connection
- Show detailed debug output
- Verify cloudscraper and brotli
- Display sample tokens
- Suggest fixes if issues found
