#!/usr/bin/env python3
"""R22-T032: boundary checks for show() in others/tower_of_hanoi.cpp.

Builds the file with the repository settings (CMake if installed, otherwise
the same flags from CMakeLists.txt), runs its self-tests, and compares each
printed case with an expected value computed here independently. Prints a
boundary table that names the source line behind each precondition.
Writes everything to evidence.txt. Exits non-zero if any check fails.
"""
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "others" / "tower_of_hanoi.cpp"
OUT = Path(__file__).resolve().parent / "evidence.txt"
CXX = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
# same flags as the root CMakeLists.txt (non-MSVC branch, C++17)
FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]

# (case, F, T, U, partition) - towers listed bottom disc first
CASES = [
    ("all_empty", [], [], [], "valid boundary (top == 0, smallest valid input)"),
    ("one_disc", [1], [], [], "valid interior, next to lower boundary (top == 1)"),
    ("mid_game", [3], [1], [2], "valid interior, ordinary input"),
    ("full_tower", list(range(10, 0, -1)), [], [], "valid boundary (top == 10)"),
]

# (precondition, source text that establishes it)
PRECONDITIONS = [
    ("each tower holds at most 10 discs, so 0 <= top <= 10", "int values[10];"),
    ("top is the number of discs in the tower", "int top;"),
    ("show takes F, T, U and cannot change them (const)", "void show(const struct tower *const F"),
    ("F must be valid; reads F->values[0..top-1]", "i < F->top"),
    ("U must be valid; reads U->values[0..top-1]", "i < U->top"),
    ("T must be valid; reads T->values[0..top-1]", "i < T->top"),
]
UNSUPPORTED = [
    "top > 10: reads past the end of values[] (undefined behaviour) - not run",
    "top < 0: not a valid tower state - not run",
    "null tower pointer: dereferenced by the loops - not run",
]

log = []


def run(cmd, **kw):
    log.append("$ " + " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def expected_show(F, T, U):
    """Independent model of show(): prints F, then U, then T."""
    row = lambda discs: "".join(f"{d}\t" for d in discs)
    return f"\n\n\tF : {row(F)}\n\tU : {row(U)}\n\tT : {row(T)}"


def visible(s):
    return s.replace("\n", "\\n").replace("\t", "\\t")


def build(out_dir):
    """Build with CMake when available, else the compiler with CMake's flags."""
    if shutil.which("cmake"):
        build_dir = Path(out_dir) / "build"
        for cmd in (["cmake", "-B", build_dir, "-S", ROOT],
                    ["cmake", "--build", build_dir, "--target", "tower_of_hanoi"]):
            r = run(cmd)
            if r.returncode:
                return None, r.stdout + r.stderr
        return build_dir / "others" / "tower_of_hanoi", ""
    exe = Path(out_dir) / "tower_of_hanoi"
    r = run([CXX, *FLAGS, SRC, "-o", exe])
    return (exe if r.returncode == 0 else None), r.stderr


def main():
    failures = []
    source = SRC.read_text().splitlines()

    with tempfile.TemporaryDirectory() as tmp:
        exe, err = build(tmp)
        if exe is None:
            failures.append("build failed:\n" + err)
            result = None
        else:
            # "2" answers the interactive prompt that runs after the tests
            result = run([exe], input="2\n")
            if result.returncode != 0:
                failures.append(f"binary exited {result.returncode}:\n{result.stderr}")

    actual = dict(re.findall(r"^show case (\w+): (.*)$",
                             result.stdout if result else "", re.M))
    if not actual:
        failures.append("no test cases ran")

    lines = [
        "R22-T032 evidence: show() in others/tower_of_hanoi.cpp",
        "",
        "Tool versions:",
        "  python " + platform.python_version() + " on " + platform.platform(),
        "  " + (subprocess.run([CXX, "--version"], capture_output=True, text=True)
                .stdout.splitlines() or ["compiler not found"])[0],
        "  cmake: " + (shutil.which("cmake") or "not installed (used CMakeLists.txt flags)"),
        "",
        "Boundary table (source contract):",
    ]
    for rule, anchor in PRECONDITIONS:
        hits = [i + 1 for i, text in enumerate(source) if anchor in text]
        if len(hits) != 1:
            failures.append(f"precondition source not found once: {anchor!r}")
        lines.append(f"  line {hits[0] if hits else '?':>3}: {rule}   [{anchor}]")
    lines += ["", "Unsupported (documented, not executed, no rejection added):"]
    lines += ["  " + u for u in UNSUPPORTED]

    lines += ["", "Cases: input -> expected (independent) vs actual (binary):"]
    for name, F, T, U, part in CASES:
        want = visible(expected_show(F, T, U))
        got = actual.get(name)
        ok = got == want
        if not ok:
            failures.append(f"{name}: expected {want!r}, got {got!r}")
        lines += [f"  {name} [{part}]",
                  f"    show(F={F}, T={T}, U={U})",
                  f"    expected: {want}",
                  f"    actual:   {got}  {'OK' if ok else 'MISMATCH'}"]

    lines += [
        "",
        f"Test cases run: {len(actual)}",
        f"Binary exit code: {result.returncode if result else 'n/a'}",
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
