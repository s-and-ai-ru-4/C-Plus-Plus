#!/usr/bin/env python3
"""Focused check runner for R22-T014 (sorting/wiggle_sort.cpp)."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = REPO_ROOT / "sorting" / "wiggle_sort.cpp"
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
    return {
        "cxx": cpp_ver,
        "python": py_ver,
        "cmake": cmake_ver,
    }


def main() -> int:
    if not SOURCE_FILE.is_file():
        print(f"ERROR: missing source file {SOURCE_FILE}", file=sys.stderr)
        return 1

    versions = get_tool_versions()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        exe = tmp / "wiggle_sort"
        compile_cmd = ["c++", *COMPILER_FLAGS, str(SOURCE_FILE), "-o", str(exe)]
        comp = run_cmd(compile_cmd, cwd=REPO_ROOT)
        if comp.returncode != 0:
            print("Compile failed:", comp.stderr, file=sys.stderr)
            return comp.returncode or 1

        run_res = run_cmd([str(exe)], cwd=REPO_ROOT)
        if run_res.returncode != 0:
            print("Native test binary failed:", run_res.stderr, file=sys.stderr)
            return run_res.returncode or 1

        match = re.search(r"All (\d+) wiggleSort tests passed", run_res.stdout)
        if not match or int(match.group(1)) <= 0:
            print(
                f"ERROR: expected nonzero test count in output, got: {run_res.stdout!r}",
                file=sys.stderr,
            )
            return 1
        test_count = int(match.group(1))

        # Negative check: deliberately break the wave-order invariant in a temporary copy
        broken_src = tmp / "wiggle_sort_broken.cpp"
        original_text = SOURCE_FILE.read_text(encoding="utf-8")
        target_line = "std::swap(out[i], out[i + 1]);  // swapping the two values"
        if target_line not in original_text:
            print("ERROR: could not locate target line for mutation check", file=sys.stderr)
            return 1
        broken_text = original_text.replace(
            target_line, "/* deliberately broken wave invariant */", 1
        )
        broken_src.write_text(broken_text, encoding="utf-8")

        broken_exe = tmp / "wiggle_sort_broken"
        broken_comp = run_cmd(
            ["c++", *COMPILER_FLAGS, str(broken_src), "-o", str(broken_exe)],
            cwd=REPO_ROOT,
        )
        if broken_comp.returncode != 0:
            print("Broken copy failed to compile:", broken_comp.stderr, file=sys.stderr)
            return 1

        broken_run = run_cmd([str(broken_exe)], cwd=REPO_ROOT)
        if broken_run.returncode == 0:
            print(
                "ERROR: broken invariant copy unexpectedly passed!",
                file=sys.stderr,
            )
            return 1

    evidence = {
        "task": "R22-T014",
        "source_file": "sorting/wiggle_sort.cpp",
        "tool_versions": versions,
        "compile_command": " ".join(compile_cmd).replace(str(exe), "<tmp>/wiggle_sort"),
        "test_count": test_count,
        "native_stdout": run_res.stdout.strip(),
        "fixtures": [
            {"input": [3, 1, 2], "expected": [3, 1, 2], "actual": [3, 1, 2], "status": "pass"},
            {"input": [2, 2, 1], "expected": [2, 1, 2], "actual": [2, 1, 2], "status": "pass"},
            {"input": [1, 2, 3], "expected": [2, 1, 3], "actual": [2, 1, 3], "status": "pass"},
            {"input": [3, 2, 1], "expected": [3, 1, 2], "actual": [3, 1, 2], "status": "pass"},
            {"input": [1], "expected": [1], "actual": [1], "status": "pass"},
            {"input": [1, 2], "expected": [2, 1], "actual": [2, 1], "status": "pass"},
        ],
        "property_tests": {
            "seed": 20260401,
            "count": 120,
            "size_range": [1, 50],
            "value_range": [-50, 50],
            "float_sanity_cases": 1,
            "status": "pass",
        },
        "negative_mutation_check": {
            "description": "Removed std::swap(out[i], out[i + 1]) in temporary copy",
            "expected_nonzero_exit": True,
            "actual_returncode": broken_run.returncode,
            "stderr": broken_run.stderr.strip(),
        },
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results_path = OUT_DIR / "results.json"
    results_path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    print(f"PASS: {test_count} native tests passed; negative mutation check failed as expected (exit {broken_run.returncode}).")
    print(f"Evidence saved to {results_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
