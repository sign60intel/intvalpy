"""Tests for certified stationary interval splittings."""

import unittest

import numpy as np

import intvalpy as ip


class StationarySplittingContract(unittest.TestCase):
    @staticmethod
    def diagonally_dominant_system():
        matrix = ip.asinterval([
            [ip.Interval(4, 4), ip.Interval(1, 1)],
            [ip.Interval(1, 1), ip.Interval(3, 3)],
        ])
        right_hand_side = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
        return matrix, right_hand_side

    def test_result_exposes_splitting_facts(self):
        matrix, right_hand_side = self.diagonally_dominant_system()
        result = ip.diagonal_splitting(matrix, right_hand_side)

        self.assertIsInstance(result, ip.SplittingResult)
        self.assertTrue(result.is_convergence_certified)
        self.assertLess(result.iteration_matrix_bound, 1.0)
        self.assertGreater(result.iterations, 0)
        self.assertEqual(result.iteration_matrix.shape, (2, 2))

    def test_iteration_matrix_bound_is_nonnegative(self):
        matrix, _ = self.diagonally_dominant_system()
        bound = ip.build_iteration_matrix_bound(
            matrix, np.diag([0.25, 1 / 3])
        )
        self.assertTrue((bound >= 0).all())

    def test_custom_preconditioner_is_accepted(self):
        matrix, right_hand_side = self.diagonally_dominant_system()
        preconditioner = np.linalg.inv(matrix.mid)
        result = ip.stationary_splitting(
            matrix,
            right_hand_side,
            strategy=ip.DIAGONAL_SPLITTING,
            preconditioner=preconditioner,
        )
        self.assertTrue(result.is_convergence_certified)
        self.assertLess(result.iterations, 100)

    def test_unknown_strategy_is_rejected(self):
        matrix, right_hand_side = self.diagonally_dominant_system()
        with self.assertRaisesRegex(ValueError, 'unknown splitting strategy'):
            ip.stationary_splitting(
                matrix, right_hand_side, strategy='spectral'
            )

    def test_dimension_mismatch_is_rejected(self):
        matrix, _ = self.diagonally_dominant_system()
        mismatched_rhs = ip.asinterval([ip.Interval(1, 1)])
        with self.assertRaisesRegex(ValueError, 'dimension'):
            ip.diagonal_splitting(matrix, mismatched_rhs)


class SplittingConvergenceBehavior(unittest.TestCase):
    def test_triangular_bound_is_tighter_for_dense_system(self):
        matrix = ip.asinterval([
            [ip.Interval(4, 4), ip.Interval(1, 1)],
            [ip.Interval(1, 1), ip.Interval(3, 3)],
        ])
        right_hand_side = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
        diagonal_result = ip.diagonal_splitting(matrix, right_hand_side)
        triangular_result = ip.triangular_splitting(matrix, right_hand_side)

        self.assertLess(
            triangular_result.iteration_matrix_bound,
            diagonal_result.iteration_matrix_bound,
        )

    def test_triangular_splitting_uses_fewer_iterations(self):
        matrix = ip.asinterval([
            [ip.Interval(4, 4), ip.Interval(1, 1)],
            [ip.Interval(1, 1), ip.Interval(3, 3)],
        ])
        right_hand_side = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
        diagonal_result = ip.diagonal_splitting(matrix, right_hand_side)
        triangular_result = ip.triangular_splitting(matrix, right_hand_side)

        self.assertLess(triangular_result.iterations, diagonal_result.iterations)
        self.assertAlmostEqual(triangular_result.solution[0].mid, 1 / 11, places=9)
        self.assertAlmostEqual(triangular_result.solution[1].mid, 7 / 11, places=9)

    def test_lower_triangular_system_is_solved_exactly(self):
        matrix = ip.asinterval([
            [ip.Interval(2, 2), ip.Interval(0, 0)],
            [ip.Interval(1, 1), ip.Interval(3, 3)],
        ])
        right_hand_side = ip.asinterval([ip.Interval(2, 2), ip.Interval(5, 5)])
        result = ip.triangular_splitting(matrix, right_hand_side)

        self.assertTrue(result.is_convergence_certified)
        self.assertAlmostEqual(result.solution[0].mid, 1.0, places=12)
        self.assertAlmostEqual(result.solution[1].mid, 4 / 3, places=12)
        self.assertLess(result.residual_bound, 1e-12)

    def test_nonconvergent_splitting_returns_no_solution(self):
        matrix = ip.asinterval([
            [ip.Interval(1, 1), ip.Interval(2, 2)],
            [ip.Interval(2, 2), ip.Interval(1, 1)],
        ])
        right_hand_side = ip.asinterval([ip.Interval(1, 1), ip.Interval(1, 1)])
        result = ip.diagonal_splitting(matrix, right_hand_side)

        self.assertFalse(result.is_convergence_certified)
        self.assertGreaterEqual(result.iteration_matrix_bound, 1.0)
        self.assertIsNone(result.solution)
        self.assertEqual(result.iterations, 0)
        self.assertTrue(np.isinf(result.residual_bound))

    def test_residual_bound_matches_substituted_residual(self):
        matrix = ip.asinterval([
            [ip.Interval(3.99, 4.01), ip.Interval(0.99, 1.01)],
            [ip.Interval(0.99, 1.01), ip.Interval(2.99, 3.01)],
        ])
        right_hand_side = ip.asinterval([
            ip.Interval(0.99, 1.01), ip.Interval(1.99, 2.01)
        ])
        result = ip.triangular_splitting(matrix, right_hand_side)
        residual = ip.asinterval(right_hand_side - matrix @ result.solution)
        expected_bound = float(np.max(np.asarray(residual.mag, dtype=np.float64)))

        self.assertAlmostEqual(result.residual_bound, expected_bound, places=12)
        self.assertTrue(result.solution.is_proper)


if __name__ == '__main__':
    unittest.main()
