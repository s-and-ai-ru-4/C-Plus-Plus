# PR Title
R22-T020: Add mutation-resistant BST inorder-successor tests (inorder_successor_of_bst.cpp)

# PR Body
Refs #20
Task: `R22-T020`

## What Changed
- `operations_on_datastructures/inorder_successor_of_bst.cpp`:
  - Documented protected `Node` and `getInorderSuccessor` invariants (sorted inorder traversal and intact child links across queries).
  - Added `testCase_4()` building a BST from `{4, 2, 6, 1, 3, 5, 7}`, verifying sorted inorder traversal `[1, 2, 3, 4, 5, 6, 7]`, child links before/after queries, root successor (`4 -> 5`), and leaf successors (`1 -> 2`, `3 -> 4`, `5 -> 6`, `7 -> nullptr`).
- `work/R22-T020/check.py` and `work/R22-T020/evidence.md`: Automated runner and evidence.

## How to Run the Check
```bash
python3 work/R22-T020/check.py
```

## Results
- `4` test suites passed on the original source (`clang++ -std=c++17 -Wall -Wextra -Wno-register -Werror=vla`).
- A temporary mutant changing `return findMinNode(current->right);` to `return current->right;` failed with exit code `-6` (assertion failure).

## Justification
`getInorderSuccessor` has two distinct branches: descending to the leftmost node in the right subtree (Case 1, tested at root `4 -> 5`) and walking ancestors for the deepest left-turn parent (Case 2, tested at leaves `1, 3, 5, 7`). Verifying both branches plus sorted inorder traversal and child-link integrity catches single-line boundary/return mutations.
