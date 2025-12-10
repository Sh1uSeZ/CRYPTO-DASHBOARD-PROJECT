"""
Mostly here is a candlestick chart that is embedded in Tkinter.
Uses REST to load historical candles and refreshes every N seconds.
"""

import tkinter as tk
from tkinter import ttk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib import patches
from utils.binance_api import get_klines, parse_klines
import threading
import time
import datetime as dt

class CandleChartPanel:
    def __init__(self, parent, symbol, interval="1h", refresh_sec=5):
        self.parent = parent
        self.symbol = symbol.upper()
        self.interval = interval
        self.refresh_sec = refresh_sec
        self.running = False

        self.frame = ttk.Frame(parent, relief="flat", padding=8)
        ttk.Label(self.frame, text=f"LIVE STOCK : {self.symbol} {self.interval.upper()} Candlestick", font=("Arial", 12, "bold")).pack(anchor="w")

        self.fig = Figure(figsize=(6,3), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # data container
        self.ohlc = []

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def pack_forget(self):
        self.frame.pack_forget()

    def start(self):
        if self.running:
            return
        self.running = True
        # load
        self._load_and_draw()
        # start timer to refresh the chart
        self._start_timer()

    def stop(self):
        self.running = False

    def _start_timer(self):
        def loop():
            while self.running:
                time.sleep(self.refresh_sec)
                try:
                    self._load_and_draw()
                except Exception as e:
                    print("Chart refresh error:", e)
        t = threading.Thread(target=loop, daemon=True)
        t.start()

    def _load_and_draw(self):
        # Fetch last 200 candles
        klines = get_klines(self.symbol, interval=self.interval, limit=120)
        if not klines:
            return
        self.ohlc = parse_klines(klines)
        if not self.ohlc:
            return
        self._draw_candles()

    def _draw_candles(self):
        self.ax.clear()
        dark_bg = "#000000"
        text_color = "#e5e7eb"
        grid_color = "#1f2937"
        self.fig.patch.set_facecolor(dark_bg)
        self.ax.set_facecolor(dark_bg)
        closes = [o[4] for o in self.ohlc]
        opens = [o[1] for o in self.ohlc]
        highs = [o[2] for o in self.ohlc]
        lows = [o[3] for o in self.ohlc]

        xs = list(range(len(self.ohlc)))
        body_width = 0.6

        for x, candle in zip(xs, self.ohlc):
            _, o, h, l, c, _ = candle
            color = "#2ecc71" if c >= o else "#e74c3c"
            self.ax.plot([x, x], [l, h], color=color, linewidth=1)
            body_low = min(o, c)
            height = max(abs(c - o), 0.0001)
            rect = patches.Rectangle((x - body_width/2, body_low), body_width, height, facecolor=color, edgecolor=color, linewidth=1)
            self.ax.add_patch(rect)

        self.ax.set_xlim(-1, len(xs))
        self.ax.set_ylabel("Price", color=text_color)
        self.ax.set_xlabel("Last candles", color=text_color)
        step = max(1, len(xs)//8)
        tick_positions = xs[::step]
        tick_labels = [dt.datetime.fromtimestamp(self.ohlc[i][0]/1000).strftime("%m-%d %H:%M") for i in tick_positions]
        self.ax.set_xticks(tick_positions)
        self.ax.set_xticklabels(tick_labels, rotation=30, ha="right", color=text_color)
        self.ax.tick_params(axis="y", colors=text_color)
        self.ax.tick_params(axis="x", colors=text_color)
        self.ax.grid(True, linestyle="--", alpha=0.3, color=grid_color)
        for spine in self.ax.spines.values():
            spine.set_color(grid_color)
        self.fig.tight_layout()
        self.canvas.draw()
