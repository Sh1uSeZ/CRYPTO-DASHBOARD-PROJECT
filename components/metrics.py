"""
MetricsPanel: shows best bid/ask/spread and quick volume + buy ratio stats.
This panel listens to orderbook updates and periodically pulls recent klines to
approximate buy/sell ratios.
"""

import threading
import time
from tkinter import ttk
from utils.binance_api import get_klines, parse_klines


class MetricsPanel:
    def __init__(self, parent, symbol, refresh_sec=20):
        self.parent = parent
        self.symbol = symbol.upper()
        self.refresh_sec = max(10, refresh_sec)
        self.running = False

        self.frame = ttk.Frame(parent, padding=8, style="Card.TFrame")
        ttk.Label(self.frame, text=f"{self.symbol} Metrics", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 6))

        self.best_bid_label = ttk.Label(self.frame, text="Best Bid: --")
        self.best_ask_label = ttk.Label(self.frame, text="Best Ask: --")
        self.spread_label = ttk.Label(self.frame, text="Spread: --")
        self.vol_1h_label = ttk.Label(self.frame, text="1h Vol / Buy Ratio: --")
        self.vol_5m_label = ttk.Label(self.frame, text="5m Vol / Buy Ratio: --")

        for w in (
            self.best_bid_label,
            self.best_ask_label,
            self.spread_label,
            ttk.Separator(self.frame, orient="horizontal"),
            self.vol_1h_label,
            self.vol_5m_label,
        ):
            if isinstance(w, ttk.Separator):
                w.pack(fill="x", pady=6)
            else:
                w.pack(anchor="w", pady=2)

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def pack_forget(self):
        self.frame.pack_forget()

    def start(self):
        if self.running:
            return
        self.running = True
        self._start_volume_thread()

    def stop(self):
        self.running = False

    def update_best_prices(self, bids, asks):
        if not (bids or asks):
            return
        try:
            best_bid = max(bids) if bids else None
            best_ask = min(asks) if asks else None
            spread = (best_ask - best_bid) if (best_bid is not None and best_ask is not None) else None
            if best_bid is not None:
                self.best_bid_label.config(text=f"Best Bid: {best_bid:,.2f}")
            if best_ask is not None:
                self.best_ask_label.config(text=f"Best Ask: {best_ask:,.2f}")
            if spread is not None and spread >= 0:
                self.spread_label.config(text=f"Spread: {spread:,.2f}")
        except Exception as e:
            print("Metrics best-price update error:", e)

    def _start_volume_thread(self):
        def loop():
            while self.running:
                try:
                    self._update_volumes()
                except Exception as e:
                    print("Metrics volume error:", e)
                for _ in range(self.refresh_sec):
                    if not self.running:
                        break
                    time.sleep(1)

        t = threading.Thread(target=loop, daemon=True)
        t.start()

    def _update_volumes(self):
        # 1h candle (interval 1h, last candle)
        kl_1h = parse_klines(get_klines(self.symbol, interval="1h", limit=2))
        vol_1h, ratio_1h = self._vol_and_ratio(kl_1h[-1:])  # last candle only

        # 5m candle (interval 5m, last candle)
        kl_5m = parse_klines(get_klines(self.symbol, interval="5m", limit=1))
        vol_5m, ratio_5m = self._vol_and_ratio(kl_5m[-1:])

        self.parent.after(
            0,
            lambda: self._apply_volume_labels(vol_1h, ratio_1h, vol_5m, ratio_5m),
        )

    def _vol_and_ratio(self, candles):
        if not candles:
            return 0.0, 0.0
        total_vol = sum(c[5] for c in candles)
        # crude approximation: treat bullish candle volume as "buy". I think this is a good approximation.
        buy_vol = sum(c[5] for c in candles if c[4] >= c[1])
        ratio = (buy_vol / total_vol) if total_vol else 0.0
        return total_vol, ratio

    def _apply_volume_labels(self, v1h, r1h, v5m, r5m):
        self.vol_1h_label.config(text=f"1h Vol / Buy Ratio: {v1h:,.2f} | {r1h*100:,.1f}%")
        self.vol_5m_label.config(text=f"5m Vol / Buy Ratio: {v5m:,.2f} | {r5m*100:,.1f}%")

