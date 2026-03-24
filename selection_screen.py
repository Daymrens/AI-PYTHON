import tkinter as tk
from tkinter import ttk


class SelectionScreen:
    def __init__(self, root, on_select):
        self.root = root
        self.on_select = on_select
        self.selected_mode = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main container
        container = ttk.Frame(self.root)
        container.pack(fill='both', expand=True)
        
        # Title
        title_frame = ttk.Frame(container)
        title_frame.pack(pady=50)
        
        ttk.Label(title_frame, text="OKX Trading Bot", 
                 font=('Arial', 28, 'bold')).pack()
        ttk.Label(title_frame, text="Select Trading Mode", 
                 font=('Arial', 14), foreground='gray').pack(pady=10)
        
        # Selection cards
        cards_frame = ttk.Frame(container)
        cards_frame.pack(pady=30)
        
        # Crypto Trading Card
        crypto_card = ttk.Frame(cards_frame, relief='raised', borderwidth=2)
        crypto_card.pack(side='left', padx=20)
        
        crypto_inner = ttk.Frame(crypto_card)
        crypto_inner.pack(padx=30, pady=30)
        
        ttk.Label(crypto_inner, text="📊", font=('Arial', 36)).pack(pady=5)
        ttk.Label(crypto_inner, text="Crypto Trading", 
                 font=('Arial', 14, 'bold')).pack(pady=5)
        ttk.Label(crypto_inner, text="RSI-based strategy\nfor stable cryptocurrencies", 
                 font=('Arial', 9), foreground='gray', justify='center').pack(pady=5)
        
        features = ["• RSI Indicator", "• Conservative approach", "• BTC, ETH, etc."]
        for feature in features:
            ttk.Label(crypto_inner, text=feature, font=('Arial', 8)).pack(anchor='w', pady=1)
        
        ttk.Button(crypto_inner, text="Select Crypto Mode", 
                  command=lambda: self.select_mode('crypto')).pack(pady=15, fill='x')
        
        # Memecoin Trading Card
        meme_card = ttk.Frame(cards_frame, relief='raised', borderwidth=2)
        meme_card.pack(side='left', padx=20)
        
        meme_inner = ttk.Frame(meme_card)
        meme_inner.pack(padx=30, pady=30)
        
        ttk.Label(meme_inner, text="🚀", font=('Arial', 36)).pack(pady=5)
        ttk.Label(meme_inner, text="Memecoin Trading", 
                 font=('Arial', 14, 'bold')).pack(pady=5)
        ttk.Label(meme_inner, text="Aggressive momentum strategy\nfor high-volatility memecoins", 
                 font=('Arial', 9), foreground='gray', justify='center').pack(pady=5)
        
        features = ["• Volume spike detection", "• Stop loss & take profit", "• DOGE, SHIB, PEPE, etc."]
        for feature in features:
            ttk.Label(meme_inner, text=feature, font=('Arial', 8)).pack(anchor='w', pady=1)
        
        ttk.Button(meme_inner, text="Select Memecoin Mode", 
                  command=lambda: self.select_mode('memecoin')).pack(pady=15, fill='x')
        
        # DEX Memecoin Trading Card (NEW!)
        dex_card = ttk.Frame(cards_frame, relief='raised', borderwidth=2)
        dex_card.pack(side='left', padx=20)
        
        dex_inner = ttk.Frame(dex_card)
        dex_inner.pack(padx=30, pady=30)
        
        ttk.Label(dex_inner, text="🔥", font=('Arial', 36)).pack(pady=5)
        ttk.Label(dex_inner, text="DEX Memecoin", 
                 font=('Arial', 14, 'bold')).pack(pady=5)
        ttk.Label(dex_inner, text="On-chain trading of ANY\nSolana memecoin via DEX", 
                 font=('Arial', 9), foreground='gray', justify='center').pack(pady=5)
        
        features = ["• GMGN trending data", "• OKX DEX aggregation", "• Any Solana token"]
        for feature in features:
            ttk.Label(dex_inner, text=feature, font=('Arial', 8)).pack(anchor='w', pady=1)
        
        ttk.Button(dex_inner, text="Select DEX Mode", 
                  command=lambda: self.select_mode('dex')).pack(pady=15, fill='x')
        
        # Footer
        footer = ttk.Label(container, text="⚠️ Warning: Trading cryptocurrencies carries significant risk. Start with small amounts.", 
                          font=('Arial', 9), foreground='orange')
        footer.pack(side='bottom', pady=20)
        
    def select_mode(self, mode):
        self.selected_mode = mode
        self.on_select(mode)
