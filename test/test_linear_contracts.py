"""Tests for explicit contracts in interval linear solvers."""

import subprocess
import sys
import unittest

import numpy as np

import intvalpy as ip


def square_point_matrix(values):
    return ip.Interval(values, values)


class ExplicitExceptionTests(unittest.TestCase):
    """Precondition failures must not depend on ``assert`` being enabled."""

    def test_h_matrix_contract_survives_optimized_python(self):
        script = """
import intvalpy as ip
import numpy as np
radius = np.array([
    [0.0, 3.58180218, 1.95040740],
    [3.02233133, 0.0, 1.51256943],
    [0.16779173, 0.33654951, 0.0],
])
matrix = ip.Interval(np.eye(3) - radius, np.eye(3) + radius, sortQ=False)
rhs = ip.Interval(np.ones(3), 2 * np.ones(3))
try:
    ip.linear.Gauss_Seidel(matrix, rhs)
except ValueError as error:
    assert 'H-matrix' in str(error)
else:
    raise SystemExit('expected ValueError under -O')
"""
        result = subprocess.run(
            [sys.executable, '-O', '-c', script],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_square_matrix_contract_survives_optimized_python(self):
        script = """
import intvalpy as ip
matrix = ip.Interval([[1.0, 2.0, 3.0]], [[1.0, 2.0, 3.0]])
rhs = ip.Interval([1.0], [2.0])
try:
    ip.linear.HBR(matrix, rhs)
except ValueError as error:
    assert 'square' in str(error)
else:
    raise SystemExit('expected ValueError under -O')
"""
        result = subprocess.run(
            [sys.executable, '-O', '-c', script],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


class LinearSolverDimensionContracts(unittest.TestCase):
    def setUp(self):
        self.rectangular = ip.Interval(
            [[1.0, 2.0, 3.0]], [[1.0, 2.0, 3.0]]
        )
        self.short_rhs = ip.Interval([1.0], [2.0])
        self.long_rhs = ip.Interval([1.0, 2.0, 3.0], [2.0, 3.0, 4.0])

    def test_gauss_seidel_rejects_rectangular_matrix(self):
        with self.assertRaisesRegex(ValueError, 'not square'):
            ip.linear.Gauss_Seidel(self.rectangular, self.short_rhs)

    def test_gauss_seidel_rejects_dimension_mismatch(self):
        matrix = square_point_matrix(np.eye(2).tolist())
        with self.assertRaisesRegex(ValueError, 'Inconsistent dimensions'):
            ip.linear.Gauss_Seidel(matrix, self.long_rhs)

    def test_hbr_rejects_rectangular_matrix(self):
        with self.assertRaisesRegex(ValueError, 'not square'):
            ip.linear.HBR(self.rectangular, self.short_rhs)

    def test_pps_rejects_rectangular_matrix(self):
        with self.assertRaisesRegex(ValueError, 'not square'):
            ip.linear.PPS(self.rectangular, self.short_rhs)

    def test_pps_rejects_singular_center(self):
        matrix = square_point_matrix([[1.0, 2.0], [2.0, 4.0]])
        rhs = ip.Interval([1.0, 1.0], [2.0, 2.0])
        with self.assertRaisesRegex(ValueError, 'singular'):
            ip.linear.PPS(matrix, rhs)

    def test_subdiff_rejects_dimension_mismatch(self):
        matrix = square_point_matrix(np.eye(2).tolist())
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            ip.linear.Subdiff(matrix, self.long_rhs)


class RohnContractTests(unittest.TestCase):
    def test_rejects_more_columns_than_rows_before_preconditioning(self):
        matrix = ip.Interval([[1.0, 2.0]], [[1.0, 2.0]])
        rhs = ip.Interval([1.0], [2.0])
        with self.assertRaisesRegex(ValueError, 'rows must be at least'):
            ip.linear.Rohn(matrix, rhs, consistency='uni')

    def test_ill_conditioned_system_uses_stable_pseudoinverse(self):
        # The normal-equations form squares the condition number. On a
        # fifth-order Hilbert matrix it loses roughly seven digits, while the
        # SVD-based pseudo-inverse keeps the enclosure near the exact solution.
        order = 5
        center = np.array([
            [1.0 / (row + column + 1) for column in range(order)]
            for row in range(order)
        ])
        expected = np.ones(order)
        rhs_center = center @ expected
        matrix = ip.Interval(center, center)
        rhs = ip.Interval(rhs_center, rhs_center)

        result = ip.linear.Rohn(matrix, rhs, consistency='uni')
        midpoints = np.array([component.mid for component in result])

        self.assertEqual(result.shape, (order,))
        self.assertLess(np.max(np.abs(midpoints - expected)), 1e-6)


if __name__ == '__main__':
    unittest.main()
