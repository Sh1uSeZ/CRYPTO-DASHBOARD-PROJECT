"""
Display all of the tkinter components for the crypto dashboard. Includes the ticker, orderbook, metrics, and chart.
Disclaimer: These comments are not written by AI, I wrote them myself for my own understanding in my code.
"""

import tkinter as tk
from tkinter import ttk
from components.ticker import CryptoTicker
from components.orderbook import OrderBookPanel
from components.chart import CandleChartPanel
from components.metrics import MetricsPanel
from utils.theme import apply_dark_theme, accent_for_symbol, PALETTE
import config

class DashboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Crypto Dashboard")
        self.root.geometry("1200x800")

        apply_dark_theme(root)

        control = ttk.Frame(root, padding=10, style="Card.TFrame")
        control.pack(fill=tk.X, padx=8, pady=8)

        self.symbols = config.SYMBOLS.copy()
        self.active = {s: False for s in self.symbols}
        
        # --- default symbols = BTC ---

        self.active[self.symbols[0]] = True

        self.buttons = {}
        for s in self.symbols:
            btn = ttk.Checkbutton(
                control,
                text=s.replace("USDT", ""),
                command=lambda sym=s: self.toggle_symbol(sym),
                width=10
            )
            btn.pack(side=tk.LEFT, padx=6)
            self.buttons[s] = btn
            if self.active[s]:
                btn.state(["selected"])

        # --- most contents and a scrollbar ---
        container = ttk.Frame(root)
        container.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        self.canvas = tk.Canvas(container, highlightthickness=0, bg=PALETTE["bg"])
        vsb = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.content = ttk.Frame(self.canvas, padding=10, style="TFrame")
        self.canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.content.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # --- dictionary of panels per symbol ---
        self.panels = {}

        # --- build initial panels for active symbols ---
        for sym in self.symbols:
            if self.active[sym]:
                self._create_symbol_block(sym)

        # --- make a clean shutdown ---
        root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def toggle_symbol(self, symbol):
        if self.active[symbol]:
            self._destroy_symbol_block(symbol)
            self.active[symbol] = False
            self.buttons[symbol].state(["!selected"])
        else:
            self._create_symbol_block(symbol)
            self.active[symbol] = True
            self.buttons[symbol].state(["selected"])

    def _create_symbol_block(self, symbol):
        block = ttk.Frame(self.content, padding=10, style="Card.TFrame")
        block.pack(fill=tk.X, pady=(6, 12))

        # --- second row: ticker/ orderbook ---
        top_row = ttk.Frame(block)
        top_row.pack(fill=tk.X)

        accent = accent_for_symbol(symbol)
        ticker_panel = CryptoTicker(top_row, symbol, symbol.replace("USDT", "/USDT"), accent=accent)
        ticker_panel.pack(side=tk.LEFT, padx=6, fill=tk.Y)

        orderbook_panel = OrderBookPanel(top_row, symbol, depth=config.ORDERBOOK_DEPTH)
        orderbook_panel.pack(side=tk.LEFT, padx=6, fill=tk.BOTH, expand=True)

        # --- row 3-5: information and candlestick chart for each symbol ---
        lower_row = ttk.Frame(block)
        lower_row.pack(fill=tk.X, pady=(8, 0))

        metrics_panel = MetricsPanel(lower_row, symbol, refresh_sec=25)
        metrics_panel.pack(side=tk.LEFT, fill=tk.Y, padx=6)

        chart_panel = CandleChartPanel(lower_row, symbol, interval=config.CHART_INTERVAL, refresh_sec=config.CHART_REFRESH_SEC)
        chart_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6)

        self.panels[symbol] = {
            "frame": block,
            "ticker": ticker_panel,
            "orderbook": orderbook_panel,
            "metrics": metrics_panel,
            "chart": chart_panel,
        }

        # --- start updating the data ---
        ticker_panel.update_rest(symbol)
        orderbook_panel.on_book_update = lambda bids, asks: metrics_panel.update_best_prices(list(bids.keys()), list(asks.keys()))
        orderbook_panel.start()
        metrics_panel.start()
        chart_panel.start()

    def _destroy_symbol_block(self, symbol):
        info = self.panels.get(symbol)
        if not info:
            return
        try:
            info["ticker"].stop()
        except Exception:
            pass
        try:
            info["orderbook"].stop()
        except Exception:
            pass
        try:
            info["metrics"].stop()
        except Exception:
            pass
        try:
            info["chart"].stop()
        except Exception:
            pass
        info["frame"].pack_forget()
        info["frame"].destroy()
        del self.panels[symbol]

    def on_closing(self):
        # --- stop everything ---
        for info in list(self.panels.values()):
            try:
                info["ticker"].stop()
            except: pass
            try:
                info["orderbook"].stop()
            except: pass
            try:
                info["metrics"].stop()
            except: pass
            try:
                info["chart"].stop()
            except: pass
        self.root.destroy()

    def _on_mousewheel(self, event):
        # --- just scroll the canvas ---
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")


if __name__ == "__main__":
    root = tk.Tk()
    app = DashboardApp(root)
    root.mainloop()
