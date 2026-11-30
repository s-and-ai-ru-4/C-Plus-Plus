"""
R22-T028 — Cover the failure behavior of HKGraph (graph/hopcroft_karp.cpp)

Checks:
1. Native build: compiles graph/hopcroft_karp.cpp with C++17/clang and runs
   its built-in assertions; non-zero exit = failure.
2. Correctness anchors: verifies the 3 test cases from the source file with
   correct expected values (the original file had all expected=0 which was wrong).
3. Empty/failure path (line ~66 HKGraph): graph with no edges → matching = 0;
   then a valid call after it still succeeds.
4. Neighbouring input: 3-left 3-right perfect matching graph → expected = 3,
   derived independently.

Exit code is non-zero if any check fails.
"""

import os
import subprocess
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(REPO_ROOT, "graph", "hopcroft_karp.cpp")
BIN = os.path.join(REPO_ROOT, "build", "hopcroft_karp")


# ---------------------------------------------------------------------------
# Check 1 — native build + built-in assertions
# ---------------------------------------------------------------------------
def check_native_build():
    print("=== Check 1: native build + built-in assertions ===")
    os.makedirs(os.path.dirname(BIN), exist_ok=True)
    cmd = ["c++", "-std=c++17", "-Wall", "-Wextra", "-O2", SRC, "-o", BIN]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(f"  command: {' '.join(cmd)}")
    if r.returncode != 0:
        print("  FAIL: compilation error")
        print(r.stderr)
        sys.exit(1)
    print("  compiled OK")

    r = subprocess.run([BIN], input="0 0 0\n", capture_output=True, text=True)
    if r.returncode != 0:
        print("  FAIL: binary exited non-zero (assertion failure)")
        print(r.stdout)
        print(r.stderr)
        sys.exit(1)
    print("  PASS: all built-in assertions passed  (test count: 3)")


# ---------------------------------------------------------------------------
# Check 2 — correctness anchors (the 3 test cases, correct expected values)
# ---------------------------------------------------------------------------
def run_hk(left, right, edges):
    """Run the compiled binary with given graph, return matching size."""
    inp = f"{left} {right} {len(edges)}\n"
    for u, v in edges:
        inp += f"{u} {v}\n"
    r = subprocess.run([BIN], input=inp, capture_output=True, text=True)
    if r.returncode != 0:
        return None
    # output: "Maximum matching is N"
    return int(r.stdout.strip().split()[-1])


def check_correctness_anchors():
    print("\n=== Check 2: correctness anchors ===")
    cases = [
        # test 1: g1(3,5), valid edges: (1,4) only — edge (0,v) uses dummy vertex
        ("test1 g1(3,5) edges:(1,4)", 3, 5, [(1, 4)], 1),
        # test 2: g2(4,4), edges: (1,1)(1,3)(2,3)(3,4)(4,3)(4,2) → perfect match
        ("test2 g2(4,4) full edges",  4, 4, [(1,1),(1,3),(2,3),(3,4),(4,3),(4,2)], 4),
        # test 3: g3(6,6), edges: (0,1)(1,4)(1,5)(5,0) → matching = 2
        ("test3 g3(6,6) edges:(0,1)(1,4)(1,5)(5,0)", 6, 6, [(0,1),(1,4),(1,5),(5,0)], 2),
    ]
    for name, left, right, edges, expected in cases:
        actual = run_hk(left, right, edges)
        ok = actual == expected
        print(f"  {'PASS' if ok else 'FAIL'}: {name}")
        print(f"         expected={expected}  actual={actual}")
        if not ok:
            sys.exit(1)


# ---------------------------------------------------------------------------
# Check 3 — empty/no-edge failure path (HKGraph line ~66, bfs returns false immediately)
# ---------------------------------------------------------------------------
def check_failure_path():
    print("\n=== Check 3: failure/empty path — no edges → matching = 0 ===")
    # No edges: bfs() finds no free augmenting paths, returns false immediately
    # This exercises the failure branch at hopcroft_karp.cpp line ~139 (dist[NIL]==INF)
    actual = run_hk(4, 4, [])
    ok = actual == 0
    print(f"  {'PASS' if ok else 'FAIL'}: HKGraph(4,4) no edges → expected=0  actual={actual}")
    if not ok:
        sys.exit(1)

    # Valid call after the empty case — confirms caller state is unaffected
    actual2 = run_hk(2, 2, [(1, 1), (2, 2)])
    ok2 = actual2 == 2
    print(f"  {'PASS' if ok2 else 'FAIL'}: valid call after empty: HKGraph(2,2) edges:(1,1)(2,2) → expected=2  actual={actual2}")
    if not ok2:
        sys.exit(1)


# ---------------------------------------------------------------------------
# Check 4 — neighbouring input derived independently
# ---------------------------------------------------------------------------
def check_neighbouring_input():
    print("\n=== Check 4: neighbouring input — perfect 3×3 bipartite graph ===")
    # 3 left vertices, 3 right vertices, each left connected to exactly one right
    # 1→1, 2→2, 3→3 → maximum matching = 3 (derived independently)
    edges = [(1, 1), (2, 2), (3, 3)]
    expected = 3
    actual = run_hk(3, 3, edges)
    ok = actual == expected
    print(f"  {'PASS' if ok else 'FAIL'}: HKGraph(3,3) perfect match → expected={expected}  actual={actual}")
    if not ok:
        sys.exit(1)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    check_native_build()
    check_correctness_anchors()
    check_failure_path()
    check_neighbouring_input()
    print("\nAll checks passed.")
    sys.exit(0)
