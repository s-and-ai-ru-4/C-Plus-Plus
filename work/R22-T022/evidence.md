# Evidence for R22-T022 (`sorting/swap_sort.cpp`, `minSwaps`)

## Function Analysis
- **Signature**: `int minSwaps(int arr[], int n)`
- **Inputs**: `arr` (pointer to `int` array), `n` (number of elements)
- **Result**: `int` (minimum swap count to sort `arr` in ascending order, assuming distinct elements)
- **Mutates input**: No (copies into `arrPos`)
- **Dependencies**: `<algorithm>`, `<cassert>`, `<iostream>`, `<utility>`, `<vector>`

## Boundary Table (citing `sorting/swap_sort.cpp`)
| Category | Condition | Example Input | Expected | Actual |
|---|---|---|---|---|
| Explicitly unsupported | `n < 0` or (`n > 0 && arr == nullptr`) | `n = -1` | UB / invalid `new[]` size | Not called in normal tests |
| Valid boundary | `n == 0` | `minSwaps(nullptr, 0)` | `0` | `0` |
| Valid boundary | `n == 1` | `[42]` | `0` | `0` |
| Valid interior | `n >= 2`, already sorted | `[1, 2, 3]` | `0` | `0` |
| Valid interior | `n >= 2`, reversed | `[3, 2, 1]` | `1` | `1` |
| Valid interior | `n >= 2`, 3-cycle | `[3, 1, 2]` | `2` | `2` |
| Valid interior (duplicates) | `n >= 2`, duplicate values | `[2, 2, 1]` | `2` (actual behavior; math min is `1`) | `2` |
| Valid interior (sample) | `n == 8` | `[6, 7, 8, 1, 2, 3, 9, 12]` | `3` | `3` |

## Note on `[2, 2, 1]`
Mathematically, `[2, 2, 1]` can be sorted to `[1, 2, 2]` in 1 swap (`swap(arr[0], arr[2])`). However, `minSwaps` stores `(arr[i], i)` pairs and sorts them with `std::sort`, which breaks ties by original index `i`: `(1,2), (2,0), (2,1)`. This forms a 3-cycle (`0 -> 2 -> 1 -> 0`) and returns `2`. Existing behavior is preserved and documented.

## Tool Versions
- Compiler: Apple clang version 21.0.0 (`clang++ -std=c++17 -Wall -Wextra -Wno-register -Werror=vla`)
- CMake: 4.4.5
- Python: 3.14.7
