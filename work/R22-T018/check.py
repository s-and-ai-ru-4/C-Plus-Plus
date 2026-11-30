#!/usr/bin/env python3
"""Focused check runner for R22-T018 (numerical_methods/brent_method_extrema.cpp)."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = REPO_ROOT / "numerical_methods" / "brent_method_extrema.cpp"
OUT_DIR = Path(__file__).resolve().parent
COMPILER_FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]


def run_cmd(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)


def get_tool_versions() -> dict[str, str]:
    cpp_ver = run_cmd(["c++", "--version"]).stdout.strip().splitlines()[0]
    py_ver = run_cmd([sys.executable, "--version"]).stdout.strip()
    cmake_res = run_cmd(["which", "cmake"])
    cmake_ver = (
        run_cmd(["cmake", "--version"]).stdout.strip().splitlines()[0]
        if cmake_res.returncode == 0
        else "not installed (used CMakeLists.txt flags directly with c++)"
    )
    return {"cxx": cpp_ver, "python": py_ver, "cmake": cmake_ver}


def main() -> int:
    if not SOURCE_FILE.is_file():
        print(f"ERROR: missing source file {SOURCE_FILE}", file=sys.stderr)
        return 1

    versions = get_tool_versions()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        exe = tmp / "brent_method_extrema"
        compile_cmd = ["c++", *COMPILER_FLAGS, str(SOURCE_FILE), "-o", str(exe)]
        comp = run_cmd(compile_cmd, cwd=REPO_ROOT)
        if comp.returncode != 0:
            print("Compile failed:", comp.stderr, file=sys.stderr)
            return comp.returncode or 1

        run_res = run_cmd([str(exe)], cwd=REPO_ROOT)
        if run_res.returncode != 0:
            print("Native test binary failed:", run_res.stderr, file=sys.stderr)
            return run_res.returncode or 1

        match = re.search(r"All (\d+) brent_method_extrema tests passed", run_res.stdout)
        if not match or int(match.group(1)) <= 0:
            print(
                f"ERROR: expected nonzero test count, got: {run_res.stdout!r}",
                file=sys.stderr,
            )
            return 1
        test_count = int(match.group(1))

        if "Search range must be greater than" not in run_res.stderr:
            print(
                f"ERROR: degenerate-range fallback branch (lines 42-45) was not reached; stderr={run_res.stderr!r}",
                file=sys.stderr,
            )
            return 1

    evidence = {
        "task": "R22-T018",
        "source_file": "numerical_methods/brent_method_extrema.cpp",
        "tool_versions": versions,
        "compile_command": " ".join(compile_cmd).replace(str(exe), "<tmp>/brent_method_extrema"),
        "test_count": test_count,
        "tested_failure_branch": {
            "source_lines": "42-45",
            "condition": "else if (std::abs(lim_a - lim_b) <= EPSILON)",
            "input": {"f": "(x - 5)^2 + 1", "lim_a": 3.0, "lim_b": 3.0},
            "expected": {"return_value": 3.0, "eval_count": 0},
            "stderr": run_res.stderr.strip(),
        },
        "anchors_and_neighbor": [
            {"test": "test1", "input": "f(x)=(x-2)^2 on [-1, 5]", "expected": 2.0, "tolerance": "EPSILON", "status": "pass"},
            {"test": "test2", "input": "f(x)=-x^(1/x) on [-2, 5]", "expected": "M_E", "tolerance": "EPSILON", "status": "pass"},
            {"test": "test3", "input": "f(x)=cos(x) on [-4, 12]", "expected": "M_PI", "tolerance": "EPSILON", "status": "pass"},
            {"test": "test_degenerate_range_fallback", "input": "f(x)=(x-5)^2+1 on [3, 3] then [0, 10]", "expected": "3.0 (fallback) then 5.0 (valid)", "status": "pass"},
        ],
        "native_stdout": run_res.stdout.strip(),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results_path = OUT_DIR / "results.json"
    results_path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    print(f"PASS: {test_count} brent_method_extrema tests passed (failure branch lines 42-45 reached).")
    print(f"Evidence saved to {results_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
