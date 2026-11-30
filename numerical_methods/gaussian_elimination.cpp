/**
 * \file
 * \brief [Gaussian elimination
 * method](https://en.wikipedia.org/wiki/Gaussian_elimination)
 *
 * @details
 * Solves a system of linear equations represented as an augmented matrix using
 * forward elimination followed by back substitution.
 *
 * Refactor (R22-T026): the forward-elimination loop body was extracted into
 * `eliminate_row` (line 29) to name the single responsibility of zeroing one
 * row entry below the pivot. Behavior is unchanged; the pivot multiplier
 * calculation `a = mat[i+1][step] / mat[step][step]` is now read as
 * "scale factor to zero out row i+1 at column step".
 */
#include <cassert>   /// for assert
#include <cmath>     /// for std::fabs
#include <iostream>  /// for std::cin / std::cout
#include <vector>    /// for std::vector

/**
 * @brief Subtracts a scaled pivot row from a target row in the augmented
 * matrix, zeroing the entry at column `step` in row `i+1`.
 *
 * This is the single responsibility extracted from the forward-elimination
 * loop (original source line 34–37).
 *
 * @param mat   augmented matrix of size n x (n+1)
 * @param step  current pivot column/row index
 * @param i     row index below the pivot (target row is i+1)
 */
void eliminate_row(std::vector<std::vector<double>>& mat, int step, int i) {
    int n = static_cast<int>(mat.size());
    // scale factor that makes mat[i+1][step] become zero after subtraction
    double a = mat[i + 1][step] / mat[step][step];
    for (int j = step; j <= n; j++) {
        mat[i + 1][j] -= a * mat[step][j];
    }
}

/**
 * @brief Performs Gaussian elimination on an augmented matrix and returns
 * the solution vector.
 *
 * @param mat  augmented matrix of size n x (n+1); modified in place
 * @return solution vector x of size n
 */
std::vector<double> gaussian_elimination(std::vector<std::vector<double>> mat) {
    int n = static_cast<int>(mat.size());

    // forward elimination
    for (int step = 0; step < n - 1; step++) {
        for (int i = step; i < n - 1; i++) {
            eliminate_row(mat, step, i);  // extracted responsibility
        }
    }

    // back substitution
    std::vector<double> x(n, 0.0);
    for (int i = n - 1; i >= 0; i--) {
        double sum = 0.0;
        for (int j = i + 1; j < n; j++) {
            sum += mat[i][j] * x[j];
        }
        x[i] = (mat[i][n] - sum) / mat[i][i];
    }
    return x;
}

/**
 * @brief Self-tests for gaussian_elimination.
 *
 * Preconditions (source line 51): mat must be a non-singular augmented matrix
 * of size n x (n+1).
 */
static void tests() {
    const double eps = 1e-9;

    // Smallest valid input: 1x1 system  2x = 6  →  x = 3
    // Precondition (line 51): mat = [[2, 6]], pivot mat[0][0]=2 ≠ 0
    {
        std::vector<std::vector<double>> mat = {{2.0, 6.0}};
        auto x = gaussian_elimination(mat);
        assert(std::fabs(x[0] - 3.0) < eps);
    }

    // Ordinary 2x2 input: x0 + x1 = 3,  2*x0 + x1 = 5  →  x0=2, x1=1
    // Precondition (line 51): mat = [[1,1,3],[2,1,5]], pivot mat[0][0]=1 ≠ 0
    {
        std::vector<std::vector<double>> mat = {
            {1.0, 1.0, 3.0},
            {2.0, 1.0, 5.0}
        };
        auto x = gaussian_elimination(mat);
        assert(std::fabs(x[0] - 2.0) < eps);
        assert(std::fabs(x[1] - 1.0) < eps);
    }

    // 3x3 system: x0+x1+x2=6, 2x1+5x2=−4, 2x0+5x1−x2=27 → x0=5,x1=3,x2=−2
    // Precondition (line 51): pivot chain mat[0][0]=1, reduced mat[1][1]=2 ≠ 0
    {
        std::vector<std::vector<double>> mat = {
            {1.0, 1.0,  1.0,  6.0},
            {0.0, 2.0,  5.0, -4.0},
            {2.0, 5.0, -1.0, 27.0}
        };
        auto x = gaussian_elimination(mat);
        assert(std::fabs(x[0] - 5.0) < eps);
        assert(std::fabs(x[1] - 3.0) < eps);
        assert(std::fabs(x[2] - (-2.0)) < eps);
    }
}

/** Main function */
int main() {
    tests();  // run self-tests first

    int mat_size;
    std::cout << "Matrix size: ";
    std::cin >> mat_size;

    std::vector<std::vector<double>> mat(mat_size,
                                         std::vector<double>(mat_size + 1));

    std::cout << std::endl << "Enter value of the matrix: " << std::endl;
    for (int i = 0; i < mat_size; i++) {
        for (int j = 0; j <= mat_size; j++) {
            std::cin >> mat[i][j];
        }
    }

    auto x = gaussian_elimination(mat);

    std::cout << std::endl
              << "Value of the Gaussian Elimination method: " << std::endl;
    for (int i = 0; i < mat_size; i++) {
        std::cout << "x" << i << "= " << x[i] << std::endl;
    }

    return 0;
}
