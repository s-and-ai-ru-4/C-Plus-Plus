## Summary

- Add an executable quicksort example to the Doxygen documentation.
- Trace input `[3, 1, 2]` with pivot `2`: the partition pass leaves `[1, 2, 3]` with bounds `i = 0`, `j = 2`; the two one-element recursive ranges complete the result.
- Add deterministic checks for duplicates, ordered and reversed inputs, a singleton, and an empty vector; confirm the by-value overload preserves its input.

## Verification

- `python3 work/R22-T037/check.py` — the partition state, bounds, documented output, fixtures, and existing randomized checks pass.
- Built with C++17 and the repository warning flags. CMake is unavailable in this environment.

Refs #2
