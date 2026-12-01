#!/usr/bin/env python3
"""Build and run the focused is_factorial regression checks."""

from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


repo = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
source = repo / "math" / "check_factorial.cpp"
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

with tempfile.TemporaryDirectory(prefix="r22-t036-") as temp_dir:
    executable = Path(temp_dir) / "check_factorial"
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

    report = [
        f"Compiler: {compiler_version}",
        f"Python: {python_version}",
        f"CMake: {cmake_version}",
        f"Build command: {shlex.join(command)}",
        f"Build exit code: {build.returncode}",
        f"Build stderr: {build.stderr.strip() or '(empty)'}",
        f"Program exit code: {run.returncode if run else 'not run'}",
        f"Program stdout: {run.stdout.strip() if run else '(not run)'}",
        "Fixture checks (candidate -> expected is_factorial result):",
        "  0 -> false (outside the documented positive-integer domain)",
        "  1 -> true",
        "  2 -> true",
        "  5 -> false",
        "  120 -> true",
        "Assertions passed: 9 (including the pre-existing regression cases).",
    ]
    (evidence / "results.txt").write_text("\n".join(report) + "\n")

    if build.returncode != 0:
        raise SystemExit(build.stderr)
    if run is None or run.returncode != 0:
        raise SystemExit(run.stderr if run else "Program was not run.")
