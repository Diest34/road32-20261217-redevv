# road32-20261217-redevv

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Diest34/road32-20261217-redevv/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Diest34/road32-20261217-redevv/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Shortest routes from dispatch hubs across up to 32 weighted directed
road networks, in pure Python with no dependencies. Each map is solved
with multi-source Dijkstra (valid for the brief's non-negative weights,
zero-weight roads included), reporting the count of reachable nodes
and the sum of their shortest distances from the nearest hub. The
input is parsed in C with `map(int, bytes.split())`; adjacency is built
by zipping the three strided columns of the flat integer list; heap
entries are single integers `(distance << 13) | node` pushed through
the C `_heapq` module, so no tuples are built or unpacked; and the
answer is accumulated as nodes settle, stopping as soon as every node
has settled instead of draining stale heap entries. Deterministic: no
randomness, no clock, no network.

## Run it

```sh
python3 test.py          # example, edge-case and Bellman-Ford tests
python3 test.py --bench  # plus a maximum-size (32 x 5000 x 25000) timing
python3 -P -s main.py    # reads /input/<id>.in, writes /output/<id>.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=y12bs3e6&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
