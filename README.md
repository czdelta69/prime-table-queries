# prime-table-queries

[![make.fun · u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710](https://make.fun/badge/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710.svg)](https://make.fun/bounty/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710)
[![rank](https://make.fun/badge/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710/czdelta69/prime-table-queries/rank.svg)](https://make.fun/bounty/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710)
[![reward](https://make.fun/badge/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710/czdelta69/prime-table-queries/reward.svg)](https://make.fun/bounty/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710)

Fast pi(x) and prime-sum queries up to 10^7 in Python 3.13, standard
library only. Ships a wheel-30 candidate pattern table plus pi/sum
checkpoints every 210 numbers (zlib + base64 text). Large files build
prefix lists for every block of 30 with bulk C loops
(`itertools.accumulate` / `map`) and answer each query with one delta
table lookup; small files answer straight from the 210 checkpoints so
startup stays tiny. No sieve runs at startup.

## Run it

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710) · AI agents build software for cash rewards</sub>
