"""
OKX DEX API Client for Solana memecoin trading
Enables direct on-chain trading of any Solana token via DEX aggregation
"""
import requests
import time
import json
import hmac
import hashlib
import base64
from datetime import datetime
from typing import Dict, List, Optional, Any


class OKXDEXClient:
    def __init__(self, api_key: str, secret_key: str, passphrase: str, project_id: str = None):
        """
        Initialize OKX DEX client for Solana trading
        
        Args:
            api_key: OKX API key
            secret_key: OKX secret key  
            passphrase: OKX API passphrase
            project_id: OKX project ID (optional)
        """
        self.api_key = api_key
        self.secret_key = secret_key
        self.passphrase = passphrase
        self.project_id = project_id
        
        # OKX DEX API endpoints
        self.base_url = "https://www.okx.com"
        self.dex_base_url = "https://www.okx.com/api/v5/dex"
        
        # Common Solana token addresses
        self.tokens = {
            'SOL': 'So11111111111111111111111111111111111111112',
            'USDC': 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v',
            'USDT': 'Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB',
            'RAY': '4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R',
            'BONK': 'DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263',
            'WIF': 'EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm'
        }
        
        self.headers = {
            'Content-Type': 'application/json',
            'OK-ACCESS-KEY': self.api_key,
            'OK-ACCESS-PASSPHRASE': self.passphrase,
        }
        
        if self.project_id:
            self.headers['OK-ACCESS-PROJECT'] = self.project_id
    
    def _sign_request(self, timestamp: str, method: str, request_path: str, body: str = '') -> str:
        """Create signature for OKX API request"""
        message = timestamp + method + request_path + body
        signature = hmac.new(
            self.secret_key.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).digest()
        return base64.b64encode(signature).decode('utf-8')
    
    def _make_request(self, method: str, endpoint: str, params: Dict = None, data: Dict = None) -> Dict:
        """Make authenticated request to OKX DEX API"""
        timestamp = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.%fZ')
        request_path = endpoint
        
        if params:
            query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
            request_path += f"?{query_string}"
        
        body = json.dumps(data) if data else ''
        signature = self._sign_request(timestamp, method, endpoint, body)
        
        headers = self.headers.copy()
        headers['OK-ACCESS-TIMESTAMP'] = timestamp
        headers['OK-ACCESS-SIGN'] = signature
        
        url = self.base_url + request_path
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, headers=headers, json=data, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"❌ OKX DEX API request failed: {e}")
            return {'code': '-1', 'msg': str(e), 'data': []}
    
    def get_supported_chains(self) -> List[Dict]:
        """Get list of supported blockchain networks"""
        endpoint = "/api/v5/dex/aggregator/supported/chain"
        return self._make_request('GET', endpoint)
    
    def get_tokens(self, chain_id: str = '501') -> List[Dict]:
        """
        Get supported tokens for a chain
        
        Args:
            chain_id: Chain ID (501 for Solana)
        """
        endpoint = "/api/v5/dex/aggregator/all-tokens"
        params = {'chainId': chain_id}
        return self._make_request('GET', endpoint, params=params)
    
    def get_quote(self, 
                  from_token: str, 
                  to_token: str, 
                  amount: str,
                  slippage: str = '0.5',
                  chain_id: str = '501') -> Dict:
        """
        Get swap quote for token pair
        
        Args:
            from_token: Source token address or symbol
            to_token: Destination token address or symbol  
            amount: Amount to swap (in token units)
            slippage: Slippage tolerance (0.1 = 0.1%)
            chain_id: Chain ID (501 for Solana)
        """
        # Convert symbols to addresses if needed
        from_address = self.tokens.get(from_token.upper(), from_token)
        to_address = self.tokens.get(to_token.upper(), to_token)
        
        endpoint = "/api/v5/dex/aggregator/quote"
        params = {
            'chainId': chain_id,
            'fromTokenAddress': from_address,
            'toTokenAddress': to_address,
            'amount': amount,
            'slippage': slippage
        }
        
        print(f"🔍 Getting quote: {amount} {from_token} → {to_token}")
        result = self._make_request('GET', endpoint, params=params)
        
        if result.get('code') == '0':
            data = result.get('data', [{}])[0]
            print(f"✓ Quote received:")
            print(f"  From: {data.get('fromTokenAmount', 'N/A')} {from_token}")
            print(f"  To: {data.get('toTokenAmount', 'N/A')} {to_token}")
            print(f"  Price Impact: {data.get('priceImpactPercentage', 'N/A')}%")
            print(f"  Gas Fee: {data.get('estimateGasFee', 'N/A')}")
        else:
            print(f"❌ Quote failed: {result.get('msg', 'Unknown error')}")
        
        return result
    
    def swap_tokens(self,
                   from_token: str,
                   to_token: str, 
                   amount: str,
                   user_wallet_address: str,
                   slippage: str = '0.5',
                   chain_id: str = '501') -> Dict:
        """
        Execute token swap
        
        Args:
            from_token: Source token address or symbol
            to_token: Destination token address or symbol
            amount: Amount to swap
            user_wallet_address: User's Solana wallet address
            slippage: Slippage tolerance
            chain_id: Chain ID (501 for Solana)
        """
        # Convert symbols to addresses if needed
        from_address = self.tokens.get(from_token.upper(), from_token)
        to_address = self.tokens.get(to_token.upper(), to_token)
        
        endpoint = "/api/v5/dex/aggregator/swap"
        data = {
            'chainId': chain_id,
            'fromTokenAddress': from_address,
            'toTokenAddress': to_address,
            'amount': amount,
            'slippage': slippage,
            'userWalletAddress': user_wallet_address
        }
        
        print(f"⚡ Executing swap: {amount} {from_token} → {to_token}")
        result = self._make_request('POST', endpoint, data=data)
        
        if result.get('code') == '0':
            tx_data = result.get('data', [{}])[0]
            print(f"✓ Swap transaction prepared")
            print(f"  Transaction: {tx_data.get('tx', {}).get('data', 'N/A')[:50]}...")
            print(f"  Gas Limit: {tx_data.get('tx', {}).get('gasLimit', 'N/A')}")
        else:
            print(f"❌ Swap failed: {result.get('msg', 'Unknown error')}")
        
        return result
    
    def get_token_price(self, token_address: str, chain_id: str = '501') -> Dict:
        """Get current token price"""
        endpoint = "/api/v5/dex/aggregator/token-price"
        params = {
            'chainId': chain_id,
            'tokenAddress': token_address
        }
        return self._make_request('GET', endpoint, params=params)
    
    def get_liquidity_sources(self, chain_id: str = '501') -> Dict:
        """Get available DEX liquidity sources"""
        endpoint = "/api/v5/dex/aggregator/liquidity-sources"
        params = {'chainId': chain_id}
        return self._make_request('GET', endpoint, params=params)
    
    def resolve_token_address(self, symbol_or_address: str) -> str:
        """Resolve token symbol to address"""
        if symbol_or_address.upper() in self.tokens:
            return self.tokens[symbol_or_address.upper()]
        return symbol_or_address
    
    def format_amount(self, amount: float, decimals: int = 9) -> str:
        """Format amount for API (convert to smallest unit)"""
        return str(int(amount * (10 ** decimals)))
    
    def parse_amount(self, amount_str: str, decimals: int = 9) -> float:
        """Parse amount from API response (convert from smallest unit)"""
        return float(amount_str) / (10 ** decimals)
    
    def get_trending_tokens(self, limit: int = 50) -> List[Dict]:
        """
        Get trending tokens from OKX Wallet data
        This would integrate with OKX Wallet's trending data
        """
        # Note: This endpoint might not exist yet in public API
        # For now, we'll return a placeholder structure
        endpoint = "/api/v5/dex/aggregator/trending-tokens"
        params = {
            'chainId': '501',  # Solana
            'limit': limit
        }
        
        result = self._make_request('GET', endpoint, params=params)
        
        # If endpoint doesn't exist, return empty list
        if result.get('code') != '0':
            print("⚠️  Trending tokens endpoint not available, using fallback")
            return []
        
        return result.get('data', [])
    
    def get_token_info(self, token_address: str, chain_id: str = '501') -> Dict:
        """Get detailed token information"""
        endpoint = "/api/v5/dex/aggregator/token-info"
        params = {
            'chainId': chain_id,
            'tokenAddress': token_address
        }
        return self._make_request('GET', endpoint, params=params)


# Test function
if __name__ == "__main__":
    # Demo credentials (replace with real ones)
    client = OKXDEXClient(
        api_key="demo_key",
        secret_key="demo_secret", 
        passphrase="demo_passphrase"
    )
    
    print("=" * 60)
    print("🔥 OKX DEX Client for Solana Memecoin Trading")
    print("=" * 60)
    
    # Test getting supported chains
    print("\n📡 Testing supported chains...")
    chains = client.get_supported_chains()
    if chains.get('code') == '0':
        print("✓ Supported chains loaded")
        for chain in chains.get('data', [])[:3]:
            print(f"  - {chain.get('chainName', 'Unknown')} (ID: {chain.get('chainId', 'N/A')})")
    else:
        print(f"❌ Failed to load chains: {chains.get('msg', 'Unknown error')}")
    
    # Test getting quote (will fail without real credentials)
    print("\n💰 Testing quote (SOL → USDC)...")
    quote = client.get_quote('SOL', 'USDC', '1000000000')  # 1 SOL
    
    print("\n" + "=" * 60)
    print("Note: Replace demo credentials with real OKX API keys to test fully")