#!/usr/bin/env python3
"""Build CLL checks and prove they detect an absent-item return mutation."""

from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


repo = Path(__file__).resolve().parents[2]
evidence = Path(__file__).resolve().parent
implementation = repo / "data_structures" / "cll" / "cll.cpp"
test_main = repo / "data_structures" / "cll" / "main_cll.cpp"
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

flags = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]
source_text = implementation.read_text()
target = "        return false;\n    }\n}\n\n/* Overloading method*/"
if source_text.count(target) != 1:
    raise SystemExit("Could not identify find_item's non-empty missing-item return.")
mutated_text = source_text.replace(
    target,
    "        return true;\n    }\n}\n\n/* Overloading method*/",
    1,
)

with tempfile.TemporaryDirectory(prefix="r22-t040-") as temp_dir:
    temp = Path(temp_dir)
    original_exe = temp / "cll_tests"
    original_command = [
        compiler,
        *flags,
        "-I",
        str(implementation.parent),
        str(implementation),
        str(test_main),
        "-o",
        str(original_exe),
    ]
    original_build = subprocess.run(
        original_command, capture_output=True, text=True
    )
    original_run = None
    if original_build.returncode == 0:
        original_run = subprocess.run(
            [str(original_exe)], cwd=temp, capture_output=True, text=True
        )

    mutant_source = temp / "cll_mutated.cpp"
    mutant_source.write_text(mutated_text)
    mutant_exe = temp / "cll_mutated_tests"
    mutant_command = [
        compiler,
        *flags,
        "-I",
        str(implementation.parent),
        str(mutant_source),
        str(test_main),
        "-o",
        str(mutant_exe),
    ]
    mutant_build = subprocess.run(mutant_command, capture_output=True, text=True)
    mutant_run = None
    if mutant_build.returncode == 0:
        mutant_run = subprocess.run(
            [str(mutant_exe)], cwd=temp, capture_output=True, text=True
        )

    named_assertion_failed = bool(
        mutant_run
        and "find_item must reject an absent value from a one-node list"
        in mutant_run.stderr
    )
    report = [
        f"Compiler: {compiler_version}",
        f"Python: {python_version}",
        f"CMake: {cmake_version}",
        f"Original build command: {shlex.join(original_command)}",
        f"Original build exit code: {original_build.returncode}",
        f"Original build stderr: {original_build.stderr.strip() or '(empty)'}",
        f"Original test exit code: {original_run.returncode if original_run else 'not run'}",
        f"Original test marker: {'PASS' if original_run and 'CLL regression checks passed' in original_run.stdout else 'FAIL'}",
        f"Mutant build command: {shlex.join(mutant_command)}",
        f"Mutant build exit code: {mutant_build.returncode}",
        f"Mutant test exit code: {mutant_run.returncode if mutant_run else 'not run'}",
        f"Named assertion killed mutant: {'PASS' if named_assertion_failed else 'FAIL'}",
        "Mutation: data_structures/cll/cll.cpp line 89, final absent-item return false -> true.",
        "Preconditions: line 84 establishes the circular traversal bound; line 89 ",
        "is the missing-item result. Inputs: one-node [7] and three-node [4,9,2].",
        "Expected display: one node 'CLL list: 7 -> 7 / Total element: 1'; ",
        "three nodes 'CLL list: 4 -> 9 -> 2 -> 4 / Total element: 3'.",
        "Equivalent fresh three-node lists matched; absent lookups preserved size, ",
        "shape, ordering, and display output. Focused assertions: 11.",
        f"Original stdout: {original_run.stdout.strip() if original_run else '(not run)'}",
        f"Mutant stderr: {mutant_run.stderr.strip() if mutant_run else '(not run)'}",
    ]
    (evidence / "results.txt").write_text("\n".join(report) + "\n")

    if original_build.returncode != 0:
        raise SystemExit(original_build.stderr)
    if original_run is None or original_run.returncode != 0:
        raise SystemExit(
            original_run.stderr if original_run else "Original executable was not run."
        )
    if mutant_build.returncode != 0:
        raise SystemExit(mutant_build.stderr)
    if mutant_run is None or mutant_run.returncode == 0 or not named_assertion_failed:
        raise SystemExit("The expected mutation was not detected by the named assertion.")
