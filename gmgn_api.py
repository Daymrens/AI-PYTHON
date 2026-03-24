"""
GMGN.AI API Client for fetching trending and new Solana memecoins
Based on: https://github.com/danieladdisonorg/gmgnai-scraping
"""
import time
from datetime import datetime
import sys

# Safe print function for Windows console
def safe_print(msg):
    """Print with fallback for Unicode errors"""
    try:
        print(msg)
    except UnicodeEncodeError:
        # Fallback: remove emojis and special characters
        safe_msg = msg.encode('ascii', 'ignore').decode('ascii')
        print(safe_msg)

try:
    import cloudscraper
    CLOUDSCRAPER_AVAILABLE = True
except ImportError:
    import requests
    CLOUDSCRAPER_AVAILABLE = False
    safe_print("Warning: cloudscraper not installed. Install with: pip install cloudscraper")


class GMGNClient:
    def __init__(self):
        self.base_url = "https://gmgn.ai/defi/quotation/v1"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://gmgn.ai/',
            'Origin': 'https://gmgn.ai'
        }
        
        # Create scraper session
        if CLOUDSCRAPER_AVAILABLE:
            self.scraper = cloudscraper.create_scraper(
                browser={
                    'browser': 'chrome',
                    'platform': 'windows',
                    'mobile': False
                },
                delay=10  # Add delay to avoid rate limiting
            )
            # Update headers for scraper
            self.scraper.headers.update(self.headers)
            safe_print("Using cloudscraper to bypass Cloudflare")
        else:
            self.scraper = None
            safe_print("Warning: Using standard requests (may be blocked by Cloudflare)")
    
    def get_trending_tokens(self, chain='sol', time_period='24h', orderby='swaps', direction='desc', limit=50):
        """
        Get trending tokens from GMGN
        
        Args:
            chain: 'sol' for Solana, 'bsc' for BSC, 'eth' for Ethereum, 'base' for Base
            time_period: '1m', '5m', '1h', '6h', '24h'
            orderby: 'swaps', 'volume', 'marketcap', 'change1h', 'change5m', 'holder_count'
            direction: 'desc' or 'asc'
            limit: Number of tokens to return (max 50)
        
        Returns:
            List of token data
        """
        try:
            url = f"{self.base_url}/rank/{chain}/swaps/{time_period}"
            params = {
                'orderby': orderby,
                'direction': direction,
                'limit': limit
            }
            
            safe_print(f"\n🔍 Fetching from: {url}")
            safe_print(f"📊 Params: {params}")
            
            # Use cloudscraper if available, otherwise fallback to requests
            if self.scraper:
                response = self.scraper.get(url, params=params, timeout=30)
            else:
                import requests
                response = requests.get(url, headers=self.headers, params=params, timeout=30)
            
            safe_print(f"📡 Status code: {response.status_code}")
            safe_print(f"📦 Content-Type: {response.headers.get('Content-Type', 'unknown')}")
            safe_print(f"📏 Content-Length: {len(response.content)} bytes")
            
            if response.status_code == 200:
                try:
                    # Debug response encoding
                    safe_print(f"🔍 Content-Encoding: {response.headers.get('Content-Encoding', 'none')}")
                    safe_print(f"🔍 First 20 bytes (hex): {response.content[:20].hex()}")
                    
                    # Try to decode response
                    try:
                        data = response.json()
                    except Exception as json_err:
                        safe_print(f"⚠️  Direct JSON failed: {json_err}")
                        # Try manual decoding if automatic fails
                        import gzip
                        import json
                        try:
                            safe_print("🔄 Trying gzip decompression...")
                            content = gzip.decompress(response.content)
                            data = json.loads(content.decode('utf-8'))
                            safe_print("✓ Gzip decompression successful!")
                        except Exception as gzip_err:
                            safe_print(f"⚠️  Gzip failed: {gzip_err}")
                            # Try brotli
                            try:
                                import brotli
                                safe_print("🔄 Trying brotli decompression...")
                                content = brotli.decompress(response.content)
                                data = json.loads(content.decode('utf-8'))
                                safe_print("✓ Brotli decompression successful!")
                            except Exception as br_err:
                                safe_print(f"⚠️  Brotli failed: {br_err}")
                                raise ValueError("Could not decode response")
                    
                    safe_print(f"✓ Response code: {data.get('code')}")
                    
                    if data.get('code') == 0:
                        tokens = data.get('data', {}).get('rank', [])
                        safe_print(f"✓ Found {len(tokens)} tokens")
                        
                        if tokens:
                            # Show sample token for debugging
                            safe_print(f"📝 Sample token keys: {list(tokens[0].keys())[:10]}")
                        
                        return tokens[:limit]
                    else:
                        error_msg = data.get('msg', 'Unknown error')
                        safe_print(f"❌ API error: {error_msg}")
                        
                        # Try alternative endpoint
                        return self._try_alternative_endpoint(chain, time_period, limit)
                        
                except ValueError as e:
                    safe_print(f"❌ JSON decode error: {e}")
                    safe_print(f"Response preview: {response.text[:500]}")
                    return []
            
            elif response.status_code == 403:
                safe_print("❌ 403 Forbidden - Cloudflare blocking detected")
                if not CLOUDSCRAPER_AVAILABLE:
                    safe_print("💡 Install cloudscraper: pip install cloudscraper")
                return []
            
            elif response.status_code == 429:
                safe_print("❌ 429 Rate Limited - Too many requests")
                safe_print("💡 Wait a few seconds and try again")
                return []
            
            else:
                safe_print(f"❌ HTTP error: {response.status_code}")
                safe_print(f"Response preview: {response.text[:200]}")
                return []
            
        except Exception as e:
            safe_print(f"❌ Error fetching trending tokens: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _try_alternative_endpoint(self, chain, time_period, limit):
        """Try alternative API endpoint format"""
        try:
            safe_print("\n🔄 Trying alternative endpoint...")
            
            # Alternative endpoint without filters
            url = f"{self.base_url}/rank/{chain}/swaps/{time_period}"
            
            if self.scraper:
                response = self.scraper.get(url, headers=self.headers, timeout=30)
            else:
                import requests
                response = requests.get(url, headers=self.headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0:
                    tokens = data.get('data', {}).get('rank', [])
                    safe_print(f"✓ Alternative endpoint found {len(tokens)} tokens")
                    return tokens[:limit]
            
            return []
        except Exception as e:
            safe_print(f"❌ Alternative endpoint failed: {e}")
            return []
    
    def get_new_tokens(self, chain='sol', time_period='1h', limit=50):
        """
        Get newly created tokens
        
        Args:
            chain: 'sol' for Solana
            time_period: '1m', '5m', '1h', '6h', '24h'
            limit: Number of tokens to fetch
        
        Returns:
            List of new token data
        """
        try:
            url = f"{self.base_url}/rank/{chain}/swaps/{time_period}"
            params = {
                'orderby': 'open_timestamp',
                'direction': 'desc',
                'limit': limit
            }
            
            safe_print(f"\n🔍 Fetching new tokens from: {url}")
            
            if self.scraper:
                response = self.scraper.get(url, headers=self.headers, params=params, timeout=30)
            else:
                import requests
                response = requests.get(url, headers=self.headers, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0:
                    tokens = data.get('data', {}).get('rank', [])
                    safe_print(f"✓ Found {len(tokens)} new tokens")
                    return tokens[:limit]
            
            return []
        except Exception as e:
            safe_print(f"❌ Error fetching new tokens: {e}")
            return []
    
    def format_token_data(self, token):
        """Format token data for display"""
        try:
            return {
                'address': token.get('address', ''),
                'symbol': token.get('symbol', 'N/A'),
                'name': token.get('name', token.get('symbol', 'N/A')),
                'price': float(token.get('price', 0)),
                'price_change_1h': float(token.get('price_change_percent1h', 0)),
                'price_change_24h': float(token.get('price_change_percent', 0)),
                'volume_1h': float(token.get('volume', 0)) / 24,  # Approximate
                'volume_24h': float(token.get('volume', 0)),
                'market_cap': float(token.get('market_cap', 0)),
                'liquidity': float(token.get('liquidity', 0)),
                'holders': int(token.get('holder_count', 0)),
                'swaps_1h': int(token.get('swaps', 0)) / 24,  # Approximate
                'swaps_24h': int(token.get('swaps', 0)),
                'created_at': token.get('open_timestamp', 0),
                'is_renounced': bool(token.get('renounced', 0)),
                'lp_burned': self.check_lp_burned(token.get('lockInfo', {})),
                'logo': token.get('logo', ''),
                'is_honeypot': bool(token.get('is_honeypot', 0)),
                'buy_tax': float(token.get('buy_tax', 0)),
                'sell_tax': float(token.get('sell_tax', 0)),
                'risk_level': self.calculate_risk_level(token)
            }
        except Exception as e:
            safe_print(f"Error formatting token: {e}")
            return None
    
    def check_lp_burned(self, lock_info):
        """Check if LP is burned"""
        try:
            if not lock_info:
                return False
            lock_details = lock_info.get('lockDetail', [])
            for detail in lock_details:
                if detail.get('isBlackHole', False):
                    return True
            return False
        except Exception:
            return False
    
    def calculate_risk_level(self, token):
        """
        Calculate risk level based on token metrics
        Returns: 'LOW', 'MEDIUM', 'HIGH', 'EXTREME'
        """
        risk_score = 0
        
        # Check if honeypot
        if token.get('is_honeypot', 0) == 1:
            return 'EXTREME'
        
        # Check if renounced (safer)
        if not token.get('renounced', 0):
            risk_score += 2
        
        # Check LP burned
        lock_info = token.get('lockInfo', {})
        if not self.check_lp_burned(lock_info):
            risk_score += 2
        
        # Check liquidity
        liquidity = float(token.get('liquidity', 0))
        if liquidity < 5000:
            risk_score += 3
        elif liquidity < 20000:
            risk_score += 1
        
        # Check holder count
        holders = int(token.get('holder_count', 0))
        if holders < 50:
            risk_score += 2
        elif holders < 200:
            risk_score += 1
        
        # Check age
        created_at = token.get('open_timestamp', 0)
        if created_at > 0:
            age_hours = (time.time() - created_at) / 3600
            if age_hours < 1:
                risk_score += 2
            elif age_hours < 24:
                risk_score += 1
        
        # Check taxes
        buy_tax = float(token.get('buy_tax', 0))
        sell_tax = float(token.get('sell_tax', 0))
        if buy_tax > 5 or sell_tax > 5:
            risk_score += 2
        
        # Determine risk level
        if risk_score >= 8:
            return 'EXTREME'
        elif risk_score >= 5:
            return 'HIGH'
        elif risk_score >= 3:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def get_demo_tokens(self, count=20):
        """
        Get demo/mock tokens for testing when API is unavailable
        """
        import random
        
        demo_tokens = []
        symbols = ['PEPE', 'DOGE', 'SHIB', 'FLOKI', 'BONK', 'WIF', 'MYRO', 'SAMO', 
                  'COPE', 'FOXY', 'CHEEMS', 'HOGE', 'ELON', 'AKITA', 'KISHU']
        
        for i in range(count):
            symbol = random.choice(symbols) + str(random.randint(1, 999))
            price = random.uniform(0.000001, 0.1)
            change = random.uniform(-50, 200)
            mcap = random.uniform(10000, 10000000)
            
            token = {
                'address': f"{''.join(random.choices('123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz', k=44))}",
                'symbol': symbol,
                'name': f"{symbol} Token",
                'price': price,
                'price_change_percent1h': random.uniform(-20, 50),
                'price_change_percent': change,
                'volume': mcap * random.uniform(0.1, 2),
                'market_cap': mcap,
                'liquidity': mcap * random.uniform(0.05, 0.3),
                'holder_count': random.randint(10, 5000),
                'swaps': random.randint(100, 10000),
                'open_timestamp': time.time() - random.uniform(3600, 86400 * 7),
                'renounced': random.choice([0, 1]),
                'lockInfo': {},
                'is_honeypot': 0,
                'buy_tax': random.uniform(0, 10),
                'sell_tax': random.uniform(0, 10)
            }
            
            demo_tokens.append(token)
        
        safe_print(f"📝 Generated {count} demo tokens for testing")
        return demo_tokens


# Test function
if __name__ == "__main__":
    client = GMGNClient()
    
    safe_print("=" * 60)
    safe_print("🔥 GMGN.AI Trending Memecoins Fetcher")
    safe_print("=" * 60)
    safe_print(f"URL: https://gmgn.ai/?chain=sol")
    safe_print(f"Cloudscraper: {'✓ Available' if CLOUDSCRAPER_AVAILABLE else '✗ Not installed'}")
    safe_print("=" * 60)
    
    safe_print("\n📡 Fetching trending Solana memecoins...")
    trending = client.get_trending_tokens(chain='sol', time_period='24h', limit=10)
    
    if trending:
        safe_print(f"\n✓ SUCCESS! Found {len(trending)} trending tokens:\n")
        for i, token in enumerate(trending[:5], 1):
            formatted = client.format_token_data(token)
            if formatted:
                safe_print(f"{i}. {formatted['symbol']} ({formatted['name']})")
                safe_print(f"   💰 Price: ${formatted['price']:.8f}")
                safe_print(f"   📈 24h Change: {formatted['price_change_24h']:+.2f}%")
                safe_print(f"   💎 Market Cap: ${formatted['market_cap']:,.0f}")
                safe_print(f"   💧 Liquidity: ${formatted['liquidity']:,.0f}")
                safe_print(f"   👥 Holders: {formatted['holders']}")
                safe_print(f"   ⚠️  Risk: {formatted['risk_level']}")
                safe_print(f"   ✅ Renounced: {'Yes' if formatted['is_renounced'] else 'No'}")
                safe_print(f"   🔥 LP Burned: {'Yes' if formatted['lp_burned'] else 'No'}")
                safe_print("")
    else:
        safe_print("\n❌ FAILED - No trending tokens found")
        safe_print("\n🔧 Troubleshooting:")
        safe_print("  1. Check internet connection")
        safe_print("  2. Install cloudscraper: pip install cloudscraper")
        safe_print("  3. GMGN.AI might be blocking requests")
        safe_print("  4. Try using demo data for testing")
        
        safe_print("\n📝 Testing with demo data...")
        demo_tokens = client.get_demo_tokens(5)
        for i, token in enumerate(demo_tokens, 1):
            formatted = client.format_token_data(token)
            if formatted:
                safe_print(f"\n{i}. {formatted['symbol']} (DEMO)")
                safe_print(f"   💰 Price: ${formatted['price']:.8f}")
                safe_print(f"   📈 24h Change: {formatted['price_change_24h']:+.2f}%")
                safe_print(f"   ⚠️  Risk: {formatted['risk_level']}")
    
    safe_print("\n" + "=" * 60)

