import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import mplfinance as mpf
from auth import AuthManager
from okx_client import OKXClient
from memecoin_strategy import MemecoinStrategy
from config import RSI_PERIOD, RSI_OVERSOLD, RSI_OVERBOUGHT


class MemecoinBotGUI:
    def __init__(self, root, on_back=None):
        self.root = root
        self.on_back = on_back
        self.auth = AuthManager()
        self.bot_running = False
        self.bot_thread = None
        self.credentials = None
        self.client = None
        self.strategy = None
        self.candles_data = None
        
        self.setup_ui()
        self.check_credentials()
        
    def setup_ui(self):
        # Main container with three columns
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Left sidebar (Account & Controls)
        left_frame = ttk.Frame(main_container, width=350)
        left_frame.pack(side='left', fill='y', padx=5, pady=5)
        left_frame.pack_propagate(False)
        
        # Center (Chart)
        center_frame = ttk.Frame(main_container)
        center_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        
        # Right sidebar (Market Info & Logs)
        right_frame = ttk.Frame(main_container, width=350)
        right_frame.pack(side='left', fill='y', padx=5, pady=5)
        right_frame.pack_propagate(False)
        
        # Setup sections
        self.setup_left_sidebar(left_frame)
        self.setup_center_chart(center_frame)
        self.setup_right_sidebar(right_frame)
        
    def setup_left_sidebar(self, parent):
        # Back button
        if self.on_back:
            ttk.Button(parent, text="← Back to Menu", command=self.go_back).pack(fill='x', padx=5, pady=5)
        
        # Title
        title = ttk.Label(parent, text="Memecoin Trading 🚀", font=('Arial', 14, 'bold'))
        title.pack(pady=10)
        
        # Bot Status
        status_frame = ttk.LabelFrame(parent, text="Status", padding=10)
        status_frame.pack(fill='x', padx=5, pady=5)
        
        self.status_label = ttk.Label(status_frame, text="● STOPPED", font=('Arial', 11, 'bold'), foreground='red')
        self.status_label.pack()
        
        # Control Buttons
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill='x', padx=5, pady=10)
        
        self.start_button = ttk.Button(control_frame, text="▶ START BOT", command=self.start_bot, state='disabled')
        self.start_button.pack(fill='x', pady=2)
        
        self.stop_button = ttk.Button(control_frame, text="■ STOP BOT", command=self.stop_bot, state='disabled')
        self.stop_button.pack(fill='x', pady=2)
        
        # Credentials form
        cred_frame = ttk.LabelFrame(parent, text="API Credentials", padding=10)
        cred_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(cred_frame, text="API Key:", font=('Arial', 8)).pack(anchor='w')
        self.api_key_entry = ttk.Entry(cred_frame, width=35)
        self.api_key_entry.pack(fill='x', pady=2)
        
        ttk.Label(cred_frame, text="API Secret:", font=('Arial', 8)).pack(anchor='w', pady=(5,0))
        self.api_secret_entry = ttk.Entry(cred_frame, width=35, show='*')
        self.api_secret_entry.pack(fill='x', pady=2)
        
        ttk.Label(cred_frame, text="Passphrase:", font=('Arial', 8)).pack(anchor='w', pady=(5,0))
        self.api_passphrase_entry = ttk.Entry(cred_frame, width=35, show='*')
        self.api_passphrase_entry.pack(fill='x', pady=2)
        
        # Trading Config
        config_frame = ttk.LabelFrame(parent, text="Memecoin Config", padding=10)
        config_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(config_frame, text="Trading Pair:", font=('Arial', 8)).pack(anchor='w')
        self.trading_pair_entry = ttk.Entry(config_frame, width=35)
        self.trading_pair_entry.insert(0, "DOGE-USDT")
        self.trading_pair_entry.pack(fill='x', pady=2)
        
        ttk.Label(config_frame, text="Trade Amount:", font=('Arial', 8)).pack(anchor='w', pady=(5,0))
        self.trade_amount_entry = ttk.Entry(config_frame, width=35)
        self.trade_amount_entry.insert(0, "10")
        self.trade_amount_entry.pack(fill='x', pady=2)
        
        self.testnet_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(config_frame, text="Use Testnet", variable=self.testnet_var).pack(anchor='w', pady=5)
        
        # Strategy info
        info_frame = ttk.LabelFrame(config_frame, text="Strategy Info", padding=5)
        info_frame.pack(fill='x', pady=5)
        
        strategy_labels = [
            "Quick Profit: 3% (take early)",
            "Max Profit: 10% (sell immediately)",
            "Stop Loss: -5% (cut fast)",
            "Hold Time: 4-8 min (no bags!)",
            "Entry: Volume spike + momentum"
        ]
        
        for label_text in strategy_labels:
            ttk.Label(info_frame, text=f"• {label_text}", 
                     font=('Arial', 7), foreground='blue').pack(anchor='w', pady=1)
        
        # Credential Buttons
        cred_btn_frame = ttk.Frame(parent)
        cred_btn_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Button(cred_btn_frame, text="Save", command=self.save_credentials).pack(side='left', fill='x', expand=True, padx=2)
        ttk.Button(cred_btn_frame, text="Load", command=self.load_credentials).pack(side='left', fill='x', expand=True, padx=2)
        ttk.Button(cred_btn_frame, text="Delete", command=self.delete_credentials).pack(side='left', fill='x', expand=True, padx=2)
        
        # Status message
        self.auth_status = ttk.Label(parent, text="", foreground='blue', font=('Arial', 8), wraplength=320)
        self.auth_status.pack(pady=5)
        
    def setup_center_chart(self, parent):
        # Chart title
        title_frame = ttk.Frame(parent)
        title_frame.pack(fill='x', pady=5)
        
        ttk.Label(title_frame, text="Live Memecoin Chart 🚀", font=('Arial', 12, 'bold')).pack(side='left')
        
        # Chart display
        self.chart_container = ttk.Frame(parent)
        self.chart_container.pack(fill='both', expand=True)
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(10, 8), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.chart_container)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Initial empty chart
        self.draw_empty_chart()
        
    def setup_right_sidebar(self, parent):
        # Market Info
        market_frame = ttk.LabelFrame(parent, text="Market Info", padding=10)
        market_frame.pack(fill='x', padx=5, pady=5)
        
        info_items = [
            ("Pair:", "pair_label"),
            ("Price:", "price_label"),
            ("RSI:", "rsi_label"),
            ("Momentum:", "momentum_label"),
            ("Volume Spike:", "volume_label"),
            ("Signal:", "signal_label"),
            ("Position:", "position_label"),
            ("Entry Price:", "entry_label"),
            ("P&L:", "pnl_label")
        ]
        
        for label_text, attr_name in info_items:
            row = ttk.Frame(market_frame)
            row.pack(fill='x', pady=2)
            ttk.Label(row, text=label_text, font=('Arial', 8)).pack(side='left')
            label = ttk.Label(row, text="-", font=('Arial', 8, 'bold'))
            label.pack(side='right')
            setattr(self, attr_name, label)
        
        # Chart Controls
        chart_control_frame = ttk.LabelFrame(parent, text="Chart Settings", padding=10)
        chart_control_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(chart_control_frame, text="Timeframe:", font=('Arial', 8)).pack(anchor='w')
        self.timeframe_var = tk.StringVar(value='15m')
        timeframe_combo = ttk.Combobox(chart_control_frame, textvariable=self.timeframe_var, 
                                       values=['1m', '5m', '15m', '1H', '4H'], 
                                       width=32, state='readonly')
        timeframe_combo.pack(fill='x', pady=2)
        
        ttk.Label(chart_control_frame, text="Candles:", font=('Arial', 8)).pack(anchor='w', pady=(5,0))
        self.candles_count_var = tk.StringVar(value='50')
        candles_combo = ttk.Combobox(chart_control_frame, textvariable=self.candles_count_var,
                                     values=['20', '50', '100'], 
                                     width=32, state='readonly')
        candles_combo.pack(fill='x', pady=2)
        
        self.auto_refresh_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(chart_control_frame, text="Auto-refresh (30s)", 
                       variable=self.auto_refresh_var).pack(anchor='w', pady=5)
        
        ttk.Button(chart_control_frame, text="Refresh Chart", command=self.refresh_chart).pack(fill='x', pady=2)
        
        # Logs
        logs_frame = ttk.LabelFrame(parent, text="Trading Logs", padding=10)
        logs_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(logs_frame, wrap=tk.WORD, height=12, font=('Consolas', 8))
        self.log_text.pack(fill='both', expand=True)
        
        ttk.Button(logs_frame, text="Clear Logs", command=self.clear_logs).pack(fill='x', pady=(5,0))
        
    def draw_empty_chart(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.text(0.5, 0.5, 'Start bot to view live memecoin chart 🚀', 
                horizontalalignment='center', verticalalignment='center',
                transform=ax.transAxes, fontsize=14, color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        self.canvas.draw()
        
    def log(self, message):
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_message = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
        
    def clear_logs(self):
        self.log_text.delete(1.0, tk.END)
        
    def check_credentials(self):
        if self.auth.has_credentials():
            self.load_credentials()
        else:
            self.auth_status.config(text="No credentials found. Please enter your API details.", foreground='orange')
            
    def save_credentials(self):
        api_key = self.api_key_entry.get().strip()
        api_secret = self.api_secret_entry.get().strip()
        api_passphrase = self.api_passphrase_entry.get().strip()
        trading_pair = self.trading_pair_entry.get().strip()
        trade_amount = self.trade_amount_entry.get().strip()
        
        if not all([api_key, api_secret, api_passphrase, trading_pair, trade_amount]):
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        try:
            import json
            credentials = {
                'api_key': api_key,
                'api_secret': api_secret,
                'api_passphrase': api_passphrase,
                'trading_pair': trading_pair,
                'trade_amount': float(trade_amount),
                'use_testnet': self.testnet_var.get()
            }
            
            encrypted_data = self.auth.cipher.encrypt(json.dumps(credentials).encode())
            with open(self.auth.credentials_file, 'wb') as f:
                f.write(encrypted_data)
            
            self.credentials = credentials
            self.auth_status.config(text="✓ Credentials saved successfully!", foreground='green')
            self.start_button.config(state='normal')
            self.log("Credentials saved successfully")
            messagebox.showinfo("Success", "Credentials saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save credentials: {str(e)}")
            
    def load_credentials(self):
        credentials = self.auth.login()
        if credentials:
            self.credentials = credentials
            self.api_key_entry.delete(0, tk.END)
            self.api_key_entry.insert(0, credentials['api_key'])
            self.api_secret_entry.delete(0, tk.END)
            self.api_secret_entry.insert(0, credentials['api_secret'])
            self.api_passphrase_entry.delete(0, tk.END)
            self.api_passphrase_entry.insert(0, credentials['api_passphrase'])
            self.trading_pair_entry.delete(0, tk.END)
            self.trading_pair_entry.insert(0, credentials['trading_pair'])
            self.trade_amount_entry.delete(0, tk.END)
            self.trade_amount_entry.insert(0, str(credentials['trade_amount']))
            self.testnet_var.set(credentials['use_testnet'])
            
            self.auth_status.config(text="✓ Credentials loaded successfully!", foreground='green')
            self.start_button.config(state='normal')
            self.log("Credentials loaded successfully")
        else:
            self.auth_status.config(text="No credentials found", foreground='orange')
            
    def delete_credentials(self):
        if messagebox.askyesno("Confirm", "Are you sure you want to delete saved credentials?"):
            self.auth.delete_credentials()
            self.api_key_entry.delete(0, tk.END)
            self.api_secret_entry.delete(0, tk.END)
            self.api_passphrase_entry.delete(0, tk.END)
            self.credentials = None
            self.auth_status.config(text="Credentials deleted", foreground='orange')
            self.start_button.config(state='disabled')
            self.log("Credentials deleted")
            messagebox.showinfo("Success", "Credentials deleted successfully!")
            
    def start_bot(self):
        if not self.credentials:
            messagebox.showerror("Error", "Please save credentials first")
            return
        
        if self.bot_running:
            messagebox.showwarning("Warning", "Bot is already running")
            return
        
        self.bot_running = True
        self.status_label.config(text="● RUNNING", foreground='green')
        self.start_button.config(state='disabled')
        self.stop_button.config(state='normal')
        
        self.client = OKXClient(
            self.credentials['api_key'],
            self.credentials['api_secret'],
            self.credentials['api_passphrase'],
            self.credentials['use_testnet']
        )
        self.strategy = MemecoinStrategy()
        
        self.pair_label.config(text=self.credentials['trading_pair'])
        
        self.log(f"🚀 Memecoin bot started - Trading {self.credentials['trading_pair']}")
        self.log(f"Mode: {'TESTNET' if self.credentials['use_testnet'] else 'LIVE'}")
        self.log("Strategy: Volume spike + Momentum + RSI")
        
        self.bot_thread = threading.Thread(target=self.run_bot, daemon=True)
        self.bot_thread.start()
        
    def stop_bot(self):
        self.bot_running = False
        self.status_label.config(text="● STOPPED", foreground='red')
        self.start_button.config(state='normal')
        self.stop_button.config(state='disabled')
        self.log("Bot stopped")
        
    def run_bot(self):
        chart_update_counter = 0
        
        while self.bot_running:
            try:
                # Get market data
                candles_response = self.client.get_candles(
                    self.credentials['trading_pair'],
                    bar=self.timeframe_var.get(),
                    limit=100
                )
                
                if candles_response['code'] != '0':
                    self.log(f"Error fetching candles: {candles_response['msg']}")
                    time.sleep(60)
                    continue
                
                candles = candles_response['data']
                self.candles_data = candles
                current_price = float(candles[0][4])
                
                # Calculate indicators
                prices = [float(candle[4]) for candle in candles]
                volumes = [candle[5] for candle in candles]
                rsi = self.strategy.calculate_rsi(np.array(prices))
                volume_spike = self.strategy.calculate_volume_spike(volumes)
                momentum = self.strategy.calculate_momentum(prices)
                
                # Generate signal
                signal = self.strategy.generate_signal(candles)
                
                # Update UI
                self.root.after(0, self.update_trading_info, current_price, rsi, signal, momentum, volume_spike)
                
                # Update chart every 30 seconds if auto-refresh is enabled
                if self.auto_refresh_var.get() and chart_update_counter % 6 == 0:
                    self.root.after(0, self.update_chart)
                
                chart_update_counter += 1
                
                # Execute trades
                if signal.startswith('BUY'):
                    signal_type = signal.replace('BUY_', '')
                    self.log(f"🟢 {signal_type} BUY - Executing order for {self.credentials['trade_amount']} {self.credentials['trading_pair']}")
                    order = self.client.place_order(
                        self.credentials['trading_pair'],
                        'buy',
                        'market',
                        self.credentials['trade_amount']
                    )
                    self.log(f"Order result: {order}")
                    self.strategy.update_position(signal, current_price, int(candles[0][0]))
                    
                elif signal == 'SELL_STOP_LOSS':
                    self.log(f"🔴 STOP LOSS (-5%) - Selling {self.credentials['trade_amount']} {self.credentials['trading_pair']}")
                    order = self.client.place_order(
                        self.credentials['trading_pair'],
                        'sell',
                        'market',
                        self.credentials['trade_amount']
                    )
                    self.log(f"Order result: {order}")
                    self.strategy.update_position('SELL')
                    
                elif signal == 'SELL_MAX_PROFIT':
                    self.log(f"💰 MAX PROFIT (10%) - Selling {self.credentials['trade_amount']} {self.credentials['trading_pair']}")
                    order = self.client.place_order(
                        self.credentials['trading_pair'],
                        'sell',
                        'market',
                        self.credentials['trade_amount']
                    )
                    self.log(f"Order result: {order}")
                    self.strategy.update_position('SELL')
                    
                elif signal == 'SELL_QUICK_PROFIT':
                    self.log(f"✅ QUICK PROFIT (3%) - Selling {self.credentials['trade_amount']} {self.credentials['trading_pair']}")
                    order = self.client.place_order(
                        self.credentials['trading_pair'],
                        'sell',
                        'market',
                        self.credentials['trade_amount']
                    )
                    self.log(f"Order result: {order}")
                    self.strategy.update_position('SELL')
                    
                elif signal == 'SELL_TIME_EXIT':
                    self.log(f"⏰ TIME EXIT - Selling {self.credentials['trade_amount']} {self.credentials['trading_pair']}")
                    order = self.client.place_order(
                        self.credentials['trading_pair'],
                        'sell',
                        'market',
                        self.credentials['trade_amount']
                    )
                    self.log(f"Order result: {order}")
                    self.strategy.update_position('SELL')
                    
                elif signal.startswith('SELL'):
                    signal_type = signal.replace('SELL_', '')
                    self.log(f"🔴 {signal_type} - Selling {self.credentials['trade_amount']} {self.credentials['trading_pair']}")
                    order = self.client.place_order(
                        self.credentials['trading_pair'],
                        'sell',
                        'market',
                        self.credentials['trade_amount']
                    )
                    self.log(f"Order result: {order}")
                    self.strategy.update_position('SELL')
                
                # Wait before next iteration (5 seconds for faster updates)
                time.sleep(5)
                
            except Exception as e:
                self.log(f"Error: {str(e)}")
                time.sleep(60)
                
    def update_trading_info(self, price, rsi, signal, momentum, volume_spike):
        self.price_label.config(text=f"${price:.4f}")
        self.rsi_label.config(text=f"{rsi:.2f}")
        self.momentum_label.config(text=f"{momentum:.2f}%")
        self.volume_label.config(text="YES 🔥" if volume_spike else "No", 
                                foreground='red' if volume_spike else 'gray')
        
        # Color code signal
        signal_colors = {
            'BUY': 'green', 
            'SELL': 'red', 
            'SELL_STOP_LOSS': 'darkred',
            'SELL_TAKE_PROFIT': 'darkgreen',
            'HOLD': 'orange'
        }
        self.signal_label.config(text=signal, foreground=signal_colors.get(signal, 'black'))
        
        position = self.strategy.position if self.strategy.position else "None"
        self.position_label.config(text=position)
        
        if self.strategy.entry_price:
            self.entry_label.config(text=f"${self.strategy.entry_price:.4f}")
            pnl = ((price - self.strategy.entry_price) / self.strategy.entry_price) * 100
            pnl_color = 'green' if pnl > 0 else 'red'
            self.pnl_label.config(text=f"{pnl:+.2f}%", foreground=pnl_color)
        else:
            self.entry_label.config(text="-")
            self.pnl_label.config(text="-")
            
    def refresh_chart(self):
        if not self.credentials or not self.client:
            messagebox.showwarning("Warning", "Please save credentials and start the bot first")
            return
            
        try:
            timeframe = self.timeframe_var.get()
            limit = int(self.candles_count_var.get())
            
            candles_response = self.client.get_candles(
                self.credentials['trading_pair'],
                bar=timeframe,
                limit=limit
            )
            
            if candles_response['code'] != '0':
                self.log(f"Error fetching candles: {candles_response['msg']}")
                return
            
            self.candles_data = candles_response['data']
            self.update_chart()
            
        except Exception as e:
            self.log(f"Error refreshing chart: {str(e)}")
            
    def update_chart(self):
        if not self.candles_data:
            return
            
        try:
            # Convert to DataFrame
            df = pd.DataFrame(self.candles_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'volCcy', 'volCcyQuote', 'confirm'])
            
            # Convert types
            df['timestamp'] = pd.to_datetime(df['timestamp'].astype(float), unit='ms')
            df['open'] = df['open'].astype(float)
            df['high'] = df['high'].astype(float)
            df['low'] = df['low'].astype(float)
            df['close'] = df['close'].astype(float)
            df['volume'] = df['volume'].astype(float)
            
            # Set timestamp as index
            df.set_index('timestamp', inplace=True)
            df.sort_index(inplace=True)
            
            # Calculate RSI for overlay
            prices = df['close'].values
            if len(prices) >= RSI_PERIOD + 1:
                rsi_values = []
                for i in range(len(prices)):
                    if i < RSI_PERIOD:
                        rsi_values.append(np.nan)
                    else:
                        rsi = self.strategy.calculate_rsi(prices[:i+1])
                        rsi_values.append(rsi)
                df['RSI'] = rsi_values
            
            # Clear figure
            self.fig.clear()
            
            # Create subplots
            ax1 = self.fig.add_subplot(3, 1, 1)
            ax2 = self.fig.add_subplot(3, 1, 2)
            ax3 = self.fig.add_subplot(3, 1, 3)
            
            # Plot candlesticks
            self.plot_candlesticks(ax1, df)
            
            # Plot Volume
            colors = ['green' if df['close'].iloc[i] >= df['open'].iloc[i] else 'red' 
                     for i in range(len(df))]
            ax2.bar(df.index, df['volume'], color=colors, alpha=0.5)
            ax2.set_ylabel('Volume', fontsize=9)
            ax2.grid(True, alpha=0.3)
            
            # Plot RSI
            if 'RSI' in df.columns:
                ax3.plot(df.index, df['RSI'], color='purple', linewidth=1.5, label='RSI')
                ax3.axhline(y=75, color='r', linestyle='--', linewidth=1, label='Overbought (75)')
                ax3.axhline(y=25, color='g', linestyle='--', linewidth=1, label='Oversold (25)')
                ax3.axhline(y=50, color='gray', linestyle=':', linewidth=0.5)
                ax3.set_ylabel('RSI', fontsize=9)
                ax3.set_ylim(0, 100)
                ax3.legend(loc='upper left', fontsize=7)
                ax3.grid(True, alpha=0.3)
            
            self.fig.tight_layout()
            self.canvas.draw()
            
        except Exception as e:
            self.log(f"Error updating chart: {str(e)}")
            
    def plot_candlesticks(self, ax, df):
        # Plot candlesticks manually
        for idx, row in df.iterrows():
            color = 'green' if row['close'] >= row['open'] else 'red'
            
            # Draw high-low line
            ax.plot([idx, idx], [row['low'], row['high']], color=color, linewidth=1)
            
            # Draw open-close box
            height = abs(row['close'] - row['open'])
            bottom = min(row['open'], row['close'])
            
            if height == 0:
                height = (row['high'] - row['low']) * 0.01
                
            ax.bar(idx, height, bottom=bottom, width=pd.Timedelta(minutes=5), 
                  color=color, alpha=0.8, edgecolor=color)
        
        ax.set_ylabel('Price (USDT)', fontsize=9)
        ax.set_title(f"{self.credentials['trading_pair']} - {self.timeframe_var.get()} 🚀", 
                    fontsize=11, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # Format x-axis
        ax.tick_params(axis='x', rotation=45, labelsize=8)
        self.fig.autofmt_xdate()
        
    def go_back(self):
        if self.bot_running:
            if messagebox.askyesno("Confirm", "Bot is running. Stop and go back?"):
                self.stop_bot()
                if self.on_back:
                    self.on_back()
        else:
            if self.on_back:
                self.on_back()


def main():
    root = tk.Tk()
    root.title("OKX Trading Bot - Memecoin")
    root.geometry("1600x900")
    app = MemecoinBotGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
