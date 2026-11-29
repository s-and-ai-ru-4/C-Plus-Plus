/**
 * @file
 * @brief Evaluation of [Postfix
 * Expression](https://en.wikipedia.org/wiki/Reverse_Polish_notation)
 * @author [Darshana Sarma](https://github.com/Darshana-Sarma)
 * @details
 * Create a stack to store operands (or values).
 * Scan the given expression and do following for every scanned element.
 * If the element is a number, push it into the stack
 * If the element is a operator, pop operands for the operator from stack.
 * Evaluate the operator and push the result back to the stack
 * When the expression is ended, the number in the stack is the final answer
 */
#include <algorithm>  // for all_of
#include <cassert>    // for assert
#include <cstdint>    // for uint32_t
#include <iostream>   // for io operations
#include <random>     // for std::mt19937
#include <stack>      // for std::stack
#include <string>     // for stof
#include <vector>     // for std::vector

/**
 * @namespace others
 * @brief Other algorithms
 */
namespace others {
/**
 * @namespace postfix_expression
 * @brief Functions for Postfix Expression algorithm
 */
namespace postfix_expression {

/**
 * @brief Checks if scanned string is a number
 * @details Invariant: is_number(s) is true exactly when s is non-empty and
 * every character is one of '0' to '9'. So "-4", "3.5", " 1" and "" are not
 * numbers: negative and decimal literals are not supported as input tokens
 * (postfix_evaluation() treats them as operators). s is only read.
 * @note Only ASCII input is supported: ::isdigit is undefined for negative
 * char values (bytes above 127 where char is signed).
 * @param s scanned string
 * @returns bool boolean value if string is number
 */
bool is_number(const std::string &s) {
    return !s.empty() && std::all_of(s.begin(), s.end(), ::isdigit);
}

/**
 * @brief Evaluate answer using given last two operands from and operation
 * @param a second last added operand which will be used for evaluation
 * @param b last added operand which will be used for evaluation
 * @param operation to be performed with respective floats
 * @param stack containing numbers
 * @returns none
 */
void evaluate(float a, float b, const std::string &operation,
              std::stack<float> &stack) {
    float c = 0;
    const char *op = operation.c_str();
    switch (*op) {
        case '+':
            c = a + b;  // Addition of numbers
            stack.push(c);
            break;

        case '-':
            c = a - b;  // Subtraction of numbers
            stack.push(c);
            break;

        case '*':
            c = a * b;  // Multiplication of numbers
            stack.push(c);
            break;

        case '/':
            c = a / b;  // Division of numbers
            stack.push(c);
            break;

        default:
            std::cout << "Operator not defined\n";
            break;
    }
}

namespace {
float remove_from_stack(std::stack<float> &stack) {
    if (stack.empty()) {
        throw std::invalid_argument("Not enough operands");
    }
    const auto res = stack.top();
    stack.pop();
    return res;
}
}  // namespace

/**
 * @brief Postfix Evaluation algorithm to compute the value from given input
 * array
 * @param input vector of strings consisting of numbers and operations
 * @returns stack[stackTop] returns the top value from the stack
 */
float postfix_evaluation(const std::vector<std::string> &input) {
    std::stack<float> stack;

    for (const auto &scan : input) {
        if (is_number(scan)) {
            stack.push(std::stof(scan));

        } else {
            const auto op2 = remove_from_stack(stack);
            const auto op1 = remove_from_stack(stack);

            evaluate(op1, op2, scan, stack);
        }
    }

    const auto res = remove_from_stack(stack);
    if (!stack.empty()) {
        throw std::invalid_argument("Too many operands");
    }
    return res;
}
}  // namespace postfix_expression
}  // namespace others

/**
 * @brief Test function 1 with input array
 * {'2', '3', '1', '*', '+', '9', '-'}
 * @returns none
 */
static void test_function_1() {
    std::vector<std::string> input = {"2", "3", "1", "*", "+", "9", "-"};

    float answer = others::postfix_expression::postfix_evaluation(input);

    assert(answer == -4);
}

/**
 * @brief Test function 2 with input array
 * {'100', '200', '+', '2', '/', '5', '*', '7', '+'}
 * @returns none
 */
static void test_function_2() {
    std::vector<std::string> input = {"100", "200", "+", "2", "/",
                                      "5",   "*",   "7", "+"};
    float answer = others::postfix_expression::postfix_evaluation(input);

    assert(answer == 757);
}

