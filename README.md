# 0/1 Knapsack Blitz: Fastest Solver Wins

[![Make.fun competition](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rsronihasan5/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rsronihasan5/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver built for the [make.fun "0/1 Knapsack Blitz: Fastest Solver Wins" competition](https://make.fun/c/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313). One Python 3.13 program, standard library only, no network — correctness first, then maximum speed, since the staged heat takes only the 9 fastest passing entries to the timing heat.

## How it works

`main.py` reads the batch from `/input/<id>.in` and writes one answer per case to `/output/<id>.out` (file I/O, not stdin/stdout). For each case it picks, case by case, the method that is fast under a bound that case meets:

- **All fit** — total usable weight ≤ W: the answer is the total value.
- **Meet in the middle** — n ≤ 30: split, enumerate subsets, sort + prefix-max + bisect.
- **DP over capacities** — n·W ≤ 2,000,000: tight list-comprehension DP.
- **DP over values** — n·total-value ≤ 2,000,000: min-weight DP over values.
- **Pareto frontier** — fallback if no bound applies (cannot happen per the rules).

Before dispatch, items are pruned exactly: per weight `w`, an optimal solution holds at most `W//w` items of that weight and they must be the highest-valued ones, so only the top `W//w` per weight class are kept. That collapses the pathological cases — 20,000 items over W=60 shrink to ~281 survivors. (Plain item dominance is *not* valid for 0/1 knapsack — the dominating item may already sit in the optimal set next to the dominated one — so it is deliberately not used.)

Parsing is a single `map(int, data.split())` over the whole file; imports are `os` and `bisect` only. Output is deterministic: two runs on the same input write byte-identical files.

## Verified

- All 4 public examples byte-identical to the kit references.
- 10 hidden-like stress tests (edge cases, 1,500 small random cases, 15k-item all-fit cases, N=20,000/W=4,000, N=20,000/W=60, N=26/28/30 meet-in-the-middle, N=150/W=8,000, 20-case N=80–120, N=500 values 1–4) — all pass against an independent brute-force / textbook-DP reference.
- Slowest stress test: 148 ms locally against a 1,600 ms cap (Python 3.12; the grader runs Python 3.13 about 4–5× slower than a fast laptop, so worst case ≈ 45% of cap).
- uid-65534 gate: runs as nobody on a fresh and a populated output directory, exit 0 both times, byte-identical output (sha256 `aa3595dda7fb297a21126c716056e76c57003dcb9beeda725faf1a825edc00ee` on the practice example).

## License

MIT — see [LICENSE](LICENSE).
