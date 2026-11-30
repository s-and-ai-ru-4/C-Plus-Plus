#!/usr/bin/env python3
"""Focused check runner for R22-T017 (others/fast_integer_input.cpp)."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = REPO_ROOT / "others" / "fast_integer_input.cpp"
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
        exe = tmp / "fast_integer_input"
        compile_cmd = ["c++", *COMPILER_FLAGS, str(SOURCE_FILE), "-o", str(exe)]
        comp = run_cmd(compile_cmd, cwd=REPO_ROOT)
        if comp.returncode != 0:
            print("Compile failed:", comp.stderr, file=sys.stderr)
            return comp.returncode or 1

        self_test = run_cmd([str(exe), "--test"], cwd=REPO_ROOT)
        if self_test.returncode != 0:
            print("Native --test failed:", self_test.stderr, file=sys.stderr)
            return self_test.returncode or 1

        match = re.search(r"All (\d+) fastinput tests passed", self_test.stdout)
        if not match or int(match.group(1)) <= 0:
            print(
                f"ERROR: expected nonzero test count, got: {self_test.stdout!r}",
                file=sys.stderr,
            )
            return 1
        in_binary_count = int(match.group(1))

        cli_cases = [
            {"input": "0\n", "expected": "0", "kind": "smallest_valid"},
            {"input": "-42\n", "expected": "-42", "kind": "ordinary_negative"},
            {"input": "123\n", "expected": "123", "kind": "ordinary_positive"},
        ]
        cli_results = []
        for tc in cli_cases:
            res = run_cmd([str(exe)], cwd=REPO_ROOT, stdin_data=tc["input"])
            actual = res.stdout.strip()
            if res.returncode != 0 or actual != tc["expected"]:
                print(
                    f"CLI mismatch for {tc['input']!r}: expected {tc['expected']!r}, got {actual!r} (rc={res.returncode})",
                    file=sys.stderr,
                )
                return 1
            cli_results.append(
                {
                    "kind": tc["kind"],
                    "input": tc["input"],
                    "expected": tc["expected"],
                    "actual": actual,
                    "status": "pass",
                }
            )

    total_count = in_binary_count + len(cli_results)
    evidence = {
        "task": "R22-T017",
        "source_file": "others/fast_integer_input.cpp",
        "tool_versions": versions,
        "compile_command": " ".join(compile_cmd).replace(str(exe), "<tmp>/fast_integer_input"),
        "test_count": total_count,
        "preconditions_by_source_line": {
            "non_null_output_pointer": "line 28/32: fastinput(int *number) dereferences *number = 0",
            "optional_negative_sign": "line 36: if (c == '-') sets negative = true and reads next char",
            "ascii_digit_loop": "line 46: for (; (c > 47 && c < 58); c = std::getchar())",
            "sign_application": "line 51: if (negative) *(number) *= -1",
        },
        "in_binary_stdout": self_test.stdout.strip(),
        "cli_worked_examples": cli_results,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results_path = OUT_DIR / "results.json"
    results_path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    print(f"PASS: {total_count} fastinput checks passed ({in_binary_count} in-binary + {len(cli_results)} CLI).")
    print(f"Evidence saved to {results_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
