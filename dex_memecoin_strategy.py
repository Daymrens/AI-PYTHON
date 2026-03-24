"""
DEX Memecoin Trading Strategy
Advanced strategy for trading Solana memecoins on DEX using OKX aggregation
"""
import time
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from okx_dex_client import OKXDEXClient


class DEXMemecoinStrategy:
    def __init__(self, dex_client: OKXDEXClient, wallet_address: str):
        """
        Initialize DEX memecoin strategy
        
        Args:
            dex_client: OKX DEX client instance
            wallet_address: Solana wallet address for trading
        """
        self.dex_client = dex_client
        self.wallet_address = wallet_address
        
        # Strategy parameters
        self.config = {
            # Entry conditions
            'min_liquidity': 50000,      # Minimum $50K liquidity
            'max_liquidity': 5000000,    # Maximum $5M liquidity (avoid whales)
            'min_holders': 100,          # Minimum holder count
            'max_market_cap': 50000000,  # Maximum $50M market cap
            'min_volume_24h': 10000,     # Minimum $10K daily volume
            
            # Risk management
            'max_position_size': 0.1,    # Max 10% of portfolio per trade
            'max_slippage': 2.0,         # Max 2% slippage
            'stop_loss': -0.05,          # -5% stop loss
            'take_profit_quick': 0.03,   # 3% quick profit
            'take_profit_max': 0.10,     # 10% maximum profit
            
            # Timing
            'max_hold_time': 480,        # 8 minutes max hold
            'min_hold_time': 60,         # 1 minute min hold
            'entry_timeout': 30,         # 30 seconds to enter
            
            # Volume analysis
            'volume_spike_threshold': 2.0,  # 2x average volume
            'price_velocity_threshold': 0.05,  # 5% price change in 1 minute
            
            # DEX specific
            'preferred_dexes': ['Raydium', 'Orca', 'Jupiter'],
            'gas_buffer': 1.2,           # 20% gas buffer
        }
        
        # Trading state
        self.active_positions = {}
        self.position_history = []
        self.last_analysis = {}
        
        # Performance tracking
        self.stats = {
            'total_trades': 0,
            'winning_trades': 0,
            'total_pnl': 0.0,
            'max_drawdown': 0.0,
            'avg_hold_time': 0.0
        }
    
    def analyze_token(self, token_data: Dict) -> Dict:
        """
        Analyze token for trading opportunity
        
        Args:
            token_data: Token information from GMGN or OKX
            
        Returns:
            Analysis result with entry signal and confidence
        """
        analysis = {
            'token_address': token_data.get('address', ''),
            'symbol': token_data.get('symbol', 'UNKNOWN'),
            'timestamp': time.time(),
            'entry_signal': 'NONE',
            'confidence': 0.0,
            'risk_level': 'HIGH',
            'reasons': []
        }
        
        try:
            # Basic validation
            if not self._validate_basic_requirements(token_data, analysis):
                return analysis
            
            # Liquidity analysis
            liquidity_score = self._analyze_liquidity(token_data, analysis)
            
            # Volume analysis  
            volume_score = self._analyze_volume(token_data, analysis)
            
            # Price momentum analysis
            momentum_score = self._analyze_momentum(token_data, analysis)
            
            # Holder analysis
            holder_score = self._analyze_holders(token_data, analysis)
            
            # Risk assessment
            risk_score = self._assess_risk(token_data, analysis)
            
            # Calculate overall confidence
            confidence = (liquidity_score + volume_score + momentum_score + holder_score) / 4
            confidence *= (1 - risk_score)  # Reduce confidence by risk
            
            analysis['confidence'] = max(0, min(1, confidence))
            
            # Determine entry signal
            if confidence >= 0.8:
                analysis['entry_signal'] = 'STRONG_BUY'
            elif confidence >= 0.6:
                analysis['entry_signal'] = 'BUY'
            elif confidence >= 0.4:
                analysis['entry_signal'] = 'WEAK_BUY'
            else:
                analysis['entry_signal'] = 'HOLD'
            
            # Risk level
            if risk_score < 0.3:
                analysis['risk_level'] = 'LOW'
            elif risk_score < 0.6:
                analysis['risk_level'] = 'MEDIUM'
            else:
                analysis['risk_level'] = 'HIGH'
            
        except Exception as e:
            analysis['reasons'].append(f"Analysis error: {str(e)}")
            print(f"❌ Token analysis failed: {e}")
        
        return analysis
    
    def _validate_basic_requirements(self, token_data: Dict, analysis: Dict) -> bool:
        """Validate basic token requirements"""
        # Check market cap
        market_cap = token_data.get('market_cap', 0)
        if market_cap > self.config['max_market_cap']:
            analysis['reasons'].append(f"Market cap too high: ${market_cap:,.0f}")
            return False
        
        # Check if token address exists
        if not token_data.get('address'):
            analysis['reasons'].append("Missing token address")
            return False
        
        # Check for honeypot
        if token_data.get('is_honeypot', False):
            analysis['reasons'].append("Token is honeypot")
            return False
        
        return True
    
    def _analyze_liquidity(self, token_data: Dict, analysis: Dict) -> float:
        """Analyze token liquidity"""
        liquidity = token_data.get('liquidity', 0)
        
        if liquidity < self.config['min_liquidity']:
            analysis['reasons'].append(f"Low liquidity: ${liquidity:,.0f}")
            return 0.0
        elif liquidity > self.config['max_liquidity']:
            analysis['reasons'].append(f"Liquidity too high: ${liquidity:,.0f}")
            return 0.3
        else:
            # Score based on liquidity range
            optimal_liquidity = 500000  # $500K optimal
            score = min(1.0, liquidity / optimal_liquidity)
            analysis['reasons'].append(f"Good liquidity: ${liquidity:,.0f}")
            return score
    
    def _analyze_volume(self, token_data: Dict, analysis: Dict) -> float:
        """Analyze trading volume"""
        volume_24h = token_data.get('volume_24h', 0)
        volume_1h = token_data.get('volume_1h', volume_24h / 24)
        
        if volume_24h < self.config['min_volume_24h']:
            analysis['reasons'].append(f"Low volume: ${volume_24h:,.0f}")
            return 0.0
        
        # Check for volume spike
        avg_hourly_volume = volume_24h / 24
        if volume_1h > avg_hourly_volume * self.config['volume_spike_threshold']:
            analysis['reasons'].append(f"Volume spike detected: {volume_1h/avg_hourly_volume:.1f}x")
            return 0.9
        
        # Regular volume scoring
        score = min(1.0, volume_24h / 100000)  # $100K = 1.0 score
        analysis['reasons'].append(f"Volume: ${volume_24h:,.0f}")
        return score
    
    def _analyze_momentum(self, token_data: Dict, analysis: Dict) -> float:
        """Analyze price momentum"""
        change_1h = token_data.get('price_change_1h', 0) / 100
        change_24h = token_data.get('price_change_24h', 0) / 100
        
        # Strong positive momentum
        if change_1h > 0.05 and change_24h > 0.1:
            analysis['reasons'].append(f"Strong momentum: +{change_1h*100:.1f}% (1h), +{change_24h*100:.1f}% (24h)")
            return 0.9
        
        # Moderate positive momentum
        elif change_1h > 0.02 and change_24h > 0.05:
            analysis['reasons'].append(f"Good momentum: +{change_1h*100:.1f}% (1h), +{change_24h*100:.1f}% (24h)")
            return 0.7
        
        # Dip buying opportunity
        elif change_1h < -0.02 and change_24h > 0.05:
            analysis['reasons'].append(f"Dip buy opportunity: {change_1h*100:.1f}% (1h), +{change_24h*100:.1f}% (24h)")
            return 0.6
        
        # Negative momentum
        elif change_24h < -0.1:
            analysis['reasons'].append(f"Negative momentum: {change_24h*100:.1f}% (24h)")
            return 0.1
        
        # Neutral
        else:
            analysis['reasons'].append(f"Neutral momentum: {change_24h*100:.1f}% (24h)")
            return 0.4
    
    def _analyze_holders(self, token_data: Dict, analysis: Dict) -> float:
        """Analyze holder distribution"""
        holders = token_data.get('holders', 0)
        
        if holders < self.config['min_holders']:
            analysis['reasons'].append(f"Too few holders: {holders}")
            return 0.0
        
        # Score based on holder count
        if holders > 5000:
            analysis['reasons'].append(f"Excellent holder count: {holders}")
            return 1.0
        elif holders > 1000:
            analysis['reasons'].append(f"Good holder count: {holders}")
            return 0.8
        elif holders > 500:
            analysis['reasons'].append(f"Decent holder count: {holders}")
            return 0.6
        else:
            analysis['reasons'].append(f"Low holder count: {holders}")
            return 0.3
    
    def _assess_risk(self, token_data: Dict, analysis: Dict) -> float:
        """Assess overall risk level (0 = low risk, 1 = high risk)"""
        risk_score = 0.0
        
        # Age risk
        created_at = token_data.get('created_at', 0)
        if created_at > 0:
            age_hours = (time.time() - created_at) / 3600
            if age_hours < 1:
                risk_score += 0.3
                analysis['reasons'].append("Very new token (<1h)")
            elif age_hours < 24:
                risk_score += 0.1
                analysis['reasons'].append("New token (<24h)")
        
        # Renounced contract (lower risk)
        if not token_data.get('is_renounced', False):
            risk_score += 0.2
            analysis['reasons'].append("Contract not renounced")
        
        # LP burned (lower risk)
        if not token_data.get('lp_burned', False):
            risk_score += 0.2
            analysis['reasons'].append("LP not burned")
        
        # Tax risk
        buy_tax = token_data.get('buy_tax', 0)
        sell_tax = token_data.get('sell_tax', 0)
        if buy_tax > 5 or sell_tax > 5:
            risk_score += 0.3
            analysis['reasons'].append(f"High taxes: {buy_tax}%/{sell_tax}%")
        
        return min(1.0, risk_score)
    
    def calculate_position_size(self, token_data: Dict, portfolio_value: float) -> float:
        """Calculate optimal position size"""
        # Base position size
        base_size = portfolio_value * self.config['max_position_size']
        
        # Adjust based on risk
        risk_multiplier = 1.0
        if token_data.get('risk_level') == 'HIGH':
            risk_multiplier = 0.5
        elif token_data.get('risk_level') == 'MEDIUM':
            risk_multiplier = 0.75
        
        # Adjust based on liquidity
        liquidity = token_data.get('liquidity', 0)
        if liquidity < 100000:  # <$100K
            risk_multiplier *= 0.5
        
        return base_size * risk_multiplier
    
    def should_enter_position(self, analysis: Dict) -> bool:
        """Determine if we should enter a position"""
        return (
            analysis['entry_signal'] in ['BUY', 'STRONG_BUY'] and
            analysis['confidence'] >= 0.6 and
            analysis['risk_level'] != 'EXTREME'
        )
    
    def should_exit_position(self, position: Dict) -> Tuple[bool, str]:
        """Determine if we should exit a position"""
        current_time = time.time()
        entry_time = position['entry_time']
        hold_time = current_time - entry_time
        
        # Get current price (would need to implement price fetching)
        current_price = position.get('current_price', position['entry_price'])
        entry_price = position['entry_price']
        pnl_percent = (current_price - entry_price) / entry_price
        
        # Stop loss
        if pnl_percent <= self.config['stop_loss']:
            return True, f"STOP_LOSS: {pnl_percent*100:.2f}%"
        
        # Take profit
        if pnl_percent >= self.config['take_profit_max']:
            return True, f"MAX_PROFIT: {pnl_percent*100:.2f}%"
        
        # Quick profit after minimum hold time
        if (hold_time >= self.config['min_hold_time'] and 
            pnl_percent >= self.config['take_profit_quick']):
            return True, f"QUICK_PROFIT: {pnl_percent*100:.2f}%"
        
        # Maximum hold time
        if hold_time >= self.config['max_hold_time']:
            return True, f"TIME_EXIT: {hold_time/60:.1f}min"
        
        return False, ""
    
    def execute_buy(self, token_address: str, amount_sol: float) -> Dict:
        """Execute buy order via DEX"""
        try:
            # Get quote first
            amount_lamports = self.dex_client.format_amount(amount_sol, 9)  # SOL has 9 decimals
            quote = self.dex_client.get_quote('SOL', token_address, amount_lamports)
            
            if quote.get('code') != '0':
                return {'success': False, 'error': f"Quote failed: {quote.get('msg')}"}
            
            # Execute swap
            swap_result = self.dex_client.swap_tokens(
                'SOL', 
                token_address, 
                amount_lamports,
                self.wallet_address,
                str(self.config['max_slippage'])
            )
            
            if swap_result.get('code') == '0':
                return {
                    'success': True,
                    'transaction': swap_result.get('data', [{}])[0],
                    'quote': quote.get('data', [{}])[0]
                }
            else:
                return {'success': False, 'error': f"Swap failed: {swap_result.get('msg')}"}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def execute_sell(self, token_address: str, amount: float) -> Dict:
        """Execute sell order via DEX"""
        try:
            # Get token decimals (would need to fetch from token info)
            token_decimals = 6  # Default, should fetch actual decimals
            amount_units = self.dex_client.format_amount(amount, token_decimals)
            
            # Get quote
            quote = self.dex_client.get_quote(token_address, 'SOL', amount_units)
            
            if quote.get('code') != '0':
                return {'success': False, 'error': f"Quote failed: {quote.get('msg')}"}
            
            # Execute swap
            swap_result = self.dex_client.swap_tokens(
                token_address,
                'SOL',
                amount_units,
                self.wallet_address,
                str(self.config['max_slippage'])
            )
            
            if swap_result.get('code') == '0':
                return {
                    'success': True,
                    'transaction': swap_result.get('data', [{}])[0],
                    'quote': quote.get('data', [{}])[0]
                }
            else:
                return {'success': False, 'error': f"Swap failed: {swap_result.get('msg')}"}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def update_stats(self, position: Dict, exit_reason: str):
        """Update performance statistics"""
        self.stats['total_trades'] += 1
        
        pnl_percent = position.get('pnl_percent', 0)
        if pnl_percent > 0:
            self.stats['winning_trades'] += 1
        
        self.stats['total_pnl'] += pnl_percent
        
        hold_time = position.get('hold_time', 0)
        self.stats['avg_hold_time'] = (
            (self.stats['avg_hold_time'] * (self.stats['total_trades'] - 1) + hold_time) /
            self.stats['total_trades']
        )
    
    def get_performance_report(self) -> Dict:
        """Get performance statistics"""
        total_trades = self.stats['total_trades']
        if total_trades == 0:
            return {'message': 'No trades executed yet'}
        
        win_rate = (self.stats['winning_trades'] / total_trades) * 100
        avg_pnl = self.stats['total_pnl'] / total_trades
        
        return {
            'total_trades': total_trades,
            'winning_trades': self.stats['winning_trades'],
            'win_rate': f"{win_rate:.1f}%",
            'total_pnl': f"{self.stats['total_pnl']*100:.2f}%",
            'average_pnl': f"{avg_pnl*100:.2f}%",
            'avg_hold_time': f"{self.stats['avg_hold_time']/60:.1f} minutes"
        }


