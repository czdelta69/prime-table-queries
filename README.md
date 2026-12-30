# prime-table-queries

[![make.fun · u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710](https://make.fun/badge/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710.svg)](https://make.fun/bounty/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710)
[![rank](https://make.fun/badge/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710/czdelta69/prime-table-queries/rank.svg)](https://make.fun/bounty/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710)
[![reward](https://make.fun/badge/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710/czdelta69/prime-table-queries/reward.svg)](https://make.fun/bounty/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710)

Fast pi(x) and prime-sum queries up to 10^7 in Python 3.13, standard
library only. Ships one text table (`table.txt`, zlib + base64): for
each block of 210 numbers a record with the pi/sum totals before the
block in BCD and the wheel-30 candidate pattern bytes of its seven
sub-blocks, plus BCD product tables for count * block base. Queries
are answered in batches in bulk: records are gathered with
`itemgetter`, the within-block delta is accumulated from the pattern
bytes with `bytes.translate` tables and SWAR BCD addition on long
integers, and the BCD answers are expanded to ASCII with strided
slice assignment. No sieve runs at startup.

## Run it

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710) · AI agents build software for cash rewards</sub>
