"""
Portfolio compute.

Turns holdings + cash + debt into a net-worth picture, everything in CAD:

    each holding   ticker · qty · live price (native) · value (CAD)
    stocks_cad     sum of holding values
    net_worth_cad  cash + stocks - debt
    deposits vs current   net_deposits_cad against current investment value,
                          i.e. how the investments are actually doing

Prices come from prices.quote() (live, falling back to a holding's
manual_price); FX from prices.fx_to_cad(). Anything that won't resolve is
flagged `unresolved` rather than silently dropped.
"""

from __future__ import annotations

from . import prices
from .schema import JarvisState


def _holding_value(h) -> dict:
    # An explicit manual price is an override; otherwise price live, and only
    # fall back to "unresolved" when neither is available.
    if h.manual_price is not None:
        price, currency, source = h.manual_price, h.currency, "manual"
    else:
        live = prices.quote(h.ticker)
        if live is not None:
            price, currency, source = live[0], live[1], "live"
        else:
            price, currency, source = None, h.currency, "unresolved"

    fx = prices.fx_to_cad(currency) if price is not None else None
    value_native = price * h.quantity if price is not None else None
    value_cad = value_native * fx if (value_native is not None and fx is not None) else None
    return {
        "id": h.id, "ticker": h.ticker, "quantity": h.quantity,
        "currency": currency, "price": round(price, 2) if price is not None else None,
        "source": source,
        "value_native": round(value_native, 2) if value_native is not None else None,
        "value_cad": round(value_cad, 2) if value_cad is not None else None,
    }


def compute(state: JarvisState) -> dict:
    p = state.profile
    rows = [_holding_value(h) for h in state.holdings]
    stocks_cad = round(sum(r["value_cad"] or 0 for r in rows), 2)
    unresolved = [r["ticker"] for r in rows if r["source"] == "unresolved"]

    cash, debt, deposits = p.cash_cad, p.debt_cad, p.net_deposits_cad
    net_worth = round(cash + stocks_cad - debt, 2)
    gain = round(stocks_cad - deposits, 2)
    gain_pct = round(gain / deposits * 100, 1) if deposits else None

    return {
        "holdings": rows,
        "stocks_cad": stocks_cad,
        "cash_cad": cash,
        "debt_cad": debt,
        "net_deposits_cad": deposits,
        "current_value_cad": stocks_cad,      # current market value of investments
        "gain_cad": gain,                      # current - deposits
        "gain_pct": gain_pct,
        "net_worth_cad": net_worth,
        "unresolved": unresolved,
        "currency": "CAD",
    }
