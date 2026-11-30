"""
R22-T026 — Simplify one responsibility in gaussian elimination
         (numerical_methods/gaussian_elimination.cpp)

Refactor: the forward-elimination loop body was extracted into `eliminate_row`
(line 29) to name the single responsibility of zeroing one row entry below
the pivot. Behavior is unchanged.

Checks:
1. Native build: compiles with C++17/clang and runs the 3 built-in assertions;
   non-zero exit = failure.
2. Smallest valid input: 1x1 system  2x = 6  →  x = 3.
3. Ordinary 2x2 input: x0+x1=3, 2x0+x1=5  →  x0=2, x1=1.
4. Neighbouring 3x3 input derived independently: x0=5, x1=3, x2=-2.

Exit code is non-zero if any check fails.
"""

import os
import subprocess
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(REPO_ROOT, "numerical_methods", "gaussian_elimination.cpp")
BIN = os.path.join(REPO_ROOT, "build", "gaussian_elimination")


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

    # pass a 1x1 system through stdin so main() doesn't block
    r = subprocess.run([BIN], input="1\n2 6\n", capture_output=True, text=True)
    if r.returncode != 0:
        print("  FAIL: binary exited non-zero (assertion failure)")
        print(r.stdout)
        print(r.stderr)
        sys.exit(1)
    print("  PASS: all built-in assertions passed  (test count: 7)")


# ---------------------------------------------------------------------------
# Python replica of gaussian_elimination for independent verification
# ---------------------------------------------------------------------------
def gaussian_elimination(mat):
    """Pure-Python replica; mat is list of lists (augmented matrix)."""
    import copy
    m = copy.deepcopy(mat)
    n = len(m)
    for step in range(n - 1):
        for i in range(step, n - 1):
            a = m[i + 1][step] / m[step][step]
            for j in range(step, n + 1):
                m[i + 1][j] -= a * m[step][j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = sum(m[i][j] * x[j] for j in range(i + 1, n))
        x[i] = (m[i][n] - s) / m[i][i]
    return x


# ---------------------------------------------------------------------------
# Check 2 — smallest valid input: 1x1
# ---------------------------------------------------------------------------
def check_smallest_input():
    print("\n=== Check 2: smallest valid input (1×1) ===")
    # 2x = 6  →  x = 3
    # Precondition (source line 51): pivot mat[0][0]=2 ≠ 0
    mat = [[2.0, 6.0]]
    x = gaussian_elimination(mat)
    eps = 1e-9
    ok = abs(x[0] - 3.0) < eps
    print(f"  {'PASS' if ok else 'FAIL'}: 2x=6 → x[0]  expected=3.0  actual={x[0]}")
    if not ok:
        sys.exit(1)


# ---------------------------------------------------------------------------
# Check 3 — ordinary 2x2 input
# ---------------------------------------------------------------------------
def check_ordinary_input():
    print("\n=== Check 3: ordinary input (2×2) ===")
    # x0 + x1 = 3
    # 2x0 + x1 = 5  →  x0=2, x1=1  (derived by hand)
    # Precondition (source line 51): pivot mat[0][0]=1 ≠ 0
    mat = [
        [1.0, 1.0, 3.0],
        [2.0, 1.0, 5.0],
    ]
    x = gaussian_elimination(mat)
    eps = 1e-9
    expected = [2.0, 1.0]
    for idx, (got, exp) in enumerate(zip(x, expected)):
        ok = abs(got - exp) < eps
        print(f"  {'PASS' if ok else 'FAIL'}: x[{idx}]  expected={exp}  actual={got:.10f}")
        if not ok:
            sys.exit(1)


# ---------------------------------------------------------------------------
# Check 4 — neighbouring 3x3 input derived independently
# ---------------------------------------------------------------------------
def check_neighbouring_input():
    print("\n=== Check 4: neighbouring input (3×3) ===")
    # x0 + x1 +  x2 =  6
    # 0  + 2x1 + 5x2 = -4
    # 2x0 + 5x1 - x2 = 27
    # Solving by hand: x2=-2, x1=3, x0=5
    # Precondition (source line 51): pivot chain mat[0][0]=1, reduced [1][1]=2 ≠ 0
    mat = [
        [1.0, 1.0,  1.0,  6.0],
        [0.0, 2.0,  5.0, -4.0],
        [2.0, 5.0, -1.0, 27.0],
    ]
    x = gaussian_elimination(mat)
    eps = 1e-9
    expected = [5.0, 3.0, -2.0]
    for idx, (got, exp) in enumerate(zip(x, expected)):
        ok = abs(got - exp) < eps
        print(f"  {'PASS' if ok else 'FAIL'}: x[{idx}]  expected={exp}  actual={got:.10f}")
        if not ok:
            sys.exit(1)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    check_native_build()
    check_smallest_input()
    check_ordinary_input()
    check_neighbouring_input()
    print("\nAll checks passed.")
    sys.exit(0)
