#!/usr/bin/env python3
"""R22-T034: property check for is_number() in others/postfix_evaluation.cpp.

Invariant: is_number(s) is true exactly when s is non-empty and every
character is '0'-'9'; s is not changed; a fresh copy gives the same answer.

1. Builds the file with the repository settings (CMake if installed,
   otherwise the same flags from CMakeLists.txt) and runs its assertions,
   including the 200-case fixed-seed property test.
2. Compares every printed case with an independent Python oracle and checks
   the generator stayed inside the supported domain (printable ASCII).
3. Breaks the invariant in temporary copies and checks the tests fail.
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
SRC = ROOT / "others" / "postfix_evaluation.cpp"
OUT = Path(__file__).resolve().parent / "evidence.txt"
CXX = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
# same flags as the root CMakeLists.txt (non-MSVC branch, C++17)
FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]
MIN_CASES = 100

ORIGINAL = "return !s.empty() && std::all_of(s.begin(), s.end(), ::isdigit);"
MUTANTS = [
    ("accepts hex letters (::isdigit -> ::isxdigit)",
     "return !s.empty() && std::all_of(s.begin(), s.end(), ::isxdigit);"),
    ("accepts the empty string (drops !s.empty())",
     "return std::all_of(s.begin(), s.end(), ::isdigit);"),
]

log = []


def run(cmd, **kw):
    log.append("$ " + " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def oracle(s):
    """Independent: non-empty and every character is an ASCII digit."""
    return s != "" and all(c in "0123456789" for c in s)


def build_native(out_dir):
    """Build with CMake when available, else the compiler with CMake's flags."""
    if shutil.which("cmake"):
        build_dir = Path(out_dir) / "build"
        for cmd in (["cmake", "-B", build_dir, "-S", ROOT],
                    ["cmake", "--build", build_dir, "--target", "postfix_evaluation"]):
            r = run(cmd)
            if r.returncode:
                return None, r.stdout + r.stderr
        return build_dir / "others" / "postfix_evaluation", ""
    exe = Path(out_dir) / "postfix_evaluation"
    r = run([CXX, *FLAGS, SRC, "-o", exe])
    return (exe if r.returncode == 0 else None), r.stderr


def main():
    failures = []
    text = SRC.read_text()
    if text.count(ORIGINAL) != 1:
        failures.append("is_number() body not found; mutants cannot be applied")

    with tempfile.TemporaryDirectory() as tmp:
        # 1. native build + assertions
        exe, err = build_native(tmp)
        native = run([exe]) if exe else None
        if native is None:
            failures.append("native build failed:\n" + err)
        elif native.returncode != 0:
            failures.append(f"native tests exited {native.returncode}:\n{native.stderr}")
        cases = [(s, r == "1") for s, r in re.findall(
            r"^case \[(.*)\] -> ([01])$", native.stdout if native else "", re.M)]

        # 3. deliberately broken copies must fail
        mutant_rows = []
        for i, (name, body) in enumerate(MUTANTS):
            src = Path(tmp) / f"mutant{i}.cpp"
            src.write_text(text.replace(ORIGINAL, body))
            mexe = Path(tmp) / f"mutant{i}"
            b = run([CXX, *FLAGS, src, "-o", mexe])
            m = run([mexe]) if b.returncode == 0 else None
            caught = m is not None and m.returncode != 0
            smallest = re.search(r"smallest failing case: \[(.*)\]", m.stdout if m else "")
            where = re.search(r"Assertion failed: \((.*?)\), function (\w+)",
                              m.stderr if m else "")
            mutant_rows.append(
                f"  {name}: exit {m.returncode if m else 'build failed'}, "
                f"{'CAUGHT' if caught else 'NOT CAUGHT'}"
                + (f", failed assert({where.group(1)}) in {where.group(2)}" if where else "")
                + (f", smallest failing case [{smallest.group(1)}]" if smallest else ""))
            if not caught:
                failures.append(f"mutant not caught: {name}")

    # 2. compare with the oracle and check the generator's domain
    rows, numbers = [], 0
    for s, got in cases:
        want = oracle(s)
        numbers += want
        rows.append(f"  [{s}] expected={int(want)} actual={int(got)} "
                    f"{'OK' if got == want else 'MISMATCH'}")
        if got != want:
            failures.append(f"is_number([{s}]): expected {want}, got {got}")
        if len(s) > 6 or any(not (32 <= ord(c) <= 126) for c in s):
            failures.append(f"generator left the supported domain: [{s}]")
    if len(cases) < MIN_CASES:
        failures.append(f"only {len(cases)} property cases ran (need {MIN_CASES})")
    if not 0 < numbers < len(cases):
        failures.append("generator did not produce both numbers and non-numbers")

    lines = [
        "R22-T034 evidence: is_number() in others/postfix_evaluation.cpp",
        "",
        "Tool versions:",
        "  python " + platform.python_version() + " on " + platform.platform(),
        "  " + (subprocess.run([CXX, "--version"], capture_output=True, text=True)
                .stdout.splitlines() or ["compiler not found"])[0],
        "  cmake: " + (shutil.which("cmake") or "not installed (used CMakeLists.txt flags)"),
        "",
        "Invariant: is_number(s) == (s is non-empty and every char is '0'-'9');",
        "s is unchanged (const reference); a fresh copy gives the same answer.",
        "Domain: printable ASCII (' ' to '~'), length 0-6. Bytes above 127 are",
        "excluded because ::isdigit is undefined for negative char values.",
        "Generator: std::mt19937 seed 2026, 200 cases, every other case digits only.",
        "",
        f"1. Native assertions: exit {native.returncode if native else 'n/a'}",
        f"2. Property cases checked against the Python oracle: {len(cases)} "
        f"({numbers} numbers, {len(cases) - numbers} non-numbers)",
        "3. Deliberately broken copies of is_number():",
        *mutant_rows,
        "",
        "Cases (input, expected from oracle, actual from is_number):",
        *rows,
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
    print("\n".join(l for l in report.splitlines() if not l.startswith("  [")))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
