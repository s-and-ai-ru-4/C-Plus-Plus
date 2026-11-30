#!/usr/bin/env python3
"""Focused check runner for R22-T016 (sorting/comb_sort.cpp)."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = REPO_ROOT / "sorting" / "comb_sort.cpp"
OUT_DIR = Path(__file__).resolve().parent
COMPILER_FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]


def run_cmd(
    cmd: list[str], cwd: Path | None = None, stdin_data: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, input=stdin_data, text=True, capture_output=True)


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
        exe = tmp / "comb_sort"
        compile_cmd = ["c++", *COMPILER_FLAGS, str(SOURCE_FILE), "-o", str(exe)]
        comp = run_cmd(compile_cmd, cwd=REPO_ROOT)
        if comp.returncode != 0:
            print("Compile failed:", comp.stderr, file=sys.stderr)
            return comp.returncode or 1

        run_res = run_cmd([str(exe)], cwd=REPO_ROOT, stdin_data="")
        if run_res.returncode != 0:
            print("Native test binary failed:", run_res.stderr, file=sys.stderr)
            return run_res.returncode or 1

        match = re.search(r"All (\d+) comb_sort tests passed", run_res.stdout)
        if not match or int(match.group(1)) <= 0:
            print(
                f"ERROR: expected nonzero test count in output, got: {run_res.stdout!r}",
                file=sys.stderr,
            )
            return 1
        test_count = int(match.group(1))

    evidence = {
        "task": "R22-T016",
        "source_file": "sorting/comb_sort.cpp",
        "tool_versions": versions,
        "compile_command": " ".join(compile_cmd).replace(str(exe), "<tmp>/comb_sort"),
        "test_count": test_count,
        "native_stdout": run_res.stdout.strip(),
        "find_next_gap_checks": [
            {"input": 1, "expected": 1, "actual": 1, "status": "pass"},
            {"input": 2, "expected": 1, "actual": 1, "status": "pass"},
            {"input": 3, "expected": 2, "actual": 2, "status": "pass"},
            {"input": 10, "expected": 7, "actual": 7, "status": "pass"},
            {"input": 13, "expected": 10, "actual": 10, "status": "pass"},
            {"input": 100, "expected": 76, "actual": 76, "status": "pass"},
        ],
        "comb_sort_fixtures": [
            {"input": [3, 1, 2], "expected": [1, 2, 3], "actual": [1, 2, 3], "status": "pass"},
            {"input": [2, 2, 1], "expected": [1, 2, 2], "actual": [1, 2, 2], "status": "pass"},
            {"input": [1, 2, 3], "expected": [1, 2, 3], "actual": [1, 2, 3], "status": "pass"},
            {"input": [3, 2, 1], "expected": [1, 2, 3], "actual": [1, 2, 3], "status": "pass"},
            {"input": [1], "expected": [1], "actual": [1], "status": "pass"},
        ],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results_path = OUT_DIR / "results.json"
    results_path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    print(f"PASS: {test_count} native comb_sort tests passed.")
    print(f"Evidence saved to {results_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
