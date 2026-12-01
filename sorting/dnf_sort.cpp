/**
 * @file
 * @brief Implementation of the [DNF
 * sort](https://www.geeksforgeeks.org/sort-an-array-of-0s-1s-and-2s/)
 * implementation
 * @details
 * C++ program to sort an array with 0, 1 and 2 in a single pass(DNF sort).
 * Since one traversal of the array is there hence it works in O(n) time
 * complexity.
 * @author [Sujal Gupta](https://github.com/heysujal)
 */

#include <algorithm>  /// for std::is_sorted
#include <cassert>    /// for assert
#include <chrono>     /// for timing the algorithm
#include <cstdint>
#include <cstring>    /// for std::strcmp
#include <iomanip>    /// for benchmark output formatting
#include <iostream>   /// for std::swap and io operations
#include <random>     /// for repeatable benchmark inputs
#include <vector>     /// for std::vector

/**
 * @namespace sorting
 * @breif Sorting algorithms
 */
namespace sorting {
/**
 * @namespace dnf_sort
 * @brief Functions for the [DNF
 * sort](https://en.wikipedia.org/wiki/Dutch_national_flag_problem)
 * implementation
 */
namespace dnf_sort {
/**
 * @brief Sort a copy of a non-empty sequence containing only 0, 1, and 2.
 * @tparam T type of array
 * @param in_arr array to be sorted
 * @returns a sorted copy of the input array
 * @details Each pass removes one value from the unresolved interval: values
 * `0` and `1` advance `mid`, while value `2` moves the high boundary left.
 * For an input of size n, the loop performs at most n passes, so the complete
 * operation, including the input copy, takes O(n) time. The returned copy
 * uses O(n) additional storage. Inputs must be non-empty and contain only
 * values in {0, 1, 2}.
 */
template <typename T>
std::vector<T> dnfSort(const std::vector<T> &in_arr) {
    std::vector<T> arr(in_arr);
    uint64_t lo = 0;
    uint64_t hi = arr.size() - 1;
    uint64_t mid = 0;

    // Iterate till all the elements
    // are sorted
    while (mid <= hi) {
        switch (arr[mid]) {
            // If the element is 0
            case 0:
                std::swap(arr[lo++], arr[mid++]);
                break;

            // If the element is 1 .
            case 1:
                mid++;
                break;

            // If the element is 2
            case 2:
                std::swap(arr[mid], arr[hi--]);
                break;
        }
    }
    return arr;
}
}  // namespace dnf_sort
}  // namespace sorting

/**
 * @brief Self-test implementations
 * @returns void
 */
