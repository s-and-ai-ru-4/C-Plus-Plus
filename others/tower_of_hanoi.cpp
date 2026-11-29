/**
 * @file
 * @brief Solve the [Tower of
 * Hanoi](https://en.wikipedia.org/wiki/Tower_of_Hanoi) problem.
 */
#include <cassert>           /// for assert
#include <initializer_list>  /// for std::initializer_list
#include <iostream>          /// for IO operations
#include <sstream>           /// for std::ostringstream
#include <string>            /// for std::string

/**
 * Define the state of tower
 */
struct tower {
    //! Values in the tower
    int values[10];
    //! top tower ID
    int top;
};

/**
 * @brief Display the towers
 * @details Prints the discs of F, then U, then T (bottom disc first). It only
 * reads the towers and never changes them.
 * @pre F, T and U point to valid towers (each one is dereferenced).
 * @pre 0 <= top <= 10 for every tower, because values[] holds 10 discs. Other
 * values are not supported: a top above 10 reads past the end of values[].
 * @param F tower printed first
 * @param T tower printed last
 * @param U tower printed second
 */
void show(const struct tower *const F, const struct tower *const T,
          const struct tower *const U) {
    std::cout << "\n\n\tF : ";
    for (int i = 0; i < F->top; i++) {
        std::cout << F->values[i] << "\t";
    }
    std::cout << "\n\tU : ";
    for (int i = 0; i < U->top; i++) {
        std::cout << U->values[i] << "\t";
    }
    std::cout << "\n\tT : ";
    for (int i = 0; i < T->top; i++) {
        std::cout << T->values[i] << "\t";
    }
}

/** Move one disc from one tower to another
 * \param [in,out] From tower to move disk *from*
 * \param [in,out] To  tower to move disk *to*
 */
void mov(tower *From, tower *To) {
    --From->top;
    To->values[To->top] = From->values[From->top];
    ++To->top;
}

/**
 * Recursive algorithm to solve the puzzle
 * \param [in] n starting number of disks
 * \param [in,out] From  tower to move disks from
 * \param [in,out] Using temporary tower for the puzzle
 * \param [in,out] To  tower to move disk to
 */
void TH(int n, tower *From, tower *Using, tower *To) {
    if (n == 1) {
        mov(From, To);
        show(From, To, Using);
    } else {
        TH(n - 1, From, To, Using);
        mov(From, To);
        show(From, To, Using);
        TH(n - 1, Using, From, To);
    }
}

/**
 * @brief Builds a tower holding the given discs, bottom disc first
 * @param discs at most 10 discs
 * @returns the tower
 */
static tower make_tower(std::initializer_list<int> discs) {
    tower t{};
    for (int d : discs) {
        t.values[t.top++] = d;
    }
    return t;
}

/**
 * @brief Runs show() and returns what it printed
 * @returns the text show() wrote to std::cout
 */
static std::string capture_show(const tower &F, const tower &T,
                                const tower &U) {
    std::ostringstream out;
    std::streambuf *old = std::cout.rdbuf(out.rdbuf());
    show(&F, &T, &U);
    std::cout.rdbuf(old);
    return out.str();
}

/**
 * @brief Prints the actual output (with \\n and \\t visible) and checks it
 * @param name name of the test case
 * @param actual what show() printed
 * @param expected what show() should print
 */
static void check_show(const char *name, const std::string &actual,
                       const std::string &expected) {
    std::string visible;
    for (char c : actual) {
        visible += c == '\n' ? "\\n" : c == '\t' ? "\\t" : std::string(1, c);
    }
    std::cout << "show case " << name << ": " << visible << "\n";
    assert(actual == expected);
}

/**
 * @brief Self-tests for show() at its boundaries
 * @returns void
 */
static void test() {
    const tower empty = make_tower({});

    // lower boundary, smallest valid input: every tower empty (top == 0)
    check_show("all_empty", capture_show(empty, empty, empty),
               "\n\n\tF : \n\tU : \n\tT : ");

    // just above the lower boundary: one disc (top == 1)
    check_show("one_disc", capture_show(make_tower({1}), empty, empty),
               "\n\n\tF : 1\t\n\tU : \n\tT : ");

    // ordinary input: a 3-disc game after two moves. show(F, T, U) prints
    // F, then U, then T
    check_show("mid_game",
               capture_show(make_tower({3}), make_tower({1}), make_tower({2})),
               "\n\n\tF : 3\t\n\tU : 2\t\n\tT : 1\t");

    // upper boundary: a full tower (top == 10, the size of values[])
    check_show("full_tower",
               capture_show(make_tower({10, 9, 8, 7, 6, 5, 4, 3, 2, 1}), empty,
                            empty),
               "\n\n\tF : 10\t9\t8\t7\t6\t5\t4\t3\t2\t1\t\n\tU : \n\tT : ");

    std::cout << "All show() tests passed (4 cases)\n";
}

/** Main function */
int main() {
    test();  // run self-test implementations

    struct tower F, U, T;

    F.top = 0;
    U.top = 0;
    T.top = 0;

    int no;

    std::cout << "\nEnter number of discs : ";
    std::cin >> no;

    for (int i = no; i > 0; i--) {
        F.values[F.top++] = i;
    }

    show(&F, &T, &U);
    TH(no, &F, &U, &T);

    return 0;
}
