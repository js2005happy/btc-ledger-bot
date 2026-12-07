# Strategy

This bot is a plain diversified buy-and-hold across ETH, SOL, and RAY,
priced against BTC — no signals, no leverage, no re-entry.

**What it does**

- The first time it sees each asset, it buys 33% of total holdings. Three
  buys invest about 99% of the 1 BTC; roughly 1% stays in BTC.
- After that it just holds. There are no indicators, no timers, no
  rebalancing, no second entries.

**Ledger mirror**

The bot keeps its own exact-integer copy of the harness ledger: BTC
balance, positions, pending orders, and latest closes, all in pBTC
(10^-12 BTC). A pending order is resolved on the next candle for that
asset — if the next candle is exactly one 15-minute step later, the order
fills at that candle's open with the 0.3% fee; otherwise it was rejected
and is dropped. Sizing is computed from the mirrored balance minus the
spends of pending buys, so it can never over-commit the BTC balance.

**The 3% equity guard**

After every candle the bot compares total equity against its running peak.
If equity falls more than 3% below the peak, it sells everything — the
current asset right away, the other two on their next lines in the same
step — and then stays flat for the rest of the run. The guard is one-way:
once flat, the bot never buys again.

**Other properties**

- Deterministic: the same input lines always give the same decisions.
- Standard library only, no network, no files, no clock.
- Dev score about 1.054 BTC on the Dec 1–4 practice window. That is a
  practice-window number only; it says nothing about the final window.
