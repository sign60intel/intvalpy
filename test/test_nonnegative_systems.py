"""Certificates for nonnegative interval systems and the NonNeg algorithm (§11.6)."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip


def hansen_system():
    """The Hansen system (11.34)."""
    matrix = ip.asinterval([
        [ip.Interval(2, 3), ip.Interval(0, 1)],
        [ip.Interval(1, 2), ip.Interval(2, 3)],
    ])
    rhs = ip.asinterval([ip.Interval(0, 120), ip.Interval(60, 240)])
    return matrix, rhs


def neumaier_system(low=0.0, high=2.0):
    """The Neumaier system (11.35) with configurable off-diagonal interval."""
    matrix = ip.asinterval([
        [
            ip.Interval(3.5, 3.5) if row == column else ip.Interval(low, high)
            for column in range(3)
        ]
        for row in range(3)
    ])
    rhs = ip.asinterval([ip.Interval(-1, 1) for _ in range(3)])
    return matrix, rhs


def midpoint_point(matrix, rhs):
    """Solve the midpoint system (11.36)."""
    return np.linalg.solve(
        np.asarray(matrix.mid, dtype=np.float64),
        np.asarray(rhs.mid, dtype=np.float64).reshape(-1),
    )


class PublicApiTests(unittest.TestCase):
    def test_certificate_classes_are_exported(self):
        for name in (
            'NonnegativeMatrixCertificate', 'PointMembershipCertificate',
            'UniMembershipCertificate', 'CoordinateSection',
            'MonotoneConfigurationCertificate',
            'NonNegInnerResult',
        ):
            self.assertIsNotNone(getattr(ip, name))

    def test_certificate_functions_are_exported(self):
        for name in (
            'nonnegative_matrix_certificate', 'united_point_certificate',
            'uni_point_certificate', 'monotone_configuration_certificate',
            'coordinate_section',
            'nonneg_inner_estimate',
        ):
            self.assertIsNotNone(getattr(ip, name))

    def test_nonnegative_matrix_certificate_rejects_negative_tolerance(self):
        matrix, _ = hansen_system()
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            ip.nonnegative_matrix_certificate(matrix, tolerance=-1.0)

    def test_matrix_certificate_rejects_negative_violation(self):
        matrix, _ = hansen_system()
        certificate = ip.nonnegative_matrix_certificate(matrix)
        with self.assertRaisesRegex(ValueError, 'violation must be finite'):
            replace(certificate, max_negative_violation=-1.0)

    def test_membership_certificate_rejects_negative_violation(self):
        matrix, rhs = hansen_system()
        certificate = ip.united_point_certificate(matrix, rhs, midpoint_point(matrix, rhs))
        with self.assertRaisesRegex(ValueError, 'violation must be finite'):
            replace(certificate, max_violation=-1.0)


class NonnegativeMatrixTests(unittest.TestCase):
    def test_hansen_matrix_is_certified_nonnegative(self):
        matrix, _ = hansen_system()
        certificate = ip.nonnegative_matrix_certificate(matrix)
        self.assertTrue(certificate.is_nonnegative)
        self.assertEqual(certificate.min_lower_endpoint, 0.0)
        self.assertEqual(certificate.max_negative_violation, 0.0)

    def test_negative_lower_endpoint_is_detected(self):
        matrix = ip.asinterval([[ip.Interval(-1, 2), ip.Interval(0, 1)]])
        certificate = ip.nonnegative_matrix_certificate(matrix)
        self.assertFalse(certificate.is_nonnegative)
        self.assertEqual(certificate.max_negative_violation, 1.0)

    def test_small_negative_violation_is_accepted_with_tolerance(self):
        matrix = ip.asinterval([[ip.Interval(-0.01, 1)]])
        strict = ip.nonnegative_matrix_certificate(matrix)
        relaxed = ip.nonnegative_matrix_certificate(matrix, tolerance=0.1)
        self.assertFalse(strict.is_nonnegative)
        self.assertTrue(relaxed.is_nonnegative)

    def test_monotone_configuration_follows_nonnegativity(self):
        matrix, _ = hansen_system()
        certificate = ip.monotone_configuration_certificate(matrix)
        self.assertTrue(certificate.is_monotone_certified)
        self.assertTrue(certificate.matrix_certificate.is_nonnegative)

    def test_monotone_configuration_fails_for_negative_matrix(self):
        matrix = ip.asinterval([[ip.Interval(-1, 1)]])
        certificate = ip.monotone_configuration_certificate(matrix)
        self.assertFalse(certificate.is_monotone_certified)


class PointMembershipTests(unittest.TestCase):
    def test_midpoint_solution_belongs_to_hansen_set(self):
        matrix, rhs = hansen_system()
        certificate = ip.united_point_certificate(matrix, rhs, midpoint_point(matrix, rhs))
        self.assertTrue(certificate.is_member)
        self.assertEqual(certificate.max_violation, 0.0)

    def test_outside_point_is_rejected(self):
        matrix, rhs = hansen_system()
        certificate = ip.united_point_certificate(matrix, rhs, np.array([1000.0, 1000.0]))
        self.assertFalse(certificate.is_member)
        self.assertGreater(certificate.max_violation, certificate.tolerance)

    def test_rectangular_system_is_supported(self):
        matrix = ip.asinterval([[ip.Interval(1, 2), ip.Interval(0, 1)]])
        rhs = ip.asinterval([ip.Interval(0, 2)])
        certificate = ip.united_point_certificate(matrix, rhs, np.array([0.5, 0.0]))
        self.assertTrue(certificate.is_member)

    def test_wrong_right_hand_side_dimension_is_rejected(self):
        matrix, _ = hansen_system()
        rhs = ip.asinterval([ip.Interval(0, 1)])
        with self.assertRaisesRegex(ValueError, 'right-hand side dimension'):
            ip.united_point_certificate(matrix, rhs, np.zeros(2))

    def test_wrong_point_dimension_is_rejected(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'point dimension'):
            ip.united_point_certificate(matrix, rhs, np.zeros(1))

    def test_nonfinite_point_is_rejected(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'finite coordinates'):
            ip.united_point_certificate(matrix, rhs, np.array([np.inf, 0.0]))


class UniMembershipTests(unittest.TestCase):
    def test_midpoint_solution_has_nonnegative_constituents(self):
        matrix, rhs = hansen_system()
        certificate = ip.uni_point_certificate(matrix, rhs, midpoint_point(matrix, rhs))
        self.assertTrue(certificate.is_member)
        self.assertGreaterEqual(certificate.min_constituent, 0.0)

    def test_outside_point_is_rejected(self):
        matrix, rhs = hansen_system()
        certificate = ip.uni_point_certificate(matrix, rhs, np.array([1000.0, 1000.0]))
        self.assertFalse(certificate.is_member)
        self.assertLess(certificate.min_constituent, 0.0)

    def test_certificate_rejects_nan_constituent(self):
        matrix, rhs = hansen_system()
        certificate = ip.uni_point_certificate(matrix, rhs, midpoint_point(matrix, rhs))
        with self.assertRaisesRegex(ValueError, 'min_constituent cannot be NaN'):
            replace(certificate, min_constituent=np.nan)

    def test_wrong_point_dimension_is_rejected(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'point dimension'):
            ip.uni_point_certificate(matrix, rhs, np.zeros(1))

    def test_negative_tolerance_is_rejected(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            ip.uni_point_certificate(matrix, rhs, np.zeros(2), tolerance=-1.0)


class CoordinateSectionTests(unittest.TestCase):
    def test_hansen_first_coordinate_section_matches_book(self):
        matrix, rhs = hansen_system()
        center = midpoint_point(matrix, rhs)
        section = ip.coordinate_section(matrix, rhs, 0, center)
        self.assertTrue(section.is_nonempty)
        self.assertAlmostEqual(section.lower, -25.909090909090907, places=10)
        self.assertAlmostEqual(section.upper, 60.0, places=10)
        self.assertEqual(len(section.row_sections), 2)

    def test_hansen_second_coordinate_section_is_nonempty(self):
        matrix, rhs = hansen_system()
        center = midpoint_point(matrix, rhs)
        section = ip.coordinate_section(matrix, rhs, 1, center)
        self.assertTrue(section.is_nonempty)
        self.assertLess(section.lower, section.upper)

    def test_upper_box_clips_the_section(self):
        matrix, rhs = hansen_system()
        center = midpoint_point(matrix, rhs)
        box = ip.asinterval([ip.Interval(-10, 10), ip.Interval(-10, 10)])
        section = ip.coordinate_section(matrix, rhs, 0, center, box)
        self.assertTrue(section.clipped_by_box)
        self.assertGreaterEqual(section.lower, -10.0)
        self.assertLessEqual(section.upper, 10.0)

    def test_zero_divisor_with_zero_numerator_gives_whole_line(self):
        matrix = ip.asinterval([[ip.Interval(0, 1)]])
        rhs = ip.asinterval([ip.Interval(-1, 1)])
        section = ip.coordinate_section(matrix, rhs, 0, np.array([0.0]))
        self.assertTrue(section.is_unbounded)
        self.assertEqual(section.lower, -np.inf)
        self.assertEqual(section.upper, np.inf)

    def test_zero_divisor_without_zero_numerator_is_empty(self):
        matrix = ip.asinterval([[ip.Interval(0, 0)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        with self.assertRaisesRegex(ValueError, 'empty coordinate section'):
            ip.coordinate_section(matrix, rhs, 0, np.array([0.0]))

    def test_coordinate_out_of_range_is_rejected(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'coordinate is outside'):
            ip.coordinate_section(matrix, rhs, 2, np.zeros(2))

    def test_nonfinite_probe_point_is_rejected(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'finite coordinates'):
            ip.coordinate_section(matrix, rhs, 0, np.array([np.nan, 0.0]))

    def test_upper_box_dimension_is_checked(self):
        matrix, rhs = hansen_system()
        center = midpoint_point(matrix, rhs)
        box = ip.asinterval([ip.Interval(-1, 1)])
        with self.assertRaisesRegex(ValueError, 'upper box dimension'):
            ip.coordinate_section(matrix, rhs, 0, center, box)


class NonNegAlgorithmTests(unittest.TestCase):
    def test_hansen_lambda_one_matches_book(self):
        matrix, rhs = hansen_system()
        result = ip.nonneg_inner_estimate(
            matrix, rhs, midpoint_point(matrix, rhs), 1.0, 1.0
        )
        self.assertTrue(result.is_inner_certified)
        np.testing.assert_allclose(
            result.lower, [-25.909090909090907, 51.81818181818181], atol=1e-9
        )
        np.testing.assert_allclose(result.upper, [60.0, 90.0], atol=1e-9)
        self.assertTrue(result.initial_point_uni_certificate.is_member)
        self.assertTrue(result.lower_point_uni_certificate.is_member)
        self.assertTrue(result.upper_point_uni_certificate.is_member)

    def test_hansen_interior_parameters_shrink_the_box(self):
        matrix, rhs = hansen_system()
        boundary = ip.nonneg_inner_estimate(
            matrix, rhs, midpoint_point(matrix, rhs), 1.0, 1.0
        )
        interior = ip.nonneg_inner_estimate(
            matrix, rhs, midpoint_point(matrix, rhs), 0.7, 0.7
        )
        self.assertTrue(interior.is_inner_certified)
        self.assertGreaterEqual(interior.lower[0], boundary.lower[0])
        self.assertLessEqual(interior.upper[0], boundary.upper[0])
        self.assertLess(interior.upper[0] - interior.lower[0],
                        boundary.upper[0] - boundary.lower[0])

    def test_neumaier_example_matches_book(self):
        matrix, rhs = neumaier_system()
        result = ip.nonneg_inner_estimate(matrix, rhs, np.zeros(3), 1.0, 1.0)
        self.assertTrue(result.is_inner_certified)
        np.testing.assert_allclose(result.lower, [-2 / 7] * 3, atol=1e-12)
        np.testing.assert_allclose(result.upper, [2 / 7] * 3, atol=1e-12)

    def test_flattening_example_with_boundary_parameters(self):
        matrix, rhs = neumaier_system(1.0, 2.0)
        result = ip.nonneg_inner_estimate(matrix, rhs, np.zeros(3), 1.0, 1.0)
        self.assertTrue(result.is_inner_certified)
        np.testing.assert_allclose(result.lower, [-2 / 7, 0.0, 0.0], atol=1e-12)
        np.testing.assert_allclose(result.upper, [2 / 7, 0.0, 0.0], atol=1e-12)

    def test_flattening_example_with_interior_parameters(self):
        matrix, rhs = neumaier_system(1.0, 2.0)
        result = ip.nonneg_inner_estimate(matrix, rhs, np.zeros(3), 0.7, 0.7)
        self.assertTrue(result.is_inner_certified)
        np.testing.assert_allclose(result.lower, [-0.2, -0.16, -0.14], atol=1e-12)
        np.testing.assert_allclose(result.upper, [0.2, 0.16, 0.14], atol=1e-12)

    def test_rectangular_system_uses_upper_box(self):
        matrix = ip.asinterval([[ip.Interval(1, 2), ip.Interval(0, 1)]])
        rhs = ip.asinterval([ip.Interval(0, 2)])
        box = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
        result = ip.nonneg_inner_estimate(
            matrix, rhs, np.array([0.5, 0.0]), 1.0, 1.0, box
        )
        self.assertTrue(result.is_inner_certified)
        self.assertTrue(result.used_upper_box)
        self.assertTrue(np.all(result.lower >= [-1, -1]))
        self.assertTrue(np.all(result.upper <= [1, 1]))

    def test_inner_box_property_matches_endpoints(self):
        matrix, rhs = hansen_system()
        result = ip.nonneg_inner_estimate(
            matrix, rhs, midpoint_point(matrix, rhs), 1.0, 1.0
        )
        np.testing.assert_allclose(result.inner_box.a, result.lower)
        np.testing.assert_allclose(result.inner_box.b, result.upper)

    def test_negative_matrix_is_rejected(self):
        matrix = ip.asinterval([[ip.Interval(-1, 1), ip.Interval(0, 1)]])
        rhs = ip.asinterval([ip.Interval(-1, 1)])
        with self.assertRaisesRegex(ValueError, 'nonnegative interval matrix'):
            ip.nonneg_inner_estimate(matrix, rhs, np.zeros(2))

    def test_initial_point_outside_solution_is_rejected(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'not in the united solution set'):
            ip.nonneg_inner_estimate(matrix, rhs, np.array([1000.0, 1000.0]))

    def test_lambda_must_be_positive(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'lambda parameter'):
            ip.nonneg_inner_estimate(
                matrix, rhs, midpoint_point(matrix, rhs), 0.0, 1.0
            )

    def test_mu_must_not_exceed_one(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'mu parameter'):
            ip.nonneg_inner_estimate(
                matrix, rhs, midpoint_point(matrix, rhs), 1.0, 1.1
            )

    def test_negative_tolerance_is_rejected(self):
        matrix, rhs = hansen_system()
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            ip.nonneg_inner_estimate(
                matrix, rhs, midpoint_point(matrix, rhs), tolerance=-1.0
            )

    def test_wrong_right_hand_side_dimension_is_rejected(self):
        matrix, _ = hansen_system()
        rhs = ip.asinterval([ip.Interval(0, 1)])
        with self.assertRaisesRegex(ValueError, 'right-hand side dimension'):
            ip.nonneg_inner_estimate(matrix, rhs, np.zeros(2))

    def test_upper_box_improper_is_rejected(self):
        matrix, rhs = hansen_system()
        box = ip.asinterval([
            ip.Interval(1, -1, sortQ=False), ip.Interval(-1, 1)
        ])
        with self.assertRaisesRegex(ValueError, 'proper interval'):
            ip.nonneg_inner_estimate(
                matrix, rhs, midpoint_point(matrix, rhs), 1.0, 1.0, box
            )

    def test_initial_point_outside_upper_box_is_rejected(self):
        matrix, rhs = hansen_system()
        box = ip.asinterval([ip.Interval(0, 1), ip.Interval(0, 1)])
        with self.assertRaisesRegex(ValueError, 'inside the upper box'):
            ip.nonneg_inner_estimate(
                matrix, rhs, midpoint_point(matrix, rhs), 1.0, 1.0, box
            )


if __name__ == '__main__':
    unittest.main()
