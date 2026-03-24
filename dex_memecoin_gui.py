"""
Enhanced Memecoin GUI with DEX Trading Integration
Combines GMGN trending data with OKX DEX trading capabilities
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
from datetime import datetime
import json
from typing import Dict, List, Optional

from auth import AuthManager
from gmgn_api import GMGNClient
from okx_dex_client import OKXDEXClient
from dex_memecoin_strategy import DEXMemecoinStrategy


class DEXMemecoinGUI:
    def __init__(self, root, on_back=None):
        self.root = root
        self.on_back = on_back
        self.auth = AuthManager()
        
        # Clients
        self.gmgn_client = GMGNClient()
        self.dex_client = None
        self.strategy = None
        
        # State
        self.bot_running = False
        self.bot_thread = None
        self.credentials = None
        self.wallet_address = ""
        
        # Data
        self.trending_tokens = []
        self.active_positions = {}
        self.selected_token = None
        
        # UI Variables
        self.auto_trade_enabled = tk.BooleanVar(value=False)
        self.trade_amount = tk.StringVar(value="0.1")  # SOL amount
        
        # Setup UI
        self.setup_theme()
        self.setup_ui()
        self.check_credentials()
    
    def setup_theme(self):
        """Setup modern dark theme"""
        style = ttk.Style()
        
        # Colors
        self.bg_dark = '#1e1e2e'
        self.bg_medium = '#2a2a3e'
        self.bg_light = '#363650'
        self.accent_green = '#00ff88'
        self.accent_red = '#ff4444'
        self.accent_blue = '#4488ff'
        self.accent_yellow = '#ffaa00'
        self.text_primary = '#ffffff'
        self.text_secondary = '#b0b0c0'
        
        self.root.configure(bg=self.bg_dark)
        style.theme_use('clam')
        
        # Configure styles
        style.configure('Dark.TFrame', background=self.bg_dark)
        style.configure('Medium.TFrame', background=self.bg_medium)
        style.configure('Light.TFrame', background=self.bg_light)
        
        style.configure('Dark.TLabel', background=self.bg_dark, foreground=self.text_primary)
        style.configure('Title.TLabel', background=self.bg_dark, foreground=self.accent_green, 
                       font=('Arial', 20, 'bold'))
        
        style.configure('TButton', font=('Arial', 9, 'bold'), borderwidth=0)
        style.configure('Green.TButton', background=self.accent_green, foreground='#000000')
        style.configure('Red.TButton', background=self.accent_red, foreground='#ffffff')
        style.configure('Blue.TButton', background=self.accent_blue, foreground='#ffffff')
        
        style.configure('TEntry', fieldbackground=self.bg_light, foreground=self.text_primary)
        style.configure('TNotebook', background=self.bg_dark, borderwidth=0)
        style.configure('TNotebook.Tab', background=self.bg_medium, foreground=self.text_primary)
        
    def setup_ui(self):
        """Setup main UI"""
        # Main container
        main_container = ttk.Frame(self.root, style='Dark.TFrame')
        main_container.pack(fill='both', expand=True)
        
        # Header
        self.setup_header(main_container)
        
        # Content area
        content = ttk.Frame(main_container, style='Dark.TFrame')
        content.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left panel (70%) - Trading interface
        left_frame = ttk.Frame(content, style='Dark.TFrame')
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        # Right panel (30%) - Controls
        right_frame = ttk.Frame(content, style='Dark.TFrame', width=400)
        right_frame.pack(side='right', fill='y', padx=(5, 0))
        right_frame.pack_propagate(False)
        
        self.setup_trading_panel(left_frame)
        self.setup_control_panel(right_frame)
    
    def setup_header(self, parent):
        """Setup header with title and status"""
        header = tk.Frame(parent, bg=self.bg_dark, height=80)
        header.pack(fill='x', pady=(0, 10))
        header.pack_propagate(False)
        
        # Back button
        if self.on_back:
            back_btn = tk.Button(header, text="←", command=self.go_back,
                               bg=self.bg_medium, fg=self.text_primary,
                               font=('Arial', 16, 'bold'), bd=0,
                               padx=15, pady=5, cursor='hand2')
            back_btn.pack(side='left', padx=15, pady=20)
        
        # Title
        title_frame = tk.Frame(header, bg=self.bg_dark)
        title_frame.pack(side='left', padx=20, pady=15)
        
        title = tk.Label(title_frame, text="DEX MEMECOIN TRADER", 
                        bg=self.bg_dark, fg=self.accent_green,
                        font=('Arial', 24, 'bold'))
        title.pack(anchor='w')
        
        subtitle = tk.Label(title_frame, text="🔥 GMGN Trending • ⚡ OKX DEX Trading • 🎯 On-Chain Execution",
                           bg=self.bg_dark, fg=self.text_secondary,
                           font=('Arial', 9))
        subtitle.pack(anchor='w')
        
        # Status
        status_frame = tk.Frame(header, bg=self.bg_medium)
        status_frame.pack(side='right', padx=20, pady=20)
        
        self.status_indicator = tk.Canvas(status_frame, width=16, height=16, 
                                         bg=self.bg_medium, highlightthickness=0)
        self.status_indicator.pack(side='left', padx=(10, 5))
        self.status_circle = self.status_indicator.create_oval(2, 2, 14, 14, 
                                                               fill=self.accent_red, outline='')
        
        self.status_label = tk.Label(status_frame, text="OFFLINE", 
                                     bg=self.bg_medium, fg=self.accent_red,
                                     font=('Arial', 12, 'bold'), padx=10)
        self.status_label.pack(side='left')
    
    def setup_trading_panel(self, parent):
        """Setup main trading interface"""
        # Notebook for different views
        notebook = ttk.Notebook(parent)
        notebook.pack(fill='both', expand=True)
        
        # Trending tokens tab
        trending_frame = tk.Frame(notebook, bg=self.bg_medium)
        notebook.add(trending_frame, text='🔥 TRENDING TOKENS')
        self.setup_trending_tab(trending_frame)
        
        # Active positions tab
        positions_frame = tk.Frame(notebook, bg=self.bg_medium)
        notebook.add(positions_frame, text='⚡ ACTIVE POSITIONS')
        self.setup_positions_tab(positions_frame)
        
        # Performance tab
        performance_frame = tk.Frame(notebook, bg=self.bg_medium)
        notebook.add(performance_frame, text='📊 PERFORMANCE')
        self.setup_performance_tab(performance_frame)
        
        # Logs tab
        logs_frame = tk.Frame(notebook, bg=self.bg_medium)
        notebook.add(logs_frame, text='📝 LOGS')
        self.setup_logs_tab(logs_frame)

    
    def setup_trending_tab(self, parent):
        """Setup trending tokens display"""
        # Header with refresh button
        header = tk.Frame(parent, bg=self.bg_medium)
        header.pack(fill='x', padx=10, pady=10)
        
        title = tk.Label(header, text="🔥 Trending Solana Memecoins", 
                        bg=self.bg_medium, fg=self.text_primary,
                        font=('Arial', 14, 'bold'))
        title.pack(side='left')
        
        refresh_btn = tk.Button(header, text="🔄 Refresh", command=self.load_trending_tokens,
                               bg=self.accent_blue, fg='white',
                               font=('Arial', 9, 'bold'), bd=0,
                               padx=15, pady=5, cursor='hand2')
        refresh_btn.pack(side='right')
        
        # Scrollable token list
        list_frame = tk.Frame(parent, bg=self.bg_medium)
        list_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        canvas = tk.Canvas(list_frame, bg=self.bg_medium, highlightthickness=0)
        scrollbar = tk.Scrollbar(list_frame, orient='vertical', command=canvas.yview)
        self.trending_container = tk.Frame(canvas, bg=self.bg_medium)
        
        self.trending_container.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all'))
        )
        
        canvas.create_window((0, 0), window=self.trending_container, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Initial load
        self.load_trending_tokens()
    
    def setup_positions_tab(self, parent):
        """Setup active positions display"""
        header = tk.Frame(parent, bg=self.bg_medium)
        header.pack(fill='x', padx=10, pady=10)
        
        title = tk.Label(header, text="⚡ Active DEX Positions", 
                        bg=self.bg_medium, fg=self.text_primary,
                        font=('Arial', 14, 'bold'))
        title.pack(side='left')
        
        # Positions list
        self.positions_container = tk.Frame(parent, bg=self.bg_medium)
        self.positions_container.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Empty state
        empty_label = tk.Label(self.positions_container, 
                              text="No active positions\n\nStart trading to see your positions here",
                              bg=self.bg_medium, fg=self.text_secondary,
                              font=('Arial', 12))
        empty_label.pack(expand=True)
    
    def setup_performance_tab(self, parent):
        """Setup performance metrics display"""
        metrics_frame = tk.Frame(parent, bg=self.bg_medium)
        metrics_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Stats grid
        stats = [
            ("Total Trades", "0", self.accent_blue),
            ("Win Rate", "0%", self.accent_green),
            ("Total P&L", "$0.00", self.accent_green),
            ("Best Trade", "$0.00", self.accent_green),
            ("Worst Trade", "$0.00", self.accent_red),
            ("Avg Hold Time", "0m", self.text_secondary)
        ]
        
        for i, (label, value, color) in enumerate(stats):
            row = i // 2
            col = i % 2
            
            stat_frame = tk.Frame(metrics_frame, bg=self.bg_light)
            stat_frame.grid(row=row, column=col, padx=10, pady=10, sticky='ew')
            
            tk.Label(stat_frame, text=label, bg=self.bg_light, fg=self.text_secondary,
                    font=('Arial', 10)).pack(pady=(10, 5))
            tk.Label(stat_frame, text=value, bg=self.bg_light, fg=color,
                    font=('Arial', 16, 'bold')).pack(pady=(0, 10))
        
        metrics_frame.grid_columnconfigure(0, weight=1)
        metrics_frame.grid_columnconfigure(1, weight=1)
    
    def setup_logs_tab(self, parent):
        """Setup logs display"""
        self.log_text = scrolledtext.ScrolledText(parent, 
                                                  bg=self.bg_light,
                                                  fg=self.text_primary,
                                                  font=('Consolas', 9),
                                                  wrap='word',
                                                  state='disabled')
        self.log_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.log("DEX Memecoin Trader initialized")
        self.log("Waiting for wallet connection...")
    
    def setup_control_panel(self, parent):
        """Setup right control panel"""
        # Wallet section
        wallet_frame = tk.LabelFrame(parent, text="💼 Wallet", 
                                    bg=self.bg_medium, fg=self.text_primary,
                                    font=('Arial', 11, 'bold'))
        wallet_frame.pack(fill='x', padx=5, pady=5)
        
        self.wallet_label = tk.Label(wallet_frame, text="Not Connected", 
                                     bg=self.bg_medium, fg=self.accent_red,
                                     font=('Arial', 9))
        self.wallet_label.pack(pady=10)
        
        connect_btn = tk.Button(wallet_frame, text="Connect Wallet", 
                               command=self.connect_wallet,
                               bg=self.accent_blue, fg='white',
                               font=('Arial', 9, 'bold'), bd=0,
                               padx=20, pady=8, cursor='hand2')
        connect_btn.pack(pady=(0, 10))
        
        # Trading controls
        trade_frame = tk.LabelFrame(parent, text="⚡ Quick Trade", 
                                   bg=self.bg_medium, fg=self.text_primary,
                                   font=('Arial', 11, 'bold'))
        trade_frame.pack(fill='x', padx=5, pady=5)
        
        tk.Label(trade_frame, text="Amount (SOL):", bg=self.bg_medium, 
                fg=self.text_primary, font=('Arial', 9)).pack(pady=(10, 5))
        
        amount_entry = tk.Entry(trade_frame, textvariable=self.trade_amount,
                               bg=self.bg_light, fg=self.text_primary,
                               font=('Arial', 10), justify='center')
        amount_entry.pack(pady=(0, 10), padx=10, fill='x')
        
        # Buy/Sell buttons
        btn_frame = tk.Frame(trade_frame, bg=self.bg_medium)
        btn_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        buy_btn = tk.Button(btn_frame, text="🚀 BUY", command=self.quick_buy,
                           bg=self.accent_green, fg='black',
                           font=('Arial', 10, 'bold'), bd=0,
                           padx=20, pady=10, cursor='hand2')
        buy_btn.pack(side='left', expand=True, fill='x', padx=(0, 5))
        
        sell_btn = tk.Button(btn_frame, text="💰 SELL", command=self.quick_sell,
                            bg=self.accent_red, fg='white',
                            font=('Arial', 10, 'bold'), bd=0,
                            padx=20, pady=10, cursor='hand2')
        sell_btn.pack(side='right', expand=True, fill='x', padx=(5, 0))
        
        # Auto-trade toggle
        auto_frame = tk.Frame(trade_frame, bg=self.bg_medium)
        auto_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        tk.Checkbutton(auto_frame, text="Auto-Trade Trending", 
                      variable=self.auto_trade_enabled,
                      command=self.toggle_auto_trade,
                      bg=self.bg_medium, fg=self.text_primary,
                      selectcolor=self.bg_light,
                      font=('Arial', 9)).pack()
        
        # Bot controls
        bot_frame = tk.LabelFrame(parent, text="🤖 Bot Control", 
                                 bg=self.bg_medium, fg=self.text_primary,
                                 font=('Arial', 11, 'bold'))
        bot_frame.pack(fill='x', padx=5, pady=5)
        
        self.start_btn = tk.Button(bot_frame, text="▶ START BOT", 
                                   command=self.start_bot,
                                   bg=self.accent_green, fg='black',
                                   font=('Arial', 10, 'bold'), bd=0,
                                   padx=20, pady=10, cursor='hand2')
        self.start_btn.pack(fill='x', padx=10, pady=10)
        
        self.stop_btn = tk.Button(bot_frame, text="⏹ STOP BOT", 
                                  command=self.stop_bot,
                                  bg=self.accent_red, fg='white',
                                  font=('Arial', 10, 'bold'), bd=0,
                                  padx=20, pady=10, cursor='hand2',
                                  state='disabled')
        self.stop_btn.pack(fill='x', padx=10, pady=(0, 10))
    
    def load_trending_tokens(self):
        """Load trending tokens from GMGN"""
        self.log("Loading trending tokens from GMGN...")
        
        def fetch():
            try:
                tokens = self.gmgn_client.get_trending_tokens(chain='sol', limit=20)
                if tokens:
                    self.trending_tokens = tokens
                    self.root.after(0, self.display_trending_tokens)
                    self.log(f"✓ Loaded {len(tokens)} trending tokens")
                else:
                    self.log("⚠ No tokens found")
            except Exception as e:
                self.log(f"✗ Error loading tokens: {str(e)}")
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def display_trending_tokens(self):
        """Display trending tokens in the list"""
        # Clear existing
        for widget in self.trending_container.winfo_children():
            widget.destroy()
        
        if not self.trending_tokens:
            tk.Label(self.trending_container, text="No trending tokens available",
                    bg=self.bg_medium, fg=self.text_secondary,
                    font=('Arial', 12)).pack(pady=50)
            return
        
        # Display tokens
        for i, token in enumerate(self.trending_tokens):
            self.add_token_row(i, token)
    
    def add_token_row(self, index, token):
        """Add a token row to the trending list"""
        row = tk.Frame(self.trending_container, bg=self.bg_light if index % 2 == 0 else self.bg_medium)
        row.pack(fill='x', pady=1)
        
        # Token info
        info_frame = tk.Frame(row, bg=row['bg'])
        info_frame.pack(side='left', fill='both', expand=True, padx=10, pady=8)
        
        # Name and symbol
        name_label = tk.Label(info_frame, 
                             text=f"{token.get('symbol', 'N/A')} • {token.get('name', 'Unknown')[:30]}",
                             bg=row['bg'], fg=self.text_primary,
                             font=('Arial', 10, 'bold'), anchor='w')
        name_label.pack(anchor='w')
        
        # Stats
        price = token.get('price', 0)
        change_24h = token.get('price_change_24h', 0)
        volume = token.get('volume_24h', 0)
        
        stats_text = f"${price:.8f} • {change_24h:+.1f}% • Vol: ${volume:,.0f}"
        stats_label = tk.Label(info_frame, text=stats_text,
                              bg=row['bg'], fg=self.text_secondary,
                              font=('Arial', 8), anchor='w')
        stats_label.pack(anchor='w')
        
        # Trade button
        trade_btn = tk.Button(row, text="⚡ TRADE", 
                             command=lambda t=token: self.select_token(t),
                             bg=self.accent_blue, fg='white',
                             font=('Arial', 8, 'bold'), bd=0,
                             padx=15, pady=5, cursor='hand2')
        trade_btn.pack(side='right', padx=10)
    
    def select_token(self, token):
        """Select a token for trading"""
        self.selected_token = token
        symbol = token.get('symbol', 'Unknown')
        self.log(f"Selected token: {symbol}")
        messagebox.showinfo("Token Selected", 
                           f"Selected {symbol} for trading\n\nUse Quick Trade panel to buy/sell")
    
    def connect_wallet(self):
        """Connect Solana wallet"""
        # Simplified wallet connection
        from tkinter import simpledialog
        
        private_key = simpledialog.askstring("Wallet Connection", 
                                            "Enter your Solana private key (base58):",
                                            show='*')
        
        if private_key:
            try:
                # Initialize DEX client
                self.dex_client = OKXDEXClient(private_key)
                self.wallet_address = self.dex_client.get_wallet_address()
                
                self.wallet_label.config(text=f"{self.wallet_address[:8]}...{self.wallet_address[-6:]}",
                                        fg=self.accent_green)
                self.log(f"✓ Wallet connected: {self.wallet_address}")
                
                # Update status
                self.update_status(True)
                
            except Exception as e:
                self.log(f"✗ Wallet connection failed: {str(e)}")
                messagebox.showerror("Connection Error", f"Failed to connect wallet:\n{str(e)}")
    
    def quick_buy(self):
        """Execute quick buy"""
        if not self.dex_client:
            messagebox.showwarning("No Wallet", "Please connect your wallet first")
            return
        
        if not self.selected_token:
            messagebox.showwarning("No Token", "Please select a token from the trending list")
            return
        
        try:
            amount = float(self.trade_amount.get())
            if amount <= 0:
                raise ValueError("Amount must be positive")
            
            symbol = self.selected_token.get('symbol', 'Unknown')
            self.log(f"Buying {amount} SOL worth of {symbol}...")
            
            # Execute trade
            def execute():
                try:
                    result = self.dex_client.swap_sol_to_token(
                        token_address=self.selected_token.get('address'),
                        sol_amount=amount
                    )
                    
                    if result.get('success'):
                        self.log(f"✓ Buy successful! TX: {result.get('signature')}")
                        self.root.after(0, lambda: messagebox.showinfo("Success", 
                                                                       f"Bought {symbol}!\n\nTX: {result.get('signature')}"))
                    else:
                        self.log(f"✗ Buy failed: {result.get('error')}")
                        self.root.after(0, lambda: messagebox.showerror("Error", 
                                                                        f"Trade failed:\n{result.get('error')}"))
                except Exception as e:
                    self.log(f"✗ Buy error: {str(e)}")
                    self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
            
            threading.Thread(target=execute, daemon=True).start()
            
        except ValueError as e:
            messagebox.showerror("Invalid Amount", str(e))
    
    def quick_sell(self):
        """Execute quick sell"""
        if not self.dex_client:
            messagebox.showwarning("No Wallet", "Please connect your wallet first")
            return
        
        if not self.selected_token:
            messagebox.showwarning("No Token", "Please select a token from the trending list")
            return
        
        messagebox.showinfo("Sell", "Sell functionality coming soon!\n\nWill sell selected token position.")
        self.log("Sell feature in development")
    
    def toggle_auto_trade(self):
        """Toggle auto-trading"""
        if self.auto_trade_enabled.get():
            self.log("✓ Auto-trade enabled")
            messagebox.showinfo("Auto-Trade", "Auto-trading enabled!\n\nBot will automatically trade trending tokens.")
        else:
            self.log("Auto-trade disabled")
    
    def start_bot(self):
        """Start the trading bot"""
        if not self.dex_client:
            messagebox.showwarning("No Wallet", "Please connect your wallet first")
            return
        
        self.bot_running = True
        self.start_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        self.update_status(True)
        
        self.log("🤖 Bot started")
        
        # Start monitoring thread
        self.bot_thread = threading.Thread(target=self.bot_loop, daemon=True)
        self.bot_thread.start()
    
    def stop_bot(self):
        """Stop the trading bot"""
        self.bot_running = False
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.update_status(False)
        
        self.log("🤖 Bot stopped")
    
    def bot_loop(self):
        """Main bot loop"""
        while self.bot_running:
            try:
                # Monitor positions
                # Update prices
                # Execute auto-trades if enabled
                time.sleep(5)
            except Exception as e:
                self.log(f"Bot error: {str(e)}")
    
    def update_status(self, online):
        """Update connection status indicator"""
        if online:
            self.status_indicator.itemconfig(self.status_circle, fill=self.accent_green)
            self.status_label.config(text="ONLINE", fg=self.accent_green)
        else:
            self.status_indicator.itemconfig(self.status_circle, fill=self.accent_red)
            self.status_label.config(text="OFFLINE", fg=self.accent_red)
    
    def log(self, message):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        
        self.log_text.config(state='normal')
        self.log_text.insert('end', log_message)
        self.log_text.see('end')
        self.log_text.config(state='disabled')
    
    def check_credentials(self):
        """Check if credentials are saved"""
        # Placeholder for credential checking
        pass
    
    def go_back(self):
        """Return to selection screen"""
        if self.bot_running:
            self.stop_bot()
        
        if self.on_back:
            self.on_back()


if __name__ == "__main__":
    root = tk.Tk()
    app = DEXMemecoinGUI(root)
    root.mainloop()
