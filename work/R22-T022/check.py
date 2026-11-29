#!/usr/bin/env python3
"""Focused check runner for R22-T022 (sorting/swap_sort.cpp)."""

import pathlib
import subprocess
import sys
import tempfile

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "sorting" / "swap_sort.cpp"
CXX_FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]
TEST_COUNT = 7


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        exe = pathlib.Path(tmpdir) / "swap_sort_test"
        compile_cmd = ["clang++", *CXX_FLAGS, str(SRC), "-o", str(exe)]
        print("Compile command:", " ".join(compile_cmd))
        res = subprocess.run(compile_cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(res.stdout)
            print(res.stderr, file=sys.stderr)
            return res.returncode

        print("Run command:", str(exe))
        run_res = subprocess.run([str(exe)], capture_output=True, text=True)
        if run_res.returncode != 0:
            print(run_res.stdout)
            print(run_res.stderr, file=sys.stderr)
            return run_res.returncode

        print(f"PASS: {TEST_COUNT} assertions passed (stdout: {run_res.stdout.strip()})")
        return 0


if __name__ == "__main__":
    sys.exit(main())
