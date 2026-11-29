# Evidence for R22-T020 (`operations_on_datastructures/inorder_successor_of_bst.cpp`, `Node`)

## Type & Function Analysis
- **Node type**: `operations_on_datastructures::inorder_traversal_of_bst::Node` (`int64_t data`, `Node *left`, `Node *right`)
- **Operations exercised**: `makeBST`, `getInorderSuccessor`, `deallocate`
- **Mutates input**: `getInorderSuccessor` is read-only on the tree; `makeBST`/`Insert` allocates and links `Node`s; `deallocate` frees all nodes.

## Fixture Verification (`{4, 2, 6, 1, 3, 5, 7}`)
- Tree structure: root `4` -> left `2` (`1`, `3`), right `6` (`5`, `7`).
- Inorder traversal: `[1, 2, 3, 4, 5, 6, 7]` (verified sorted before and after queries).
- Root successor (`4`): `5` (Case 1: leftmost node of right subtree `6`).
- Leaf successors (Case 2): `1 -> 2`, `3 -> 4`, `5 -> 6`, `7 -> nullptr`.

## Mutation-Resistance Test
- **Mutated line (temporary copy only, never committed)**:
  `return findMinNode(current->right);` -> `return current->right;`
- **Minimal failing input**: `{4, 2, 6, 5}` (or full fixture `{4, 2, 6, 1, 3, 5, 7}`), querying `getInorderSuccessor(root, 4)`.
- **Original vs Mutant**:
  - Original returns `5` -> `assert(succ4 != nullptr && succ4->data == 5)` **passes**.
  - Mutant returns `6` -> `assert(succ4 != nullptr && succ4->data == 5)` **fails** (abort).

## Tool Versions
- Compiler: Apple clang version 21.0.0 (`clang++ -std=c++17 -Wall -Wextra -Wno-register -Werror=vla`)
- CMake: 4.4.5
- Python: 3.14.7