# Test function
if __name__ == "__main__":
    from okx_dex_client import OKXDEXClient
    
    # Demo setup
    dex_client = OKXDEXClient("demo_key", "demo_secret", "demo_passphrase")
    strategy = DEXMemecoinStrategy(dex_client, "demo_wallet_address")
    
    print("=" * 60)
    print("🎯 DEX Memecoin Trading Strategy")
    print("=" * 60)
    
    # Test token analysis
    sample_token = {
        'address': 'DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263',
        'symbol': 'BONK',
        'market_cap': 1500000,
        'liquidity': 250000,
        'volume_24h': 50000,
        'volume_1h': 8000,
        'holders': 1500,
        'price_change_1h': 5.2,
        'price_change_24h': 15.8,
        'is_renounced': True,
        'lp_burned': True,
        'buy_tax': 0,
        'sell_tax': 0,
        'created_at': time.time() - 86400  # 1 day old
    }
    
    print("\n🔍 Analyzing sample token...")
    analysis = strategy.analyze_token(sample_token)
    
    print(f"Token: {analysis['symbol']}")
    print(f"Entry Signal: {analysis['entry_signal']}")
    print(f"Confidence: {analysis['confidence']:.2f}")
    print(f"Risk Level: {analysis['risk_level']}")
    print("\nReasons:")
    for reason in analysis['reasons']:
        print(f"  • {reason}")
    
    print(f"\nShould Enter: {strategy.should_enter_position(analysis)}")
    
    print("\n" + "=" * 60)