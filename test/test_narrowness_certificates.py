"""Characterization tests for the narrowness cone condition (12.59)."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip
from intvalpy.linear.subdiff_certificates import (
    interval_bounds,
    narrowness_cone_certificate,
)


def positive_point_system():
    """A point system whose induced matrices are nonsingular."""
    return ip.asinterval([
        [ip.Interval(0.1, 0.1), ip.Interval(0.02, 0.02)],
        [ip.Interval(0.03, 0.03), ip.Interval(0.2, 0.2)],
    ])


def signed_point_system():
    """A point system with both signs, exercising improper row signs."""
    return ip.asinterval([
        [ip.Interval(0.0, 0.0), ip.Interval(-0.2, -0.2)],
        [ip.Interval(0.1, 0.1), ip.Interval(0.0, 0.0)],
    ])


def negative_point_system():
    """A point system with a negative diagonal."""
    return ip.asinterval([
        [ip.Interval(-0.3, -0.3), ip.Interval(0.1, 0.1)],
        [ip.Interval(0.2, 0.2), ip.Interval(-0.4, -0.4)],
    ])


def improper_point_system():
    """A point system whose first row is improper in the Kaucher sense."""
    return ip.asinterval([
        [ip.Interval(2, 1, sortQ=False), ip.Interval(0.6, 0.4, sortQ=False)],
        [ip.Interval(0, 0), ip.Interval(3, 3)],
    ])


def tiny_interval_system(radius=0.001):
    """A point system inflated by a small radius both equations can certify."""
    return ip.asinterval([
        [ip.Interval(0.1 - radius, 0.1 + radius),
         ip.Interval(0.02 - radius, 0.02 + radius)],
        [ip.Interval(0.03 - radius, 0.03 + radius),
         ip.Interval(0.2 - radius, 0.2 + radius)],
    ])


def narrow_interval_system():
    """A row-homogeneous interval system outside the uniform-bound margin."""
    return ip.asinterval([
        [ip.Interval(-0.3, -0.2, sortQ=False), ip.Interval(0.1, 0.2, sortQ=False)],
        [ip.Interval(0.1, 0.2, sortQ=False), ip.Interval(-0.4, -0.3, sortQ=False)],
    ])


def wide_interval_system():
    """An interval system whose midpoint inverse violates the Neumann bound."""
    return ip.asinterval([
        [ip.Interval(2, 4, sortQ=False), ip.Interval(-2, 1, sortQ=False)],
        [ip.Interval(-1, 2, sortQ=False), ip.Interval(2, 4, sortQ=False)],
    ])


def mixed_improper_system():
    """A matrix with mixed proper/improper rows; (12.35) fails."""
    return ip.asinterval([
        [ip.Interval(0.2, -0.1, sortQ=False), ip.Interval(-0.05, 0.05)],
        [ip.Interval(0.05, -0.05), ip.Interval(0.3, -0.2, sortQ=False)],
    ])


def singular_external_point_system():
    """A matrix with a singular midpoint of the external induced matrix."""
    return ip.asinterval([
        [ip.Interval(1, 1), ip.Interval(0.1, 0.1)],
        [ip.Interval(0, 0), ip.Interval(0.5, 0.5)],
    ])


def endpoints(matrix):
    """Return lower and upper endpoint arrays of an interval matrix."""
    bounds = interval_bounds(matrix)
    return bounds[..., 0], bounds[..., 1]


def coordinate_signs(matrix):
    """Signs of the (12.38) orthant rays, ordered as ``(lower, upper)``."""
    homogeneity = ip.row_homogeneity_certificate(matrix)
    return np.array([
        1.0 if row in homogeneity.proper_rows else -1.0
        for row in range(matrix.shape[0])
        for _ in range(2)
    ])


class NarrownessApiTests(unittest.TestCase):
    def test_certificate_class_is_exported(self):
        self.assertIsNotNone(ip.NarrownessConeCertificate)

    def test_certificate_function_is_exported(self):
        self.assertIsNotNone(ip.narrowness_cone_certificate)

    def test_unknown_equation_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown SubDiff equation'):
            narrowness_cone_certificate(positive_point_system(), equation='unknown')

    def test_negative_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            narrowness_cone_certificate(positive_point_system(), tolerance=-1.0)

    def test_infinite_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            narrowness_cone_certificate(positive_point_system(), tolerance=np.inf)

    def test_dataclass_rejects_negative_generator_count(self):
        certificate = narrowness_cone_certificate(positive_point_system())
        with self.assertRaisesRegex(ValueError, 'generator count cannot be negative'):
            replace(certificate, generator_count=-1)

    def test_dataclass_rejects_negative_tolerance(self):
        certificate = narrowness_cone_certificate(positive_point_system())
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            replace(certificate, tolerance=-1.0)

    def test_neumann_factor_above_one_decertifies(self):
        certificate = narrowness_cone_certificate(positive_point_system())
        self.assertFalse(replace(certificate, neumann_factor=1.5).is_cone_certified)

    def test_nonpositive_margin_decertifies(self):
        certificate = narrowness_cone_certificate(positive_point_system())
        self.assertFalse(replace(certificate, margin=0.0).is_cone_certified)


class PointMatrixNarrownessTests(unittest.TestCase):
    def test_positive_point_external_cone_is_certified(self):
        certificate = narrowness_cone_certificate(
            positive_point_system(), ip.SUBDIFF1_EXTERNAL
        )
        self.assertTrue(certificate.is_cone_certified)
        self.assertTrue(certificate.center_nonsingular)
        self.assertTrue(certificate.row_homogeneous)
        self.assertEqual(certificate.generator_count, 4)

    def test_positive_point_internal_cone_is_certified(self):
        certificate = narrowness_cone_certificate(
            positive_point_system(), ip.SUBDIFF2_INTERNAL
        )
        self.assertTrue(certificate.is_cone_certified)
        self.assertEqual(certificate.neumann_factor, 0.0)
        self.assertEqual(certificate.radius_norm, 0.0)

    def test_point_margin_is_exactly_one(self):
        for equation in ip.SUBDIFF_EQUATIONS:
            certificate = narrowness_cone_certificate(
                positive_point_system(), equation
            )
            self.assertAlmostEqual(certificate.margin, 1.0, places=14)

    def test_signed_point_cone_is_certified(self):
        matrix = signed_point_system()
        certificate = narrowness_cone_certificate(matrix, ip.SUBDIFF1_EXTERNAL)
        self.assertTrue(certificate.is_cone_certified)
        np.testing.assert_array_equal(coordinate_signs(matrix), [1.0, 1.0, 1.0, 1.0])

    def test_improper_row_signs_are_negative(self):
        matrix = improper_point_system()
        certificate = narrowness_cone_certificate(matrix, ip.SUBDIFF2_INTERNAL)
        self.assertTrue(certificate.row_homogeneous)
        self.assertTrue(certificate.center_nonsingular)
        np.testing.assert_array_equal(coordinate_signs(matrix), [-1.0, -1.0, 1.0, 1.0])
        self.assertFalse(certificate.is_cone_certified)

    def test_negative_point_cone_is_certified(self):
        matrix = negative_point_system()
        certificate = narrowness_cone_certificate(matrix, ip.SUBDIFF2_INTERNAL)
        self.assertTrue(certificate.is_cone_certified)
        np.testing.assert_array_equal(coordinate_signs(matrix), [1.0, 1.0, 1.0, 1.0])

    def test_dual_witness_is_finite_for_point_matrix(self):
        certificate = narrowness_cone_certificate(
            positive_point_system(), ip.SUBDIFF1_EXTERNAL
        )
        self.assertTrue(np.isfinite(certificate.dual_witness).all())

    def test_large_tolerance_decertifies_point_matrix(self):
        certificate = narrowness_cone_certificate(
            positive_point_system(), tolerance=2.0
        )
        self.assertFalse(certificate.is_cone_certified)


class IntervalMatrixNarrownessTests(unittest.TestCase):
    def test_tiny_interval_external_cone_is_certified(self):
        certificate = narrowness_cone_certificate(
            tiny_interval_system(), ip.SUBDIFF1_EXTERNAL
        )
        self.assertTrue(certificate.is_cone_certified)
        self.assertLess(certificate.neumann_factor, 1.0)
        self.assertGreater(certificate.margin, 0.0)

    def test_tiny_interval_internal_cone_is_certified(self):
        certificate = narrowness_cone_certificate(
            tiny_interval_system(), ip.SUBDIFF2_INTERNAL
        )
        self.assertTrue(certificate.is_cone_certified)

    def test_narrow_interval_external_margin_is_negative(self):
        certificate = narrowness_cone_certificate(
            narrow_interval_system(), ip.SUBDIFF1_EXTERNAL
        )
        self.assertLess(certificate.neumann_factor, 1.0)
        self.assertLess(certificate.margin, 0.0)
        self.assertFalse(certificate.is_cone_certified)

    def test_narrow_interval_internal_margin_is_negative(self):
        certificate = narrowness_cone_certificate(
            narrow_interval_system(), ip.SUBDIFF2_INTERNAL
        )
        self.assertLess(certificate.neumann_factor, 1.0)
        self.assertLess(certificate.margin, 0.0)
        self.assertFalse(certificate.is_cone_certified)

    def test_wide_interval_external_is_uncertified(self):
        certificate = narrowness_cone_certificate(
            wide_interval_system(), ip.SUBDIFF1_EXTERNAL
        )
        self.assertGreaterEqual(certificate.neumann_factor, 1.0)
        self.assertFalse(certificate.is_cone_certified)

    def test_wide_interval_internal_is_uncertified(self):
        certificate = narrowness_cone_certificate(
            wide_interval_system(), ip.SUBDIFF2_INTERNAL
        )
        self.assertGreaterEqual(certificate.neumann_factor, 1.0)
        self.assertFalse(certificate.is_cone_certified)

    def test_mixed_rows_are_rejected_before_matrix_inversion(self):
        certificate = narrowness_cone_certificate(mixed_improper_system())
        self.assertFalse(certificate.row_homogeneous)
        self.assertIsNone(certificate.dual_witness)
        self.assertFalse(certificate.is_cone_certified)

    def test_singular_external_midpoint_is_uncertified(self):
        certificate = narrowness_cone_certificate(
            singular_external_point_system(), ip.SUBDIFF1_EXTERNAL
        )
        self.assertFalse(certificate.center_nonsingular)
        self.assertIsNone(certificate.dual_witness)
        self.assertFalse(certificate.is_cone_certified)

    def test_internal_cone_of_singular_external_system_is_certified(self):
        certificate = narrowness_cone_certificate(
            singular_external_point_system(), ip.SUBDIFF2_INTERNAL
        )
        self.assertTrue(certificate.is_cone_certified)


class UniformWitnessTests(unittest.TestCase):
    def test_point_witness_is_strictly_positive_on_all_generators(self):
        matrix = positive_point_system()
        certificate = narrowness_cone_certificate(
            matrix, ip.SUBDIFF1_EXTERNAL
        )
        lower, upper = endpoints(ip.induced_external_matrix(matrix))
        center = 0.5 * (lower + upper)
        signs = coordinate_signs(matrix)
        products = certificate.dual_witness @ np.linalg.inv(center)
        np.testing.assert_allclose(products * signs, np.ones(4), atol=1e-14)

    def test_uniform_witness_survives_sampled_interior_matrices(self):
        matrix = tiny_interval_system()
        certificate = narrowness_cone_certificate(
            matrix, ip.SUBDIFF1_EXTERNAL
        )
        lower, upper = endpoints(ip.induced_external_matrix(matrix))
        signs = coordinate_signs(matrix)
        generator_signs = signs.reshape(4, 1)
        generator = generator_signs * np.eye(4)
        rng = np.random.default_rng(17)
        for _ in range(20):
            sample = lower + rng.random(lower.shape) * (upper - lower)
            products = certificate.dual_witness @ np.linalg.solve(sample, generator)
            self.assertTrue(np.all(products > 0.0))

    def test_certified_margin_lower_bounds_sampled_generators(self):
        matrix = tiny_interval_system()
        certificate = narrowness_cone_certificate(
            matrix, ip.SUBDIFF1_EXTERNAL
        )
        lower, upper = endpoints(ip.induced_external_matrix(matrix))
        signs = coordinate_signs(matrix)
        generator = signs.reshape(4, 1) * np.eye(4)
        sample = 0.5 * (lower + upper)
        products = certificate.dual_witness @ np.linalg.solve(sample, generator)
        self.assertGreaterEqual(float(products.min()), certificate.margin - 1e-12)


class ApplicabilityNarrownessTests(unittest.TestCase):
    def setUp(self):
        self.rhs = ip.Interval([1, 2], [1, 2])

    def test_applicability_exposes_both_narrowness_certificates(self):
        applicability = ip.subdiff_applicability(positive_point_system(), self.rhs)
        self.assertIsInstance(applicability.narrowness, ip.NarrownessConeCertificate)
        self.assertIsInstance(
            applicability.induced_external_narrowness, ip.NarrownessConeCertificate
        )

    def test_selected_narrowness_follows_the_equation(self):
        matrix = positive_point_system()
        internal = ip.subdiff_applicability(matrix, self.rhs)
        external = ip.subdiff_applicability(
            matrix, self.rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertTrue(internal.narrowness.is_cone_certified)
        self.assertTrue(external.induced_external_narrowness.is_cone_certified)
        self.assertEqual(internal.equation_narrowness, internal.narrowness)
        self.assertEqual(
            external.equation_narrowness, external.induced_external_narrowness
        )

    def test_point_external_convergence_is_certified(self):
        applicability = ip.subdiff_applicability(
            positive_point_system(), self.rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertTrue(applicability.narrowness_cone_certified)
        self.assertTrue(applicability.is_convergence_certified)

    def test_narrow_interval_external_convergence_is_not_certified(self):
        applicability = ip.subdiff_applicability(
            narrow_interval_system(),
            ip.Interval([0.9, 1.9], [1.1, 2.1]),
            equation=ip.SUBDIFF1_EXTERNAL,
        )
        self.assertFalse(applicability.narrowness_cone_certified)
        self.assertFalse(applicability.is_convergence_certified)

    def test_mixed_system_convergence_is_not_certified(self):
        applicability = ip.subdiff_applicability(
            mixed_improper_system(), ip.Interval([0.9, 0.9], [1.1, 1.1])
        )
        self.assertFalse(applicability.narrowness_cone_certified)
        self.assertFalse(applicability.is_convergence_certified)

    def test_singular_external_matrix_has_equation_specific_narrowness(self):
        matrix = singular_external_point_system()
        applicability = ip.subdiff_applicability(matrix, self.rhs)
        self.assertTrue(applicability.narrowness.is_cone_certified)
        self.assertFalse(applicability.induced_external_narrowness.is_cone_certified)
        self.assertTrue(applicability.is_convergence_certified)
        external = narrowness_cone_certificate(matrix, ip.SUBDIFF1_EXTERNAL)
        self.assertFalse(external.is_cone_certified)

    def test_solver_result_carries_the_narrowness_certificate(self):
        result = ip.certified_subdiff_newton(
            positive_point_system(), self.rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertTrue(result.applicability.equation_narrowness.is_cone_certified)
        self.assertTrue(result.applicability.is_convergence_certified)

    def test_replacing_narrowness_with_uncertified_drops_convergence(self):
        applicability = ip.subdiff_applicability(
            positive_point_system(), self.rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        uncertified = replace(
            applicability.narrowness,
            row_homogeneous=False,
            dual_witness=None,
            margin=-np.inf,
        )
        modified = replace(
            applicability,
            narrowness=uncertified,
            induced_external_narrowness=uncertified,
        )
        self.assertFalse(modified.narrowness_cone_certified)
        self.assertFalse(modified.is_convergence_certified)


if __name__ == '__main__':
    unittest.main()
