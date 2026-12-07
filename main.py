#!/usr/bin/env python3
"""BTC Ledger Bot — diversified buy-and-hold across ETH/SOL/RAY vs BTC.

Reads one JSON candle per line on stdin, writes exactly one JSON decision
per line on stdout. All money is integer pBTC (10^-12 BTC); the bot mirrors
the harness ledger exactly so its sizing can never over-commit the balance.
Standard library only. Deterministic: no randomness, no time, no network.
"""

import json
import sys

ASSETS = ("ETH", "SOL", "RAY")
STEP_MS = 900000  # 15 minutes
START_BTC = 10 ** 12
FEE_NUM = 9970  # 0.3% fee: keep 99.7% of the fill
FEE_DEN = 10000


def is_price(value):
    """A price is a digit string of at most 20 digits."""
    return (
        isinstance(value, str)
        and 1 <= len(value) <= 20
        and value.isdigit()
    )


def parse_line(raw):
    """Return (asset, t, open, close) or None if the line is unusable."""
    try:
        obj = json.loads(raw)
    except (ValueError, TypeError):
        return None
    if not isinstance(obj, dict):
        return None
    asset = obj.get("asset")
    t = obj.get("t")
    if asset not in ASSETS:
        return None
    if not isinstance(t, int) or isinstance(t, bool):
        return None
    if not is_price(obj.get("open")) or not is_price(obj.get("close")):
        return None
    if not is_price(obj.get("high")) or not is_price(obj.get("low")):
        return None
    if not isinstance(obj.get("volume"), str):
        return None
    return asset, t, int(obj["open"]), int(obj["close"])


def main():
    balance = START_BTC          # BTC balance, int pBTC
    positions = {}               # asset -> qty (int, 10^-12 units)
    pending = {}                 # asset -> (side, amount, t)
    latest_close = {}            # asset -> latest close, int pBTC
    seen = set()
    flat = False
    peak = START_BTC

    out = sys.stdout
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            out.write('{"action": "hold"}\n')
            out.flush()
            continue

        parsed = parse_line(line)
        if parsed is None:
            out.write('{"action": "hold"}\n')
            out.flush()
            continue

        asset, t, open_px, close_px = parsed

        # 1. Resolve this asset's pending order against this candle.
        #    It filled at this candle's open iff this is the very next step.
        if asset in pending:
            side, amount, placed_t = pending.pop(asset)
            if t == placed_t + STEP_MS:
                if side == "buy":
                    # qty = floor(floor(spend*9970/10000) * 10^12 / open)
                    qty = (amount * FEE_NUM // FEE_DEN) * START_BTC // open_px
                    if qty > 0:
                        balance -= amount
                        positions[asset] = positions.get(asset, 0) + qty
                    # qty == 0: rejected, no BTC taken
                else:  # sell
                    qty = min(amount, positions.get(asset, 0))
                    if qty > 0:
                        # proceeds = floor(floor(qty*open/10^12)*9970/10000)
                        proceeds = qty * open_px // START_BTC
                        proceeds = proceeds * FEE_NUM // FEE_DEN
                        balance += proceeds
                        positions[asset] -= qty
                        if positions[asset] == 0:
                            del positions[asset]
            # else: no candle at the next step — order rejected, just dropped.

        # Record this candle's close as the asset's latest close.
        latest_close[asset] = close_px
        first_seen = asset not in seen
        seen.add(asset)

        # Total holdings E = balance + positions valued at latest closes.
        equity = balance
        for a, qty in positions.items():
            equity += qty * latest_close[a] // START_BTC
        if equity > peak:
            peak = equity

        decision = {"action": "hold"}

        # 2. Equity guard (one-way, no re-entry): more than 3% below the
        #    running peak -> flatten everything and stay flat.
        if not flat and equity * 100 < peak * 97:
            flat = True
        if flat:
            if positions.get(asset, 0) > 0:
                pending[asset] = ("sell", positions[asset], t)
                decision = {"action": "sell", "pct": 100}
        # 3. Entry: first time an asset is seen, buy 33% of holdings.
        elif first_seen:
            pending_spend = sum(
                amt for (s, amt, _) in pending.values() if s == "buy"
            )
            available = balance - pending_spend
            pct = min(33, available * 100 // equity) if equity > 0 else 0
            if pct >= 20:
                spend = equity * pct // 100
                pending[asset] = ("buy", spend, t)
                decision = {"action": "buy", "pct": pct}

        out.write(json.dumps(decision, separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
