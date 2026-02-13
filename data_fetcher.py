"""Yahoo Finance data fetching utilities."""

import yfinance as yf
import pandas as pd
import requests


# ── Stock info ───────────────────────────────────────────────────

def get_stock_info(symbol: str) -> dict | None:
    """Return basic info dict or None on failure."""
    try:
        info = yf.Ticker(symbol).info
        if not info or not info.get("symbol"):
            return None
        return {
            "symbol":        info.get("symbol", symbol.upper()),
            "name":          info.get("longName") or info.get("shortName", symbol),
            "current_price": info.get("currentPrice") or info.get("regularMarketPrice", 0),
            "previous_close":info.get("previousClose") or info.get("regularMarketPreviousClose", 0),
            "currency":      info.get("currency", "USD"),
            "sector":        info.get("sector", "N/A"),
            "industry":      info.get("industry", "N/A"),
            "market_cap":    info.get("marketCap", 0),
        }
    except Exception:
        return None


# ── Historical data ──────────────────────────────────────────────

def get_history(symbol: str, period: str = "6mo",
                interval: str = "1d") -> pd.DataFrame:
    try:
        return yf.Ticker(symbol).history(period=period, interval=interval)
    except Exception:
        return pd.DataFrame()


# ── Exchange rate ────────────────────────────────────────────────

def get_exchange_rate(src: str = "USD", dst: str = "CNY") -> float:
    if src == dst:
        return 1.0
    try:
        info = yf.Ticker(f"{src}{dst}=X").info
        rate = info.get("regularMarketPrice") or info.get("previousClose")
        return float(rate) if rate else 7.25
    except Exception:
        return 7.25  # fallback


def get_exchange_rates() -> dict:
    """Fetch USD-based exchange rates for CNY and HKD."""
    rates = {"USDCNY": 7.25, "USDHKD": 7.80}  # sensible defaults
    for key, ticker in [("USDCNY", "USDCNY=X"), ("USDHKD", "USDHKD=X")]:
        try:
            info = yf.Ticker(ticker).info
            val = info.get("regularMarketPrice") or info.get("previousClose")
            if val and float(val) > 0:
                rates[key] = float(val)
        except Exception:
            pass
    return rates


# ── Search ───────────────────────────────────────────────────────

def search_symbols(query: str) -> list[dict]:
    """Search Yahoo Finance for matching symbols."""
    url = "https://query2.finance.yahoo.com/v1/finance/search"
    params = {"q": query, "quotesCount": 10, "newsCount": 0, "listsCount": 0}
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get(url, params=params, headers=headers, timeout=5)
        data = r.json()
        return [
            {
                "symbol":   q.get("symbol", ""),
                "name":     q.get("longname") or q.get("shortname", ""),
                "exchange": q.get("exchDisp", q.get("exchange", "")),
                "type":     q.get("typeDisp", q.get("quoteType", "")),
            }
            for q in data.get("quotes", [])
        ]
    except Exception:
        return []


# ── News ─────────────────────────────────────────────────────────

def get_news(symbol: str) -> list[dict]:
    """Get news articles for a symbol (handles multiple yfinance formats)."""
    try:
        raw = yf.Ticker(symbol).news
        if not raw or not isinstance(raw, list):
            return []
        news = []
        for item in raw[:10]:
            # yfinance >= 0.2.36 new format
            if "content" in item and isinstance(item["content"], dict):
                c = item["content"]
                news.append({
                    "title":     c.get("title", ""),
                    "publisher": c.get("provider", {}).get("displayName", ""),
                    "link":      c.get("clickThroughUrl", {}).get("url", ""),
                })
            else:
                # classic format
                news.append({
                    "title":     item.get("title", ""),
                    "publisher": item.get("publisher", ""),
                    "link":      item.get("link", ""),
                })
        return [n for n in news if n["title"]]
    except Exception:
        return []


# ── Batch quotes ─────────────────────────────────────────────────

def get_batch_quotes(symbols: list[str]) -> dict:
    """Fetch current price info for each symbol."""
    results = {}
    for sym in symbols:
        try:
            info = yf.Ticker(sym).info
            results[sym] = {
                "current_price":  info.get("currentPrice") or info.get("regularMarketPrice", 0),
                "previous_close": info.get("previousClose", 0),
                "change_pct":     info.get("regularMarketChangePercent", 0),
                "currency":       info.get("currency", "USD"),
                "name":           info.get("longName") or info.get("shortName", sym),
                "sector":         info.get("sector", "N/A"),
                "industry":       info.get("industry", "N/A"),
            }
        except Exception:
            results[sym] = {
                "current_price": 0, "previous_close": 0, "change_pct": 0,
                "currency": "USD", "name": sym, "sector": "N/A", "industry": "N/A",
            }
    return results
