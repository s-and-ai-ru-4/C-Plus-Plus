#!/usr/bin/env python3
"""Focused check & mutation-resistance runner for R22-T020 (inorder_successor_of_bst.cpp)."""

import pathlib
import subprocess
import sys
import tempfile

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "operations_on_datastructures" / "inorder_successor_of_bst.cpp"
CXX_FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]
TEST_COUNT = 4  # testCase_1, testCase_2, testCase_3, testCase_4


def compile_and_run(cpp_path: pathlib.Path, out_exe: pathlib.Path, label: str) -> subprocess.CompletedProcess:
    compile_cmd = ["clang++", *CXX_FLAGS, str(cpp_path), "-o", str(out_exe)]
    print(f"[{label}] Compile command:", " ".join(compile_cmd))
    res = subprocess.run(compile_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr, file=sys.stderr)
        sys.exit(res.returncode)
    return subprocess.run([str(out_exe)], capture_output=True, text=True)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = pathlib.Path(tmpdir)
        orig_res = compile_and_run(SRC, tmp / "bst_orig", "original")
        if orig_res.returncode != 0:
            print(orig_res.stdout)
            print(orig_res.stderr, file=sys.stderr)
            return orig_res.returncode

        # Temporary mutant (never committed): in Case 1 of getInorderSuccessor,
        # return current->right directly instead of findMinNode(current->right).
        orig_text = SRC.read_text()
        target = "return findMinNode(current->right);"
        replacement = "return current->right;"
        assert target in orig_text, "Expected target line not found"
        mutant_text = orig_text.replace(target, replacement, 1)

        mut_src = tmp / "bst_mutant.cpp"
        mut_src.write_text(mutant_text)
        mut_res = compile_and_run(mut_src, tmp / "bst_mut", "temporary-mutant")
        if mut_res.returncode == 0:
            print("FAIL: temporary mutant unexpectedly passed!", file=sys.stderr)
            return 1

        print(f"Mutant failed as expected (exit code {mut_res.returncode}):")
        for line in mut_res.stderr.strip().splitlines()[-3:]:
            print(" ", line)
        print(f"PASS: {TEST_COUNT} test suites passed on original; mutant caught")
        return 0


if __name__ == "__main__":
    sys.exit(main())
