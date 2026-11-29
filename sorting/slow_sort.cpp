// Returns the sorted vector after performing SlowSort
// It is a sorting algorithm that is of humorous nature and not useful.
// It's based on the principle of multiply and surrender, a tongue-in-cheek joke
// of divide and conquer. It was published in 1986 by Andrei Broder and Jorge
// Stolfi in their paper Pessimal Algorithms and Simplexity Analysis. This
// algorithm multiplies a single problem into multiple subproblems It is
// interesting because it is provably the least efficient sorting algorithm that
// can be built asymptotically, and with the restriction that such an algorithm,
// while being slow, must still all the time be working towards a result.

#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

/**
 * @brief Sorts subarray `a[i..j]` (inclusive bounds) in ascending order
 * using the SlowSort ("multiply and surrender") algorithm.
 * @details
 * Representative trace for `[3, 1, 2]` (`i = 0, j = 2`):
 * - `m = 1`: `SlowSort(a, 0, 1)` sorts `[3, 1]` into `[1, 3, 2]`.
 * - `SlowSort(a, 2, 2)` returns immediately (`i >= j`).
 * - Since `a[2] (2) < a[1] (3)`, they swap to `[1, 2, 3]`, placing the maximum
 *   at `a[2]`.
 * - `SlowSort(a, 0, 1)` leaves `[1, 2, 3]`.
 * @param a Array of integers (mutated in place)
 * @param i Inclusive start index
 * @param j Inclusive end index (`i >= j` is a no-op)
 * @return void
 */
void SlowSort(int a[], int i, int j) {
    if (i >= j)
        return;
    int m = i + (j - i) / 2;  // midpoint, implemented this way to avoid
                              // overflow
    int temp;
    SlowSort(a, i, m);
    SlowSort(a, m + 1, j);
    if (a[j] < a[m]) {
        temp = a[j];  // swapping a[j] & a[m]
        a[j] = a[m];
        a[m] = temp;
    }
    SlowSort(a, i, j - 1);
}

/**
 * @brief Reference-comparison regression tests against `std::sort`.
 * @returns void
 */
static void test() {
    const std::vector<std::vector<int>> cases = {
        {3, 1, 2},
        {2, 2, 1},
        {1, 2, 3},
        {3, 2, 1},
        {42},
        {2, 1},
        {1, 2},
        {5, 5},
        {0, 0, 0},
        {-3, -1, -2},
        {-5, 0, 5, -1},
        {1, 1, 2},
        {2, 1, 2},
        {4, 1, 3, 2},
        {1, 2, 3, 4},
        {4, 3, 2, 1},
        {2, 1, 2, 1},
        {10, -10, 0, 10, -10},
        {5, 4, 3, 2, 1},
        {1, 3, 2, 4, 5},
        {3, 3, 1, 2, 2},
        {-1, -5, -3, -2, -4},
    };

    for (const auto &input : cases) {
        std::vector<int> expected = input;
        std::sort(expected.begin(), expected.end());

        std::vector<int> actual = input;
        SlowSort(actual.data(), 0, static_cast<int>(actual.size()) - 1);

        assert(std::is_sorted(actual.begin(), actual.end()));
        assert(actual == expected);
    }

    // Also verify no-op boundary when i >= j
    int single[] = {7};
    SlowSort(single, 0, 0);
    assert(single[0] == 7);
}

// Sample Main function

int main() {
    test();
    int size;
    std::cout << "\nEnter the number of elements : ";

    std::cin >> size;

    int *arr = new int[size];

    std::cout << "\nEnter the unsorted elements : ";

    for (int i = 0; i < size; ++i) {
        std::cout << "\n";
        std::cin >> arr[i];
    }

    SlowSort(arr, 0, size);

    std::cout << "Sorted array\n";

    for (int i = 0; i < size; ++i) {
        std::cout << arr[i] << " ";
    }

    delete[] arr;
    return 0;
}
