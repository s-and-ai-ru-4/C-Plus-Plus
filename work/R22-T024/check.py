#!/usr/bin/env python3
"""Focused check runner for R22-T024 (data_structures/trie_using_hashmap.cpp)."""

import pathlib
import subprocess
import sys
import tempfile

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "data_structures" / "trie_using_hashmap.cpp"
CXX_FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]
TEST_COUNT = 121  # 1 fixed fixture ("car", "cat", "dog") + 120 seeded cases


def compile_and_run(cpp_path: pathlib.Path, out_exe: pathlib.Path, label: str) -> int:
    compile_cmd = ["clang++", *CXX_FLAGS, str(cpp_path), "-o", str(out_exe)]
    print(f"[{label}] Compile command:", " ".join(compile_cmd))
    res = subprocess.run(compile_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr, file=sys.stderr)
        return res.returncode
    run_res = subprocess.run([str(out_exe)], capture_output=True, text=True)
    return run_res.returncode


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = pathlib.Path(tmpdir)
        rc = compile_and_run(SRC, tmp / "trie_orig", "original")
        if rc != 0:
            print(f"FAIL: original exited with {rc}", file=sys.stderr)
            return rc

        # Prove the invariant check fails when whole-word vs prefix is broken
        # in a temporary copy (startwith returning curr->word_end instead of true)
        orig_text = SRC.read_text()
        mutant_text = orig_text.replace(
            "        return true;\n    }\n\n    /**\n     * @brief delete a word",
            "        return curr->word_end;\n    }\n\n    /**\n     * @brief delete a word",
            1,
        )
        assert mutant_text != orig_text, "Failed to apply temporary mutant"
        mut_src = tmp / "trie_mutant.cpp"
        mut_src.write_text(mutant_text)
        mut_rc = compile_and_run(mut_src, tmp / "trie_mut", "temporary-mutant")
        if mut_rc == 0:
            print("FAIL: temporary mutant unexpectedly passed!", file=sys.stderr)
            return 1
        print(f"PASS: {TEST_COUNT} invariant cases passed; temporary mutant failed with exit code {mut_rc}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
