"""
Config file for config to use in the main.py file
"""
SYMBOLS = [
    "BTCUSDT",
    "ETHUSDT",
    "SOLUSDT",
]

# symbol and their coin colors
SYMBOL_ACCENTS = {
    "BTCUSDT": "#f7931a",   # bitcoin orange
    "ETHUSDT": "#627eea",   # ethereum blue
    "SOLUSDT": "#14f195",   # solana green
}

# orderbook depth is the number of bids and asks to show
ORDERBOOK_DEPTH = 10

# chart interval is the time interval for the candlestick chart
CHART_INTERVAL = "1h"
CHART_REFRESH_SEC = 5
