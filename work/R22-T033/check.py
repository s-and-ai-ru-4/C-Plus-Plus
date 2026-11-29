#!/usr/bin/env python3
"""R22-T033: cross-check imod() in math/modular_inverse_simple.cpp.

Oracle (independent of imod): brute-force search for the r in [0, y) with
(x * r) % y == 1, itself checked against Python's built-in pow(x, -1, y).

1. Builds the file with the repository settings (CMake if installed,
   otherwise the same flags from CMakeLists.txt), runs its assertions and
   compares every printed table result with the oracle.
2. Builds a small driver that calls the real imod() and compares it with the
   oracle for every coprime pair 1 <= x < y <= 40.
3. Records the documented y = 1 mismatch (not a failure).
Writes everything to evidence.txt. Exits non-zero if any check fails.
"""
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "math" / "modular_inverse_simple.cpp"
OUT = Path(__file__).resolve().parent / "evidence.txt"
CXX = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
# same flags as the root CMakeLists.txt (non-MSVC branch, C++17)
FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]
ANCHORS = [(3, 11, 4), (3, 26, 9), (7, 26, 15), (3, 10, 7)]  # last = neighbour
SWEEP_MAX_Y = 40
DRIVER = """#define main original_main
#include "math/modular_inverse_simple.cpp"
#undef main
int main() {
    uint64_t x = 0, y = 0;
    while (std::cin >> x >> y) std::cout << imod(x, y) << "\\n";
}
"""

log = []


def run(cmd, **kw):
    log.append("$ " + " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def oracle(x, y):
    """Smallest r >= 0 with x * r = 1 (mod y), found by trying every r."""
    return next(r for r in range(y) if x * r % y == 1 % y)


def pairs(max_y):
    return [(x, y) for y in range(2, max_y + 1) for x in range(1, y) if gcd(x, y) == 1]


def build_native(out_dir):
    """Build with CMake when available, else the compiler with CMake's flags."""
    if shutil.which("cmake"):
        build_dir = Path(out_dir) / "build"
        for cmd in (["cmake", "-B", build_dir, "-S", ROOT],
                    ["cmake", "--build", build_dir, "--target", "modular_inverse_simple"]):
            r = run(cmd)
            if r.returncode:
                return None, r.stdout + r.stderr
        return build_dir / "math" / "modular_inverse_simple", ""
    exe = Path(out_dir) / "modular_inverse_simple"
    r = run([CXX, *FLAGS, SRC, "-o", exe])
    return (exe if r.returncode == 0 else None), r.stderr


def main():
    failures = []

    # the oracle must agree with Python's own modular inverse
    for x, y in pairs(SWEEP_MAX_Y):
        if oracle(x, y) != pow(x, -1, y):
            failures.append(f"oracle disagrees with pow() at ({x}, {y})")
    for x, y, want in ANCHORS:
        if oracle(x, y) != want:
            failures.append(f"anchor imod({x}, {y}) == {want} disagrees with oracle")

    with tempfile.TemporaryDirectory() as tmp:
        # 1. native build + assertions
        exe, err = build_native(tmp)
        native = run([exe]) if exe else None
        if native is None:
            failures.append("native build failed:\n" + err)
        elif native.returncode != 0:
            failures.append(f"native tests exited {native.returncode}:\n{native.stderr}")
        table = [tuple(map(int, m)) for m in re.findall(
            r"^imod\((\d+), (\d+)\) = (\d+)$", native.stdout if native else "", re.M)]

        # 2. driver sweep over the real imod()
        drv_src = Path(tmp) / "driver.cpp"
        drv_src.write_text(DRIVER)
        drv_exe = Path(tmp) / "driver"
        r = run([CXX, *FLAGS, "-I", ROOT, drv_src, "-o", drv_exe])
        sweep_in = pairs(SWEEP_MAX_Y)
        probe_in = [(1, 1), (2, 1), (3, 1)]
        if r.returncode:
            failures.append("driver build failed:\n" + r.stderr)
            sweep_out, probe_out = [], []
        else:
            feed = "".join(f"{x} {y}\n" for x, y in sweep_in + probe_in)
            out = run([drv_exe], input=feed).stdout.split()
            got = [int(v) for v in out]
            sweep_out, probe_out = got[:len(sweep_in)], got[len(sweep_in):]

    # compare native table output with the oracle and check coverage
    table_rows = []
    for x, y, got in table:
        want = oracle(x, y)
        table_rows.append(f"  imod({x}, {y}): expected={want} actual={got} "
                          f"{'OK' if got == want else 'MISMATCH'}")
        if got != want:
            failures.append(f"table imod({x}, {y}): expected {want}, got {got}")
    if sorted((x, y) for x, y, _ in table) != sorted(pairs(8)):
        failures.append("table does not cover every coprime pair with y <= 8")

    sweep_bad = [(x, y, oracle(x, y), g) for (x, y), g in zip(sweep_in, sweep_out)
                 if g != oracle(x, y)]
    if len(sweep_out) != len(sweep_in):
        failures.append("driver sweep returned the wrong number of results")
    for x, y, want, got in sweep_bad:
        failures.append(f"sweep imod({x}, {y}): expected {want}, got {got}")

    lines = [
        "R22-T033 evidence: imod() in math/modular_inverse_simple.cpp",
        "",
        "Tool versions:",
        "  python " + platform.python_version() + " on " + platform.platform(),
        "  " + (subprocess.run([CXX, "--version"], capture_output=True, text=True)
                .stdout.splitlines() or ["compiler not found"])[0],
        "  cmake: " + (shutil.which("cmake") or "not installed (used CMakeLists.txt flags)"),
        "",
        "Contract: imod(x, y) returns r with x * r = 1 (mod y). Inputs are passed",
        "by value (no mutation). Supported: x >= 1, y >= 2, gcd(x, y) = 1.",
        "Oracle: brute-force search over r in [0, y), checked against pow(x, -1, y).",
        "",
        "Anchors and neighbour (expected from oracle):",
        *(f"  imod({x}, {y}) == {w}" for x, y, w in ANCHORS),
        "",
        f"1. Native assertions: exit {native.returncode if native else 'n/a'}; "
        f"table cases run: {len(table)}",
        *table_rows,
        "",
        f"2. Driver sweep, coprime 1 <= x < y <= {SWEEP_MAX_Y}: {len(sweep_out)} inputs, "
        f"{len(sweep_bad)} mismatches",
        "",
        "3. Documented mismatch (outside supported domain, not a failure):",
        *(f"  imod({x}, {y}) = {g}; canonical value in [0, y) is 0 "
          f"(every number is an inverse mod 1)" for (x, y), g in zip(probe_in, probe_out)),
        "  Minimal case: imod(1, 1) returns 1, canonical 0. Documented in the",
        "  source; behaviour left unchanged.",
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
