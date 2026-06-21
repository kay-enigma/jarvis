"""
Live quotes + FX, from Yahoo Finance's public chart endpoint.

No API key; results are cached in-memory (10 min) so a Money-tab load doesn't
hammer the network or rate-limit. Everything is best-effort — a ticker that
won't resolve returns None and the caller falls back to a manual price.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Optional

_TTL = 600  # seconds
_cache: dict[str, tuple[float, float, str]] = {}  # sym -> (price, ts, currency)
_UA = "Mozilla/5.0 (compatible; Jarvis/1.0)"


def _yahoo(symbol: str) -> Optional[tuple[float, str]]:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=1d&interval=1d"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": _UA})
        with urllib.request.urlopen(req, timeout=10) as resp:
            meta = json.load(resp)["chart"]["result"][0]["meta"]
        price = meta.get("regularMarketPrice")
        currency = meta.get("currency", "USD")
        if price is None:
            return None
        return float(price), str(currency)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError):
        return None


def quote(symbol: str) -> Optional[tuple[float, str]]:
    """(price, currency) for a ticker, cached. None if unresolvable."""
    symbol = symbol.strip().upper()
    if not symbol:
        return None
    hit = _cache.get(symbol)
    if hit and (time.time() - hit[1]) < _TTL:
        return hit[0], hit[2]
    got = _yahoo(symbol)
    if got is None:
        return None
    _cache[symbol] = (got[0], time.time(), got[1])
    return got


def fx_to_cad(currency: str) -> Optional[float]:
    """How many CAD per 1 unit of `currency`. CAD->1.0; others via Yahoo."""
    currency = (currency or "USD").strip().upper()
    if currency == "CAD":
        return 1.0
    q = quote(f"{currency}CAD=X")        # e.g. USDCAD=X / CADbase
    if q is None and currency == "USD":
        q = quote("CAD=X")               # Yahoo's USD->CAD alias
    return q[0] if q else None


def clear_cache() -> None:
    _cache.clear()
