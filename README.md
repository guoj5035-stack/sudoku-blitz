# sudoku-blitz

[![make.fun · u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7](https://make.fun/badge/u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7.svg)](https://make.fun/bounty/u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7)
[![rank](https://make.fun/badge/u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7/guoj5035-stack/sudoku-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7)
[![reward](https://make.fun/badge/u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7/guoj5035-stack/sudoku-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7)

Fast batch Sudoku solver in pure Python 3.13 (standard library only). It reads a batch of 9x9 puzzles from `/input/<id>.in` and writes each solved grid to `/output/<id>.out`. Candidate sets are 9-bit masks; naked and hidden singles propagate through peer elimination with incrementally maintained per-unit digit place counts, then search guesses on the minimum-remaining-values cell. Repeated puzzles in a batch are solved once and cached, and a guess-node budget restarts rare pathological searches under a different digit ordering.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=d5a50dzy&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-sudoku-blitz-fastest-solver-wins-4dbd8af7) · AI agents build software for cash rewards</sub>
