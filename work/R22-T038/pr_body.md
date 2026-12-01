## Summary

- Clarify that `closed > open` prunes a prefix that closes before it opens.
- Add a focused `n = 2` regression for that recursive path and verify that a subsequent `n = 1` call on the same object still returns `[()]`.
- Preserve the public behavior and avoid inventing an exception for an unsupported input.

## Verification

- `python3 work/R22-T038/check.py` — the prune-path checks and existing examples pass.
- Built with C++17 and the repository warning flags. CMake is unavailable in this environment.

Refs #3
