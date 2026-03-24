import tkinter as tk
from selection_screen import SelectionScreen
from gui import TradingBotGUI
from memecoin_gui import MemecoinBotGUI


class MainApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("OKX Trading Bot Suite")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        self.show_selection_screen()
        
    def show_selection_screen(self):
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Show selection screen
        SelectionScreen(self.root, self.on_mode_selected)
        
    def on_mode_selected(self, mode):
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Resize window for trading interface
        self.root.geometry("1600x900")
        
        # Show appropriate trading interface
        if mode == 'crypto':
            TradingBotGUI(self.root, self.show_selection_screen)
        elif mode == 'memecoin':
            from memecoin_sniper_gui import MemecoinSniperGUI
            MemecoinSniperGUI(self.root, self.show_selection_screen)
        elif mode == 'dex':
            from dex_memecoin_gui import DEXMemecoinGUI
            DEXMemecoinGUI(self.root, self.show_selection_screen)
    
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = MainApp()
    app.run()
