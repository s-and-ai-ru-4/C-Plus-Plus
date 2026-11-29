# Evidence for R22-T019 (`sorting/quick_sort_iterative.cpp`, `partition`)

## Function Analysis
- **Signature**: `int partition(std::vector<int> &arr, int start, int end)`
- **Inputs**: `arr` (`std::vector<int>&`), `start` (inclusive start index), `end` (inclusive end index, `start <= end`)
- **Result**: `int` final pivot index `p` (`start <= p <= end`), with `arr[start..p-1] <= arr[p]` and `arr[p+1..end] > arr[p]`
- **Mutates input**: Yes (rearranges `arr[start..end]` in place)
- **Dependencies**: `<algorithm>`, `<cassert>`, `<iostream>`, `<stack>`, `<vector>`

## Fixture Verification
- `[3, 1, 2]` -> pivot `2` placed at `p = 1`, `arr = [1, 2, 3]`
- `[2, 2, 1]` -> pivot `1` placed at `p = 0`, `arr = [1, 2, 2]`
- `[1, 2, 3]` -> pivot `3` placed at `p = 2`, `arr = [1, 2, 3]`
- `[3, 2, 1]` -> pivot `1` placed at `p = 0`, `arr = [1, 2, 3]`
- `[42]` (smallest input, `n = 1`) -> pivot `42` at `p = 0`, `arr = [42]`

## Complexity Experiment (`n = end - start + 1`, 5 repetitions per size, seeds `1000..1004`)
| `n` | Comparisons (exact) | Swaps Median [Range] | Time (us) Median [Range] |
|---|---|---|---|
| 1000 | 999 (`n - 1`) | 479 [25..952] | 1.17 [0.75..3.54] |
| 5000 | 4999 (`n - 1`) | 3900 [3208..4694] | 9.42 [6.04..14.96] |
| 25000 | 24999 (`n - 1`) | 6600 [2665..14138] | 79.62 [38.04..153.58] |

- **Claim vs Observation**: `partition` is $\Theta(n)$ time (always `n - 1` comparisons, `1..n` swaps) and $O(1)$ auxiliary space. (By contrast, `iterativeQuickSort` is $O(N \log N)$ best/average and $O(N^2)$ worst-case.) Pass/fail assertions use exact operation counts (`comparisons == n - 1`, `1 <= swaps <= n`), never wall-clock thresholds.

## Tool Versions
- Compiler: Apple clang version 21.0.0 (`clang++ -std=c++17 -Wall -Wextra -Wno-register -Werror=vla`)
- CMake: 4.4.5
- Python: 3.14.7
