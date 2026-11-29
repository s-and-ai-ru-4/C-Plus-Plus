// C++ program to find minimum number of swaps required to sort an array
#include <algorithm>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>

/**
 * @brief Returns the minimum number of swaps required to sort an array of
 * distinct elements in ascending order.
 * @details
 * Supported boundary contract:
 * - Valid boundary: `n == 0` (returns 0; `arr` is not dereferenced) and
 *   `n == 1` (returns 0).
 * - Valid interior: `n >= 2` with `arr != nullptr`.
 * - Explicitly unsupported: `n < 0` (invalid negative allocation size) or
 *   `n > 0 && arr == nullptr`.
 * - Note on duplicates: Because `std::sort` orders `(value, index)` pairs,
 *   duplicate values (e.g., `{2, 2, 1}`) can form extra cycles and yield a
 *   larger count (`2`) than the true minimum (`1`).
 * Does not mutate `arr`.
 * @param arr Input array of integers
 * @param n Number of elements in `arr` (`n >= 0`)
 * @return Minimum swap count (for distinct elements)
 */
int minSwaps(int arr[], int n) {
    // Create an array of pairs where first
    // element is array element and second element
    // is position of first element
    std::pair<int, int> *arrPos = new std::pair<int, int>[n];
    for (int i = 0; i < n; i++) {
        arrPos[i].first = arr[i];
        arrPos[i].second = i;
    }

    // Sort the array by array element values to
    // get right position of every element as second
    // element of pair.
    std::sort(arrPos, arrPos + n);

    // To keep track of visited elements. Initialize
    // all elements as not visited or false.
    std::vector<bool> vis(n, false);

    // Initialize result
    int ans = 0;

    // Traverse array elements
    for (int i = 0; i < n; i++) {
        // already swapped and corrected or
        // already present at correct pos
        if (vis[i] || arrPos[i].second == i)
            continue;

        // find out the number of node in
        // this cycle and add in ans
        int cycle_size = 0;
        int j = i;
        while (!vis[j]) {
            vis[j] = 1;

            // move to next node
            j = arrPos[j].second;
            cycle_size++;
        }

        // Update answer by adding current cycle.
        if (cycle_size > 0) {
            ans += (cycle_size - 1);
        }
    }

    delete[] arrPos;

    // Return result
    return ans;
}

/**
 * @brief Self-test implementations covering boundary and interior cases.
 * @returns void
 */
static void test() {
    // Valid boundary: n == 0 (empty collection; arr not dereferenced)
    assert(minSwaps(nullptr, 0) == 0);

    // Valid boundary: n == 1 (smallest non-empty collection)
    int single[] = {42};
    assert(minSwaps(single, 1) == 0);

    // Valid interior: already sorted [1, 2, 3] -> 0 swaps
    int sorted_arr[] = {1, 2, 3};
    assert(minSwaps(sorted_arr, 3) == 0);

    // Valid interior: reversed [3, 2, 1] -> 1 swap (swap 3 and 1)
    int rev_arr[] = {3, 2, 1};
    assert(minSwaps(rev_arr, 3) == 1);

    // Valid interior: cyclic permutation [3, 1, 2] -> 2 swaps (3-cycle)
    int cyc_arr[] = {3, 1, 2};
    assert(minSwaps(cyc_arr, 3) == 2);

    // Valid interior with duplicates: [2, 2, 1]
    // Note: mathematical minimum is 1, but minSwaps returns 2 due to (val, idx)
    // pair tie-breaking.
    int dup_arr[] = {2, 2, 1};
    assert(minSwaps(dup_arr, 3) == 2);

    // Original sample fixture: three 2-cycles (6<->1, 7<->2, 8<->3) -> 3 swaps
    int sample_arr[] = {6, 7, 8, 1, 2, 3, 9, 12};
    int sample_n = sizeof(sample_arr) / sizeof(int);
    assert(minSwaps(sample_arr, sample_n) == 3);
}

// program to test
int main() {
    test();
    int arr[] = {6, 7, 8, 1, 2, 3, 9, 12};
    int n = (sizeof(arr) / sizeof(int));
    std::cout << minSwaps(arr, n);
    return 0;
}
