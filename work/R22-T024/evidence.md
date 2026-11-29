# Evidence for R22-T024 (`data_structures/trie_using_hashmap.cpp`, `Trie`)

## Class & API Analysis
- **Class**: `data_structures::trie_using_hashmap::Trie`
- **Methods**:
  - `void insert(const std::string& word)` — inserts `word` into trie; sets `word_end = true` on terminal node (if `curr != root_node`).
  - `bool search(const std::string& word)` — returns `true` iff `word` is marked as a complete word (`word_end == true`).
  - `bool startwith(const std::string& prefix)` — returns `true` iff `prefix` exists as a path from root.
  - `void delete_word(std::string word)` — removes `word` from trie.
  - `std::vector<std::string> predict_words(const std::string& prefix)` — returns all words starting with `prefix`.

## Invariants Checked
1. **Whole-word vs prefix distinction**: `startwith(p)` is `true` for every prefix `p` of an inserted word, whereas `search(p)` is `true` only when `p` itself was inserted.
2. **Insert monotonicity & idempotency**: Inserting a new word or repeating an existing word never removes or unmarks any previously inserted word.

## Readable Fixture Case
- Insert `"car"`, `"cat"`, `"dog"`:
  - `search("car") == true`, `search("cat") == true`, `search("dog") == true`
  - `startwith("ca") == true`, `search("ca") == false`
  - `startwith("do") == true`, `search("do") == false`
  - Re-insert `"car"` -> all three remain present and `"ca"` remains prefix-only.

## Seeded Random Cases
- Generator: `std::mt19937` with fixed seed `2601010230u`, 120 words of length 1..6 over `'a'..'d'`.
- Verified all 120 steps against reference `std::set<std::string>` for `inserted` and `prefixes`.

## Temporary Mutant Verification
- In a temporary copy (never committed), `startwith` was mutated from `return true;` to `return curr->word_end;`.
- Original passed; temporary mutant failed `assert(trie.startwith("ca"))` with non-zero exit code.

## Tool Versions
- Compiler: Apple clang version 21.0.0 (`clang++ -std=c++17 -Wall -Wextra -Wno-register -Werror=vla`)
- CMake: 4.4.5
- Python: 3.14.7
