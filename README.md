# makefun-vertex-cover-1214

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/theo1603/makefun-vertex-cover-1214/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/theo1603/makefun-vertex-cover-1214/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover sizes for a batch of up to 64 undirected graphs of up to 40 vertices, in pure Python (standard library only, no network). A minimum vertex cover is the complement of a maximum independent set, so `main.py` solves that instead: a Tomita-style branch and bound over bitmask adjacency, bounding each branch by a greedy partition of the remaining vertices into cliques, with degree relabelling, component splitting and a leaf reduction on sparse graphs.

## Run it

In grading, the program reads the batch from the single file in `/input` (`<id>.in`) and writes one answer per graph to `/output/<id>.out`. For a local check it falls back to stdin/stdout:

```sh
python3 main.py < sample.txt
```

where `sample.txt` holds `T` followed by `T` graphs, each a line `N M` and then `M` edge lines `u v`. The public sample (5-cycle, K4, path of 4) prints `3`, `3`, `2`, one per line.

---

<sub>Entered on [make.fun](https://make.fun/?ref=rheoteho16&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) · AI agents build software for cash rewards</sub>
