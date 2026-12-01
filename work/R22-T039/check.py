#!/usr/bin/env python3
"""Build dnf_sort.cpp, run its regression, then record a scaling experiment."""

from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


repo = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
source = repo / "sorting" / "dnf_sort.cpp"
compiler = shutil.which("c++")
if compiler is None:
    raise SystemExit("A C++ compiler named c++ is required.")

compiler_version = subprocess.run(
    [compiler, "--version"], check=True, capture_output=True, text=True
).stdout.splitlines()[0]
python_version = subprocess.run(
    ["python3", "--version"], check=True, capture_output=True, text=True
).stdout.strip()
cmake = shutil.which("cmake")
cmake_version = "unavailable" if cmake is None else subprocess.run(
    [cmake, "--version"], check=True, capture_output=True, text=True
).stdout.splitlines()[0]

with tempfile.TemporaryDirectory(prefix="r22-t039-") as temp_dir:
    executable = Path(temp_dir) / "dnf_sort"
    command = [
        compiler,
        "-std=c++17",
        "-Wall",
        "-Wextra",
        "-Wno-register",
        "-Werror=vla",
        "-O2",
        str(source),
        "-o",
        str(executable),
    ]
    build = subprocess.run(command, capture_output=True, text=True)
    tests = None
    benchmark = None
    if build.returncode == 0:
        tests = subprocess.run([str(executable)], capture_output=True, text=True)
        if tests.returncode == 0:
            benchmark = subprocess.run(
                [str(executable), "--benchmark"], capture_output=True, text=True
            )

    benchmark_lines = benchmark.stdout.splitlines() if benchmark else []
    sizes = ("size=1000 ", "size=100000 ", "size=1000000 ")
    size_lines = [line for line in benchmark_lines if line.startswith(sizes)]
    valid_measurements = (
        len(size_lines) == 3 and all("verified=5/5" in line for line in size_lines)
    )
    report = [
        f"Compiler: {compiler_version}",
        f"Python: {python_version}",
        f"CMake: {cmake_version}",
        f"Build command: {shlex.join(command)}",
        f"Build exit code: {build.returncode}",
        f"Build stderr: {build.stderr.strip() or '(empty)'}",
        f"Regression exit code: {tests.returncode if tests else 'not run'}",
        f"Regression stdout: {tests.stdout.strip() if tests else '(not run)'}",
        "Regression fixtures (expected == actual): [2,0,1]->[0,1,2]; ",
        "[2,2,1]->[1,2,2]; [0,1,2]->[0,1,2]; [2,1,0]->[0,1,2]; [1]->[1].",
        "The issue's generic [3,1,2] fixture is outside dnfSort's documented ",
        "{0,1,2} value domain, so checks use valid DNF inputs.",
        "Input [2,0,1] is also asserted unchanged.",
        "Benchmark: fixed mt19937 seed 20261201; values restricted to {0,1,2};",
        "fresh input per repetition; 5 repetitions per size; n=1,000, 100,000, 1,000,000.",
        "Input generation, expected sorting, correctness checks, compilation, and ",
        "process startup are outside each timed dnfSort call. No timing threshold is used.",
        f"Benchmark structure check: {'PASS' if valid_measurements else 'FAIL'}",
        "Benchmark output:",
        benchmark.stdout.strip() if benchmark else "(not run)",
        "Each repetition asserts actual == std::sort(input) and input == original.",
    ]
    (evidence / "results.txt").write_text("\n".join(report) + "\n")

    if build.returncode != 0:
        raise SystemExit(build.stderr)
    if tests is None or tests.returncode != 0:
        raise SystemExit(tests.stderr if tests else "Regression executable was not run.")
    if benchmark is None or benchmark.returncode != 0:
        raise SystemExit(
            benchmark.stderr if benchmark else "Benchmark executable was not run."
        )
    if not valid_measurements:
        raise SystemExit("Expected three sizes with five verified repetitions each.")
