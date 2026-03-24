import hmac
import base64
import json
import time
from datetime import datetime
import requests


class OKXClient:
    def __init__(self, api_key, api_secret, api_passphrase, use_testnet=True):
        self.api_key = api_key
        self.api_secret = api_secret
        self.passphrase = api_passphrase
        self.base_url = "https://www.okx.com" if not use_testnet else "https://www.okx.com"
        
    def _generate_signature(self, timestamp, method, request_path, body=''):
        message = timestamp + method + request_path + body
        mac = hmac.new(
            bytes(self.api_secret, encoding='utf8'),
            bytes(message, encoding='utf-8'),
            digestmod='sha256'
        )
        return base64.b64encode(mac.digest()).decode()
    
    def _get_headers(self, method, request_path, body=''):
        timestamp = datetime.utcnow().isoformat(timespec='milliseconds') + 'Z'
        signature = self._generate_signature(timestamp, method, request_path, body)
        
        return {
            'OK-ACCESS-KEY': self.api_key,
            'OK-ACCESS-SIGN': signature,
            'OK-ACCESS-TIMESTAMP': timestamp,
            'OK-ACCESS-PASSPHRASE': self.passphrase,
            'Content-Type': 'application/json'
        }
    
    def get_ticker(self, inst_id):
        """Get current ticker price"""
        request_path = f'/api/v5/market/ticker?instId={inst_id}'
        headers = self._get_headers('GET', request_path)
        response = requests.get(self.base_url + request_path, headers=headers)
        return response.json()
    
    def get_candles(self, inst_id, bar='1H', limit=100):
        """Get historical candlestick data"""
        request_path = f'/api/v5/market/candles?instId={inst_id}&bar={bar}&limit={limit}'
        headers = self._get_headers('GET', request_path)
        response = requests.get(self.base_url + request_path, headers=headers)
        return response.json()
    
    def place_order(self, inst_id, side, order_type, size, price=None):
        """Place a trading order"""
        request_path = '/api/v5/trade/order'
        body_dict = {
            'instId': inst_id,
            'tdMode': 'cash',
            'side': side,
            'ordType': order_type,
            'sz': str(size)
        }
        if price:
            body_dict['px'] = str(price)
        
        body = json.dumps(body_dict)
        headers = self._get_headers('POST', request_path, body)
        response = requests.post(self.base_url + request_path, headers=headers, data=body)
        return response.json()
    
    def get_balance(self):
        """Get account balance"""
        request_path = '/api/v5/account/balance'
        headers = self._get_headers('GET', request_path)
        response = requests.get(self.base_url + request_path, headers=headers)
        return response.json()
