"""Characterization tests for certified linear Krawczyk iterations (§7.6)."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip
from intvalpy.linear.preconditioning import vertex_solutions


def example_7_5_1():
    matrix = ip.asinterval(
        [
            [ip.Interval(2, 4), ip.Interval(-2, 1)],
            [ip.Interval(-1, 2), ip.Interval(2, 4)],
        ]
    )
    right_hand_side = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
    return matrix, right_hand_side


def point_system():
    matrix = ip.asinterval(
        [
            [ip.Interval(4, 4), ip.Interval(1, 1)],
            [ip.Interval(1, 1), ip.Interval(3, 3)],
        ]
    )
    right_hand_side = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
    return matrix, right_hand_side


def endpoint_pairs(box):
    return [
        (float(box[index].a), float(box[index].b))
        for index in range(len(box))
    ]


def point_inside(box, point, tolerance=1e-12):
    return all(
        float(box[index].a) - tolerance <= point[index] <= float(box[index].b) + tolerance
        for index in range(len(box))
    )


class KrawczykApplicabilityTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()

    def test_eta_is_infinity_norm_of_condition_matrix(self):
        applicability = ip.krawczyk_applicability(self.matrix, self.rhs)
        expected = float(np.max(np.sum(applicability.condition_matrix, axis=1)))
        self.assertAlmostEqual(applicability.eta, expected)
        self.assertEqual(applicability.norm, ip.INFINITY_NORM)

    def test_theta_follows_proposition_5_8_1(self):
        applicability = ip.krawczyk_applicability(self.matrix, self.rhs)
        rhs_norm = float(np.max(np.abs(np.array([
            [float(component.a), float(component.b)]
            for component in applicability.preconditioned_rhs
        ]))))
        self.assertAlmostEqual(applicability.theta, rhs_norm / (1.0 - applicability.eta))
        self.assertAlmostEqual(applicability.theta, 14.0, places=9)

    def test_initial_box_is_symmetric_and_finite(self):
        applicability = ip.krawczyk_applicability(self.matrix, self.rhs)
        self.assertTrue(applicability.is_applicable)
        for pair in endpoint_pairs(applicability.initial_box):
            self.assertAlmostEqual(pair[0], -applicability.theta)
            self.assertAlmostEqual(pair[1], applicability.theta)

    def test_default_preconditioner_is_inverse_midpoint(self):
        applicability = ip.krawczyk_applicability(self.matrix, self.rhs)
        np.testing.assert_allclose(
            applicability.preconditioner, np.linalg.inv(self.matrix.mid)
        )

    def test_custom_preconditioner_changes_the_norm_bound(self):
        custom = np.eye(2)
        applicability = ip.krawczyk_applicability(
            self.matrix, self.rhs, preconditioner=custom
        )
        np.testing.assert_array_equal(applicability.preconditioner, custom)
        self.assertGreater(applicability.eta, 1.0)

    def test_inapplicable_system_has_no_initial_box(self):
        applicability = ip.krawczyk_applicability(
            self.matrix, self.rhs, preconditioner=np.eye(2)
        )
        self.assertFalse(applicability.is_applicable)
        self.assertIsNone(applicability.initial_box)
        self.assertTrue(np.isinf(applicability.theta))

    def test_point_system_has_zero_norm_bound(self):
        matrix, rhs = point_system()
        applicability = ip.krawczyk_applicability(matrix, rhs)
        self.assertAlmostEqual(applicability.eta, 0.0)

    def test_dataclass_rejects_unknown_norm(self):
        applicability = ip.krawczyk_applicability(self.matrix, self.rhs)
        with self.assertRaisesRegex(ValueError, 'unknown Krawczyk norm'):
            replace(applicability, norm='spectral')

    def test_dataclass_rejects_applicable_bound_above_one(self):
        applicability = ip.krawczyk_applicability(self.matrix, self.rhs)
        with self.assertRaisesRegex(ValueError, 'below one'):
            replace(applicability, eta=1.5)

    def test_dataclass_rejects_negative_radius(self):
        applicability = ip.krawczyk_applicability(self.matrix, self.rhs)
        with self.assertRaisesRegex(ValueError, 'cannot be negative'):
            replace(applicability, theta=-1.0)

    def test_negative_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            ip.krawczyk_applicability(self.matrix, self.rhs, tolerance=-1.0)


class CertifiedLinearKrawczykTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()
        self.result = ip.certified_linear_krawczyk(self.matrix, self.rhs)

    def test_result_reports_applicability_and_iterations(self):
        self.assertTrue(self.result.applicability.is_applicable)
        self.assertGreater(self.result.iterations, 0)
        self.assertTrue(self.result.is_converged)

    def test_iterations_intersect_with_the_previous_box(self):
        applicability = self.result.applicability
        operator = ip.asinterval(np.eye(2)) - applicability.preconditioned_matrix
        current = applicability.initial_box.copy()
        for _ in range(self.result.iterations):
            candidate = ip.intersection(
                applicability.preconditioned_rhs + operator @ current, current
            )
            current = candidate
        for expected, actual in zip(endpoint_pairs(current), endpoint_pairs(self.result.enclosure)):
            self.assertAlmostEqual(expected[0], actual[0], places=9)
            self.assertAlmostEqual(expected[1], actual[1], places=9)

    def test_initial_box_covers_all_vertices(self):
        self.assertEqual(self.result.initial_failures, 0)

    def test_final_box_covers_all_vertices_and_lies_in_initial_box(self):
        points = vertex_solutions(
            self.result.applicability.preconditioned_matrix,
            self.result.applicability.preconditioned_rhs,
        )
        self.assertEqual(self.result.witness_count, len(points))
        self.assertEqual(self.result.witness_failures, 0)
        self.assertTrue(all(point_inside(self.result.enclosure, point) for point in points))
        self.assertTrue(ip.enclosure_is_not_worse(
            self.result.applicability.initial_box, self.result.enclosure
        ))

    def test_quality_bound_matches_theorem_7_6_2(self):
        eta = self.result.applicability.eta
        self.assertAlmostEqual(self.result.quality_bound, (1.0 + eta) / (1.0 - eta))

    def test_radius_bounds_are_ordered_and_certified(self):
        self.assertGreater(self.result.hull_radius, 0.0)
        self.assertGreaterEqual(self.result.limit_radius, self.result.hull_radius - 1e-12)
        self.assertLessEqual(
            self.result.limit_radius,
            self.result.quality_bound * self.result.hull_radius + 1e-12,
        )
        self.assertTrue(self.result.is_quality_certified)
        self.assertTrue(self.result.is_certified)

    def test_point_system_stops_quickly_with_unit_quality_bound(self):
        matrix, rhs = point_system()
        result = ip.certified_linear_krawczyk(matrix, rhs)
        self.assertLessEqual(result.iterations, 2)
        self.assertAlmostEqual(result.quality_bound, 1.0)
        self.assertAlmostEqual(float(result.enclosure[0].a), 1 / 11, places=12)
        self.assertAlmostEqual(float(result.enclosure[1].b), 7 / 11, places=12)

    def test_maxiter_can_stop_before_convergence(self):
        result = ip.certified_linear_krawczyk(
            self.matrix, self.rhs, maxiter=5
        )
        self.assertFalse(result.is_converged)
        self.assertEqual(result.iterations, 5)
        self.assertFalse(result.is_quality_certified)
        self.assertFalse(result.is_certified)
        self.assertEqual(result.witness_failures, 0)

    def test_witness_checks_can_be_disabled(self):
        result = ip.certified_linear_krawczyk(
            self.matrix, self.rhs, check_witnesses=False
        )
        self.assertEqual(result.witness_count, 0)
        self.assertEqual(result.witness_failures, 0)
        self.assertTrue(result.is_certified)

    def test_inapplicable_iteration_returns_flags_without_an_enclosure(self):
        result = ip.certified_linear_krawczyk(
            self.matrix, self.rhs, preconditioner=np.eye(2)
        )
        self.assertIsNone(result.enclosure)
        self.assertEqual(result.iterations, 0)
        self.assertFalse(result.is_converged)
        self.assertFalse(result.is_certified)

    def test_nonpositive_maxiter_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'maxiter'):
            ip.certified_linear_krawczyk(self.matrix, self.rhs, maxiter=0)

    def test_dataclass_rejects_negative_iterations(self):
        with self.assertRaisesRegex(ValueError, 'iteration count'):
            replace(self.result, iterations=-1)

    def test_dataclass_rejects_inconsistent_witness_counts(self):
        with self.assertRaisesRegex(ValueError, 'cannot exceed'):
            replace(self.result, witness_count=2, witness_failures=3)

    def test_dataclass_rejects_certification_without_inclusion(self):
        with self.assertRaisesRegex(ValueError, 'inclusion and quality'):
            replace(self.result, is_inclusion_certified=False)


class HBRKravchikComparisonTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()
        self.comparison = ip.hbr_not_worse_than_krawczyk(self.matrix, self.rhs)

    def test_hbr_is_not_worse_than_krawczyk(self):
        self.assertTrue(self.comparison.is_not_worse)
        self.assertTrue(self.comparison.certificate.is_subset)
        self.assertEqual(self.comparison.certificate.witness_failures, 0)

    def test_hbr_width_does_not_exceed_krawczyk_width(self):
        self.assertLess(
            self.comparison.hbr_width, self.comparison.krawczyk_width
        )

    def test_comparison_is_certified(self):
        self.assertTrue(self.comparison.is_certified)

    def test_explicit_results_are_reused(self):
        hbr = ip.certified_hbr(self.matrix, self.rhs)
        krawczyk = ip.certified_linear_krawczyk(self.matrix, self.rhs)
        comparison = ip.hbr_not_worse_than_krawczyk(
            self.matrix, self.rhs, hbr_result=hbr, krawczyk_result=krawczyk
        )
        self.assertTrue(comparison.is_not_worse)
        self.assertEqual(
            comparison.hbr_width, ip.total_width(hbr.enclosure)
        )

    def test_point_system_gives_equal_widths(self):
        matrix, rhs = point_system()
        comparison = ip.hbr_not_worse_than_krawczyk(matrix, rhs)
        self.assertTrue(comparison.is_not_worse)
        self.assertAlmostEqual(comparison.hbr_width, comparison.krawczyk_width)

    def test_inapplicable_krawczyk_stops_comparison(self):
        hbr = ip.certified_hbr(self.matrix, self.rhs)
        krawczyk = ip.certified_linear_krawczyk(
            self.matrix, self.rhs, preconditioner=np.eye(2)
        )
        with self.assertRaisesRegex(ValueError, 'both methods'):
            ip.hbr_not_worse_than_krawczyk(
                self.matrix, self.rhs, hbr_result=hbr, krawczyk_result=krawczyk
            )

    def test_inapplicable_hbr_stops_comparison(self):
        radius = np.array([
            [0.0, 3.58180218, 1.95040740],
            [3.02233133, 0.0, 1.51256943],
            [0.16779173, 0.33654951, 0.0],
        ])
        matrix = ip.Interval(np.eye(3) - radius, np.eye(3) + radius, sortQ=False)
        rhs = ip.Interval(np.ones(3), 2 * np.ones(3))
        hbr = ip.certified_hbr(matrix, rhs, preconditioner=np.eye(3))
        krawczyk = ip.certified_linear_krawczyk(matrix, rhs, preconditioner=np.eye(3))
        with self.assertRaisesRegex(ValueError, 'both methods'):
            ip.hbr_not_worse_than_krawczyk(
                matrix, rhs, hbr_result=hbr, krawczyk_result=krawczyk
            )

    def test_dataclass_rejects_not_worse_without_certificate(self):
        with self.assertRaisesRegex(ValueError, 'must match its certificate'):
            ip.HBRKravchikComparison(
                ip.NotWorseCertificate(False, 0, 0, False, 1e-12), 1.0, 2.0, True, False
            )

    def test_dataclass_rejects_certification_without_not_worse(self):
        with self.assertRaisesRegex(ValueError, 'requires the not-worse'):
            ip.HBRKravchikComparison(
                ip.NotWorseCertificate(True, 0, 0, True, 1e-12), 1.0, 2.0, False, True
            )


class PublicApiTests(unittest.TestCase):
    def test_new_api_is_exported(self):
        for exported in (
            ip.INFINITY_NORM,
            ip.KRAWCZYK_NORMS,
            ip.KrawczykApplicability,
            ip.KrawczykLinearResult,
            ip.HBRKravchikComparison,
            ip.krawczyk_applicability,
            ip.certified_linear_krawczyk,
            ip.hbr_not_worse_than_krawczyk,
        ):
            self.assertIsNotNone(exported)


if __name__ == '__main__':
    unittest.main()
