"""32 Road Networks: fastest Python shortest paths.

Multi-source Dijkstra over each directed, non-negatively weighted map,
reporting how many nodes are reachable from the nearest hub and the sum
of their shortest distances.

Speed choices, all standard library only:

* The whole input is parsed in C with ``map(int, bytes.split())``.
* Adjacency is built by zipping the three strided columns of the flat
  integer list (sources, targets, weights) in one comprehension.
* Heap entries are single integers ``(distance << 13) | node`` -- node
  ids stay below 5000 < 8192 -- so heap comparisons and pushes never
  build or unpack tuples.  The C ``_heapq`` module is imported
  directly, skipping compilation of the Python ``heapq`` wrapper.
* Reachable count and distance sum are accumulated as nodes settle
  (their final distance is known then), and the search stops as soon
  as every node has settled instead of draining stale heap entries.
* Zero-weight roads need no special case: Dijkstra stays valid for
  non-negative weights, and equal-distance entries settle in any order.

Reads /input/<id>.in and writes /output/<id>.out (the directories can
be overridden with MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR for tests).
"""

from _heapq import heappop, heappush
from os import environ, listdir

INF = 10 ** 18


def solve(data):
    """data: flat list of ints. Returns one 'count sum' line per map."""
    answers = []
    append = answers.append
    i = 1
    for _ in range(data[0]):
        n = data[i]
        m = data[i + 1]
        s = data[i + 2]
        i += 3
        hubs = data[i:i + s]
        i += s
        adj = [[] for _ in range(n)]
        end = i + 3 * m
        # Strided slices are the u, v and w columns of the road list.
        [adj[u].append((v, w)) for u, v, w in
         zip(data[i:end:3], data[i + 1:end:3], data[i + 2:end:3])]
        i = end

        dist = [INF] * n
        heap = []
        for h in hubs:
            if dist[h]:  # first time this hub is seen (INF, not 0)
                dist[h] = 0
                heap.append(h)  # encoded (0 << 13) | h

        count = 0
        total = 0
        while heap:
            code = heappop(heap)
            d = code >> 13
            u = code & 8191
            if d != dist[u]:
                continue  # stale entry; a shorter path already settled u
            count += 1
            total += d
            if count == n:
                break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd << 13) | v)
        append(f"{count} {total}")
    return answers


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [f for f in listdir(in_dir) if f.endswith(".in")][0]
    with open(in_dir + "/" + name, "rb") as f:
        data = list(map(int, f.read().split()))
    answers = solve(data)
    with open(out_dir + "/" + name[:-3] + ".out", "wb") as f:
        f.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
