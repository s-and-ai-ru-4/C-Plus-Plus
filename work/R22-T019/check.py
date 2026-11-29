#!/usr/bin/env python3
"""Focused check runner & complexity experiment for R22-T019 (sorting/quick_sort_iterative.cpp)."""

import pathlib
import statistics
import subprocess
import sys
import tempfile

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "sorting" / "quick_sort_iterative.cpp"
CXX_FLAGS = ["-std=c++17", "-Wall", "-Wextra", "-Wno-register", "-Werror=vla"]
TEST_COUNT = 7  # 2 existing iterativeQuickSort tests + 5 partition fixture regressions

BENCH_CPP = r"""
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>

static int partition_instrumented(std::vector<int>& arr, int start, int end,
                                  long long& comparisons, long long& swaps) {
    int pivot = arr[end];
    int index = start - 1;
    for (int j = start; j < end; j++) {
        comparisons++;
        if (arr[j] <= pivot) {
            swaps++;
            std::swap(arr[++index], arr[j]);
        }
    }
    swaps++;
    std::swap(arr[index + 1], arr[end]);
    return index + 1;
}

int main() {
    const std::vector<int> sizes = {1000, 5000, 25000};
    const int reps = 5;
    for (int n : sizes) {
        for (int r = 0; r < reps; ++r) {
            std::mt19937 rng(static_cast<unsigned>(1000 + r));
            std::uniform_int_distribution<int> dist(-100000, 100000);
            std::vector<int> arr(n);
            for (int i = 0; i < n; ++i) arr[i] = dist(rng);
            std::vector<int> copy_for_multiset = arr;

            long long comps = 0, swaps = 0;
            auto t0 = std::chrono::steady_clock::now();
            int p = partition_instrumented(arr, 0, n - 1, comps, swaps);
            auto t1 = std::chrono::steady_clock::now();
            double us = std::chrono::duration<double, std::micro>(t1 - t0).count();

            // Correctness check outside timed section
            assert(p >= 0 && p < n);
            for (int i = 0; i < p; ++i) assert(arr[i] <= arr[p]);
            for (int i = p + 1; i < n; ++i) assert(arr[i] > arr[p]);
            assert(comps == n - 1);
            assert(swaps >= 1 && swaps <= n);
            std::sort(arr.begin(), arr.end());
            std::sort(copy_for_multiset.begin(), copy_for_multiset.end());
            assert(arr == copy_for_multiset);

            std::cout << n << " " << r << " " << comps << " " << swaps << " " << us << "\n";
        }
    }
    return 0;
}
"""


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = pathlib.Path(tmpdir)
        exe = tmp / "quick_sort_test"
        compile_cmd = ["clang++", *CXX_FLAGS, str(SRC), "-o", str(exe)]
        print("Compile command:", " ".join(compile_cmd))
        res = subprocess.run(compile_cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(res.stdout)
            print(res.stderr, file=sys.stderr)
            return res.returncode

        run_res = subprocess.run([str(exe)], capture_output=True, text=True)
        if run_res.returncode != 0:
            print(run_res.stdout)
            print(run_res.stderr, file=sys.stderr)
            return run_res.returncode

        # Run complexity experiment (3 sizes, 5 reps each, fixed seeds)
        bench_src = tmp / "bench_partition.cpp"
        bench_exe = tmp / "bench_partition"
        bench_src.write_text(BENCH_CPP)
        bres = subprocess.run(
            ["clang++", *CXX_FLAGS, "-O2", str(bench_src), "-o", str(bench_exe)],
            capture_output=True,
            text=True,
        )
        if bres.returncode != 0:
            print(bres.stderr, file=sys.stderr)
            return bres.returncode

        brun = subprocess.run([str(bench_exe)], capture_output=True, text=True)
        if brun.returncode != 0:
            print(brun.stderr, file=sys.stderr)
            return brun.returncode

        by_n = {}
        for line in brun.stdout.strip().splitlines():
            n_s, _, c_s, s_s, us_s = line.split()
            n = int(n_s)
            by_n.setdefault(n, []).append((int(c_s), int(s_s), float(us_s)))

        print("\nComplexity Experiment (n = end - start + 1, 5 reps/size, fixed seeds 1000..1004):")
        for n in sorted(by_n):
            comps = [x[0] for x in by_n[n]]
            swaps = [x[1] for x in by_n[n]]
            times = [x[2] for x in by_n[n]]
            print(
                f"  n={n}: comps={comps[0]} (exact n-1), "
                f"swaps median={statistics.median(swaps):.0f} [range {min(swaps)}..{max(swaps)}], "
                f"time_us median={statistics.median(times):.2f} [range {min(times):.2f}..{max(times):.2f}]"
            )

        print(f"\nPASS: {TEST_COUNT} assertions + 15 complexity experiment runs passed")
        return 0


if __name__ == "__main__":
    sys.exit(main())
