/**
 * @file
 * @brief Read integers from stdin continuously as they are entered without
 * waiting for the `\n` character
 */
#include <cassert>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <string>

/** Function to read the number from stdin. The function reads input until a non
 * numeric character is entered.
 *
 * @param number non-null pointer where the parsed integer is stored
 *
 * @example
 * Worked trace 1 (smallest valid input `"0\n"`):
 * - Initial state: `*number = 0`, `negative = false`.
 * - Read `'0'` (ASCII 48): `*number = 0 * 10 + (48 - 48) = 0`.
 * - Read `'\n'`: loop stops; `negative` is false -> final `*number = 0`.
 *
 * Worked trace 2 (ordinary input `"-42\n"`):
 * - Sign latch (line 36): `c == '-'` sets `negative = true` and advances to `'4'`.
 * - Digit loop (line 46): `'4'` -> `*number = 4`; `'2'` -> `*number = 42`.
 * - Stop & negate (line 51): `'\n'` exits loop; `negative` flips `*number` to `-42`.
 */
void fastinput(int *number) {
    // variable to indicate sign of input integer
    bool negative = false;
    int c;
    *number = 0;

    // extract current character from buffer
    c = std::getchar();
    if (c == '-') {
        // number is negative
        negative = true;

        // extract the next character from the buffer
        c = std::getchar();
    }

    // Keep on extracting characters if they are integers
    // i.e ASCII Value lies from '0'(48) to '9' (57)
    for (; (c > 47 && c < 58); c = std::getchar())
        *number = *number * 10 + c - 48;

    // if scanned input has a negative sign, negate the
    // value of the input number
    if (negative)
        *(number) *= -1;
}

/**
 * @brief Self-test helper verifying worked examples via stdin redirection.
 */
static void tests() {
    struct WorkedExample {
        const char *input;
        int expected;
    };
    const WorkedExample cases[] = {
        {"0\n", 0},
        {"-42\n", -42},
        {"123\n", 123},
    };

    const char *tmp_path = "/tmp/fast_integer_input_test.txt";
    int total_tests = 0;
    for (const auto &tc : cases) {
        FILE *f = std::fopen(tmp_path, "w");
        assert(f != nullptr);
        std::fputs(tc.input, f);
        std::fclose(f);

        FILE *reopened = std::freopen(tmp_path, "r", stdin);
        assert(reopened != nullptr);

        int value = -999;
        fastinput(&value);
        assert(value == tc.expected);
        ++total_tests;
    }
    std::remove(tmp_path);
    std::cout << "All " << total_tests << " fastinput tests passed\n";
}

/** Main function */
int main(int argc, char *argv[]) {
    if (argc > 1 && std::strcmp(argv[1], "--test") == 0) {
        tests();
        return 0;
    }
    int number = 0;
    fastinput(&number);
    std::cout << number << std::endl;
    return 0;
}
