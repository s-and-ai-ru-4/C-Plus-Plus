/**
 * @file
 * @brief Well-formed [Generated
 * Parentheses](https://leetcode.com/explore/interview/card/top-interview-questions-medium/109/backtracking/794/) with all combinations.
 *
 * @details a sequence of parentheses is well-formed if each opening parentheses
 * has a corresponding closing parenthesis
 * and the closing parentheses are correctly ordered
 *
 * @author [Giuseppe Coco](https://github.com/WoWS17)

 */

#include <cassert>   /// for assert
#include <iostream>  /// for I/O operation
#include <vector>    /// for vector container

/**
 * @brief Backtracking algorithms
 * @namespace backtracking
 */
namespace backtracking {
/**
 * @brief generate_parentheses class
 */
class generate_parentheses {
 private:
    std::vector<std::string> res;  ///< Contains all possible valid patterns

    void makeStrings(std::string str, int n, int closed, int open);

 public:
    std::vector<std::string> generate(int n);
};

/**
 * @brief function that adds parenthesis to the string.
 *
 * @param str string build during backtracking
 * @param n number of pairs of parentheses
 * @param closed number of closed parentheses
 * @param open number of open parentheses
 */

void generate_parentheses::makeStrings(std::string str, int n,
                                                     int closed, int open) {
    if (closed > open) {  // Prune a prefix that closes before it opens.
        return;
    }

    if ((str.length() == 2 * n) &&
        (closed != open)) {  // closed and open must be the same
        return;
    }

    if (str.length() == 2 * n) {
        res.push_back(str);
        return;
    }

    makeStrings(str + ')', n, closed + 1, open);
    makeStrings(str + '(', n, closed, open + 1);
}

/**
 * @brief wrapper interface
 *
 * @param n number of pairs of parentheses
 * @return all well-formed pattern of parentheses
 */
std::vector<std::string> generate_parentheses::generate(int n) {
    backtracking::generate_parentheses::res.clear();
    std::string str = "(";
    generate_parentheses::makeStrings(str, n, 0, 1);
    return res;
}
}  // namespace backtracking

/**
 * @brief Self-test implementations
 * @returns void
 */
static void test() {
    int n = 0;
    std::vector<std::string> patterns;
    backtracking::generate_parentheses p;

    n = 1;
    patterns = {{"()"}};
    assert(p.generate(n) == patterns);

    n = 3;
    patterns = {{"()()()"}, {"()(())"}, {"(())()"}, {"(()())"}, {"((()))"}};

    assert(p.generate(n) == patterns);

    n = 4;
    patterns = {{"()()()()"}, {"()()(())"}, {"()(())()"}, {"()(()())"},
                {"()((()))"}, {"(())()()"}, {"(())(())"}, {"(()())()"},
                {"(()()())"}, {"(()(()))"}, {"((()))()"}, {"((())())"},
                {"((()()))"}, {"(((())))"}};
    assert(p.generate(n) == patterns);

    std::cout << "All tests passed\n";
}

/** Test the invalid-prefix prune and a successful call after it. */
static void test_prunes_invalid_prefix() {
    backtracking::generate_parentheses p;
    const std::vector<std::string> two_pairs = {"()()", "(())"};
    const std::vector<std::string> one_pair = {"()"};

    // With n=2, recursion first tries a third closing parenthesis at the
    // `closed > open` guard in makeStrings; that branch must not be returned.
    assert(p.generate(2) == two_pairs);
    // A valid call on the same object still succeeds after that pruned branch.
    assert(p.generate(1) == one_pair);
    std::cout << "generate_parentheses prune check: n=2 -> [()(), (())]; "
                 "after prune n=1 -> [()]\n";
}

/**
 * @brief Main function
 * @returns 0 on exit
 */
int main() {
    test_prunes_invalid_prefix();
    test();  // run self-test implementations
    return 0;
}
