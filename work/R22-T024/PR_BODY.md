# PR Title
R22-T024: Document Trie invariants and add invariant-based tests (trie_using_hashmap.cpp)

# PR Body
Refs #18
Task: `R22-T024`

## What Changed
- `data_structures/trie_using_hashmap.cpp`:
  - Documented `Trie` invariants in Doxygen comments: whole-word queries (`search`) and prefix queries (`startwith`) remain distinct, and `insert` is monotonic and idempotent.
  - Added `test_invariants()` testing the `{"car", "cat", "dog"}` fixture (including `"ca"` prefix-only and repeated `"car"` insertion) plus `120` seeded random cases (`std::mt19937` seed `2601010230u`) cross-checked against `std::set<std::string>`.
- `work/R22-T024/check.py` and `work/R22-T024/evidence.md`: Automated runner (including temporary mutant verification) and evidence.

## How to Run the Check
```bash
python3 work/R22-T024/check.py
```

## Results
- `121` invariant cases (`1` fixed fixture + `120` seeded random steps) passed on original.
- A temporary mutant changing `startwith` to `return curr->word_end;` failed with exit code `-6`.

## Justification
Each `Trie::Node` stores `word_end` independently of its `children` map. Checking every inserted word and every prefix after each of the 120 insertions proves `search` and `startwith` stay distinct and no insertion ever overwrites or erases prior words.
