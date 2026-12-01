## Summary

- Rename the candidate/division-loop state in `is_factorial` to describe what it represents.
- Add explicit assertions for candidate values 0, 1, 2, 5, and 120 while preserving the predicate's behavior and signature.

## Verification

- `python3 work/R22-T036/check.py` — all 9 assertions pass.
- Built with C++17 and the repository warning flags. CMake is unavailable in this environment.

## Fixture note

`is_factorial` returns a boolean for a candidate value; it does not compute factorial values. The issue's listed outputs `1, 1, 2, 120` do not match this public interface, so the checks assert the documented predicate results instead. Zero remains outside the source's documented positive-integer domain.

Refs #1
