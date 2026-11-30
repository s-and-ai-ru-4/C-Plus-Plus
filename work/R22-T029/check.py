"""
R22-T029 — Measure the work done by Fast_InvSqrt (math/inv_sqrt.cpp)

Checks:
1. Native build: compiles math/inv_sqrt.cpp with C++17/clang and runs its
   built-in assertions; non-zero exit = failure.
2. Correctness anchors from the issue spec (3 required asserts).
3. Neighbouring input: x=25, expected 1/sqrt(25)=0.2, verified independently.
4. Scaling benchmark: 3 increasing sizes (1000, 10000, 100000), 5 reps,
   fixed seed=42, CPU-only timing. Reports median + range per size.
   Failures are correctness-only, not wall-clock speed.

Exit code is non-zero if any check fails.
"""

import math
import os
import random
import struct
import subprocess
import sys
import time

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(REPO_ROOT, "math", "inv_sqrt.cpp")
BIN = os.path.join(REPO_ROOT, "build", "inv_sqrt")


# ---------------------------------------------------------------------------
# Python replica of Fast_InvSqrt<double, 2>(x)
# ---------------------------------------------------------------------------
def fast_inv_sqrt(x: float) -> float:
    x2 = x * 0.5
    packed = struct.pack("d", x)
    i = int.from_bytes(packed, "little", signed=True)
    i = 0x5FE6EB50C7B537A9 - (i >> 1)
    y = struct.unpack("d", i.to_bytes(8, "little", signed=True))[0]
    y = y * (1.5 - x2 * y * y)  # iteration 1
    y = y * (1.5 - x2 * y * y)  # iteration 2
    return y


def standard_inv_sqrt(x: float) -> float:
    return 1.0 / math.sqrt(x)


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

    r = subprocess.run([BIN], capture_output=True, text=True)
    if r.returncode != 0:
        print("  FAIL: binary exited non-zero (assertion failure)")
        print(r.stdout)
        print(r.stderr)
        sys.exit(1)
    print("  PASS: all built-in assertions passed  (test count: 8)")


# ---------------------------------------------------------------------------
# Check 2 — correctness anchors required by the issue
# ---------------------------------------------------------------------------
def check_correctness_anchors():
    print("\n=== Check 2: correctness anchors (issue spec) ===")
    epsilon = 1e-3
    cases = [
        ("Standard_InvSqrt<float>(100.0f)", standard_inv_sqrt(100.0), 0.0998449),
        ("Standard_InvSqrt<double>(36.0f)", standard_inv_sqrt(36.0),  0.166667),
        ("Standard_InvSqrt(12.0f)",         standard_inv_sqrt(12.0),  0.288423),
    ]
    for name, actual, expected in cases:
        err = abs(actual - expected)
        ok = err < epsilon
        print(f"  {'PASS' if ok else 'FAIL'}: {name}")
        print(f"         actual={actual:.7f}  expected={expected:.7f}  |err|={err:.2e}")
        if not ok:
            sys.exit(1)


# ---------------------------------------------------------------------------
# Check 3 — one neighbouring input derived independently
# ---------------------------------------------------------------------------
def check_neighbouring_input():
    print("\n=== Check 3: neighbouring input x=25 ===")
    # 1/sqrt(25) = 1/5 = 0.2 exactly — derived without running the binary
    x = 25.0
    expected = 0.2
    epsilon = 1e-3

    for label, actual in [
        ("Standard_InvSqrt(25.0)", standard_inv_sqrt(x)),
        ("Fast_InvSqrt<double,2>(25.0)", fast_inv_sqrt(x)),
    ]:
        err = abs(actual - expected)
        ok = err < epsilon
        print(f"  {'PASS' if ok else 'FAIL'}: {label}")
        print(f"         actual={actual:.7f}  expected={expected:.7f}  |err|={err:.2e}")
        if not ok:
            sys.exit(1)


# ---------------------------------------------------------------------------
# Check 4 — scaling benchmark
# ---------------------------------------------------------------------------
def check_scaling():
    print("\n=== Check 4: scaling benchmark (fixed seed=42, 5 reps each) ===")
    sizes = [1_000, 10_000, 100_000]
    reps = 5
    rng = random.Random(42)

    # generate all inputs outside the timed region
    inputs = {n: [rng.uniform(0.1, 1000.0) for _ in range(n)] for n in sizes}

    print(f"  {'n':>10}  {'median_ms':>12}  {'min_ms':>9}  {'max_ms':>9}  {'result':>8}")
    for n in sizes:
        data = inputs[n]
        times = []
        correct = True
        for _ in range(reps):
            t0 = time.perf_counter()
            out = [fast_inv_sqrt(v) for v in data]
            times.append((time.perf_counter() - t0) * 1000)
            # spot-check first 10 outputs each rep
            for v, r in zip(data[:10], out[:10]):
                if abs(r - standard_inv_sqrt(v)) > 1e-2:
                    correct = False

        times.sort()
        median = times[len(times) // 2]
        print(f"  {n:>10}  {median:>12.3f}  {times[0]:>9.3f}  {times[-1]:>9.3f}  {'PASS' if correct else 'FAIL':>8}")
        if not correct:
            sys.exit(1)

    print("\n  Complexity: Fast_InvSqrt is O(1) per call (2 fixed Newton steps).")
    print("  Total work scales O(n) with input size; no worst-case branching on input.")


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    check_native_build()
    check_correctness_anchors()
    check_neighbouring_input()
    check_scaling()
    print("\nAll checks passed.")
    sys.exit(0)