static void test_function_3() {
    std::vector<std::string> input = {
        "1", "1", "1", "1", "1", "1", "1", "1", "1", "1", "1",
        "1", "1", "1", "1", "1", "1", "1", "1", "1", "1", "1",
        "+", "+", "+", "+", "+", "+", "+", "+", "+", "+", "+",
        "+", "+", "+", "+", "+", "+", "+", "+", "+", "+"};
    float answer = others::postfix_expression::postfix_evaluation(input);

    assert(answer == 22);
}

static void test_single_input() {
    std::vector<std::string> input = {"1"};
    float answer = others::postfix_expression::postfix_evaluation(input);

    assert(answer == 1);
}

static void test_not_enough_operands() {
    std::vector<std::string> input = {"+"};
    bool throws = false;
    try {
        others::postfix_expression::postfix_evaluation(input);
    } catch (std::invalid_argument &) {
        throws = true;
    }
    assert(throws);
}

static void test_not_enough_operands_empty_input() {
    std::vector<std::string> input = {};
    bool throws = false;
    try {
        others::postfix_expression::postfix_evaluation(input);
    } catch (std::invalid_argument &) {
        throws = true;
    }
    assert(throws);
}

static void test_too_many_operands() {
    std::vector<std::string> input = {"1", "2"};
    bool throws = false;
    try {
        others::postfix_expression::postfix_evaluation(input);
    } catch (std::invalid_argument &) {
        throws = true;
    }
    assert(throws);
}

/**
 * @brief Neighbour of test_function_1 with 9 replaced by 8, so the answer is
 * 2 + 3 * 1 - 8 = -3
 * @returns none
 */
static void test_function_1_neighbour() {
    std::vector<std::string> input = {"2", "3", "1", "*", "+", "8", "-"};
    float answer = others::postfix_expression::postfix_evaluation(input);

    assert(answer == -3);
}

/**
 * @brief Readable examples of the is_number() invariant
 * @returns none
 */
static void test_is_number_examples() {
    using others::postfix_expression::is_number;
    assert(is_number("0") == true);
    assert(is_number("7") == true);
    assert(is_number("757") == true);  // digits of an anchor answer
    assert(is_number("-4") == false);  // answer -4 can't be an input token
    assert(is_number("") == false);
    assert(is_number("3.5") == false);
    assert(is_number(" 1") == false);
    assert(is_number("+") == false);
}

/**
 * @brief Independent oracle for is_number(): non-empty and every character
 * is between '0' and '9'
 * @param s string to check
 * @returns true if s is a non-empty string of ASCII digits
 */
static bool only_ascii_digits(const std::string &s) {
    if (s.empty()) {
        return false;
    }
    for (char c : s) {
        if (c < '0' || c > '9') {
            return false;
        }
    }
    return true;
}

/**
 * @brief Property test for is_number(): 200 strings from a fixed seed
 * (length 0 to 6, printable ASCII only, every other one built from digits
 * only). For each one is_number(s) must equal only_ascii_digits(s), s must
 * be unchanged and a fresh copy must give the same answer. On failure the
 * shortest failing string is printed.
 * @returns none
 */
static void test_is_number_property() {
    using others::postfix_expression::is_number;
    std::mt19937 rng(2026);  // fixed seed: the same cases on every run
    const std::string digits = "0123456789";
    int numbers = 0;
    bool failed = false;
    std::string smallest_failure;
    for (int i = 0; i < 200; ++i) {
        std::string s;
        const uint32_t length = rng() % 7;
        for (uint32_t k = 0; k < length; ++k) {
            // printable ASCII ' ' to '~' only: ::isdigit is undefined above 127
            s += i % 2 == 0 ? digits[rng() % 10]
                            : static_cast<char>(' ' + rng() % 95);
        }
        const std::string before = s;
        const bool result = is_number(s);
        std::cout << "case [" << s << "] -> " << result << "\n";
        const bool ok = result == only_ascii_digits(s) && s == before &&
                        is_number(std::string(before)) == result;
        if (!ok && (!failed || s.size() < smallest_failure.size())) {
            smallest_failure = s;
        }
        failed = failed || !ok;
        numbers += result;
    }
    std::cout << "is_number property: 200 cases, " << numbers << " numbers"
              << std::endl;
    if (failed) {
        std::cout << "smallest failing case: [" << smallest_failure << "]"
                  << std::endl;
    }
    assert(failed == false);
}

/**
 * @brief Main function
 * @returns 0 on exit
 */
int main() {
    test_function_1();
    test_function_2();
    test_function_3();
    test_single_input();
    test_not_enough_operands();
    test_not_enough_operands_empty_input();
    test_too_many_operands();
    test_function_1_neighbour();
    test_is_number_examples();
    test_is_number_property();

    std::cout << "\nTest implementations passed!\n";

    return 0;
}
