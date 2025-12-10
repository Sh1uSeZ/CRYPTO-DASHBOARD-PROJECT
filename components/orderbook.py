# components/orderbook.py
"""
Loads an initial REST depth snapshot, then subscribes to the Binance depth WebSocket to keep bids/asks updated. Renders two Treeviews (bids/asks) 
and emits a callback with current bids/asks so metrics can use best bid/ask.
"""

import tkinter as tk
from tkinter import ttk
from utils.binance_api import get_orderbook_snapshot
from websocket import WebSocketApp
import json
import threading

class OrderBookPanel:
    def __init__(self, parent, symbol, depth=10):
        self.parent = parent
        self.symbol = symbol.upper()
        self.depth = depth
        self.frame = ttk.Frame(parent, relief="flat", padding=10)
        ttk.Label(self.frame, text=f"Order Book ({self.symbol})", font=("Arial", 12, "bold")).pack(anchor="w")
        inner = ttk.Frame(self.frame)
        inner.pack(fill=tk.BOTH, expand=True)
        self.bids_tree = ttk.Treeview(inner, columns=("price","qty"), show="headings", height=depth)
        self.asks_tree = ttk.Treeview(inner, columns=("price","qty"), show="headings", height=depth)
        for t in (self.bids_tree, self.asks_tree):
            t.heading("price", text="Price")
            t.heading("qty", text="Qty")
        self.bids_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,6))
        self.asks_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.bids = {}
        self.asks = {}
        self.ws = None
        self.ws_thread = None
        self.running = False
        self.on_book_update = None

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def pack_forget(self):
        self.frame.pack_forget()

    def _load_snapshot(self):
        try:
            data = get_orderbook_snapshot(self.symbol, limit=self.depth)
            self.bids = {float(p): float(q) for p,q in data.get("bids", [])}
            self.asks = {float(p): float(q) for p,q in data.get("asks", [])}
            self._refresh_trees()
            self._emit_book_update()
        except Exception as e:
            print("Orderbook snapshot error:", e)

    def _refresh_trees(self):
        for t in (self.bids_tree, self.asks_tree):
            for i in t.get_children():
                t.delete(i)
        bids_sorted = sorted(self.bids.items(), key=lambda x: -x[0])[:self.depth]
        asks_sorted = sorted(self.asks.items(), key=lambda x: x[0])[:self.depth]
        for p,q in bids_sorted:
            self.bids_tree.insert("", "end", values=(f"{p:,.2f}", f"{q:,.6f}"))
        for p,q in asks_sorted:
            self.asks_tree.insert("", "end", values=(f"{p:,.2f}", f"{q:,.6f}"))
        self._emit_book_update()

    def _emit_book_update(self):
        if callable(self.on_book_update):
            try:
                self.on_book_update(self.bids, self.asks)
            except Exception as e:
                print("Orderbook callback error:", e)

    def _on_message(self, ws, message):
        """
        Depth stream sends incremental updates; Binance depth message contains:
         - 'b' bids to update, 'a' asks to update
        Each is list of [price, qty]
        """
        try:
            data = json.loads(message)
            if 'b' in data:
                for price, qty in data['b']:
                    p = float(price)
                    q = float(qty)
                    if q == 0:
                        self.bids.pop(p, None)
                    else:
                        self.bids[p] = q
            if 'a' in data:
                for price, qty in data['a']:
                    p = float(price)
                    q = float(qty)
                    if q == 0:
                        self.asks.pop(p, None)
                    else:
                        self.asks[p] = q
            self.parent.after(0, self._refresh_trees)
        except Exception as e:
            print("Orderbook WS parse error:", e)

    def _on_error(self, ws, err):
        print("OrderBook WS error:", err)

    def _on_close(self, ws, code, msg):
        print("OrderBook WS closed")

    def start(self):
        if self.running:
            return
        self.running = True
        self._load_snapshot()
        ws_url = f"wss://stream.binance.com:9443/ws/{self.symbol.lower()}@depth"
        self.ws = WebSocketApp(
            ws_url,
            on_message=self._on_message,
            on_error=self._on_error,
            on_close=self._on_close,
        )
        self.ws_thread = threading.Thread(target=self.ws.run_forever, daemon=True)
        self.ws_thread.start()

    def stop(self):
        self.running = False
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
            self.ws = None
