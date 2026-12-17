"""Tests for main.py: official example, edge cases, Bellman-Ford
cross-checks on deterministic random small graphs, the kit's public
examples when present, and an end-to-end /input -> /output run.

    python3 test.py          # correctness tests
    python3 test.py --bench  # plus a maximum-size timing
"""

import glob
import os
import random
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import solve  # noqa: E402

passed = 0
total = 0


def check(name, got, want):
    global passed, total
    total += 1
    if got == want:
        passed += 1
    else:
        print(f"FAIL {name}: got {got!r}, want {want!r}")


def run(text):
    return solve(list(map(int, text.split())))


def reference(n, hubs, edges):
    """Bellman-Ford from all hubs at distance 0."""
    inf = float("inf")
    dist = [inf] * n
    for h in hubs:
        dist[h] = 0
    for _ in range(n):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break
    reached = [d for d in dist if d != inf]
    return f"{len(reached)} {sum(reached)}"


# Official example from the brief.
check("official example",
      run("1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10"),
      ["5 11"])

# Edge cases.
check("no roads, one hub", run("1\n3 0 1\n2"), ["1 0"])
check("single node", run("1\n1 0 1\n0"), ["1 0"])
check("duplicate hubs", run("1\n2 1 2\n1 1\n1 0 5"), ["2 5"])
check("unreachable nodes excluded",
      run("1\n4 1 1\n0\n0 1 7"), ["2 7"])
check("zero-weight chain",
      run("1\n4 3 1\n0\n0 1 0\n1 2 0\n2 3 0"), ["4 0"])
check("zero-weight shortcut beats paid road",
      run("1\n3 3 1\n0\n0 2 9\n0 1 0\n1 2 0"), ["3 0"])
check("self-loops ignored",
      run("1\n2 3 1\n0\n0 0 0\n0 1 3\n1 1 0"), ["2 3"])
check("directed: reverse road does not help",
      run("1\n2 1 1\n0\n1 0 1"), ["1 0"])
check("parallel roads take the cheapest",
      run("1\n2 3 1\n0\n0 1 8\n0 1 2\n0 1 5"), ["2 2"])
check("every node a hub",
      run("1\n3 2 3\n0 1 2\n0 1 4\n1 2 4"), ["3 0"])
check("nearest hub wins",
      run("1\n3 2 2\n0 2\n0 1 10\n2 1 3"), ["3 3"])
check("maximum weights sum exactly",
      run("1\n3 2 1\n0\n0 1 1000000\n1 2 1000000"), ["3 3000000"])
check("several maps in order",
      run("3\n1 0 1\n0\n2 1 1\n0\n0 1 4\n3 0 2\n0 2"),
      ["1 0", "2 4", "2 0"])

# Deterministic random small graphs vs Bellman-Ford.  Weights include
# 0 often; hubs may repeat; self-loops and parallel roads occur.
rng = random.Random(20261217)
for trial in range(300):
    maps = []
    want = []
    for _ in range(rng.randint(1, 4)):
        n = rng.randint(1, 14)
        m = rng.randint(0, 40)
        s = rng.randint(1, 10)
        hubs = [rng.randrange(n) for _ in range(s)]
        edges = [(rng.randrange(n), rng.randrange(n),
                  rng.choice((0, 0, 1, 2, 3, 7, 1000000)))
                 for _ in range(m)]
        maps.append((n, m, s, hubs, edges))
        want.append(reference(n, hubs, edges))
    flat = [len(maps)]
    for n, m, s, hubs, edges in maps:
        flat += [n, m, s] + hubs
        for u, v, w in edges:
            flat += [u, v, w]
    check(f"random graph batch {trial}", solve(flat), want)

# The kit's public examples, when the kit sits next to this repo.
kit_inputs = sorted(glob.glob(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..",
    "road32-20261217-kit", "*", "examples", "input", "*.in")))
for path in kit_inputs:
    expected_path = path.replace(
        os.path.join("examples", "input"), os.path.join("examples", "reference")
    )[:-3] + ".out"
    with open(path, "rb") as f:
        data = list(map(int, f.read().split()))
    with open(expected_path) as f:
        want = [line.strip() for line in f if line.strip()]
    check(f"kit example {os.path.basename(path)}", solve(data), want)

# End to end: files in an input dir, answers in an output dir.
with tempfile.TemporaryDirectory() as tmp:
    in_dir = os.path.join(tmp, "input")
    out_dir = os.path.join(tmp, "output")
    os.mkdir(in_dir)
    os.mkdir(out_dir)
    with open(os.path.join(in_dir, "case1.in"), "w") as f:
        f.write("1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n")
    env = dict(os.environ, MAKEFUN_INPUT_DIR=in_dir,
               MAKEFUN_OUTPUT_DIR=out_dir)
    subprocess.run([sys.executable, "-P", "-s",
                    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "main.py")],
                   check=True, env=env)
    with open(os.path.join(out_dir, "case1.out")) as f:
        check("end-to-end file run", f.read(), "5 11\n")

print(f"{passed}/{total} tests passed")

if "--bench" in sys.argv:
    # Maximum brief size: 32 maps of 5,000 nodes and 25,000 roads.
    # (Hidden tests are sized well below this; it is a stress bound.)
    rng = random.Random(32)
    parts = ["32"]
    for _ in range(32):
        parts.append("5000 25000 10")
        parts.append(" ".join(str(rng.randrange(5000)) for _ in range(10)))
        for _ in range(25000):
            parts.append(f"{rng.randrange(5000)} {rng.randrange(5000)} "
                         f"{rng.randrange(1000001)}")
    raw = "\n".join(parts).encode()
    start = time.perf_counter()
    answers = solve(list(map(int, raw.split())))
    elapsed = time.perf_counter() - start
    print(f"bench max (T=32, N=5000, M=25000, parse+solve): "
          f"{elapsed:.3f}s, first answer {answers[0]}")

sys.exit(0 if passed == total else 1)
