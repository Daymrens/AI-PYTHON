import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
from datetime import datetime
import pandas as pd
import numpy as np
from auth import AuthManager
from okx_client import OKXClient
from memecoin_strategy import MemecoinStrategy
from gmgn_api import GMGNClient


class MemecoinSniperGUI:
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
        
        # GMGN client for trending tokens
        self.gmgn_client = GMGNClient()
        self.trending_tokens = []
        self.selected_token = None
        
        # Trading state
        self.active_trades = []
        self.pending_orders = []
        self.auto_trade_enabled = tk.BooleanVar(value=False)
        self.fast_buy_amount = tk.StringVar(value="10")
        self.fast_sell_percent = tk.StringVar(value="100")
        
        # Configure modern theme
        self.setup_theme()
        self.setup_ui()
        self.check_credentials()
    
    def setup_theme(self):
        """Setup modern dark theme"""
        style = ttk.Style()
        
        # Configure colors
        self.bg_dark = '#1e1e2e'
        self.bg_medium = '#2a2a3e'
        self.bg_light = '#363650'
        self.accent_green = '#00ff88'
        self.accent_red = '#ff4444'
        self.accent_blue = '#4488ff'
        self.accent_yellow = '#ffaa00'
        self.text_primary = '#ffffff'
        self.text_secondary = '#b0b0c0'
        
        # Configure root
        self.root.configure(bg=self.bg_dark)
        
        # Configure styles
        style.theme_use('clam')
        
        # Frame styles
        style.configure('Dark.TFrame', background=self.bg_dark)
        style.configure('Medium.TFrame', background=self.bg_medium)
        style.configure('Light.TFrame', background=self.bg_light)
        
        # Label styles
        style.configure('Dark.TLabel', background=self.bg_dark, foreground=self.text_primary)
        style.configure('Medium.TLabel', background=self.bg_medium, foreground=self.text_primary)
        style.configure('Light.TLabel', background=self.bg_light, foreground=self.text_primary)
        style.configure('Title.TLabel', background=self.bg_dark, foreground=self.accent_green, 
                       font=('Arial', 20, 'bold'))
        style.configure('Subtitle.TLabel', background=self.bg_dark, foreground=self.text_secondary, 
                       font=('Arial', 10))
        
        # Button styles
        style.configure('TButton', font=('Arial', 9, 'bold'), borderwidth=0, 
                       focuscolor='none', padding=8)
        style.map('TButton', background=[('active', self.bg_light)])
        
        style.configure('Green.TButton', background=self.accent_green, foreground='#000000')
        style.map('Green.TButton', background=[('active', '#00dd77')])
        
        style.configure('Red.TButton', background=self.accent_red, foreground='#ffffff')
        style.map('Red.TButton', background=[('active', '#dd3333')])
        
        style.configure('Blue.TButton', background=self.accent_blue, foreground='#ffffff')
        style.map('Blue.TButton', background=[('active', '#3377ee')])
        
        style.configure('Yellow.TButton', background=self.accent_yellow, foreground='#000000')
        style.map('Yellow.TButton', background=[('active', '#ee9900')])
        
        # Entry styles
        style.configure('TEntry', fieldbackground=self.bg_light, foreground=self.text_primary,
                       borderwidth=0, insertcolor=self.text_primary)
        
        # Notebook styles
        style.configure('TNotebook', background=self.bg_dark, borderwidth=0)
        style.configure('TNotebook.Tab', background=self.bg_medium, foreground=self.text_primary,
                       padding=[20, 10], borderwidth=0)
        style.map('TNotebook.Tab', background=[('selected', self.bg_light)],
                 foreground=[('selected', self.accent_green)])
        
        # LabelFrame styles
        style.configure('TLabelframe', background=self.bg_medium, foreground=self.text_primary,
                       borderwidth=1, relief='solid')
        style.configure('TLabelframe.Label', background=self.bg_medium, foreground=self.accent_blue,
                       font=('Arial', 10, 'bold'))
        
        # Checkbutton styles
        style.configure('TCheckbutton', background=self.bg_medium, foreground=self.text_primary)
        style.map('TCheckbutton', background=[('active', self.bg_medium)])
        
    def setup_ui(self):
        # Main container
        main_container = ttk.Frame(self.root, style='Dark.TFrame')
        main_container.pack(fill='both', expand=True)
        
        # Top bar with gradient effect
        top_bar = tk.Frame(main_container, bg=self.bg_dark, height=80)
        top_bar.pack(fill='x', pady=(0, 10))
        top_bar.pack_propagate(False)
        
        # Back button
        if self.on_back:
            back_btn = tk.Button(top_bar, text="←", command=self.go_back,
                               bg=self.bg_medium, fg=self.text_primary,
                               font=('Arial', 16, 'bold'), bd=0,
                               padx=15, pady=5, cursor='hand2',
                               activebackground=self.bg_light)
            back_btn.pack(side='left', padx=15, pady=20)
        
        # Title section
        title_frame = tk.Frame(top_bar, bg=self.bg_dark)
        title_frame.pack(side='left', padx=20, pady=15)
        
        title = tk.Label(title_frame, text="MEMECOIN SNIPER", 
                        bg=self.bg_dark, fg=self.accent_green,
                        font=('Arial', 24, 'bold'))
        title.pack(anchor='w')
        
        subtitle = tk.Label(title_frame, text="⚡ Lightning Fast Trades • 🎯 Precision Entry/Exit",
                           bg=self.bg_dark, fg=self.text_secondary,
                           font=('Arial', 9))
        subtitle.pack(anchor='w')
        
        # Status indicator
        status_frame = tk.Frame(top_bar, bg=self.bg_medium, bd=0)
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
        
        # Main layout: Left (Trades) | Right (Controls)
        content = ttk.Frame(main_container, style='Dark.TFrame')
        content.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left side - Trades (70%)
        left_frame = ttk.Frame(content, style='Dark.TFrame')
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        # Right side - Controls (30%)
        right_frame = ttk.Frame(content, style='Dark.TFrame', width=420)
        right_frame.pack(side='right', fill='y', padx=(5, 0))
        right_frame.pack_propagate(False)
        
        self.setup_trades_section(left_frame)
        self.setup_controls_section(right_frame)
        
    def setup_trades_section(self, parent):
        # Tabs for Pending/Active/Completed
        notebook = ttk.Notebook(parent)
        notebook.pack(fill='both', expand=True)
        
        # Trending Tab (NEW!)
        trending_frame = tk.Frame(notebook, bg=self.bg_medium)
        notebook.add(trending_frame, text='🔥 TRENDING')
        self.setup_trending_tab(trending_frame)
        
        # Pending/Active Tab
        active_frame = tk.Frame(notebook, bg=self.bg_medium)
        notebook.add(active_frame, text='⚡ ACTIVE TRADES')
        
        # Stats bar
        stats_bar = tk.Frame(active_frame, bg=self.bg_light, height=60)
        stats_bar.pack(fill='x', padx=10, pady=10)
        stats_bar.pack_propagate(False)
        
        # Stats
        self.total_trades_label = self.create_stat_widget(stats_bar, "Active", "0", self.accent_blue)
        self.total_trades_label.pack(side='left', padx=20, pady=10)
        
        self.winning_trades_label = self.create_stat_widget(stats_bar, "Winning", "0", self.accent_green)
        self.winning_trades_label.pack(side='left', padx=20, pady=10)
        
        self.losing_trades_label = self.create_stat_widget(stats_bar, "Losing", "0", self.accent_red)
        self.losing_trades_label.pack(side='left', padx=20, pady=10)
        
        self.total_pnl_label = self.create_stat_widget(stats_bar, "Total P&L", "+0.00%", self.accent_yellow)
        self.total_pnl_label.pack(side='left', padx=20, pady=10)
        
        # Active trades list
        active_list_frame = tk.Frame(active_frame, bg=self.bg_medium)
        active_list_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Headers
        headers_frame = tk.Frame(active_list_frame, bg=self.bg_light, height=40)
        headers_frame.pack(fill='x', pady=(0, 5))
        headers_frame.pack_propagate(False)
        
        headers = [
            ("TOKEN", 15),
            ("ENTRY", 12),
            ("CURRENT", 12),
            ("P&L", 10),
            ("TIME", 10),
            ("ACTIONS", 25)
        ]
        
        for text, width in headers:
            lbl = tk.Label(headers_frame, text=text, width=width,
                          bg=self.bg_light, fg=self.text_secondary,
                          font=('Arial', 9, 'bold'), anchor='w')
            lbl.pack(side='left', padx=5, pady=10)
        
        # Scrollable trades list
        trades_canvas = tk.Canvas(active_list_frame, bg=self.bg_medium, 
                                 highlightthickness=0, height=350)
        trades_scrollbar = tk.Scrollbar(active_list_frame, orient="vertical", 
                                       command=trades_canvas.yview,
                                       bg=self.bg_light, troughcolor=self.bg_medium)
        self.trades_list_frame = tk.Frame(trades_canvas, bg=self.bg_medium)
        
        self.trades_list_frame.bind(
            "<Configure>",
            lambda e: trades_canvas.configure(scrollregion=trades_canvas.bbox("all"))
        )
        
        trades_canvas.create_window((0, 0), window=self.trades_list_frame, anchor="nw")
        trades_canvas.configure(yscrollcommand=trades_scrollbar.set)
        
        trades_canvas.pack(side="left", fill="both", expand=True)
        trades_scrollbar.pack(side="right", fill="y")
        
        # Empty state
        self.empty_state = tk.Label(self.trades_list_frame, 
                                   text="No active trades\n\nUse Fast Trade to open positions",
                                   bg=self.bg_medium, fg=self.text_secondary,
                                   font=('Arial', 11), pady=50)
        self.empty_state.pack(fill='both', expand=True)
        
        # Quick Actions
        actions_frame = tk.Frame(active_frame, bg=self.bg_medium)
        actions_frame.pack(fill='x', padx=10, pady=10)
        
        btn_frame = tk.Frame(actions_frame, bg=self.bg_medium)
        btn_frame.pack(fill='x')
        
        self.panic_sell_btn = tk.Button(btn_frame, text="🚨 PANIC SELL ALL", 
                                       command=self.panic_sell_all,
                                       bg=self.accent_red, fg='#ffffff',
                                       font=('Arial', 11, 'bold'), bd=0,
                                       padx=20, pady=12, cursor='hand2',
                                       activebackground='#dd3333')
        self.panic_sell_btn.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        self.sweep_btn = tk.Button(btn_frame, text="🧹 SWEEP PROFITS", 
                                  command=self.sweep_profits,
                                  bg=self.accent_green, fg='#000000',
                                  font=('Arial', 11, 'bold'), bd=0,
                                  padx=20, pady=12, cursor='hand2',
                                  activebackground='#00dd77')
        self.sweep_btn.pack(side='left', fill='x', expand=True, padx=(5, 0))
        
        # Completed Tab
        completed_frame = tk.Frame(notebook, bg=self.bg_medium)
        notebook.add(completed_frame, text='📊 HISTORY')
        
        self.completed_text = scrolledtext.ScrolledText(
            completed_frame, wrap=tk.WORD, height=20,
            bg=self.bg_light, fg=self.text_primary,
            font=('Consolas', 9), bd=0,
            insertbackground=self.text_primary)
        self.completed_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Logs Tab
        logs_frame = tk.Frame(notebook, bg=self.bg_medium)
        notebook.add(logs_frame, text='📝 LOGS')
        
        self.log_text = scrolledtext.ScrolledText(
            logs_frame, wrap=tk.WORD, height=20,
            bg=self.bg_light, fg=self.text_primary,
            font=('Consolas', 8), bd=0,
            insertbackground=self.text_primary)
        self.log_text.pack(fill='both', expand=True, padx=10, pady=10)
    
    def create_stat_widget(self, parent, label, value, color):
        """Create a stat display widget"""
        frame = tk.Frame(parent, bg=self.bg_light)
        
        value_label = tk.Label(frame, text=value, bg=self.bg_light, fg=color,
                              font=('Arial', 16, 'bold'))
        value_label.pack()
        
        label_label = tk.Label(frame, text=label, bg=self.bg_light, fg=self.text_secondary,
                              font=('Arial', 8))
        label_label.pack()
        
        frame.value_label = value_label
        return frame
    
    def setup_trending_tab(self, parent):
        """Setup trending memecoins browser"""
        # Top controls
        controls_frame = tk.Frame(parent, bg=self.bg_light, height=60)
        controls_frame.pack(fill='x', padx=10, pady=10)
        controls_frame.pack_propagate(False)
        
        tk.Label(controls_frame, text="🔥 Discover Trending Memecoins", 
                bg=self.bg_light, fg=self.accent_yellow,
                font=('Arial', 12, 'bold')).pack(side='left', padx=15, pady=15)
        
        # Filter buttons
        filter_frame = tk.Frame(controls_frame, bg=self.bg_light)
        filter_frame.pack(side='right', padx=15, pady=10)
        
        self.trending_filter = tk.StringVar(value='trending')
        
        for text, value in [('Trending', 'trending'), ('New', 'new'), ('Top Gainers', 'gainers')]:
            btn = tk.Radiobutton(filter_frame, text=text, variable=self.trending_filter,
                                value=value, command=self.load_trending_tokens,
                                bg=self.bg_light, fg=self.text_primary,
                                selectcolor=self.accent_blue,
                                font=('Arial', 9, 'bold'), bd=0,
                                activebackground=self.bg_light)
            btn.pack(side='left', padx=5)
        
        refresh_btn = tk.Button(filter_frame, text="🔄", command=self.load_trending_tokens,
                               bg=self.accent_blue, fg='#ffffff',
                               font=('Arial', 10, 'bold'), bd=0, cursor='hand2',
                               padx=10, pady=5, activebackground='#3377ee')
        refresh_btn.pack(side='left', padx=5)
        
        # Tokens list
        list_frame = tk.Frame(parent, bg=self.bg_medium)
        list_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Headers
        headers_frame = tk.Frame(list_frame, bg=self.bg_light, height=35)
        headers_frame.pack(fill='x', pady=(0, 5))
        headers_frame.pack_propagate(False)
        
        headers = [
            ("#", 4),
            ("TOKEN", 12),
            ("PRICE", 10),
            ("24H%", 8),
            ("MCAP", 10),
            ("VOL 24H", 10),
            ("HOLDERS", 8),
            ("RISK", 8),
            ("ACTION", 10)
        ]
        
        for text, width in headers:
            lbl = tk.Label(headers_frame, text=text, width=width,
                          bg=self.bg_light, fg=self.text_secondary,
                          font=('Arial', 8, 'bold'), anchor='w')
            lbl.pack(side='left', padx=3, pady=8)
        
        # Scrollable list
        canvas = tk.Canvas(list_frame, bg=self.bg_medium, highlightthickness=0)
        scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=canvas.yview,
                                bg=self.bg_light, troughcolor=self.bg_medium)
        self.trending_list_frame = tk.Frame(canvas, bg=self.bg_medium)
        
        self.trending_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.trending_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Loading message
        self.trending_loading = tk.Label(self.trending_list_frame,
                                        text="Click 🔄 to load trending memecoins from GMGN.ai",
                                        bg=self.bg_medium, fg=self.text_secondary,
                                        font=('Arial', 11), pady=50)
        self.trending_loading.pack(fill='both', expand=True)
        
    def load_trending_tokens(self):
        """Load trending tokens from GMGN"""
        self.trending_loading.config(text="Loading... 🔄")
        
        # Clear existing tokens
        for widget in self.trending_list_frame.winfo_children():
            widget.destroy()
        
        # Load in background thread
        def fetch():
            filter_type = self.trending_filter.get()
            
            try:
                if filter_type == 'new':
                    tokens = self.gmgn_client.get_new_tokens(limit=50)
                elif filter_type == 'gainers':
                    tokens = self.gmgn_client.get_trending_tokens(orderby='price_change_percent', limit=50)
                else:  # trending
                    tokens = self.gmgn_client.get_trending_tokens(limit=50)
                
                # If no tokens, offer demo mode
                if not tokens:
                    self.root.after(0, self.show_demo_option)
                    return
                
                self.trending_tokens = [self.gmgn_client.format_token_data(t) for t in tokens if t]
                self.trending_tokens = [t for t in self.trending_tokens if t]  # Remove None
                
                self.root.after(0, self.display_trending_tokens)
                
            except Exception as e:
                self.log(f"Error loading tokens: {e}")
                self.root.after(0, self.show_demo_option)
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def show_demo_option(self):
        """Show option to use demo data when API fails"""
        for widget in self.trending_list_frame.winfo_children():
            widget.destroy()
        
        msg_frame = tk.Frame(self.trending_list_frame, bg=self.bg_medium)
        msg_frame.pack(fill='both', expand=True, pady=50)
        
        tk.Label(msg_frame, text="⚠️ Unable to fetch live data from GMGN.ai",
                bg=self.bg_medium, fg=self.accent_yellow,
                font=('Arial', 12, 'bold')).pack(pady=10)
        
        tk.Label(msg_frame, text="This might be due to:\n• Cloudflare protection\n• Network issues\n• API rate limiting",
                bg=self.bg_medium, fg=self.text_secondary,
                font=('Arial', 9), justify='center').pack(pady=10)
        
        tk.Label(msg_frame, text="💡 Install cloudscraper to bypass Cloudflare:",
                bg=self.bg_medium, fg=self.text_primary,
                font=('Arial', 9, 'bold')).pack(pady=(20, 5))
        
        cmd_frame = tk.Frame(msg_frame, bg=self.bg_light, bd=0)
        cmd_frame.pack(pady=5)
        
        tk.Label(cmd_frame, text="pip install cloudscraper",
                bg=self.bg_light, fg=self.accent_green,
                font=('Consolas', 10, 'bold')).pack(padx=20, pady=10)
        
        # Demo mode button
        demo_btn = tk.Button(msg_frame, text="📝 Use Demo Data (for testing)",
                           command=self.load_demo_tokens,
                           bg=self.accent_blue, fg='#ffffff',
                           font=('Arial', 11, 'bold'), bd=0, cursor='hand2',
                           padx=30, pady=12, activebackground='#3377ee')
        demo_btn.pack(pady=20)
        
        retry_btn = tk.Button(msg_frame, text="🔄 Retry",
                            command=self.load_trending_tokens,
                            bg=self.bg_light, fg=self.text_primary,
                            font=('Arial', 10, 'bold'), bd=0, cursor='hand2',
                            padx=20, pady=10, activebackground=self.accent_blue)
        retry_btn.pack(pady=5)
    
    def load_demo_tokens(self):
        """Load demo tokens for testing"""
        self.log("📝 Loading demo tokens for testing...")
        
        # Clear existing
        for widget in self.trending_list_frame.winfo_children():
            widget.destroy()
        
        # Generate demo tokens
        demo_tokens = self.gmgn_client.get_demo_tokens(30)
        self.trending_tokens = [self.gmgn_client.format_token_data(t) for t in demo_tokens]
        
        # Add demo banner
        banner = tk.Frame(self.trending_list_frame, bg=self.accent_yellow, height=30)
        banner.pack(fill='x', pady=(0, 10))
        banner.pack_propagate(False)
        
        tk.Label(banner, text="📝 DEMO MODE - Using simulated data for testing",
                bg=self.accent_yellow, fg='#000000',
                font=('Arial', 10, 'bold')).pack(pady=5)
        
        self.display_trending_tokens()
    
    def display_trending_tokens(self):
        """Display trending tokens in the list"""
        # Clear loading message
        for widget in self.trending_list_frame.winfo_children():
            widget.destroy()
        
        if not self.trending_tokens:
            tk.Label(self.trending_list_frame,
                    text="No tokens found. Try refreshing or check your connection.",
                    bg=self.bg_medium, fg=self.text_secondary,
                    font=('Arial', 11), pady=50).pack()
            return
        
        # Display tokens
        for i, token in enumerate(self.trending_tokens[:50], 1):
            self.add_trending_token_row(i, token)
    
    def add_trending_token_row(self, index, token):
        """Add a trending token row"""
        row = tk.Frame(self.trending_list_frame, bg=self.bg_light, bd=0)
        row.pack(fill='x', pady=2, padx=5)
        
        # Hover effect
        def on_enter(e):
            row.config(bg=self.bg_dark)
            for widget in row.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.config(bg=self.bg_dark)
        
        def on_leave(e):
            row.config(bg=self.bg_light)
            for widget in row.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.config(bg=self.bg_light)
        
        row.bind('<Enter>', on_enter)
        row.bind('<Leave>', on_leave)
        
        # Index
        tk.Label(row, text=str(index), width=4, bg=self.bg_light, fg=self.text_secondary,
                font=('Arial', 8), anchor='w').pack(side='left', padx=3, pady=8)
        
        # Token symbol
        symbol_label = tk.Label(row, text=token['symbol'][:10], width=12,
                               bg=self.bg_light, fg=self.accent_blue,
                               font=('Arial', 9, 'bold'), anchor='w')
        symbol_label.pack(side='left', padx=3)
        symbol_label.bind('<Enter>', on_enter)
        symbol_label.bind('<Leave>', on_leave)
        
        # Price
        price_text = f"${token['price']:.8f}" if token['price'] < 0.01 else f"${token['price']:.4f}"
        tk.Label(row, text=price_text, width=10, bg=self.bg_light, fg=self.text_primary,
                font=('Arial', 8), anchor='w').pack(side='left', padx=3)
        
        # 24h change
        change_color = self.accent_green if token['price_change_24h'] > 0 else self.accent_red
        tk.Label(row, text=f"{token['price_change_24h']:+.1f}%", width=8,
                bg=self.bg_light, fg=change_color,
                font=('Arial', 8, 'bold'), anchor='w').pack(side='left', padx=3)
        
        # Market cap
        mcap_text = self.format_number(token['market_cap'])
        tk.Label(row, text=mcap_text, width=10, bg=self.bg_light, fg=self.text_primary,
                font=('Arial', 8), anchor='w').pack(side='left', padx=3)
        
        # Volume 24h
        vol_text = self.format_number(token['volume_24h'])
        tk.Label(row, text=vol_text, width=10, bg=self.bg_light, fg=self.text_primary,
                font=('Arial', 8), anchor='w').pack(side='left', padx=3)
        
        # Holders
        tk.Label(row, text=str(token['holders']), width=8, bg=self.bg_light, fg=self.text_primary,
                font=('Arial', 8), anchor='w').pack(side='left', padx=3)
        
        # Risk level
        risk_colors = {
            'LOW': self.accent_green,
            'MEDIUM': self.accent_yellow,
            'HIGH': self.accent_red,
            'EXTREME': '#ff0000'
        }
        risk_color = risk_colors.get(token['risk_level'], self.text_secondary)
        tk.Label(row, text=token['risk_level'], width=8, bg=self.bg_light, fg=risk_color,
                font=('Arial', 8, 'bold'), anchor='w').pack(side='left', padx=3)
        
        # Action button
        trade_btn = tk.Button(row, text="Trade", width=8,
                             bg=self.accent_green, fg='#000000',
                             font=('Arial', 8, 'bold'), bd=0, cursor='hand2',
                             activebackground='#00dd77',
                             command=lambda: self.select_token_for_trade(token))
        trade_btn.pack(side='left', padx=3)
    
    def select_token_for_trade(self, token):
        """Select a token and prepare for trading"""
        self.selected_token = token
        
        # For Solana tokens, we'd need to convert to a trading pair
        # For now, show info and allow manual entry
        msg = f"Selected: {token['symbol']}\n\n"
        msg += f"Price: ${token['price']:.8f}\n"
        msg += f"Market Cap: ${token['market_cap']:,.0f}\n"
        msg += f"24h Change: {token['price_change_24h']:+.2f}%\n"
        msg += f"Risk Level: {token['risk_level']}\n\n"
        msg += f"Contract: {token['address'][:20]}...\n\n"
        msg += "Note: This is a Solana token. To trade on OKX,\n"
        msg += "check if there's a corresponding pair like\n"
        msg += f"{token['symbol']}-USDT or {token['symbol']}-SOL"
        
        if messagebox.askyesno("Trade Token", msg + "\n\nCopy symbol to Fast Trade?"):
            # Try to set the token in fast trade
            self.fast_token_entry.delete(0, tk.END)
            self.fast_token_entry.insert(0, f"{token['symbol']}-USDT")
            
            # Switch to active trades tab
            self.log(f"Selected {token['symbol']} for trading")
            self.log(f"Risk Level: {token['risk_level']}")
            self.log(f"Market Cap: ${token['market_cap']:,.0f}")
    
    def format_number(self, num):
        """Format large numbers with K, M, B suffixes"""
        if num >= 1_000_000_000:
            return f"${num/1_000_000_000:.2f}B"
        elif num >= 1_000_000:
            return f"${num/1_000_000:.2f}M"
        elif num >= 1_000:
            return f"${num/1_000:.2f}K"
        else:
            return f"${num:.2f}"
        
    def setup_controls_section(self, parent):
        # Bot Control
        control_frame = ttk.LabelFrame(parent, text="🎮 BOT CONTROL", padding=15)
        control_frame.pack(fill='x', pady=(0, 10))
        
        self.start_btn = tk.Button(control_frame, text="▶ START SNIPER", 
                                  command=self.start_bot, state='disabled',
                                  bg=self.accent_green, fg='#000000',
                                  font=('Arial', 12, 'bold'), bd=0,
                                  padx=20, pady=15, cursor='hand2',
                                  activebackground='#00dd77')
        self.start_btn.pack(fill='x', pady=(0, 5))
        
        self.stop_btn = tk.Button(control_frame, text="■ STOP SNIPER", 
                                 command=self.stop_bot, state='disabled',
                                 bg=self.accent_red, fg='#ffffff',
                                 font=('Arial', 12, 'bold'), bd=0,
                                 padx=20, pady=15, cursor='hand2',
                                 activebackground='#dd3333')
        self.stop_btn.pack(fill='x')
        
        # Fast Trade
        fast_trade_frame = ttk.LabelFrame(parent, text="⚡ FAST TRADE", padding=15)
        fast_trade_frame.pack(fill='x', pady=(0, 10))
        
        # Token input with modern styling
        tk.Label(fast_trade_frame, text="Token Pair", 
                bg=self.bg_medium, fg=self.text_secondary,
                font=('Arial', 8, 'bold')).pack(anchor='w', pady=(0, 3))
        
        token_entry_frame = tk.Frame(fast_trade_frame, bg=self.bg_light, bd=0)
        token_entry_frame.pack(fill='x', pady=(0, 10))
        
        self.fast_token_entry = tk.Entry(token_entry_frame, bg=self.bg_light, 
                                         fg=self.text_primary, font=('Arial', 11),
                                         bd=0, insertbackground=self.text_primary)
        self.fast_token_entry.insert(0, "DOGE-USDT")
        self.fast_token_entry.pack(fill='x', padx=10, pady=8)
        
        # Amount with quick buttons
        tk.Label(fast_trade_frame, text="Amount (USDT)", 
                bg=self.bg_medium, fg=self.text_secondary,
                font=('Arial', 8, 'bold')).pack(anchor='w', pady=(0, 3))
        
        amount_container = tk.Frame(fast_trade_frame, bg=self.bg_medium)
        amount_container.pack(fill='x', pady=(0, 10))
        
        amount_entry_frame = tk.Frame(amount_container, bg=self.bg_light, bd=0)
        amount_entry_frame.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        amount_entry = tk.Entry(amount_entry_frame, textvariable=self.fast_buy_amount,
                               bg=self.bg_light, fg=self.text_primary,
                               font=('Arial', 11, 'bold'), bd=0,
                               insertbackground=self.text_primary, width=8)
        amount_entry.pack(side='left', padx=10, pady=8)
        
        # Quick amount buttons
        for amt in ['10', '50', '100', '500']:
            btn = tk.Button(amount_container, text=amt, width=4,
                          bg=self.bg_light, fg=self.text_primary,
                          font=('Arial', 9, 'bold'), bd=0, cursor='hand2',
                          activebackground=self.accent_blue,
                          command=lambda a=amt: self.fast_buy_amount.set(a))
            btn.pack(side='left', padx=2)
        
        # Fast Buy/Sell buttons with modern styling
        btn_frame = tk.Frame(fast_trade_frame, bg=self.bg_medium)
        btn_frame.pack(fill='x', pady=(5, 10))
        
        self.fast_buy_btn = tk.Button(btn_frame, text="⚡ FAST BUY", 
                                     command=self.fast_buy, state='disabled',
                                     bg=self.accent_green, fg='#000000',
                                     font=('Arial', 12, 'bold'), bd=0,
                                     padx=20, pady=15, cursor='hand2',
                                     activebackground='#00dd77')
        self.fast_buy_btn.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        self.fast_sell_btn = tk.Button(btn_frame, text="⚡ FAST SELL", 
                                      command=self.fast_sell, state='disabled',
                                      bg=self.accent_red, fg='#ffffff',
                                      font=('Arial', 12, 'bold'), bd=0,
                                      padx=20, pady=15, cursor='hand2',
                                      activebackground='#dd3333')
        self.fast_sell_btn.pack(side='left', fill='x', expand=True, padx=(5, 0))
        
        # Auto Trade toggle
        auto_frame = tk.Frame(fast_trade_frame, bg=self.bg_light, bd=0)
        auto_frame.pack(fill='x', pady=(5, 0))
        
        auto_check = tk.Checkbutton(auto_frame, text="🤖 Auto Trade", 
                                    variable=self.auto_trade_enabled,
                                    command=self.toggle_auto_trade,
                                    bg=self.bg_light, fg=self.text_primary,
                                    selectcolor=self.bg_dark,
                                    activebackground=self.bg_light,
                                    font=('Arial', 10, 'bold'), bd=0)
        auto_check.pack(side='left', padx=10, pady=10)
        
        tk.Label(auto_frame, text="Bot decides entry/exit", 
                bg=self.bg_light, fg=self.text_secondary,
                font=('Arial', 8)).pack(side='left', padx=5)
        
        # Strategy Settings
        strategy_frame = ttk.LabelFrame(parent, text="⚙️ STRATEGY", padding=15)
        strategy_frame.pack(fill='x', pady=(0, 10))
        
        settings = [
            ("Quick Profit", "3%", self.accent_green),
            ("Max Profit", "10%", self.accent_green),
            ("Stop Loss", "-5%", self.accent_red),
            ("Hold Time", "4-8 min", self.accent_blue),
            ("Volume Spike", "2x avg", self.accent_yellow)
        ]
        
        for label, value, color in settings:
            row = tk.Frame(strategy_frame, bg=self.bg_medium)
            row.pack(fill='x', pady=3)
            
            tk.Label(row, text=label, bg=self.bg_medium, fg=self.text_secondary,
                    font=('Arial', 9), anchor='w').pack(side='left')
            
            tk.Label(row, text=value, bg=self.bg_medium, fg=color,
                    font=('Arial', 9, 'bold'), anchor='e').pack(side='right')
        
        # API Credentials
        cred_frame = ttk.LabelFrame(parent, text="🔐 API CREDENTIALS", padding=15)
        cred_frame.pack(fill='x', pady=(0, 10))
        
        for label_text, entry_var, show_char in [
            ("API Key", 'api_key_entry', None),
            ("API Secret", 'api_secret_entry', '*'),
            ("Passphrase", 'api_passphrase_entry', '*')
        ]:
            tk.Label(cred_frame, text=label_text, bg=self.bg_medium, 
                    fg=self.text_secondary, font=('Arial', 8, 'bold')).pack(anchor='w', pady=(5, 2))
            
            entry_frame = tk.Frame(cred_frame, bg=self.bg_light, bd=0)
            entry_frame.pack(fill='x', pady=(0, 5))
            
            entry = tk.Entry(entry_frame, bg=self.bg_light, fg=self.text_primary,
                           font=('Arial', 9), bd=0, show=show_char,
                           insertbackground=self.text_primary)
            entry.pack(fill='x', padx=10, pady=6)
            setattr(self, entry_var, entry)
        
        self.testnet_var = tk.BooleanVar(value=True)
        testnet_check = tk.Checkbutton(cred_frame, text="Use Testnet", 
                                      variable=self.testnet_var,
                                      bg=self.bg_medium, fg=self.text_primary,
                                      selectcolor=self.bg_dark,
                                      activebackground=self.bg_medium,
                                      font=('Arial', 9), bd=0)
        testnet_check.pack(anchor='w', pady=5)
        
        # Credential buttons
        cred_btn_frame = tk.Frame(cred_frame, bg=self.bg_medium)
        cred_btn_frame.pack(fill='x', pady=(5, 0))
        
        save_btn = tk.Button(cred_btn_frame, text="💾 Save", command=self.save_credentials,
                           bg=self.accent_blue, fg='#ffffff',
                           font=('Arial', 9, 'bold'), bd=0, cursor='hand2',
                           padx=15, pady=8, activebackground='#3377ee')
        save_btn.pack(side='left', fill='x', expand=True, padx=(0, 3))
        
        load_btn = tk.Button(cred_btn_frame, text="📂 Load", command=self.load_credentials,
                           bg=self.bg_light, fg=self.text_primary,
                           font=('Arial', 9, 'bold'), bd=0, cursor='hand2',
                           padx=15, pady=8, activebackground=self.accent_blue)
        load_btn.pack(side='left', fill='x', expand=True, padx=(3, 0))
        
        self.cred_status = tk.Label(cred_frame, text="", bg=self.bg_medium,
                                   fg=self.accent_green, font=('Arial', 8))
        self.cred_status.pack(pady=(5, 0))
        
    def add_trade_row(self, trade):
        """Add a trade to the active trades list with modern styling"""
        # Hide empty state
        if hasattr(self, 'empty_state'):
            self.empty_state.pack_forget()
        
        row = tk.Frame(self.trades_list_frame, bg=self.bg_light, bd=0, relief='flat')
        row.pack(fill='x', pady=3, padx=5)
        
        # Add hover effect
        def on_enter(e):
            row.config(bg=self.bg_dark)
            for widget in row.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.config(bg=self.bg_dark)
        
        def on_leave(e):
            row.config(bg=self.bg_light)
            for widget in row.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.config(bg=self.bg_light)
        
        row.bind('<Enter>', on_enter)
        row.bind('<Leave>', on_leave)
        
        # Token
        token_label = tk.Label(row, text=trade['pair'], width=15,
                              bg=self.bg_light, fg=self.accent_blue,
                              font=('Arial', 10, 'bold'), anchor='w')
        token_label.pack(side='left', padx=5, pady=10)
        token_label.bind('<Enter>', on_enter)
        token_label.bind('<Leave>', on_leave)
        
        # Entry price
        entry_label = tk.Label(row, text=f"${trade['entry_price']:.4f}", width=12,
                              bg=self.bg_light, fg=self.text_primary,
                              font=('Arial', 9), anchor='w')
        entry_label.pack(side='left', padx=5)
        entry_label.bind('<Enter>', on_enter)
        entry_label.bind('<Leave>', on_leave)
        
        # Current price
        current_label = tk.Label(row, text=f"${trade['current_price']:.4f}", width=12,
                                bg=self.bg_light, fg=self.text_primary,
                                font=('Arial', 9, 'bold'), anchor='w')
        current_label.pack(side='left', padx=5)
        current_label.bind('<Enter>', on_enter)
        current_label.bind('<Leave>', on_leave)
        trade['current_label'] = current_label
        
        # P&L
        pnl = ((trade['current_price'] - trade['entry_price']) / trade['entry_price']) * 100
        pnl_color = self.accent_green if pnl > 0 else self.accent_red
        pnl_label = tk.Label(row, text=f"{pnl:+.2f}%", width=10,
                            bg=self.bg_light, fg=pnl_color,
                            font=('Arial', 10, 'bold'), anchor='w')
        pnl_label.pack(side='left', padx=5)
        pnl_label.bind('<Enter>', on_enter)
        pnl_label.bind('<Leave>', on_leave)
        trade['pnl_label'] = pnl_label
        
        # Time held
        time_label = tk.Label(row, text="0m", width=10,
                             bg=self.bg_light, fg=self.text_secondary,
                             font=('Arial', 8), anchor='w')
        time_label.pack(side='left', padx=5)
        time_label.bind('<Enter>', on_enter)
        time_label.bind('<Leave>', on_leave)
        trade['time_label'] = time_label
        
        # Actions
        actions_frame = tk.Frame(row, bg=self.bg_light)
        actions_frame.pack(side='left', padx=5)
        actions_frame.bind('<Enter>', on_enter)
        actions_frame.bind('<Leave>', on_leave)
        
        sell_50_btn = tk.Button(actions_frame, text="50%", width=5,
                               bg=self.accent_yellow, fg='#000000',
                               font=('Arial', 8, 'bold'), bd=0, cursor='hand2',
                               activebackground='#ee9900',
                               command=lambda: self.sell_position(trade, 0.5))
        sell_50_btn.pack(side='left', padx=2)
        
        sell_all_btn = tk.Button(actions_frame, text="ALL", width=5,
                                bg=self.accent_red, fg='#ffffff',
                                font=('Arial', 8, 'bold'), bd=0, cursor='hand2',
                                activebackground='#dd3333',
                                command=lambda: self.sell_position(trade, 1.0))
        sell_all_btn.pack(side='left', padx=2)
        
        trade['row'] = row
        self.active_trades.append(trade)
        self.update_stats()
        
    def update_stats(self):
        """Update statistics bar"""
        total = len(self.active_trades)
        winning = sum(1 for t in self.active_trades if t['current_price'] > t['entry_price'])
        losing = total - winning
        
        total_pnl = 0
        for trade in self.active_trades:
            pnl = ((trade['current_price'] - trade['entry_price']) / trade['entry_price']) * 100
            total_pnl += pnl
        
        avg_pnl = total_pnl / total if total > 0 else 0
        
        self.total_trades_label.value_label.config(text=str(total))
        self.winning_trades_label.value_label.config(text=str(winning))
        self.losing_trades_label.value_label.config(text=str(losing))
        
        pnl_color = self.accent_green if avg_pnl > 0 else self.accent_red
        self.total_pnl_label.value_label.config(text=f"{avg_pnl:+.2f}%", fg=pnl_color)
    
    def update_trade_row(self, trade, current_price):
        """Update trade row with new price"""
        trade['current_price'] = current_price
        
        if 'current_label' in trade:
            trade['current_label'].config(text=f"${current_price:.4f}")
        
        if 'pnl_label' in trade:
            pnl = ((current_price - trade['entry_price']) / trade['entry_price']) * 100
            pnl_color = self.accent_green if pnl > 0 else self.accent_red
            trade['pnl_label'].config(text=f"{pnl:+.2f}%", fg=pnl_color)
        
        if 'time_label' in trade:
            time_held = (time.time() - trade['entry_time']) / 60
            trade['time_label'].config(text=f"{int(time_held)}m")
        
        self.update_stats()
        
    def remove_trade_row(self, trade):
        """Remove trade from active list"""
        if 'row' in trade:
            trade['row'].destroy()
        if trade in self.active_trades:
            self.active_trades.remove(trade)
        
    def fast_buy(self):
        """Execute fast buy"""
        if not self.credentials or not self.client:
            messagebox.showerror("Error", "Please save credentials and start bot first")
            return
        
        pair = self.fast_token_entry.get().strip()
        amount = float(self.fast_buy_amount.get())
        
        try:
            self.log(f"⚡ FAST BUY: {amount} USDT of {pair}")
            
            # Get current price
            ticker = self.client.get_ticker(pair)
            if ticker['code'] != '0':
                self.log(f"Error: {ticker['msg']}")
                return
            
            current_price = float(ticker['data'][0]['last'])
            
            # Place order
            order = self.client.place_order(pair, 'buy', 'market', amount / current_price)
            self.log(f"Order result: {order}")
            
            # Add to active trades
            trade = {
                'pair': pair,
                'entry_price': current_price,
                'current_price': current_price,
                'amount': amount / current_price,
                'entry_time': time.time()
            }
            self.add_trade_row(trade)
            
        except Exception as e:
            self.log(f"Fast buy error: {str(e)}")
            messagebox.showerror("Error", str(e))
    
    def fast_sell(self):
        """Execute fast sell for selected token"""
        pair = self.fast_token_entry.get().strip()
        
        # Find trade
        trade = next((t for t in self.active_trades if t['pair'] == pair), None)
        if not trade:
            messagebox.showwarning("Warning", f"No active position for {pair}")
            return
        
        self.sell_position(trade, 1.0)
    
    def sell_position(self, trade, percent):
        """Sell a position"""
        try:
            amount = trade['amount'] * percent
            self.log(f"⚡ SELLING {percent*100}% of {trade['pair']}: {amount:.4f}")
            
            order = self.client.place_order(trade['pair'], 'sell', 'market', amount)
            self.log(f"Order result: {order}")
            
            # Calculate profit
            pnl = ((trade['current_price'] - trade['entry_price']) / trade['entry_price']) * 100
            
            # Log to completed
            self.log_completed_trade(trade, percent, pnl)
            
            if percent >= 1.0:
                self.remove_trade_row(trade)
            else:
                trade['amount'] *= (1 - percent)
                
        except Exception as e:
            self.log(f"Sell error: {str(e)}")
            messagebox.showerror("Error", str(e))
    
    def panic_sell_all(self):
        """Panic sell all positions"""
        if not self.active_trades:
            messagebox.showinfo("Info", "No active positions")
            return
        
        if messagebox.askyesno("Confirm", "🚨 PANIC SELL ALL POSITIONS?"):
            self.log("🚨 PANIC SELL ACTIVATED")
            for trade in self.active_trades[:]:  # Copy list
                self.sell_position(trade, 1.0)
    
    def sweep_profits(self):
        """Sweep all profitable positions"""
        profitable = [t for t in self.active_trades 
                     if t['current_price'] > t['entry_price']]
        
        if not profitable:
            messagebox.showinfo("Info", "No profitable positions")
            return
        
        if messagebox.askyesno("Confirm", f"Sweep {len(profitable)} profitable positions?"):
            self.log(f"🧹 SWEEPING {len(profitable)} POSITIONS")
            for trade in profitable:
                self.sell_position(trade, 1.0)
    
    def toggle_auto_trade(self):
        """Toggle auto trade mode"""
        if self.auto_trade_enabled.get():
            self.log("🤖 AUTO TRADE ENABLED - Bot will trade automatically")
        else:
            self.log("🤖 AUTO TRADE DISABLED - Manual mode")
    
    def log_completed_trade(self, trade, percent, pnl):
        """Log completed trade"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        duration = (time.time() - trade['entry_time']) / 60
        
        msg = f"[{timestamp}] {trade['pair']} | "
        msg += f"Entry: ${trade['entry_price']:.4f} | "
        msg += f"Exit: ${trade['current_price']:.4f} | "
        msg += f"P&L: {pnl:+.2f}% | "
        msg += f"Size: {percent*100:.0f}% | "
        msg += f"Duration: {duration:.1f}min\n"
        
        self.completed_text.insert(tk.END, msg)
        self.completed_text.see(tk.END)
    
    def log(self, message):
        """Log message"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
    
    def check_credentials(self):
        """Check for saved credentials"""
        if self.auth.has_credentials():
            self.load_credentials()
    
    def save_credentials(self):
        """Save API credentials"""
        api_key = self.api_key_entry.get().strip()
        api_secret = self.api_secret_entry.get().strip()
        api_passphrase = self.api_passphrase_entry.get().strip()
        
        if not all([api_key, api_secret, api_passphrase]):
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        try:
            import json
            credentials = {
                'api_key': api_key,
                'api_secret': api_secret,
                'api_passphrase': api_passphrase,
                'use_testnet': self.testnet_var.get()
            }
            
            encrypted_data = self.auth.cipher.encrypt(json.dumps(credentials).encode())
            with open(self.auth.credentials_file, 'wb') as f:
                f.write(encrypted_data)
            
            self.credentials = credentials
            self.cred_status.config(text="✓ Saved", foreground='green')
            self.start_btn.config(state='normal')
            self.log("Credentials saved")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")
    
    def load_credentials(self):
        """Load saved credentials"""
        credentials = self.auth.login()
        if credentials:
            self.credentials = credentials
            self.api_key_entry.delete(0, tk.END)
            self.api_key_entry.insert(0, credentials['api_key'])
            self.api_secret_entry.delete(0, tk.END)
            self.api_secret_entry.insert(0, credentials['api_secret'])
            self.api_passphrase_entry.delete(0, tk.END)
            self.api_passphrase_entry.insert(0, credentials['api_passphrase'])
            self.testnet_var.set(credentials['use_testnet'])
            
            self.cred_status.config(text="✓ Loaded", foreground='green')
            self.start_btn.config(state='normal')
            self.log("Credentials loaded")
    
    def start_bot(self):
        """Start the sniper bot"""
        if not self.credentials:
            messagebox.showerror("Error", "Please save credentials first")
            return
        
        self.bot_running = True
        self.status_label.config(text="ONLINE", fg=self.accent_green)
        self.status_indicator.itemconfig(self.status_circle, fill=self.accent_green)
        self.start_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        self.fast_buy_btn.config(state='normal')
        self.fast_sell_btn.config(state='normal')
        
        self.client = OKXClient(
            self.credentials['api_key'],
            self.credentials['api_secret'],
            self.credentials['api_passphrase'],
            self.credentials['use_testnet']
        )
        self.strategy = MemecoinStrategy()
        
        self.log("🎯 SNIPER BOT ONLINE")
        self.log("Ready for fast trades")
        
        # Start monitoring thread
        self.bot_thread = threading.Thread(target=self.monitor_trades, daemon=True)
        self.bot_thread.start()
    
    def stop_bot(self):
        """Stop the sniper bot"""
        self.bot_running = False
        self.status_label.config(text="OFFLINE", fg=self.accent_red)
        self.status_indicator.itemconfig(self.status_circle, fill=self.accent_red)
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.fast_buy_btn.config(state='disabled')
        self.fast_sell_btn.config(state='disabled')
        self.log("🎯 SNIPER BOT OFFLINE")
    
    def monitor_trades(self):
        """Monitor active trades and update prices"""
        while self.bot_running:
            try:
                for trade in self.active_trades[:]:
                    # Get current price
                    ticker = self.client.get_ticker(trade['pair'])
                    if ticker['code'] == '0':
                        current_price = float(ticker['data'][0]['last'])
                        self.root.after(0, self.update_trade_row, trade, current_price)
                        
                        # Auto trade logic
                        if self.auto_trade_enabled.get():
                            pnl = ((current_price - trade['entry_price']) / trade['entry_price']) * 100
                            
                            # Auto sell conditions
                            if pnl >= 10:  # Max profit
                                self.root.after(0, self.sell_position, trade, 1.0)
                                self.log(f"🤖 AUTO SELL: {trade['pair']} at +{pnl:.2f}%")
                            elif pnl <= -5:  # Stop loss
                                self.root.after(0, self.sell_position, trade, 1.0)
                                self.log(f"🤖 AUTO STOP LOSS: {trade['pair']} at {pnl:.2f}%")
                
                time.sleep(2)  # Update every 2 seconds
                
            except Exception as e:
                self.log(f"Monitor error: {str(e)}")
                time.sleep(5)
    
    def go_back(self):
        """Go back to main menu"""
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
    root.title("Memecoin Sniper Bot")
    root.geometry("1400x800")
    
    # Custom style for danger button
    style = ttk.Style()
    style.configure('Danger.TButton', foreground='red')
    
    app = MemecoinSniperGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
