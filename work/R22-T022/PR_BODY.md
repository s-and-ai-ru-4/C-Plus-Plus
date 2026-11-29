# PR Title
R22-T022: Document minSwaps boundary contract and add boundary tests (swap_sort.cpp)

# PR Body
Refs #16
Task: `R22-T022`

## What Changed
- `sorting/swap_sort.cpp`:
  - Added Doxygen documentation on `minSwaps` specifying valid boundaries (`n == 0`, `n == 1`), valid interior (`n >= 2`), explicitly unsupported inputs (`n < 0` or `n > 0 && arr == nullptr`), and the duplicate-element tie-breaking behavior on `[2, 2, 1]`.
  - Added `test()` with `assert()` checks for `n == 0`, `n == 1` (`[42]`), `[1, 2, 3]`, `[3, 2, 1]`, `[3, 1, 2]`, `[2, 2, 1]`, and `[6, 7, 8, 1, 2, 3, 9, 12]`.
- `work/R22-T022/check.py` and `work/R22-T022/evidence.md`: Focused check runner and boundary evidence.

## How to Run the Check
```bash
python3 work/R22-T022/check.py
```

## Results
- `7` assertions passed (`clang++ -std=c++17 -Wall -Wextra -Wno-register -Werror=vla`).

## Justification
`minSwaps` allocates `new std::pair<int, int>[n]` and `std::vector<bool>(n, false)`, so `n >= 0` is the exact supported domain (`n == 0` is safe and returns `0`, while `n < 0` is invalid). On `[2, 2, 1]`, sorting `(value, index)` pairs creates a 3-cycle and returns `2` (even though 1 swap suffices mathematically); this existing behavior is preserved and documented.
