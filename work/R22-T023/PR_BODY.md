# PR Title
R22-T023: Add SlowSort reference-comparison tests against std::sort (slow_sort.cpp)

# PR Body
Refs #17
Task: `R22-T023`

## What Changed
- `sorting/slow_sort.cpp`:
  - Added Doxygen documentation on `SlowSort` explaining its inclusive `[i, j]` bounds and tracing `[3, 1, 2]` step-by-step.
  - Added `test()` comparing `SlowSort` against an independent `std::sort` oracle on 22 small valid inputs (including `[3, 1, 2]`, `[2, 2, 1]`, `[1, 2, 3]`, `[3, 2, 1]`, negatives, duplicates, and 1..5 element arrays) plus the `i >= j` no-op boundary.
- `work/R22-T023/check.py` and `work/R22-T023/evidence.md`: Focused check runner and comparison evidence.

## How to Run the Check
```bash
python3 work/R22-T023/check.py
```

## Results
- `23` reference-comparison checks passed (`clang++ -std=c++17 -Wall -Wextra -Wno-register -Werror=vla`).

## Justification
Comparing `SlowSort`'s in-place output against `std::sort` on a copy checks both sortedness (`std::is_sorted`) and multiset preservation (`actual == expected`) without calling `SlowSort` inside the oracle.
