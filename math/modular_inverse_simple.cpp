/**
 * @file
 * @brief Simple implementation of [modular multiplicative
 * inverse](https://en.wikipedia.org/wiki/Modular_multiplicative_inverse)
 *
 * @details
 * this algorithm calculates the modular inverse x^{-1} \mod y iteratively
 */

#include <cassert>   /// for assert
#include <cstdint>   /// for uint64_t
#include <iostream>  /// for IO operations

/**
 * @brief Function imod
 * Calculates the modular inverse of x with respect to y, x^{-1} \mod y
 * @details Tries aux = y * k + 1 for k = 0, 1, 2, ... until x divides aux,
 * then returns aux / x. Example: imod(3, 11) tries aux = 1 (not divisible by
 * 3), then aux = 12, so it returns 12 / 3 = 4. Check: 3 * 4 = 12 = 11 + 1.
 *
 * Supported inputs: x >= 1, y >= 2 and gcd(x, y) = 1; the result is then in
 * [1, y - 1]. For y = 1 it returns 1 (every number is an inverse modulo 1;
 * the canonical value would be 0). x = 0 divides by zero, and when
 * gcd(x, y) != 1 no inverse exists, so the loop practically never ends.
 * @param x number
 * @param y number
 * @returns the modular inverse
 */
uint64_t imod(uint64_t x, uint64_t y) {
    uint64_t aux = 0;  // auxiliary variable
    uint64_t itr = 0;  // iteration counter

    do {  // run the algorithm while not find the inverse
        aux = y * itr + 1;
        itr++;
    } while (aux % x);  // while module aux % x non-zero

    return aux / x;
}

/**
 * @brief  self-test implementations
 * @returns void
 */
static void test() {
    std::cout << "First case testing... \n";
    // for a = 3 and b = 11 return 4
    assert(imod(3, 11) == 4);
    std::cout << "\nPassed!\n";

    std::cout << "Second case testing... \n";
    // for a = 3 and b = 26 return 9
    assert(imod(3, 26) == 9);
    std::cout << "\nPassed!\n";

    std::cout << "Third case testing... \n";
    // for a = 7 and b = 26 return 15
    assert(imod(7, 26) == 15);
    std::cout << "\nPassed!\n";

    std::cout << "Fourth case testing... \n";
    // for a = 3 and b = 10 return 7, because 3 * 7 = 21 = 2 * 10 + 1
    assert(imod(3, 10) == 7);
    std::cout << "\nPassed!\n";

    std::cout << "Reference table testing... \n";
    // every coprime pair 1 <= x < y <= 8 (21 inputs). The expected values come
    // from a separate brute-force search for r with (x * r) % y == 1, not
    // from imod itself
    struct {
        uint64_t x, y, expected;
    } table[] = {{1, 2, 1}, {1, 3, 1}, {2, 3, 2}, {1, 4, 1}, {3, 4, 3},
                 {1, 5, 1}, {2, 5, 3}, {3, 5, 2}, {4, 5, 4}, {1, 6, 1},
                 {5, 6, 5}, {1, 7, 1}, {2, 7, 4}, {3, 7, 5}, {4, 7, 2},
                 {5, 7, 3}, {6, 7, 6}, {1, 8, 1}, {3, 8, 3}, {5, 8, 5},
                 {7, 8, 7}};
    for (const auto &c : table) {
        const uint64_t result = imod(c.x, c.y);
        std::cout << "imod(" << c.x << ", " << c.y << ") = " << result << "\n";
        assert(result == c.expected);
        assert((c.x * result) % c.y == 1);  // x * x^{-1} = 1 (mod y)
        assert(imod(c.x, c.y) == result);   // a fresh call gives the same
    }
    std::cout << "\nPassed!\n";

    std::cout << "\nAll test cases have successfully passed!\n";
}
/**
 * @brief Main function
 * @returns 0 on exit
 */
int main() {
    test();  // run self-test implementations
};
