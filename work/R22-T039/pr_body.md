## Summary

- State the actual DNF domain `{0, 1, 2}`, the O(n) total time bound, and O(n) storage for the returned copy.
- Add exact valid-domain regression cases for `[2, 0, 1]`, duplicates, ordered/reversed input, and the one-element case.
- Add a fixed-seed benchmark mode that times only `dnfSort`, validates exact output outside the timed interval, and reports five-run median and range.

## Verification

- `python3 work/R22-T039/check.py` — functional checks and all 15 benchmark repetitions pass.
- This run's medians were 0.006 ms at n=1,000, 0.866 ms at n=100,000, and 4.155 ms at n=1,000,000; timings are observations, not pass/fail thresholds.
- Built with C++17, repository warning flags, and `-O2` for measurement. CMake is unavailable in this environment.

## Fixture note

The issue's generic `[3, 1, 2]` fixture contains `3`, which is outside `dnfSort`'s three-value domain. The regression and benchmark use only valid values.

Refs #4
