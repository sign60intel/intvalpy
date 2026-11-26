"""Tests for finite chapter-6 tolerance-set certificates."""

import unittest

import numpy as np

import intvalpy as ip
from intvalpy.linear.tolerance_box_certificates import (
    branch_and_bound_phi,
    gray_code_phi_enumeration,
    phi_derivative_sign_certificate,
    tolerance_box_radius_certificate,
)
from intvalpy.linear.tolerance_set_certificates import (
    is_tolerance_point,
    rectangular_endpoints,
    rohn_tolerance_certificate,
    row_vertices,
    tolerance_membership_certificate,
    tolerance_row_vertex_certificate,
    tolerance_unboundedness_certificate,
)
from intvalpy.linear.tolerance_solver_certificates import (
    coarse_emptiness_certificate,
    matrix_correction_certificate,
    right_hand_side_correction_certificate,
    scaled_tolerance_functional,
    tolerance_functional,
    tolerance_functional_certificate,
)


class ToleranceMembershipContracts(unittest.TestCase):
    @staticmethod
    def scalar_system():
        return (
            ip.asinterval([[ip.Interval(-1, 2)]]),
            ip.asinterval([[ip.Interval(-2, 6)]]),
        )

    def test_rectangular_endpoints_are_normalized(self):
        matrix, rhs = self.scalar_system()
        lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, rhs)
        self.assertEqual(lower_a.shape, (1, 1))
        self.assertEqual(lower_b.shape, (1,))
        self.assertEqual(float(lower_a[0, 0]), -1.0)
        self.assertEqual(float(upper_a[0, 0]), 2.0)

    def test_row_vertices_cover_each_interval_row(self):
        matrix, rhs = self.scalar_system()
        vertices = row_vertices(*rectangular_endpoints(matrix, rhs)[:2])
        self.assertEqual(len(vertices), 1)
        self.assertEqual(tuple(vertices[0][0]), (-1.0,))

    def test_tolerance_membership_is_certified_on_scalar_example(self):
        matrix, rhs = self.scalar_system()
        result = tolerance_membership_certificate(matrix, rhs, [1.0])
        self.assertEqual(result.row_vertices_verified, 1)
        self.assertEqual(result.matrices_verified, result.matrices_checked)
        self.assertTrue(result.is_certified)

    def test_tolerance_point_matches_modulus_inequality(self):
        matrix, rhs = self.scalar_system()
        self.assertTrue(is_tolerance_point(matrix, rhs, [1.0]))
        self.assertFalse(is_tolerance_point(matrix, rhs, [4.0]))

    def test_row_vertex_description_matches_membership(self):
        matrix, rhs = self.scalar_system()
        result = tolerance_row_vertex_certificate(
            matrix, rhs, [[-1.0], [0.0], [1.0], [4.0]]
        )
        self.assertEqual(result.agreements, 4)
        self.assertTrue(result.enumeration_exhaustive)
        self.assertTrue(result.is_certified)

    def test_rohn_system_matches_tolerance_on_sample(self):
        matrix, rhs = self.scalar_system()
        result = rohn_tolerance_certificate(
            matrix, rhs, [[-1.0], [0.0], [1.0], [4.0]]
        )
        self.assertEqual(result.modulus_agreements, 4)
        self.assertEqual(result.rohn_inequality_agreements, 4)
        self.assertTrue(result.is_certified)

    def test_unbounded_direction_witnesses_rectangular_system(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(1, 2), ip.Interval(0, 0)],
                [ip.Interval(0, 0), ip.Interval(1, 2)],
            ]
        )
        rhs = ip.asinterval([[ip.Interval(1, 2)], [ip.Interval(1, 2)]])
        result = tolerance_unboundedness_certificate(matrix, rhs, [1.0, 1.0])
        self.assertEqual(result.point_column_count, 0)
        self.assertTrue(result.center_verified)
        self.assertTrue(result.is_certified)

    def test_linearly_dependent_point_columns_give_unbounded_witness(self):
        matrix = ip.asinterval([[ip.Interval(1.0, 1.0), ip.Interval(2.0, 2.0)]])
        rhs = ip.asinterval([[ip.Interval(1.0, 1.0)]])
        result = tolerance_unboundedness_certificate(matrix, rhs, [1.0, 0.0])
        self.assertEqual(result.point_column_count, 2)
        self.assertEqual(result.point_column_rank, 1)
        self.assertLessEqual(result.interval_direction_residual, 1e-12)
        self.assertEqual(result.conclusion, 'unbounded')
        self.assertEqual(result.sampled_scales_verified, result.sampled_scales_checked)
        self.assertTrue(result.is_certified)

    def test_unboundedness_requires_supplied_center(self):
        matrix, rhs = self.scalar_system()
        result = tolerance_unboundedness_certificate(matrix, rhs)
        self.assertFalse(result.center_verified)
        self.assertEqual(result.conclusion, 'unknown')


