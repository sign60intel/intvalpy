"""Tests for formal Kaucher primitives and the generalized Gauss-Seidel solver."""

import unittest

import numpy as np

import intvalpy as ip


class KaucherIntervalPrimitives(unittest.TestCase):
    def test_is_kaucher_interval_distinguishes_scalars_and_arrays(self):
        proper = ip.Interval(2, 3)
        kaucher = ip.as_kaucher_interval(proper)

        self.assertFalse(ip.is_kaucher_interval(proper))
        self.assertTrue(ip.is_kaucher_interval(kaucher))

        kaucher_array = ip.as_kaucher_interval(
            ip.asinterval([ip.Interval(2, 3), ip.Interval(4, 5)])
        )
        self.assertTrue(ip.is_kaucher_interval(kaucher_array))

    def test_as_kaucher_interval_preserves_dual_bounds(self):
        improper = ip.Interval(3, 2, sortQ=False)
        kaucher = ip.as_kaucher_interval(improper)

        self.assertAlmostEqual(kaucher.a, 3.0)
        self.assertAlmostEqual(kaucher.b, 2.0)
        self.assertTrue(kaucher.is_improper)

    def test_proper_projection_of_improper_interval(self):
        improper = ip.as_kaucher_interval(ip.Interval(3, 2, sortQ=False))
        projected = ip.proper_projection(improper)

        self.assertTrue(projected.is_proper)
        self.assertAlmostEqual(projected.a, 2.0)
        self.assertAlmostEqual(projected.b, 3.0)

    def test_zero_outside_projection_checks_divisor_domain(self):
        self.assertTrue(ip.zero_outside_projection(ip.Interval(2, 3)))
        self.assertTrue(ip.zero_outside_projection(ip.Interval(-3, -2)))
        self.assertFalse(ip.zero_outside_projection(ip.Interval(-1, 1)))

    def test_inner_division_matches_division_by_dual(self):
        numerator = ip.Interval(1, 2)
        denominator = ip.Interval(2, 3)
        result = ip.inner_division(numerator, denominator)

        self.assertAlmostEqual(result.a, (numerator / denominator.dual).a, places=12)
        self.assertAlmostEqual(result.b, (numerator / denominator.dual).b, places=12)

    def test_inner_division_rejects_zero_in_projected_divisor(self):
        with self.assertRaisesRegex(ValueError, 'zero outside pro'):
            ip.inner_division(ip.Interval(1, 2), ip.Interval(-1, 1))

    def test_inner_subtraction_matches_addition_of_opposite(self):
        minuend = ip.Interval(2, 3)
        subtrahend = ip.Interval(1, 2)
        result = ip.inner_subtraction(minuend, subtrahend)

        self.assertAlmostEqual(result.a, (minuend + subtrahend.opp).a, places=12)
        self.assertAlmostEqual(result.b, (minuend + subtrahend.opp).b, places=12)


class FormalGaussSeidelSolver(unittest.TestCase):
    @staticmethod
    def scalar_system():
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        right_hand_side = ip.asinterval([ip.Interval(1, 2)])
        return matrix, right_hand_side

    @staticmethod
    def two_dimensional_system():
        matrix = ip.asinterval([
            [ip.Interval(3.99, 4.01), ip.Interval(0.99, 1.01)],
            [ip.Interval(0.99, 1.01), ip.Interval(2.99, 3.01)],
        ])
        right_hand_side = ip.asinterval([
            ip.Interval(0.99, 1.01), ip.Interval(1.99, 2.01)
        ])
        return matrix, right_hand_side

    def test_result_exposes_formal_and_proper_solutions(self):
        matrix, rhs = self.scalar_system()
        result = ip.formal_gauss_seidel(matrix, rhs)

        self.assertIsInstance(result, ip.FormalSolutionResult)
        self.assertEqual(result.solution_set_kind, ip.AE_SOLUTION_SET)
        self.assertTrue(result.is_ae_certified)
        self.assertGreater(result.iterations, 0)
        self.assertTrue(result.proper_solution.is_proper)
        self.assertFalse(result.is_proper)

    def test_scalar_formal_solution_matches_step14_inner_estimate(self):
        matrix, rhs = self.scalar_system()
        formal_result = ip.formal_gauss_seidel(matrix, rhs)
        inner_result = ip.inner_estimation(matrix, rhs)

        self.assertAlmostEqual(
            formal_result.proper_solution[0].a, inner_result.inner_box[0].a, places=9
        )
        self.assertAlmostEqual(
            formal_result.proper_solution[0].b, inner_result.inner_box[0].b, places=9
        )
        self.assertGreaterEqual(formal_result.proper_solution[0].a, 1 / 3 - 1e-9)
        self.assertLessEqual(formal_result.proper_solution[0].b, 1.0 + 1e-9)

    def test_two_dimensional_result_matches_inner_estimation(self):
        matrix, rhs = self.two_dimensional_system()
        formal_result = ip.formal_gauss_seidel(matrix, rhs)
        inner_result = ip.inner_estimation(matrix, rhs)

        self.assertTrue(formal_result.is_ae_certified)
        for coordinate in range(2):
            self.assertAlmostEqual(
                formal_result.proper_solution[coordinate].a,
                inner_result.inner_box[coordinate].a,
                places=9,
            )
            self.assertAlmostEqual(
                formal_result.proper_solution[coordinate].b,
                inner_result.inner_box[coordinate].b,
                places=9,
            )
        midpoint = np.asarray(formal_result.proper_solution.mid, dtype=np.float64)
        self.assertTrue(ip.is_united_solution(matrix, rhs, midpoint))

    def test_all_solution_set_kinds_are_accepted(self):
        matrix, rhs = self.scalar_system()
        for kind in (
            ip.UNITED_SOLUTION_SET,
            ip.TOLERANCE_SOLUTION_SET,
            ip.CONTROLLED_SOLUTION_SET,
            ip.AE_SOLUTION_SET,
        ):
            result = ip.formal_gauss_seidel(matrix, rhs, solution_set_kind=kind)
            self.assertEqual(result.solution_set_kind, kind)
            self.assertTrue(result.is_ae_certified)

    def test_irregular_system_does_not_claim_ae_certificate(self):
        matrix = ip.asinterval([
            [ip.Interval(0, 2), ip.Interval(1, 3)],
            [ip.Interval(1, 3), ip.Interval(2, 4)],
        ])
        rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)])
        result = ip.formal_gauss_seidel(matrix, rhs)

        self.assertFalse(result.is_ae_certified)
        self.assertIsNone(result.formal_solution)
        self.assertIsNone(result.proper_solution)
        self.assertEqual(result.iterations, 0)

    def test_dimension_mismatch_is_rejected(self):
        matrix, _ = self.two_dimensional_system()
        mismatched_rhs = ip.asinterval([ip.Interval(1, 2)])
        with self.assertRaisesRegex(ValueError, 'dimension'):
            ip.formal_gauss_seidel(matrix, mismatched_rhs)

    def test_unknown_solution_set_kind_is_rejected(self):
        matrix, rhs = self.scalar_system()
        with self.assertRaisesRegex(ValueError, 'unknown solution set kind'):
            ip.formal_gauss_seidel(matrix, rhs, solution_set_kind='unknown')


if __name__ == '__main__':
    unittest.main()
