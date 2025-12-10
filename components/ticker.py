"""
Shows live price (WebSocket) + 24h stats (REST).
Auto-starts WS when update_rest() first runs.
"""

import tkinter as tk
from tkinter import ttk
from utils.theme import PALETTE
from utils.binance_api import get_price, get_24h_stats
from websocket import WebSocketApp
import json
import threading

class CryptoTicker:
    def __init__(self, parent, symbol, display_name, accent="#3b82f6"):
        self.parent = parent
        self.symbol = symbol.upper()
        self.display_name = display_name
        self.is_active = False
        self.ws = None
        self.ws_thread = None
        self.accent = accent

        self.frame = tk.Frame(parent, relief="flat", bg=PALETTE["card"], padx=10, pady=10)
        # Title card style
        self.title = ttk.Label(self.frame, text=self.display_name, font=("Arial", 14, "bold"), foreground=self.accent, background=PALETTE["card"])
        self.title.pack(anchor="w")

        self.price_label = tk.Label(self.frame, text="--,---", font=("Arial", 28, "bold"), bg=PALETTE["card"], fg=self.accent)
        self.price_label.pack(anchor="w", pady=(8,2))

        self.change_label = ttk.Label(self.frame, text="--", font=("Arial", 11), background=PALETTE["card"])
        self.change_label.pack(anchor="w")

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def pack_forget(self):
        self.frame.pack_forget()

    # REST updater (24h stats)
    def update_rest(self, symbol, refresh_ms=5000):
        try:
            price = get_price(symbol)
        except Exception as e:
            price = None
            print("REST price error:", e)

        try:
            stats = get_24h_stats(symbol)
        except Exception as e:
            stats = None
            print("REST stats error:", e)

        if price is not None:
            self.price_label.config(text=f"{price:,.2f}")

        if stats:
            change = stats.get("priceChange", 0.0)
            pct = stats.get("priceChangePercent", 0.0)
            color = "#22c55e" if change >= 0 else "#ef4444"
            sign = "+" if change >= 0 else ""
            self.change_label.config(text=f"{sign}{change:,.2f} ({sign}{pct:.2f}%)", foreground=color)

        if not self.is_active:
            self.start()

        self.parent.after(refresh_ms, lambda: self.update_rest(symbol, refresh_ms))

    def _on_message(self, ws, message):
        try:
            data = json.loads(message)
            price = float(data.get("c", 0.0))
            change = float(data.get("p", 0.0))
            pct = float(data.get("P", 0.0))
            self.parent.after(0, self._update_display, price, change, pct)
        except Exception as e:
            print("WS parse error:", e)

    def _update_display(self, price, change, percent):
        if not self.is_active:
            return
        color = "#22c55e" if change >= 0 else "#ef4444"
        self.price_label.config(text=f"{price:,.2f}", fg=color)
        sign = "+" if change >= 0 else ""
        self.change_label.config(text=f"{sign}{change:,.2f} ({sign}{percent:.2f}%)", foreground=color)

    def _on_error(self, ws, err):
        print(f"{self.symbol} WS error:", err)

    def _on_close(self, ws, code, msg):
        print(f"{self.symbol} WS closed")

    def _on_open(self, ws):
        print(f"{self.symbol} WS connected")

    def start(self):
        if self.is_active:
            return
        self.is_active = True
        ws_url = f"wss://stream.binance.com:9443/ws/{self.symbol.lower()}@ticker"
        self.ws = WebSocketApp(
            ws_url,
            on_message=self._on_message,
            on_error=self._on_error,
            on_close=self._on_close,
            on_open=self._on_open,
        )
        self.ws_thread = threading.Thread(target=self.ws.run_forever, daemon=True)
        self.ws_thread.start()

    def stop(self):
        self.is_active = False
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
            self.ws = None
