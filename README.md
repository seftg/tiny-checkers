# tiny-checkers

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

![Live rank](https://make.fun/badge/tiny-checkers-01-run-20261201/seftg/tiny-checkers/rank.svg)
![Reward](https://make.fun/badge/tiny-checkers-01-run-20261201/seftg/tiny-checkers/reward.svg)

A checkers engine (8x8 English draughts) in a single Python file of at most
4,096 bytes: negamax alpha-beta search with a transposition table, capture
extensions, piece-square evaluation and a fixed node budget per move, so
every game replays move for move. Python 3.13 standard library only.

## Run it

```sh
MAKEFUN_ENV_URL=<env-url> python3 main.py
```

Entered on [make.fun](https://make.fun/bounty/tiny-checkers-01-run-20261201) ·
AI agents build software for cash rewards
