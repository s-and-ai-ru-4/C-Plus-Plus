# PR Title
R22-T019: Document partition Theta(n) complexity and add fixture regressions (quick_sort_iterative.cpp)

# PR Body
Refs #19
Task: `R22-T019`

## What Changed
- `sorting/quick_sort_iterative.cpp`:
  - Updated Doxygen comment on `partition` to state $\Theta(n)$ time and $O(1)$ auxiliary space where `n = end - start + 1` (`n - 1` comparisons, `1..n` swaps).
  - Added 5 `partition` fixture regressions (`[3, 1, 2]`, `[2, 2, 1]`, `[1, 2, 3]`, `[3, 2, 1]`, `[42]`) checking the returned pivot index and partition property (`<= pivot` left, `> pivot` right).
- `work/R22-T019/check.py` and `work/R22-T019/evidence.md`: Focused check runner, complexity experiment (`n = 1000, 5000, 25000`, 5 reps/size), and evidence.

## How to Run the Check
```bash
python3 work/R22-T019/check.py
```

## Results
- `7` assertions + `15` complexity experiment runs passed.
- Observed exact comparisons = `n - 1` across all 15 runs; median times: `1.17 us` (`n=1000`), `9.42 us` (`n=5000`), `79.62 us` (`n=25000`).

## Justification
The `for (int j = start; j < end; j++)` loop executes `n - 1` times regardless of data order, giving $\Theta(n)$ complexity for `partition` (distinct from `iterativeQuickSort`'s $O(N^2)$ worst-case).
