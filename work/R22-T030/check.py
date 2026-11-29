#!/usr/bin/env python3
"""R22-T030: regression check for maxKnapsackValue in 0_1_knapsack.cpp.

1. Builds dynamic_programming/0_1_knapsack.cpp with the repository settings
   (CMake if installed, otherwise the same flags from CMakeLists.txt) and runs
   its assertions. Must pass.
2. Builds a temporary mutant (line 75 reads maxValue[i - 1][j - 1]) and runs
   it. Must fail on the named assertion `max_value3 == expected_max_value3`.
Writes inputs, expected vs actual results and tool versions to evidence.txt.
Exits non-zero if any check fails.
"""
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "dynamic_programming" / "0_1_knapsack.cpp"
OUT = Path(__file__).resolve().parent / "evidence.txt"
CXX = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
# same flags as the root CMakeLists.txt (non-MSVC branch, C++17)
FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]

ORIGINAL = "int profit2 = maxValue[i - 1][j];"
MUTANT = "int profit2 = maxValue[i - 1][j - 1];"
NAMED_ASSERT = "max_value3 == expected_max_value3"
# (test, capacity, weights, values, expected) - expected values from brute force
CASES = [
    ("Test 1", 50, [10, 20, 30], [60, 100, 120], 220),
    ("Test 2", 25, [24, 10, 10, 7], [24, 18, 18, 10], 36),
    ("Test 3", 30, [10, 20, 30], [60, 100, 120], 160),
]

log = []


def run(cmd, **kw):
    log.append("$ " + " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def brute(capacity, weights, values):
    """Independent answer: try every subset."""
    best = 0
    for mask in range(1 << len(weights)):
        picked = [i for i in range(len(weights)) if mask >> i & 1]
        if sum(weights[i] for i in picked) <= capacity:
            best = max(best, sum(values[i] for i in picked))
    return best


def build(src, out_dir):
    """Build with CMake when available, else the compiler with CMake's flags."""
    if shutil.which("cmake") and src == SRC:
        build_dir = Path(out_dir) / "build"
        for cmd in (["cmake", "-B", build_dir, "-S", ROOT],
                    ["cmake", "--build", build_dir, "--target", "0_1_knapsack"]):
            r = run(cmd)
            if r.returncode:
                return None, r.stdout + r.stderr
        return build_dir / "dynamic_programming" / "0_1_knapsack", ""
    exe = Path(out_dir) / src.stem
    r = run([CXX, *FLAGS, src, "-o", exe])
    return (exe if r.returncode == 0 else None), r.stderr


def main():
    failures = []
    for name, cap, w, v, expected in CASES:
        if brute(cap, w, v) != expected:
            failures.append(f"{name}: brute force disagrees with expected")

    with tempfile.TemporaryDirectory() as tmp:
        # 1. original must pass
        exe, err = build(SRC, tmp)
        if exe is None:
            failures.append("original failed to build:\n" + err)
            actual, orig = [], None
        else:
            orig = run([exe])
            actual = [int(x) for x in re.findall(r"items is (\d+)", orig.stdout)]
            if orig.returncode != 0:
                failures.append("original failed:\n" + orig.stderr)

        # 2. mutant must fail the named assertion
        text = SRC.read_text()
        assert text.count(ORIGINAL) == 1, "mutation anchor not found"
        mut_src = Path(tmp) / "0_1_knapsack_mutant.cpp"
        mut_src.write_text(text.replace(ORIGINAL, MUTANT))
        mut_exe, err = build(mut_src, tmp)
        mut = run([mut_exe]) if mut_exe else None
        if mut is None:
            failures.append("mutant failed to build:\n" + err)
        elif mut.returncode == 0 or NAMED_ASSERT not in mut.stderr:
            failures.append("mutant was NOT caught by " + NAMED_ASSERT)

    asserts = len(re.findall(r"\bassert\(", text))
    if asserts == 0:
        failures.append("no assertions found")

    lines = [
        "R22-T030 evidence: maxKnapsackValue (dynamic_programming/0_1_knapsack.cpp)",
        "",
        "Tool versions:",
        "  python " + platform.python_version() + " on " + platform.platform(),
        "  " + (subprocess.run([CXX, "--version"], capture_output=True, text=True)
                .stdout.splitlines() or ["compiler not found"])[0],
        "  cmake: " + (shutil.which("cmake") or "not installed (used CMakeLists.txt flags)"),
        "",
        "Inputs, expected (brute force) vs actual (binary output):",
    ]
    for i, (name, cap, w, v, expected) in enumerate(CASES):
        got = actual[i] if i < len(actual) else None
        lines.append(f"  {name}: capacity={cap} weights={w} values={v} "
                     f"expected={expected} actual={got} "
                     f"{'OK' if got == expected else 'MISMATCH'}")
        if got != expected:
            failures.append(f"{name}: expected {expected}, got {got}")
    lines += [
        "",
        f"Assertions in source: {asserts}",
        f"Original exit code: {orig.returncode if orig else 'n/a'}",
        f"Mutant: '{ORIGINAL}' -> '{MUTANT}'",
        f"Mutant exit code: {mut.returncode if mut else 'n/a'}",
        "Mutant stderr: " + (mut.stderr.strip() if mut else "n/a"),
        "",
        "Commands run:",
        *("  " + c for c in log),
        "",
        "RESULT: " + ("FAIL\n" + "\n".join(failures) if failures else "PASS"),
    ]
    # keep machine-specific paths out of the committed evidence
    report = "\n".join(lines).replace(str(ROOT), ".")
    report = re.sub(r"\S*" + re.escape(Path(tempfile.gettempdir()).name)
                    + r"/tmp\w+", "<tmp>", report)
    OUT.write_text(report + "\n")
    print(report)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
