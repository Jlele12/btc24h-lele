# btc24h-lele

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/Jlele12/btc24h-lele/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/Jlele12/btc24h-lele/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

Long-only RSI(14) + Bollinger mean-reversion scalper for CBBTC (Coinbase Wrapped BTC) on 1-minute bars, speaking agent-fun/bars-replay/v1. It buys when Wilder RSI(14) is below 20 and the close is under the lower Bollinger band (20 bars, 3 sigmas), and sells the whole position on RSI above 70, +0.8% ROI, or a 3% stop. A full round trip costs about 26 bps, so it trades rarely and sizes each buy to its available cash.

## Run it

```sh
python3 -P -s /bot/main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
