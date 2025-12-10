"""
Small helpers / UI for indicators (SMA/EMA/RSI).
"""

from tkinter import ttk

class IndicatorBox:
    def __init__(self, parent):
        self.frame = ttk.Frame(parent, padding=6)
        ttk.Label(self.frame, text="Indicators", font=("Arial", 11, "bold")).pack(anchor="w")
        self.sma_label = ttk.Label(self.frame, text="SMA(20): --")
        self.ema_label = ttk.Label(self.frame, text="EMA(50): --")
        self.rsi_label = ttk.Label(self.frame, text="RSI(14): --")
        for w in (self.sma_label, self.ema_label, self.rsi_label):
            w.pack(anchor="w", pady=2)

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)
