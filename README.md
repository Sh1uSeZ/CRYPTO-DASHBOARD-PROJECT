# Crypto Dashboard

A desktop crypto dashboard built with Python + Tkinter that streams live Binance market data. View per-symbol tickers, depth, key metrics, and a live candlestick chart in a dark, card-based UI.

## Features
- Symbol selector to toggle BTC/ETH/SOL panels.
- Live ticker with WebSocket price updates and REST-based 24h stats.
- Order book with snapshot + streaming depth (bids/asks tables).
- Metrics cards showing best bid/ask/spread and quick 1h/5m volume + buy-ratio estimates.
- Matplotlib candlestick chart refreshed on a timer.
- Scrollable layout with per-symbol accent colors (BTC orange, ETH blue, SOL green) on a dark theme.

## Demo & Screenshots

### Video Demonstration
Watch the full demo video to see the app in action:

📹 [Demo Video](Images_and_video/Demo.mp4)

*Note: Click the link above to view the demonstration video showing all features of the crypto dashboard.*

### Screenshots

**Bitcoin (BTC) Dashboard:**
![BTC Dashboard](Images_and_video/BTCimages.png)

**Ethereum (ETH) Dashboard:**
![ETH Dashboard](Images_and_video/ETHimages.png)

**Solana (SOL) Dashboard:**
![SOL Dashboard](Images_and_video/SOLimages.png)

## Project Structure
- `main.py` — Application entry; builds the window, symbol toggles, scrollable content, and per-symbol panels.
- `config.py` — Symbols, order book depth, chart interval/refresh, and accent colors.
- `utils/binance_api.py` — Thin REST helpers (price, 24h stats, order book snapshot, klines).
- `utils/theme.py` — Dark theme palette and per-symbol accent helper.
- `components/ticker.py` — Live ticker widget (REST + WebSocket).
- `components/orderbook.py` — Order book widget (REST snapshot + WebSocket updates).
- `components/metrics.py` — Metrics widget (best bid/ask/spread + volume/buy ratios).
- `components/chart.py` — Embedded Matplotlib candlestick chart.
- `components/indicators.py` — Placeholder for future indicator UI.
- `requirements.txt` — Python dependencies.

## Prerequisites
- Python 3.11+ (standard installer with Tkinter included).
- Internet access (Binance public REST/WebSocket endpoints).

## Installation
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run
```bash
python main.py
```

### Quick start (fresh machine)
1) Install Python 3.11+ (standard installer with Tkinter; check “Add Python to PATH”).  
2) In a terminal from the project folder:
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```
That’s it—UI should open with live Binance data.

## Configuration
Edit `config.py` to change:
- `SYMBOLS`: list of pairs to show.
- `ORDERBOOK_DEPTH`: number of levels per side.
- `CHART_INTERVAL`, `CHART_REFRESH_SEC`: candle interval and refresh cadence.
- `SYMBOL_ACCENTS`: per-symbol accent colors.

## Notes
- Binance WebSocket URLs are hardcoded for the default symbols; ensure the symbols you set are supported.
- If you use a minimal Python build without Tkinter, install a full Python distribution.

