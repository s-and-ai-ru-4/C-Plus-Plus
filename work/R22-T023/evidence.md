# Evidence for R22-T023 (`sorting/slow_sort.cpp`, `SlowSort`)

## Function Analysis
- **Signature**: `void SlowSort(int a[], int i, int j)`
- **Inputs**: `a` (array of `int`), `i` (inclusive start index), `j` (inclusive end index)
- **Result**: `void` (mutates `a[i..j]` in place into non-decreasing order; no-op if `i >= j`)
- **Mutates input**: Yes (in-place swaps on `a`)
- **Dependencies**: `<algorithm>`, `<cassert>`, `<iostream>`, `<vector>`

## Independent Oracle Comparison (22 inputs + 1 boundary)
Every input is copied into `expected` (sorted with `std::sort`) and `actual` (sorted in place with `SlowSort(actual.data(), 0, n - 1)`), checking `std::is_sorted` and `actual == expected` (same multiset and order):
- `[3, 1, 2]` -> `[1, 2, 3]` (match)
- `[2, 2, 1]` -> `[1, 2, 2]` (match)
- `[1, 2, 3]` -> `[1, 2, 3]` (match)
- `[3, 2, 1]` -> `[1, 2, 3]` (match)
- Plus 18 additional small cases (1-element, 2-element, duplicates, negatives, zeros, 4- and 5-element arrays) and `i >= j` no-op on `[7]`: all matched `std::sort`.

## Note on Existing `main()`
`main()` in the original file calls `SlowSort(arr, 0, size);` (off-by-one when `size > 0`; safe when `size == 0` because `0 >= 0` returns immediately). Preserved `main()` and passed `0\n` in `check.py` after running `test()`.

## Tool Versions
- Compiler: Apple clang version 21.0.0 (`clang++ -std=c++17 -Wall -Wextra -Wno-register -Werror=vla`)
- CMake: 4.4.5
- Python: 3.14.7
