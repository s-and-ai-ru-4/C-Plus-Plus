#!/usr/bin/env python3
"""R22-T035: repeatable verification of _random() in
machine_learning/kohonen_som_topology.cpp.

Dependency: _random() reads the global std::rand() state, which main()
seeds from the clock. The tests either reset it with std::srand() or inject
a fixed random source through the new optional rand_fn parameter.

1. Builds the file with the repository settings (CMake if installed,
   otherwise the same flags from CMakeLists.txt) and runs it in a temporary
   folder (main() also writes CSV files). Compares the printed injected cases
   with values calculated here.
2. Builds a driver that checks the default path (no rand_fn) gives exactly
   the same numbers as the original formula for the same seed.
3. Prints a precondition/dependency table naming the source lines.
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
SRC = ROOT / "machine_learning" / "kohonen_som_topology.cpp"
OUT = Path(__file__).resolve().parent / "evidence.txt"
CXX = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
# same flags as the root CMakeLists.txt (non-MSVC branch, C++17)
FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]
TIMEOUT = 900  # the three SOM trainings in main() take about a minute

# (rule, source text that establishes it)
PRECONDITIONS = [
    ("a is the lower limit", "\\param[in] a lower limit"),
    ("b is the upper limit (a <= b; a == b is the smallest valid input)",
     "\\param[in] b upper limit"),
    ("only r % 100 is used, so r must be >= 0 and k = r % 100 is 0..99",
     "return ((b - a) * (r % 100) / 100.f) + a;"),
    ("no rand_fn -> std::rand(), so existing two-argument callers are unchanged",
     "const int r = rand_fn ? rand_fn() : std::rand();"),
    ("dependency: global std::rand() state seeded from the clock",
     "std::srand(std::time(nullptr));"),
    ("tests run before that clock-based seed", "test_random();  // run before"),
]
DEPENDENCIES = [
    "std::rand() global state (and, through main(), std::time for the seed)",
    "no network, no user account, no GUI, no files used by _random() itself",
    "(main()'s SOM tests write CSV files, so the binary runs in a temp folder)",
]
DRIVER = r"""#define main original_main
#include "machine_learning/kohonen_som_topology.cpp"
#undef main
// formula of _random() before this change (master)
static double original_random(double a, double b) {
    return ((b - a) * (std::rand() % 100) / 100.f) + a;
}
int main() {
    int same = 0, total = 0;
    const double ranges[][2] = {{-10, 10}, {0, 1}, {0, 0}, {-2.5, 7.5}};
    for (const auto &r : ranges) {
        for (int seed = 1; seed <= 5; ++seed) {
            std::srand(seed);
            double before[50];
            for (double &v : before) v = original_random(r[0], r[1]);
            std::srand(seed);
            for (double v : before) {
                same += _random(r[0], r[1]) == v;
                ++total;
            }
        }
    }
    std::cout << same << " " << total << "\n";
    return same == total ? 0 : 1;
}
"""

log = []


def run(cmd, **kw):
    log.append("$ " + " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def expected(a, b, r):
    """Hand formula from the documentation: a + (b - a) * (r % 100) / 100."""
    return a + (b - a) * (r % 100) / 100


def build_native(out_dir):
    """Build with CMake when available, else the compiler with CMake's flags."""
    if shutil.which("cmake"):
        build_dir = Path(out_dir) / "build"
        for cmd in (["cmake", "-B", build_dir, "-S", ROOT],
                    ["cmake", "--build", build_dir, "--target", "kohonen_som_topology"]):
            r = run(cmd)
            if r.returncode:
                return None, r.stdout + r.stderr
        return build_dir / "machine_learning" / "kohonen_som_topology", ""
    exe = Path(out_dir) / "kohonen_som_topology"
    r = run([CXX, *FLAGS, SRC, "-o", exe])
    return (exe if r.returncode == 0 else None), r.stderr


def main():
    failures = []
    source = SRC.read_text().splitlines()

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "run"
        work.mkdir()
        # 1. native build + assertions (run inside the temp folder)
        exe, err = build_native(tmp)
        native = run([exe], cwd=work, timeout=TIMEOUT) if exe else None
        if native is None:
            failures.append("native build failed:\n" + err)
        elif native.returncode != 0:
            failures.append(f"native binary exited {native.returncode}:\n{native.stderr}")
        out = native.stdout if native else ""

        # 2. default path == original formula
        drv = Path(tmp) / "driver.cpp"
        drv.write_text(DRIVER)
        b = run([CXX, *FLAGS, "-w", "-I", ROOT, drv, "-o", Path(tmp) / "driver"])
        d = run([Path(tmp) / "driver"]) if b.returncode == 0 else None
        same_total = d.stdout.split() if d else ["0", "0"]
        if d is None or d.returncode != 0:
            failures.append("default path differs from the original formula "
                            + (b.stderr if b.returncode else d.stdout))

    cases = [(float(a), float(bb), int(r), float(v)) for a, bb, r, v in re.findall(
        r"^_random\(([-\d.]+), ([-\d.]+), r=(\d+)\) = ([-\d.e]+)$", out, re.M)]
    if not cases:
        failures.append("no injected test cases ran")
    rows = []
    for a, bb, r, got in cases:
        want = expected(a, bb, r)
        ok = abs(got - want) < 1e-6  # printed with default 6 significant digits
        rows.append(f"  _random({a:g}, {bb:g}, r={r}): expected={want:g} actual={got:g} "
                    f"{'OK' if ok else 'MISMATCH'}")
        if not ok:
            failures.append(f"_random({a}, {bb}, r={r}): expected {want}, got {got}")
    seeded = re.search(r"^_random\(-10, 10\) after srand\(1\) = ([-\d.]+)$", out, re.M)

    lines = [
        "R22-T035 evidence: _random() in machine_learning/kohonen_som_topology.cpp",
        "",
        "Tool versions:",
        "  python " + platform.python_version() + " on " + platform.platform(),
        "  " + (subprocess.run([CXX, "--version"], capture_output=True, text=True)
                .stdout.splitlines() or ["compiler not found"])[0],
        "  cmake: " + (shutil.which("cmake") or "not installed (used CMakeLists.txt flags)"),
        "",
        "Observable dependencies of _random():",
        *("  - " + x for x in DEPENDENCIES),
        "",
        "Preconditions and dependencies (source lines):",
    ]
    for rule, anchor in PRECONDITIONS:
        hits = [i + 1 for i, t in enumerate(source) if anchor in t]
        if len(hits) != 1:
            failures.append(f"source line not found once: {anchor!r}")
        lines.append(f"  line {hits[0] if hits else '?':>3}: {rule}   [{anchor}]")
    lines += [
        "",
        f"1. Native binary (CMake build, run in temp folder): exit "
        f"{native.returncode if native else 'n/a'}",
        "   Smallest valid input: _random(0, 0) == 0 and _random(5, 5) == 5 (asserted)",
        "   Ordinary input with std::srand(1), run twice and after another input: "
        + (f"{seeded.group(1)} each time (asserted equal)" if seeded else "not printed"),
        f"   Injected cases (literal inputs, hand-calculated outputs): {len(cases)}",
        *rows,
        "   Injected source leaves the std::rand() sequence untouched (asserted)",
        "",
        f"2. Default path (no rand_fn) vs original formula, seeds 1-5, 4 ranges: "
        f"{same_total[0]}/{same_total[1]} identical",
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
