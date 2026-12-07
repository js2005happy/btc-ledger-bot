# BTC Ledger Bot

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/js2005happy/btc-ledger-bot/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/js2005happy/btc-ledger-bot/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A trading bot for the make.fun "BTC Ledger" bounty. It reads 15-minute
candles for ETH, SOL, and RAY (priced in pBTC against BTC) on stdin, one
JSON object per line, and writes one JSON decision per line on stdout:
`hold`, or `buy`/`sell` with a percentage.

How it decides: the first time it sees each asset it buys 33% of total
holdings, so about 99% of the 1 BTC ends up spread across the three
assets. After that it holds, tracking its own exact-integer mirror of the
harness ledger so sizing never over-commits the balance. If total equity
ever falls more than 3% below its running peak, it sells everything and
stays flat for the rest of the run. No signals, no leverage, no re-entry,
fully deterministic.

Run it locally with:

```
python3 main.py
```

It reads candle lines on stdin and prints one decision line per input
line until EOF. Dev score about 1.054 BTC on the Dec 1–4 practice window.
