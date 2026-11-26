"""Certificates for the centered approach of Shary §11.7."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip
from intvalpy.linear.centered_inner import _phi


def point_system():
    """The point system ``x1 + x2 = b1``, ``x1 - x2 = b2`` with ``|b| <= 1``."""
    matrix = ip.asinterval([
        [ip.Interval(1, 1), ip.Interval(1, 1)],
        [ip.Interval(1, 1), ip.Interval(-1, -1)],
    ])
    rhs = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
    return matrix, rhs


class PublicApiTests(unittest.TestCase):
    def test_certificate_classes_are_exported(self):
        for name in (
            'WeightedScalingCertificate', 'QuasiconcavityCertificate',
            'CenteredRadiusCertificate', 'CenteredEstimationResult',
        ):
            self.assertIsNotNone(getattr(ip, name))

    def test_certificate_functions_are_exported(self):
        for name in (
            'weighted_scaling_certificate', 'quasiconcavity_certificate',
            'centered_radius_certificate', 'centered_inner_estimate',
        ):
            self.assertIsNotNone(getattr(ip, name))

    def test_negative_tolerance_is_rejected(self):
        matrix, rhs = point_system()
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            ip.centered_radius_certificate(matrix, rhs, np.zeros(2), tolerance=-1.0)

    def test_certificate_rejects_negative_tolerance(self):
        matrix, rhs = point_system()
        certificate = ip.centered_radius_certificate(matrix, rhs, np.zeros(2))
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            replace(certificate, tolerance=-1.0)

    def test_certificate_rejects_nan_radius(self):
        matrix, rhs = point_system()
        certificate = ip.centered_radius_certificate(matrix, rhs, np.zeros(2))
        with self.assertRaisesRegex(ValueError, 'radius cannot be NaN'):
            replace(certificate, radius=np.nan)


class WeightedScalingTests(unittest.TestCase):
    def test_equal_scaled_widths_are_certified(self):
        matrix, _ = point_system()
        box = ip.asinterval([
            ip.Interval(-1.0, 1.0), ip.Interval(-0.5, 0.5)
        ])
        certificate = ip.weighted_scaling_certificate(
            matrix, np.array([2.0, 1.0]), box
        )
        self.assertTrue(certificate.weights_positive)
        self.assertTrue(certificate.scaled_widths_equal)
        self.assertTrue(certificate.width_ratios_preserved)
        self.assertTrue(certificate.is_equivalence_certified)

    def test_scaled_matrix_uses_column_multiplication(self):
        matrix, _ = point_system()
        box = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
        certificate = ip.weighted_scaling_certificate(
            matrix, np.array([2.0, 1.0]), box
        )
        scaled = certificate.scaled_matrix
        self.assertEqual(float(scaled[0, 0].a), 2.0)
        self.assertEqual(float(scaled[0, 1].a), 1.0)
        self.assertEqual(float(scaled[1, 0].a), 2.0)
        self.assertEqual(float(scaled[1, 1].a), -1.0)

    def test_mismatched_width_ratios_are_rejected(self):
        matrix, _ = point_system()
        box = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
        certificate = ip.weighted_scaling_certificate(
            matrix, np.array([2.0, 1.0]), box
        )
        self.assertFalse(certificate.is_equivalence_certified)

    def test_nonpositive_weight_is_rejected(self):
        matrix, _ = point_system()
        box = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
        with self.assertRaisesRegex(ValueError, 'positive'):
            ip.weighted_scaling_certificate(matrix, np.array([2.0, 0.0]), box)

    def test_wrong_weight_dimension_is_rejected(self):
        matrix, _ = point_system()
        box = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
        with self.assertRaisesRegex(ValueError, 'one weight per matrix column'):
            ip.weighted_scaling_certificate(matrix, np.array([2.0]), box)

    def test_wrong_box_dimension_is_rejected(self):
        matrix, _ = point_system()
        box = ip.asinterval([ip.Interval(-1, 1)])
        with self.assertRaisesRegex(ValueError, 'proper interval per column'):
            ip.weighted_scaling_certificate(matrix, np.ones(2), box)

    def test_improper_box_is_rejected(self):
        matrix, _ = point_system()
        box = ip.asinterval([
            ip.Interval(1, -1, sortQ=False), ip.Interval(-1, 1)
        ])
        with self.assertRaisesRegex(ValueError, 'proper interval per column'):
            ip.weighted_scaling_certificate(matrix, np.ones(2), box)

    def test_nonfinite_box_endpoint_is_rejected(self):
        matrix, _ = point_system()
        box = ip.asinterval([
            ip.Interval(-1, 1), ip.Interval(-1, np.inf)
        ])
        with self.assertRaisesRegex(ValueError, 'finite endpoints'):
            ip.weighted_scaling_certificate(matrix, np.ones(2), box)


class QuasiconcavityTests(unittest.TestCase):
    def test_point_system_excludes_origin_in_every_row(self):
        matrix, _ = point_system()
        certificate = ip.quasiconcavity_certificate(matrix)
        self.assertEqual(certificate.rows_excluding_origin, (True, True))
        self.assertTrue(certificate.is_quasiconcave_certified)

    def test_zero_row_includes_origin(self):
        matrix = ip.asinterval([
            [ip.Interval(0, 0), ip.Interval(0, 0)],
            [ip.Interval(1, 1), ip.Interval(-1, -1)],
        ])
        certificate = ip.quasiconcavity_certificate(matrix)
        self.assertEqual(certificate.rows_excluding_origin, (False, True))
        self.assertFalse(certificate.is_quasiconcave_certified)

    def test_row_with_one_nonzero_element_excludes_origin(self):
        matrix = ip.asinterval([[ip.Interval(0, 1), ip.Interval(1, 2)]])
        certificate = ip.quasiconcavity_certificate(matrix)
        self.assertTrue(certificate.is_quasiconcave_certified)


class RadiusCertificateTests(unittest.TestCase):
    def test_identity_system_has_radius_one(self):
        matrix = ip.asinterval([
            [ip.Interval(1, 1), ip.Interval(0, 0)],
            [ip.Interval(0, 0), ip.Interval(1, 1)],
        ])
        rhs = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
        certificate = ip.centered_radius_certificate(matrix, rhs, np.zeros(2))
        self.assertTrue(certificate.is_inner_certified)
        self.assertAlmostEqual(certificate.radius, 1.0)

    def test_point_system_has_radius_one_half(self):
        matrix, rhs = point_system()
        certificate = ip.centered_radius_certificate(matrix, rhs, np.zeros(2))
        self.assertTrue(certificate.is_inner_certified)
        self.assertAlmostEqual(certificate.radius, 0.5)
        self.assertTrue(certificate.is_bounded)

    def test_row_bounds_match_candidate_maxima(self):
        matrix, rhs = point_system()
        certificate = ip.centered_radius_certificate(matrix, rhs, np.zeros(2))
        self.assertEqual(len(certificate.row_bounds), 2)
        for bound, values in zip(certificate.row_bounds, certificate.candidate_values):
            self.assertEqual(len(values), 3)
            self.assertAlmostEqual(bound, max(values))

    def test_candidate_points_belong_to_coefficient_box(self):
        matrix, rhs = point_system()
        certificate = ip.centered_radius_certificate(matrix, rhs, np.zeros(2))
        for row, candidates in enumerate(certificate.candidate_points):
            for point in candidates:
                for column, value in enumerate(point):
                    self.assertLessEqual(float(matrix[row, column].a), value)
                    self.assertLessEqual(value, float(matrix[row, column].b))

    def test_center_outside_solution_is_not_certified(self):
        matrix, rhs = point_system()
        certificate = ip.centered_radius_certificate(matrix, rhs, np.array([2.0, 0.0]))
        self.assertFalse(certificate.center_certificate.is_member)
        self.assertFalse(certificate.is_inner_certified)

    def test_zero_denominator_with_zero_numerator_gives_infinite_candidate(self):
        self.assertEqual(_phi(np.zeros(1), 0.0, 1.0, np.zeros(1)), np.inf)

    def test_zero_denominator_with_negative_numerator_gives_minus_infinity(self):
        self.assertEqual(_phi(np.zeros(1), 2.0, 1.0, np.zeros(1)), -np.inf)

    def test_wrong_right_hand_side_dimension_is_rejected(self):
        matrix, _ = point_system()
        rhs = ip.asinterval([ip.Interval(-1, 1)])
        with self.assertRaisesRegex(ValueError, 'right-hand side dimension'):
            ip.centered_radius_certificate(matrix, rhs, np.zeros(2))

    def test_wrong_center_dimension_is_rejected(self):
        matrix, rhs = point_system()
        with self.assertRaisesRegex(ValueError, 'center dimension'):
            ip.centered_radius_certificate(matrix, rhs, np.zeros(1))


class CenteredEstimateTests(unittest.TestCase):
    def test_point_system_estimate_is_certified(self):
        matrix, rhs = point_system()
        result = ip.centered_inner_estimate(matrix, rhs, np.zeros(2))
        self.assertTrue(result.is_inner_certified)
        self.assertAlmostEqual(result.radius, 0.5)
        np.testing.assert_allclose(result.lower, [-0.5, -0.5])
        np.testing.assert_allclose(result.upper, [0.5, 0.5])

    def test_inner_box_property_matches_endpoints(self):
        matrix, rhs = point_system()
        result = ip.centered_inner_estimate(matrix, rhs, np.zeros(2))
        np.testing.assert_allclose(result.inner_box.a, result.lower)
        np.testing.assert_allclose(result.inner_box.b, result.upper)

    def test_weighted_estimate_preserves_width_ratios(self):
        matrix, rhs = point_system()
        result = ip.centered_inner_estimate(
            matrix, rhs, np.zeros(2), weights=np.array([2.0, 1.0])
        )
        self.assertTrue(result.is_inner_certified)
        np.testing.assert_allclose(result.lower, [-2 / 3, -1 / 3], atol=1e-12)
        np.testing.assert_allclose(result.upper, [2 / 3, 1 / 3], atol=1e-12)
        self.assertIsNotNone(result.scaling_certificate)
        self.assertTrue(result.scaling_certificate.is_equivalence_certified)

    def test_default_weights_are_ones(self):
        matrix, rhs = point_system()
        result = ip.centered_inner_estimate(matrix, rhs, np.zeros(2))
        np.testing.assert_array_equal(result.weights, np.ones(2))

    def test_interval_matrix_gives_nonnegative_radius(self):
        matrix = ip.asinterval([
            [ip.Interval(1, 2), ip.Interval(1, 1)],
            [ip.Interval(1, 1), ip.Interval(-1, -1)],
        ])
        rhs = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
        result = ip.centered_inner_estimate(matrix, rhs, np.zeros(2))
        self.assertGreaterEqual(result.radius, 0.0)
        self.assertTrue(result.is_inner_certified)

    def test_center_outside_solution_is_not_certified(self):
        matrix, rhs = point_system()
        result = ip.centered_inner_estimate(matrix, rhs, np.array([2.0, 0.0]))
        self.assertFalse(result.is_inner_certified)

    def test_nonpositive_weight_is_rejected(self):
        matrix, rhs = point_system()
        with self.assertRaisesRegex(ValueError, 'positive'):
            ip.centered_inner_estimate(
                matrix, rhs, np.zeros(2), weights=np.array([1.0, -1.0])
            )

    def test_wrong_weight_dimension_is_rejected(self):
        matrix, rhs = point_system()
        with self.assertRaisesRegex(ValueError, 'one weight per matrix column'):
            ip.centered_inner_estimate(
                matrix, rhs, np.zeros(2), weights=np.ones(1)
            )

    def test_nonfinite_center_is_rejected(self):
        matrix, rhs = point_system()
        with self.assertRaisesRegex(ValueError, 'finite coordinates'):
            ip.centered_inner_estimate(matrix, rhs, np.array([0.0, np.inf]))

    def test_negative_tolerance_is_rejected(self):
        matrix, rhs = point_system()
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            ip.centered_inner_estimate(matrix, rhs, np.zeros(2), tolerance=-1.0)


if __name__ == '__main__':
    unittest.main()
