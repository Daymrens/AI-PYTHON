import time
from okx_client import OKXClient
from strategy import TradingStrategy
from auth import AuthManager


class TradingBot:
    def __init__(self, credentials):
        self.credentials = credentials
        self.client = OKXClient(
            credentials['api_key'],
            credentials['api_secret'],
            credentials['api_passphrase'],
            credentials['use_testnet']
        )
        self.strategy = TradingStrategy()
        self.trading_pair = credentials['trading_pair']
        self.trade_amount = credentials['trade_amount']
        
    def run(self):
        """Main trading loop"""
        print(f"\nStarting trading bot for {self.trading_pair}")
        print(f"Mode: {'TESTNET' if self.credentials['use_testnet'] else 'LIVE'}")
        print("Press Ctrl+C to stop\n")
        
        while True:
            try:
                # Get market data
                candles_response = self.client.get_candles(self.trading_pair, bar='1H', limit=100)
                
                if candles_response['code'] != '0':
                    print(f"Error fetching candles: {candles_response['msg']}")
                    time.sleep(60)
                    continue
                
                candles = candles_response['data']
                current_price = float(candles[0][4])
                
                # Generate trading signal
                signal = self.strategy.generate_signal(candles)
                
                print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"Price: ${current_price:.2f}")
                print(f"Signal: {signal}")
                print(f"Position: {self.strategy.position}")
                print("-" * 50)
                
                # Execute trades
                if signal == 'BUY':
                    print(f"Executing BUY order for {self.trade_amount} {self.trading_pair}")
                    order = self.client.place_order(
                        self.trading_pair,
                        'buy',
                        'market',
                        self.trade_amount
                    )
                    print(f"Order result: {order}")
                    self.strategy.update_position('BUY')
                    
                elif signal == 'SELL':
                    print(f"Executing SELL order for {self.trade_amount} {self.trading_pair}")
                    order = self.client.place_order(
                        self.trading_pair,
                        'sell',
                        'market',
                        self.trade_amount
                    )
                    print(f"Order result: {order}")
                    self.strategy.update_position('SELL')
                
                # Wait before next iteration
                time.sleep(300)  # Check every 5 minutes
                
            except KeyboardInterrupt:
                print("\nStopping trading bot...")
                break
            except Exception as e:
                print(f"Error: {str(e)}")
                time.sleep(60)


if __name__ == "__main__":
    auth = AuthManager()
    
    print("=" * 50)
    print("OKX Trading Bot")
    print("=" * 50)
    
    # Check if credentials exist
    if auth.has_credentials():
        print("\n1. Login with existing credentials")
        print("2. Register new account")
        print("3. Update credentials")
        print("4. Delete credentials")
        choice = input("\nChoose option (1-4): ").strip()
        
        if choice == '2':
            credentials = auth.register()
        elif choice == '3':
            credentials = auth.update_credentials()
        elif choice == '4':
            auth.delete_credentials()
            print("Please restart the bot to register new credentials.")
            exit()
        else:
            credentials = auth.login()
            if credentials:
                print("\n✓ Logged in successfully!")
            else:
                print("\n✗ Failed to load credentials. Please register.")
                credentials = auth.register()
    else:
        print("\nNo credentials found. Let's set up your account.\n")
        credentials = auth.register()
    
    if credentials:
        bot = TradingBot(credentials)
        bot.run()
