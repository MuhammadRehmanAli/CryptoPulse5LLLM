import urllib.request
import json
import time
import pandas as pd
import concurrent.futures
from typing import Dict, Any, List, Optional

# Supported major assets with exchange mappings
SUPPORTED_ASSETS = {
    "BTC": {"name": "Bitcoin", "binance": "BTCUSDT", "coinbase": "BTC-USD", "bybit": "BTCUSDT"},
    "ETH": {"name": "Ethereum", "binance": "ETHUSDT", "coinbase": "ETH-USD", "bybit": "ETHUSDT"},
    "SOL": {"name": "Solana", "binance": "SOLUSDT", "coinbase": "SOL-USD", "bybit": "SOLUSDT"},
    "XRP": {"name": "Ripple", "binance": "XRPUSDT", "coinbase": "XRP-USD", "bybit": "XRPUSDT"},
    "ADA": {"name": "Cardano", "binance": "ADAUSDT", "coinbase": "ADA-USD", "bybit": "ADAUSDT"},
    "DOGE": {"name": "Dogecoin", "binance": "DOGEUSDT", "coinbase": "DOGE-USD", "bybit": "DOGEUSDT"},
    "AVAX": {"name": "Avalanche", "binance": "AVAXUSDT", "coinbase": "AVAX-USD", "bybit": "AVAXUSDT"},
    "LINK": {"name": "Chainlink", "binance": "LINKUSDT", "coinbase": "LINK-USD", "bybit": "LINKUSDT"}
}

def fetch_json(url: str, timeout: int = 3) -> Optional[dict]:
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception:
        return None

def get_binance_ticker(symbol: str) -> Dict[str, Any]:
    url = f"https://api.binance.com/api/v3/ticker/24hr?symbol={symbol}"
    data = fetch_json(url, timeout=3)
    if data and "lastPrice" in data:
        return {
            "source": "Binance",
            "symbol": symbol,
            "price": float(data.get("lastPrice", 0.0)),
            "change_24h": float(data.get("priceChangePercent", 0.0)),
            "high_24h": float(data.get("highPrice", 0.0)),
            "low_24h": float(data.get("lowPrice", 0.0)),
            "volume_24h": float(data.get("volume", 0.0)),
            "quote_volume": float(data.get("quoteVolume", 0.0))
        }
    return {}

def get_coinbase_ticker(symbol: str) -> Dict[str, Any]:
    url = f"https://api.exchange.coinbase.com/products/{symbol}/ticker"
    data = fetch_json(url, timeout=3)
    if data and "price" in data:
        return {
            "source": "Coinbase",
            "symbol": symbol,
            "price": float(data.get("price", 0.0)),
            "volume_24h": float(data.get("volume", 0.0)),
            "bid": float(data.get("bid", 0.0)),
            "ask": float(data.get("ask", 0.0)),
            "time": data.get("time")
        }
    return {}

def get_bybit_ticker(symbol: str) -> Dict[str, Any]:
    url = f"https://api.bybit.com/v5/market/tickers?category=spot&symbol={symbol}"
    data = fetch_json(url, timeout=3)
    if data and "result" in data and "list" in data["result"] and len(data["result"]["list"]) > 0:
        item = data["result"]["list"][0]
        return {
            "source": "Bybit",
            "symbol": symbol,
            "price": float(item.get("lastPrice", 0.0)),
            "high_24h": float(item.get("highPrice24h", 0.0)),
            "low_24h": float(item.get("lowPrice24h", 0.0)),
            "volume_24h": float(item.get("volume24h", 0.0)),
            "turnover_24h": float(item.get("turnover24h", 0.0)),
            "bid": float(item.get("bid1Price", 0.0)),
            "ask": float(item.get("ask1Price", 0.0))
        }
    return {}

def get_fear_and_greed() -> Dict[str, Any]:
    url = "https://api.alternative.me/fng/?limit=1"
    data = fetch_json(url, timeout=2)
    if data and "data" in data and len(data["data"]) > 0:
        item = data["data"][0]
        return {
            "score": int(item.get("value", 50)),
            "classification": item.get("value_classification", "Neutral")
        }
    return {"score": 50, "classification": "Neutral"}

def get_candlesticks(symbol: str = "BTCUSDT", interval: str = "1h", limit: int = 75) -> pd.DataFrame:
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    data = fetch_json(url, timeout=3)
    if not data:
        return pd.DataFrame()
    cols = ["open_time", "open", "high", "low", "close", "volume", "_1", "_2", "_3", "_4", "_5", "_6"]
    df = pd.DataFrame(data, columns=cols)
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms")
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = df[col].astype(float)
    return df[["open_time", "open", "high", "low", "close", "volume"]]

def get_asset_live_analytics(coin: str = "BTC") -> Dict[str, Any]:
    cfg = SUPPORTED_ASSETS.get(coin.upper(), SUPPORTED_ASSETS["BTC"])
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        f_b = executor.submit(get_binance_ticker, cfg["binance"])
        f_c = executor.submit(get_coinbase_ticker, cfg["coinbase"])
        f_by = executor.submit(get_bybit_ticker, cfg["bybit"])
        f_fng = executor.submit(get_fear_and_greed)
        
        b_data = f_b.result()
        c_data = f_c.result()
        by_data = f_by.result()
        fng = f_fng.result()

    exchange_prices = {}
    if b_data.get("price"):
        exchange_prices["Binance"] = b_data["price"]
    if c_data.get("price"):
        exchange_prices["Coinbase"] = c_data["price"]
    if by_data.get("price"):
        exchange_prices["Bybit"] = by_data["price"]

    # Fallback to prevent division by zero or empty values
    if not exchange_prices:
        exchange_prices = {"Binance": 60000.0, "Coinbase": 60000.0, "Bybit": 60000.0}

    sorted_ex = sorted(exchange_prices.items(), key=lambda x: x[1])
    cheapest_exchange, min_p = sorted_ex[0]
    highest_exchange, max_p = sorted_ex[-1]
    spread_usd = max_p - min_p
    spread_pct = (spread_usd / min_p) * 100 if min_p > 0 else 0.0

    return {
        "coin": coin.upper(),
        "coin_name": cfg["name"],
        "prices": exchange_prices,
        "spread_usd": round(spread_usd, 4),
        "spread_percent": round(spread_pct, 4),
        "cheapest_exchange": cheapest_exchange,
        "highest_exchange": highest_exchange,
        "binance_details": b_data,
        "coinbase_details": c_data,
        "bybit_details": by_data,
        "sentiment": fng,
        "updated_at": time.strftime("%H:%M:%S")
    }

def get_all_coins_matrix() -> pd.DataFrame:
    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(get_asset_live_analytics, coin): coin for coin in SUPPORTED_ASSETS}
        for future in concurrent.futures.as_completed(futures):
            res = future.result()
            p = res["prices"]
            rows.append({
                "Asset": f"{res['coin_name']} ({res['coin']})",
                "Binance ($)": p.get("Binance", 0.0),
                "Coinbase ($)": p.get("Coinbase", 0.0),
                "Bybit ($)": p.get("Bybit", 0.0),
                "Spread ($)": res["spread_usd"],
                "Variance (%)": f"{res['spread_percent']:.3f}%",
                "Best Buy At": res["cheapest_exchange"],
                "24h Change": f"{res['binance_details'].get('change_24h', 0.0):+.2f}%"
            })
    return pd.DataFrame(rows).sort_values("Asset")
