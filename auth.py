import json
import os
from getpass import getpass
from cryptography.fernet import Fernet


class AuthManager:
    def __init__(self):
        self.credentials_file = 'credentials.enc'
        self.key_file = '.key'
        self.key = self._load_or_create_key()
        self.cipher = Fernet(self.key)
        
    def _load_or_create_key(self):
        """Load encryption key or create new one"""
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
            return key
    
    def register(self):
        """Register new account credentials"""
        print("\n=== OKX Trading Bot - Account Registration ===\n")
        print("Please enter your OKX API credentials:")
        print("(You can get these from: https://www.okx.com/account/my-api)\n")
        
        api_key = input("API Key: ").strip()
        api_secret = getpass("API Secret (hidden): ").strip()
        api_passphrase = getpass("API Passphrase (hidden): ").strip()
        
        print("\nTrading Configuration:")
        trading_pair = input("Trading Pair (default: BTC-USDT): ").strip() or "BTC-USDT"
        trade_amount = input("Trade Amount (default: 0.001): ").strip() or "0.001"
        use_testnet = input("Use Testnet? (y/n, default: y): ").strip().lower() != 'n'
        
        credentials = {
            'api_key': api_key,
            'api_secret': api_secret,
            'api_passphrase': api_passphrase,
            'trading_pair': trading_pair,
            'trade_amount': float(trade_amount),
            'use_testnet': use_testnet
        }
        
        # Encrypt and save
        encrypted_data = self.cipher.encrypt(json.dumps(credentials).encode())
        with open(self.credentials_file, 'wb') as f:
            f.write(encrypted_data)
        
        print("\n✓ Credentials saved securely!")
        return credentials
    
    def login(self):
        """Load existing credentials"""
        if not os.path.exists(self.credentials_file):
            return None
        
        try:
            with open(self.credentials_file, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = self.cipher.decrypt(encrypted_data)
            credentials = json.loads(decrypted_data.decode())
            return credentials
        except Exception as e:
            print(f"Error loading credentials: {e}")
            return None
    
    def has_credentials(self):
        """Check if credentials exist"""
        return os.path.exists(self.credentials_file)
    
    def update_credentials(self):
        """Update existing credentials"""
        print("\n=== Update Credentials ===\n")
        print("Leave blank to keep current value\n")
        
        current = self.login()
        if not current:
            print("No existing credentials found. Please register first.")
            return self.register()
        
        api_key = input(f"API Key (current: {current['api_key'][:10]}...): ").strip()
        api_secret = getpass("API Secret (hidden, leave blank to keep): ").strip()
        api_passphrase = getpass("API Passphrase (hidden, leave blank to keep): ").strip()
        trading_pair = input(f"Trading Pair (current: {current['trading_pair']}): ").strip()
        trade_amount = input(f"Trade Amount (current: {current['trade_amount']}): ").strip()
        use_testnet_input = input(f"Use Testnet? (y/n, current: {'y' if current['use_testnet'] else 'n'}): ").strip().lower()
        
        credentials = {
            'api_key': api_key or current['api_key'],
            'api_secret': api_secret or current['api_secret'],
            'api_passphrase': api_passphrase or current['api_passphrase'],
            'trading_pair': trading_pair or current['trading_pair'],
            'trade_amount': float(trade_amount) if trade_amount else current['trade_amount'],
            'use_testnet': use_testnet_input == 'y' if use_testnet_input else current['use_testnet']
        }
        
        encrypted_data = self.cipher.encrypt(json.dumps(credentials).encode())
        with open(self.credentials_file, 'wb') as f:
            f.write(encrypted_data)
        
        print("\n✓ Credentials updated!")
        return credentials
    
    def delete_credentials(self):
        """Delete stored credentials"""
        if os.path.exists(self.credentials_file):
            os.remove(self.credentials_file)
        if os.path.exists(self.key_file):
            os.remove(self.key_file)
        print("✓ Credentials deleted!")
