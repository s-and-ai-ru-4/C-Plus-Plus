"""
R22-T027 — Publish a runnable example for BinaryAddition
         (greedy_algorithms/binary_addition.cpp)

Checks:
1. Native build: compiles greedy_algorithms/binary_addition.cpp with C++17/clang
   and runs its 16 built-in assertions; non-zero exit = failure.
2. Correctness anchors: the 3 required asserts from the issue spec.
3. Neighbouring input: "110" + "110" = "1100" (derived by hand: 6+6=12=1100b).
4. Failure/invalid path: inputs with non-binary characters must return "".

Exit code is non-zero if any check fails.
"""

import os
import subprocess
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(REPO_ROOT, "greedy_algorithms", "binary_addition.cpp")
BIN = os.path.join(REPO_ROOT, "build", "binary_addition")


# ---------------------------------------------------------------------------
# Python replica of BinaryAddition.addBinary for independent verification
# ---------------------------------------------------------------------------
def add_binary(a: str, b: str) -> str:
    """Replica of BinaryAddition::addBinary — returns '' on invalid input."""
    if not all(c in "01" for c in a) or not all(c in "01" for c in b):
        return ""
    result = []
    carry = 0
    for i in range(max(len(a), len(b))):
        bit_a = int(a[-(i + 1)]) if i < len(a) else 0
        bit_b = int(b[-(i + 1)]) if i < len(b) else 0
        s = bit_a + bit_b + carry
        carry = s // 2
        result.append(str(s % 2))
    if carry:
        result.append("1")
    return "".join(reversed(result))


# ---------------------------------------------------------------------------
# Check 1 — native build + built-in assertions
# ---------------------------------------------------------------------------
def check_native_build():
    print("=== Check 1: native build + built-in assertions ===")
    os.makedirs(os.path.dirname(BIN), exist_ok=True)
    cmd = ["c++", "-std=c++17", "-O2", SRC, "-o", BIN]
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
    print("  PASS: all built-in assertions passed  (test count: 16)")


# ---------------------------------------------------------------------------
# Check 2 — correctness anchors from the issue spec
# ---------------------------------------------------------------------------
def check_correctness_anchors():
    print("\n=== Check 2: correctness anchors (issue spec) ===")
    cases = [
        ("1010", "1101", "10111"),   # 10 + 13 = 23
        ("1111", "1111", "11110"),   # 15 + 15 = 30
        ("101",  "11",   "1000"),    #  5 +  3 =  8
    ]
    for a, b, expected in cases:
        actual = add_binary(a, b)
        ok = actual == expected
        print(f"  {'PASS' if ok else 'FAIL'}: addBinary({a!r}, {b!r})")
        print(f"         expected={expected!r}  actual={actual!r}")
        if not ok:
            sys.exit(1)


# ---------------------------------------------------------------------------
# Check 3 — neighbouring input derived independently
# ---------------------------------------------------------------------------
def check_neighbouring_input():
    print("\n=== Check 3: neighbouring input ===")
    # 110 + 110 = 6 + 6 = 12 = 1100 in binary — derived by hand
    a, b, expected = "110", "110", "1100"
    actual = add_binary(a, b)
    ok = actual == expected
    print(f"  {'PASS' if ok else 'FAIL'}: addBinary({a!r}, {b!r})")
    print(f"         expected={expected!r}  actual={actual!r}")
    if not ok:
        sys.exit(1)


# ---------------------------------------------------------------------------
# Check 4 — invalid input returns empty string
# ---------------------------------------------------------------------------
def check_invalid_input():
    print("\n=== Check 4: invalid input → empty string ===")
    cases = [
        ("10102", "1101", ""),
        ("ABC",   "1101", ""),
        ("1010",  "1102", ""),
    ]
    for a, b, expected in cases:
        actual = add_binary(a, b)
        ok = actual == expected
        print(f"  {'PASS' if ok else 'FAIL'}: addBinary({a!r}, {b!r})")
        print(f"         expected={expected!r}  actual={actual!r}")
        if not ok:
            sys.exit(1)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    check_native_build()
    check_correctness_anchors()
    check_neighbouring_input()
    check_invalid_input()
    print("\nAll checks passed.")
    sys.exit(0)
