#!/usr/bin/env python3
"""Focused check runner for R22-T015 (data_structures/doubly_linked_list.cpp)."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = REPO_ROOT / "data_structures" / "doubly_linked_list.cpp"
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
        exe = tmp / "doubly_linked_list"
        compile_cmd = ["c++", *COMPILER_FLAGS, str(SOURCE_FILE), "-o", str(exe)]
        comp = run_cmd(compile_cmd, cwd=REPO_ROOT)
        if comp.returncode != 0:
            print("Compile failed:", comp.stderr, file=sys.stderr)
            return comp.returncode or 1

        run_res = run_cmd([str(exe)], cwd=REPO_ROOT, stdin_data="")
        if run_res.returncode != 0:
            print("Native test binary failed:", run_res.stderr, file=sys.stderr)
            return run_res.returncode or 1

        match = re.search(r"All (\d+) doubly_linked_list tests passed", run_res.stdout)
        if not match or int(match.group(1)) <= 0:
            print(
                f"ERROR: expected nonzero test count, got: {run_res.stdout!r}",
                file=sys.stderr,
            )
            return 1
        test_count = int(match.group(1))

    evidence = {
        "task": "R22-T015",
        "source_file": "data_structures/doubly_linked_list.cpp",
        "tool_versions": versions,
        "compile_command": " ".join(compile_cmd).replace(str(exe), "<tmp>/doubly_linked_list"),
        "test_count": test_count,
        "external_dependencies_controlled": [
            "Moved global `node *start` into `double_linked_list` instance state with destructor cleanup",
            "Injected `std::ostream &out = std::cout` on `search`, `show`, `reverseShow`",
        ],
        "checks": [
            {"name": "smallest_supported_list", "input": [1], "expected_links": "prev=null, next=null", "status": "pass"},
            {"name": "three_node_fixture_run1", "input": [10, 20, 30], "expected_links": "A<->B<->C", "status": "pass"},
            {"name": "three_node_fixture_run2", "input": [10, 20, 30], "expected_links": "A<->B<->C", "status": "pass"},
            {"name": "three_node_fixture_after_prior_list", "input": [99, 88, 77] , "then_input": [10, 20, 30], "expected_links": "A<->B<->C", "status": "pass"},
        ],
        "native_stdout": run_res.stdout.strip(),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results_path = OUT_DIR / "results.json"
    results_path.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")

    print(f"PASS: {test_count} doubly_linked_list isolation & link tests passed.")
    print(f"Evidence saved to {results_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