static void test() {
    // 1st test
    // [1, 0, 2, 1] return [0, 1, 1, 2]
    std::vector<uint64_t> array1 = {0, 1, 1, 2};
    std::cout << "Test 1... ";
    std::vector<uint64_t> arr1 = sorting::dnf_sort::dnfSort(array1);
    assert(std::is_sorted(std::begin(arr1), std::end(arr1)));
    std::cout << "passed" << std::endl;
    // 2nd test
    // [1, 0, 0, 1, 1, 0, 2, 1] return [0, 0, 0, 1, 1, 1, 1, 2]
    std::vector<uint64_t> array2 = {1, 0, 0, 1, 1, 0, 2, 1};
    std::cout << "Test 2... ";
    std::vector<uint64_t> arr2 = sorting::dnf_sort::dnfSort(array2);
    assert(std::is_sorted(std::begin(arr2), std::end(arr2)));
    std::cout << "passed" << std::endl;
    // 3rd test
    // [1, 1, 0, 0, 1, 2, 2, 0, 2, 1] return [0, 0, 0, 1, 1, 1, 1, 2, 2, 2]
    std::vector<uint64_t> array3 = {1, 1, 0, 0, 1, 2, 2, 0, 2, 1};
    std::cout << "Test 3... ";
    std::vector<uint64_t> arr3 = sorting::dnf_sort::dnfSort(array3);
    assert(std::is_sorted(std::begin(arr3), std::end(arr3)));
    std::cout << "passed" << std::endl;
    // 4th test
    // [2, 2, 2, 0, 0, 1, 1] return [0, 0, 1, 1, 2, 2, 2]
    std::vector<uint64_t> array4 = {2, 2, 2, 0, 0, 1, 1};
    std::cout << "Test 4... ";
    std::vector<uint64_t> arr4 = sorting::dnf_sort::dnfSort(array4);
    assert(std::is_sorted(std::begin(arr4), std::end(arr4)));
    std::cout << "passed" << std::endl;

    // Regression: the valid input [2, 0, 1] must return [0, 1, 2].
    const std::vector<uint64_t> array5 = {2, 0, 1};
    const std::vector<uint64_t> expected5 = {0, 1, 2};
    const std::vector<uint64_t> arr5 = sorting::dnf_sort::dnfSort(array5);
    assert(arr5 == expected5);
    assert(array5 == std::vector<uint64_t>({2, 0, 1}));

    // The DNF domain is {0, 1, 2}; use its valid duplicate/order fixtures.
    assert(sorting::dnf_sort::dnfSort(std::vector<uint64_t>({2, 2, 1})) ==
           std::vector<uint64_t>({1, 2, 2}));
    assert(sorting::dnf_sort::dnfSort(std::vector<uint64_t>({0, 1, 2})) ==
           std::vector<uint64_t>({0, 1, 2}));
    assert(sorting::dnf_sort::dnfSort(std::vector<uint64_t>({2, 1, 0})) ==
           std::vector<uint64_t>({0, 1, 2}));
    assert(sorting::dnf_sort::dnfSort(std::vector<uint64_t>({1})) ==
           std::vector<uint64_t>({1}));
    std::cout << "Test 5... valid-domain fixtures passed" << std::endl;
}

/** Run a fixed-seed scaling experiment without timing setup or checks. */
static void benchmark_dnf_sort() {
    constexpr uint32_t seed = 20261201;
    constexpr size_t repetitions = 5;
    const std::vector<size_t> sizes = {1000, 100000, 1000000};
    std::mt19937 generator(seed);
    std::uniform_int_distribution<uint64_t> value_distribution(0, 2);

    std::cout << "seed=" << seed << " repetitions=" << repetitions << '\n';
    for (const size_t size : sizes) {
        std::vector<double> elapsed_ms;
        for (size_t repetition = 0; repetition < repetitions; repetition++) {
            // Input generation and expected-output calculation stay outside
            // the timed interval. Every repetition gets a fresh input.
            std::vector<uint64_t> input(size);
            for (uint64_t &value : input) {
                value = value_distribution(generator);
            }
            const std::vector<uint64_t> original = input;
            std::vector<uint64_t> expected = input;
            std::sort(expected.begin(), expected.end());

            const auto start = std::chrono::steady_clock::now();
            const std::vector<uint64_t> actual =
                sorting::dnf_sort::dnfSort(input);
            const auto finish = std::chrono::steady_clock::now();

            // Verify exact output and the documented non-mutation behavior
            // after stopping the timer.
            assert(actual == expected);
            assert(input == original);
            elapsed_ms.push_back(
                std::chrono::duration<double, std::milli>(finish - start)
                    .count());
        }

        std::sort(elapsed_ms.begin(), elapsed_ms.end());
        std::cout << "size=" << size << " median_ms=" << std::fixed
                  << std::setprecision(3) << elapsed_ms[repetitions / 2]
                  << " min_ms=" << elapsed_ms.front()
                  << " max_ms=" << elapsed_ms.back()
                  << " verified=" << repetitions << '/' << repetitions
                  << '\n';
    }
}

/**
 * @brief Main function
 * @returns 0 on exit
 */
int main(int argc, char *argv[]) {
    if (argc == 2 && std::strcmp(argv[1], "--benchmark") == 0) {
        benchmark_dnf_sort();
        return 0;
    }
    if (argc != 1) {
        std::cerr << "Usage: dnf_sort [--benchmark]" << std::endl;
        return 2;
    }
    test();  // execute the test
    return 0;
}
