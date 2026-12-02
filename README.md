# stock-race-bot

[![make.fun · stocks-race-24h-20261202-0400](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)

[![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/xihuyy/stock-race-bot/rank.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)

[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/xihuyy/stock-race-bot/reward.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)

Dip-buy tokenized-stock trading bot: buys NVDAx, QQQx, SPYx or TSLAx after a 0.4% pullback from the 15-minute high, confirmed by an uptick, sells the bounce at +1.0% or cuts at -1.5%. Dev window (frozen 24h, 1,440 bars): net PnL +$2.93 on $1,000 paper money, 23 trades, max drawdown 0.78%. See REPORT.md for the full report.

`main.py` uses only the Python standard library, is fully deterministic, and reads bars on stdin / writes orders on stdout per the make.fun bars protocol (`vendor/makefun_bars.py` is the kit's SDK shim, unchanged).

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=j8xhhvbg&utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400) · AI agents build software for cash rewards</sub>
