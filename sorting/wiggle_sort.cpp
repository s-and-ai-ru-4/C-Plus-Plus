/**
 * \addtogroup sorting Sorting Algorithms
 * @{
 * \file
 * \brief [Wiggle Sort Algorithm]
 * (https://leetcode.com/problems/wiggle-sort-ii/) Implementation
 *
 * \author [Roshan Kanwar](http://github.com/roshan0708)
 *
 * \details
 * Wiggle Sort sorts the array into a wave like array.
 * An array ‘arr[0..n-1]’ is sorted in wave form,
 * if arr[0] >= arr[1] <= arr[2] >= arr[3] <= arr[4] >= …..
 *
 * \example
 * arr = [1,1,5,6,1,4], after wiggle sort arr will become equal to [1,1,6,1,5,4]
 * arr = [2,8,9,1,7], after wiggle sort arr will become equal to [8,2,9,1,7]
 */

#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>  /// for io operations
#include <random>
#include <vector>

/**
 * @namespace sorting
 * @brief Sorting algorithms
 */
namespace sorting {
/**
 * @namespace wiggle_sort
 * @brief Functions for [Wiggle
 * Sort](https://leetcode.com/problems/wiggle-sort-ii/) algorithm
 */
namespace wiggle_sort {

/**
 *
 * @brief Function used for sorting the elements in wave form.
 * @details
 * Checking whether the even indexed elements are greater than
 * their adjacent odd elements.
 * Traversing all even indexed elements of the input arr.
 * If current element is smaller than the previous odd element, swap them.
 * If current element is smaller than the next odd element, swap them.
 *
 * Invariants (for non-empty input `arr` of size `n >= 1`):
 * - Wave order: for all `0 <= k < n - 1`, `out[k] >= out[k + 1]` when `k` is
 *   even, and `out[k] <= out[k + 1]` when `k` is odd.
 * - Multiplicity preservation: `out` is a permutation of `arr`.
 * - Non-mutating contract: `arr` is passed by const reference and is not
 *   modified; a new sorted vector is returned.
 *
 * @param arr input array (non-empty, unsorted elements)
 * @return std::vector<T> wave-sorted copy of `arr`
 *
 */
template <typename T>  // this allows to have vectors of ints, double, float,
                       // etc
std::vector<T> wiggleSort(const std::vector<T> &arr) {
    uint32_t size = arr.size();

    std::vector<T> out(
        arr);  // create a copy of input vector. this way, the original input
               // vector does not get modified. a sorted array is returned.

    for (uint32_t i = 0; i < size; i += 2) {
        if (i > 0 && out[i - 1] > out[i]) {
            std::swap(out[i], out[i - 1]);  // swapping the two values
        }

        if (i < size - 1 && out[i] < out[i + 1]) {
            std::swap(out[i], out[i + 1]);  // swapping the two values
        }
    }

    return out;  // returns the sorted vector
}
}  // namespace wiggle_sort
}  // namespace sorting

/**
 *
 * @brief Utility function used for printing the elements.
 * Prints elements of the array after they're sorted using wiggle sort
 * algorithm.
 *
 * @param arr array containing the sorted elements
 *
 */
template <typename T>
static void displayElements(const std::vector<T> &arr) {
    uint32_t size = arr.size();

    std::cout << "Sorted elements are as follows: ";

    std::cout << "[";

    for (uint32_t i = 0; i < size; i++) {
        std::cout << arr[i];
        if (i != size - 1) {
            std::cout << ", ";
        }
    }

    std::cout << "]" << std::endl;
}

/**
 * @brief Verify wave-order and multiplicity-preservation invariants.
 * @tparam T element type
 * @param input original input vector
 * @param output vector returned by wiggleSort
 */
template <typename T>
static void verifyWiggleInvariant(const std::vector<T> &input,
                                  const std::vector<T> &output) {
    assert(output.size() == input.size());

    for (size_t i = 0; i + 1 < output.size(); ++i) {
        if (i % 2 == 0) {
            assert(output[i] >= output[i + 1]);
        } else {
            assert(output[i] <= output[i + 1]);
        }
    }

    std::vector<T> sorted_in(input);
    std::vector<T> sorted_out(output);
    std::sort(sorted_in.begin(), sorted_in.end());
    std::sort(sorted_out.begin(), sorted_out.end());
    assert(sorted_in == sorted_out);
}

/**
 * @brief Run deterministic fixture and property tests for wiggleSort.
 * @returns void
 */
static void test() {
    struct FixtureCase {
        std::vector<int> input;
        std::vector<int> expected;
    };

    // Fixture cases covering unsorted, duplicates, ascending, descending,
    // smallest supported collection (size 1), and 2-element pair.
    const std::vector<FixtureCase> fixtures = {
        {{3, 1, 2}, {3, 1, 2}},
        {{2, 2, 1}, {2, 1, 2}},
        {{1, 2, 3}, {2, 1, 3}},
        {{3, 2, 1}, {3, 1, 2}},
        {{1}, {1}},
        {{1, 2}, {2, 1}},
    };

    int total_tests = 0;
    for (const auto &tc : fixtures) {
        const std::vector<int> original(tc.input);
        const std::vector<int> result =
            sorting::wiggle_sort::wiggleSort(tc.input);
        assert(tc.input == original);  // source non-mutation contract
        assert(result == tc.expected);
        verifyWiggleInvariant(tc.input, result);
        ++total_tests;
    }

    displayElements(sorting::wiggle_sort::wiggleSort(fixtures[2].input));

    // Deterministic property tests over 120 bounded valid inputs (size >= 1)
    constexpr uint32_t kSeed = 20260401;
    constexpr int kPropertyCases = 120;
    std::mt19937 rng(kSeed);
    std::uniform_int_distribution<size_t> len_dist(1, 50);
    std::uniform_int_distribution<int> val_dist(-50, 50);

    for (int c = 0; c < kPropertyCases; ++c) {
        const size_t n = len_dist(rng);
        std::vector<int> data(n);
        for (size_t i = 0; i < n; ++i) {
            data[i] = val_dist(rng);
        }
        const std::vector<int> original(data);
        const std::vector<int> result = sorting::wiggle_sort::wiggleSort(data);
        assert(data == original);  // source non-mutation contract
        verifyWiggleInvariant(data, result);
        ++total_tests;
    }

    // Float sanity case
    const std::vector<float> float_in = {-1.5F, 2.5F, 0.0F, 2.5F, -3.0F};
    const std::vector<float> float_orig(float_in);
    const std::vector<float> float_out =
        sorting::wiggle_sort::wiggleSort(float_in);
    assert(float_in == float_orig);
    verifyWiggleInvariant(float_in, float_out);
    ++total_tests;

    std::cout << "All " << total_tests << " wiggleSort tests passed\n";
}

/** Driver Code */
int main() {
    test();
    return 0;
}

/** @} */
