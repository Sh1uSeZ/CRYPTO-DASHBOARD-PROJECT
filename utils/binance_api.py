"""
for rest api calls to binance, and rest functions to parse the data.
"""

import requests
BASE_REST = "https://api.binance.com/api/v3"

def get_price(symbol):
    url = f"{BASE_REST}/ticker/price"
    resp = requests.get(url, params={"symbol": symbol}, timeout=8)
    resp.raise_for_status()
    return float(resp.json().get("price", 0.0))

def get_24h_stats(symbol):
    url = f"{BASE_REST}/ticker/24hr"
    resp = requests.get(url, params={"symbol": symbol}, timeout=8)
    resp.raise_for_status()
    d = resp.json()
    return {
        "lastPrice": float(d.get("lastPrice", 0)),
        "priceChange": float(d.get("priceChange", 0)),
        "priceChangePercent": float(d.get("priceChangePercent", 0)),
        "volume": float(d.get("volume", 0)),
        "quoteVolume": float(d.get("quoteVolume", 0)),
        "takerBuyBaseVolume": float(d.get("takerBuyBaseAssetVolume", 0)),
        "takerBuyQuoteVolume": float(d.get("takerBuyQuoteAssetVolume", 0)),
        "bidPrice": float(d.get("bidPrice", 0)),
        "askPrice": float(d.get("askPrice", 0)),
        "highPrice": float(d.get("highPrice", 0)),
        "lowPrice": float(d.get("lowPrice", 0)),
    }

def get_orderbook_snapshot(symbol, limit=10):
    url = f"{BASE_REST}/depth"
    resp = requests.get(url, params={"symbol": symbol, "limit": limit}, timeout=8)
    resp.raise_for_status()
    return resp.json()

def get_klines(symbol, interval="1h", limit=200):
    url = f"{BASE_REST}/klines"
    resp = requests.get(url, params={"symbol": symbol, "interval": interval, "limit": limit}, timeout=10)
    resp.raise_for_status()
    return resp.json()


def parse_klines(klines):
    """
    Convert Binance kline rows into float tuples. Found on binance api documentation.
    """
    parsed = []
    for k in klines:
        try:
            parsed.append([k[0], float(k[1]), float(k[2]), float(k[3]), float(k[4]), float(k[5])])
        except (TypeError, ValueError):
            continue
    return parsed
