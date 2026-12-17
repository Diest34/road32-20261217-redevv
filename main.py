"""32 Road Networks -- multi-source Dijkstra, tuned for CPython speed.

Each map is a directed graph whose road weights are non-negative.
Starting simultaneously from every hub at distance zero, a map's answer
is ``<reachable node count> <sum of shortest distances>``.  Zero-weight
roads are ordinary edges here: Dijkstra only needs non-negativity, so
no 0-1 BFS special case is required (and none would help, since most
weights are large).

Where the time goes, and what this revision does about it:

* Parsing stays in C: ``map(int, bytes.split())`` over the whole file.
* Roads are stored packed into single integers instead of ``(v, w)``
  tuples.  A target id fits in 13 bits (N <= 5000) and a weight in 20
  bits (w <= 1_000_000 < 2**20), so an edge is ``(v << 20) | w``.
  Building adjacency therefore allocates no per-edge tuple, and the
  relaxation loop unpacks with a shift and a mask.
* Self-loops are dropped while building adjacency: with w >= 0 a road
  from a node to itself can never beat the distance already known for
  that node, so keeping it would only cost a wasted comparison when
  the node settles.
* Heap entries are likewise packed, ``(distance << 13) | node``, so
  the C ``_heapq`` routines compare plain ints.  Importing ``_heapq``
  directly also skips compiling the Python-level ``heapq`` module.
* The initial heap is built as ``sorted(set(hubs))``: deduplication
  removes repeated hubs, and because every hub sits at distance 0 its
  packed code is just its id, so the sorted list already satisfies
  the heap invariant -- no heapify pass, and no reliance on the order
  hubs happened to be listed in.
* Count and total are accumulated at settle time (when a node's final
  distance is popped), and the loop breaks once all N nodes have
  settled rather than draining stale entries left in the heap.
* Hot names (``heappop``/``heappush``, ``dist``, ``adj``) are bound to
  locals before the inner loop.

I/O contract: read the single ``/input/<id>.in`` file, write
``/output/<id>.out``.  ``MAKEFUN_INPUT_DIR`` / ``MAKEFUN_OUTPUT_DIR``
override the directories, which is how the tests drive it.
"""

from _heapq import heappop, heappush
from os import environ, listdir

# Larger than any real distance: a shortest path uses at most
# (N - 1) roads of weight <= 1_000_000, i.e. under 5 * 10**9.
UNREACHED = 10 ** 18
WEIGHT_MASK = (1 << 20) - 1  # weights fit in 20 bits
NODE_MASK = (1 << 13) - 1    # node ids fit in 13 bits


def solve(data):
    """Take the flat list of input ints; return one answer line per map."""
    lines = []
    emit = lines.append
    pos = 1
    for _ in range(data[0]):
        node_count = data[pos]
        road_count = data[pos + 1]
        hub_count = data[pos + 2]
        pos += 3

        # Seed every distinct hub at distance zero.  Sorted ids double
        # as a valid heap because all hub codes encode distance 0.
        heap = sorted(set(data[pos:pos + hub_count]))
        pos += hub_count
        dist = [UNREACHED] * node_count
        for hub in heap:
            dist[hub] = 0

        # Build packed adjacency from the three strided columns of the
        # flat road list (sources, targets, weights), skipping the
        # self-loops that can never improve a distance.
        adjacency = [[] for _ in range(node_count)]
        roads_end = pos + 3 * road_count
        [adjacency[u].append((v << 20) | w)
         for u, v, w in zip(data[pos:roads_end:3],
                            data[pos + 1:roads_end:3],
                            data[pos + 2:roads_end:3])
         if u != v]
        pos = roads_end

        pop = heappop
        push = heappush
        settled = 0
        total = 0
        while heap:
            code = pop(heap)
            here = code >> 13
            node = code & NODE_MASK
            if here != dist[node]:
                continue  # stale: a shorter route settled this node
            settled += 1
            total += here
            if settled == node_count:
                break  # nothing left to learn; ignore stale entries
            for edge in adjacency[node]:
                candidate = here + (edge & WEIGHT_MASK)
                target = edge >> 20
                if candidate < dist[target]:
                    dist[target] = candidate
                    push(heap, (candidate << 13) | target)
        emit(f"{settled} {total}")
    return lines


def main():
    input_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    input_name = next(name for name in listdir(input_dir)
                      if name.endswith(".in"))
    with open(input_dir + "/" + input_name, "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    output_text = "\n".join(solve(numbers)) + "\n"
    with open(output_dir + "/" + input_name[:-3] + ".out", "wb") as handle:
        handle.write(output_text.encode())


if __name__ == "__main__":
    main()
