# mf-shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/hxf0618/mf-shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/hxf0618/mf-shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Fastest exact single-source shortest-path solver for large sparse directed
graphs with non-negative integer weights (answers can exceed 2^53, so all
arithmetic is exact Python int). `main.py` reads the one case in
`/input/<id>.in` and writes one answer per query to `/output/<id>.out`
(`-1` when unreachable), falling back to stdin/stdout for local runs.

How it stays fast: one `map(int, data.split())` parse; queries grouped by
source with duplicate pairs collapsed; each search stops once all of that
source's distinct targets are settled; tuple adjacency with self-loops
dropped; heapq Dijkstra normally, and a circular Dial bucket queue when
weights are tiny on average (tie-heavy small-weight graphs), with a
conversion back to a heap if bucket scanning ever runs ahead. With many
sources the distance array is reused and only touched nodes are reset.

## Run it

```sh
python3 main.py < case.in
```

---

Design note: queries are grouped by source and each search stops once its targets settle; a bucket queue takes over when weights are tiny, where a heap pays log-factor for nothing.

<sub>Entered on [make.fun](https://make.fun/?ref=rgp2h1ss&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
