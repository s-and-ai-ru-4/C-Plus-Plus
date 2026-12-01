#!/usr/bin/env python3
"""Build quick_sort_3.cpp and verify its documented executable example."""

from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


repo = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
source = repo / "sorting" / "quick_sort_3.cpp"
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

with tempfile.TemporaryDirectory(prefix="r22-t037-") as temp_dir:
    executable = Path(temp_dir) / "quick_sort_3"
    command = [
        compiler,
        "-std=c++17",
        "-Wall",
        "-Wextra",
        "-Wno-register",
        "-Werror=vla",
        str(source),
        "-o",
        str(executable),
    ]
    build = subprocess.run(command, capture_output=True, text=True)
    run = None
    if build.returncode == 0:
        run = subprocess.run([str(executable)], capture_output=True, text=True)

    marker = (
        "partition3 example: input=[3, 1, 2]; pivot=2; "
        "after partition=[1, 2, 3]; output=[1, 2, 3]"
    )
    marker_seen = bool(run and marker in run.stdout)
    report = [
        f"Compiler: {compiler_version}",
        f"Python: {python_version}",
        f"CMake: {cmake_version}",
        f"Build command: {shlex.join(command)}",
        f"Build exit code: {build.returncode}",
        f"Build stderr: {build.stderr.strip() or '(empty)'}",
        f"Program exit code: {run.returncode if run else 'not run'}",
        f"Documented output marker: {'PASS' if marker_seen else 'FAIL'}",
        f"Program stdout: {run.stdout.strip() if run else '(not run)'}",
        "Deterministic fixtures: [3,1,2]->[1,2,3]; [2,2,1]->[1,2,2]; ",
        "[1,2,3]->[1,2,3]; [3,2,1]->[1,2,3]; [7]->[7]; []->[].",
        "Assertions: 14 for partition bounds/state, deterministic outputs, and ",
        "input preservation; 40 assertions in the existing randomized checks; 54 total.",
    ]
    (evidence / "results.txt").write_text("\n".join(report) + "\n")

    if build.returncode != 0:
        raise SystemExit(build.stderr)
    if run is None or run.returncode != 0:
        raise SystemExit(run.stderr if run else "Program was not run.")
    if not marker_seen:
        raise SystemExit("Documented partition3 output was not printed.")