class ToleranceSolverContracts(unittest.TestCase):
    def test_coarse_emptiness_condition_is_certified(self):
        matrix = ip.asinterval([[ip.Interval(1, 2)]])
        rhs = ip.asinterval([[ip.Interval(2, 3)]])
        result = coarse_emptiness_certificate(matrix, rhs)
        self.assertEqual(result.witness_row, 0)
        self.assertTrue(result.condition_holds)
        self.assertTrue(result.is_certified)

    def test_tolerance_functional_matches_book_example(self):
        matrix = ip.Interval(
            [
                [[2, 3], [-1, 2]],
                [[1, 2], [1, 3]],
                [[-1, 1], [0, 1]],
            ]
        )
        rhs = ip.Interval([[[0, 60]], [[10, 72]], [[-10, 36]]])
        self.assertAlmostEqual(
            tolerance_functional(matrix, rhs, [6.0, 8.0]), 4.0, places=10
        )

    def test_functional_maximization_has_exhaustive_interior_witness(self):
        matrix = ip.Interval(
            [
                [[2, 3], [-1, 2]],
                [[1, 2], [1, 3]],
                [[-1, 1], [0, 1]],
            ]
        )
        rhs = ip.Interval([[[0, 60]], [[10, 72]], [[-10, 36]]])
        result = tolerance_functional_certificate(matrix, rhs, [5.0, 5.0])
        self.assertTrue(result.enumeration_exhaustive)
        self.assertTrue(result.nonempty_witness)
        self.assertTrue(result.interior_witness)
        self.assertGreaterEqual(result.maximum_estimate, 4.0 - 1e-8)
        self.assertTrue(result.is_certified)

    def test_scaled_functional_rejects_invalid_weights(self):
        matrix = ip.asinterval([[ip.Interval(-1, 2)]])
        rhs = ip.asinterval([[ip.Interval(-2, 6)]])
        with self.assertRaises(ValueError):
            scaled_tolerance_functional(matrix, rhs, [1.0], [0.0])

    def test_right_hand_side_correction_identity_is_certified(self):
        matrix = ip.asinterval([[ip.Interval(1, 2)]])
        rhs = ip.asinterval([[ip.Interval(2, 3)]])
        result = right_hand_side_correction_certificate(
            matrix, rhs, [0.0], -1.0, 2.0
        )
        self.assertEqual(result.identity_agreements, 3)
        self.assertTrue(result.corrected_point_verified)
        self.assertTrue(result.is_certified)

    def test_matrix_correction_gain_is_certified(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([[ip.Interval(1, 4)]])
        result = matrix_correction_certificate(matrix, rhs, [1.0], 0.5, 0.1)
        self.assertAlmostEqual(result.functional_gain, 0.1, places=8)
        self.assertTrue(result.corrected_point_verified)
        self.assertTrue(result.is_certified)


class ToleranceBoxContracts(unittest.TestCase):
    def test_centered_box_is_certified(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(2, 3), ip.Interval(0, 0)],
                [ip.Interval(0, 0), ip.Interval(2, 3)],
            ]
        )
        rhs = ip.asinterval([[ip.Interval(1, 4)], [ip.Interval(1, 4)]])
        result = tolerance_box_radius_certificate(matrix, rhs, [1.0, 1.0])
        self.assertTrue(result.endpoint_inclusion_verified)
        self.assertEqual(result.sampled_points_verified, result.sampled_points_checked)
        self.assertLessEqual(result.shaidurov_radius, result.vertex_radius + 1e-10)
        self.assertTrue(result.is_certified)

    def test_gray_code_enumeration_certifies_recurrences(self):
        result = gray_code_phi_enumeration(
            [-1.0, -2.0], [2.0, 3.0], [0.5, -0.25], 1.0, 4.0
        )
        self.assertEqual(result.vertices_visited, 4)
        self.assertTrue(result.adjacency_verified)
        self.assertTrue(result.recurrence_verified)
        self.assertTrue(result.is_certified)

    def test_derivative_sign_certifies_monotonicity(self):
        result = phi_derivative_sign_certificate(
            [1.0], [2.0], [1.0], 10.0, 0.0, 0
        )
        self.assertEqual(result.monotonicity, 'increasing')
        self.assertEqual(result.sampled_sign_agreements, result.samples_checked)
        self.assertTrue(result.is_certified)

    def test_derivative_sign_is_unknown_at_crossing(self):
        result = phi_derivative_sign_certificate(
            [-1.0], [1.0], [1.0], 0.0, 1.0, 0
        )
        self.assertEqual(result.monotonicity, 'unknown')
        self.assertFalse(result.is_certified)

    def test_branch_and_bound_matches_gray_code_minimum(self):
        lower = [-1.0, -2.0]
        upper = [2.0, 3.0]
        center = [0.5, -0.25]
        mid_constant = 1.0
        radius_constant = 4.0
        enumerated = gray_code_phi_enumeration(
            lower, upper, center, mid_constant, radius_constant
        )
        result = branch_and_bound_phi(
            lower, upper, center, mid_constant, radius_constant
        )
        self.assertTrue(result.monotonicity_verified)
        self.assertTrue(result.is_certified)
        self.assertAlmostEqual(
            result.upper_bound, enumerated.minimum, places=6
        )


if __name__ == '__main__':
    unittest.main()
