"""Characterization tests for certified subdifferential Newton (§12)."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip
from intvalpy.linear.subdiff_certificates import interval_bounds


def example_12_6_1():
    """Interval system (5.12) from Shary §12.6 (proper matrix)."""
    matrix = ip.asinterval([
        [ip.Interval(2, 4, sortQ=False), ip.Interval(-2, 1, sortQ=False)],
        [ip.Interval(-1, 2, sortQ=False), ip.Interval(2, 4, sortQ=False)],
    ])
    rhs = ip.asinterval([
        ip.Interval(-2, 2, sortQ=False),
        ip.Interval(-2, 2, sortQ=False),
    ])
    return matrix, rhs


def dualized_12_6_1():
    """The dualized version of (5.12), also from Shary §12.6."""
    matrix = ip.asinterval([
        [ip.Interval(4, 2, sortQ=False), ip.Interval(1, -2, sortQ=False)],
        [ip.Interval(2, -1, sortQ=False), ip.Interval(4, 2, sortQ=False)],
    ])
    rhs = ip.asinterval([
        ip.Interval(-2, 2, sortQ=False),
        ip.Interval(-2, 2, sortQ=False),
    ])
    return matrix, rhs


def divergent_12_6_2():
    """The oscillating/diverging system from Shary example 12.6.2."""
    matrix = ip.asinterval([
        [ip.Interval(3, 4, sortQ=False), ip.Interval(5, 6, sortQ=False)],
        [ip.Interval(-1, 1, sortQ=False), ip.Interval(-3, 1, sortQ=False)],
    ])
    rhs = ip.asinterval([
        ip.Interval(-3, 4, sortQ=False),
        ip.Interval(-1, 2, sortQ=False),
    ])
    return matrix, rhs


def point_system():
    matrix = ip.asinterval([
        [ip.Interval(4, 4), ip.Interval(1, 1)],
        [ip.Interval(1, 1), ip.Interval(3, 3)],
    ])
    rhs = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
    return matrix, rhs


def mixed_row_system():
    return ip.asinterval([
        [ip.Interval(2, 4, sortQ=False), ip.Interval(1, -1, sortQ=False)],
        [ip.Interval(-1, 2, sortQ=False), ip.Interval(2, 4, sortQ=False)],
    ])


def endpoint_pairs(box):
    return [(float(component.a), float(component.b)) for component in box]


class RowHomogeneityTests(unittest.TestCase):
    def test_proper_matrix_rows_are_proper(self):
        matrix, _ = example_12_6_1()
        certificate = ip.row_homogeneity_certificate(matrix)
        self.assertEqual(certificate.proper_rows, (0, 1))
        self.assertEqual(certificate.improper_rows, ())
        self.assertTrue(certificate.is_row_homogeneous)
        self.assertFalse(certificate.is_point_matrix)

    def test_dualized_matrix_rows_are_improper(self):
        matrix, _ = dualized_12_6_1()
        certificate = ip.row_homogeneity_certificate(matrix)
        self.assertEqual(certificate.proper_rows, ())
        self.assertEqual(certificate.improper_rows, (0, 1))
        self.assertTrue(certificate.is_row_homogeneous)

    def test_mixed_row_is_rejected_by_condition_12_35(self):
        certificate = ip.row_homogeneity_certificate(mixed_row_system())
        self.assertEqual(certificate.mixed_rows, (0,))
        self.assertFalse(certificate.is_row_homogeneous)

    def test_point_matrix_is_proper_and_point(self):
        matrix, _ = point_system()
        certificate = ip.row_homogeneity_certificate(matrix)
        self.assertTrue(certificate.is_point_matrix)
        self.assertTrue(certificate.is_row_homogeneous)

    def test_classification_uses_projected_order_of_bounds(self):
        matrix = ip.asinterval([[ip.Interval(2, 1, sortQ=False)]])
        certificate = ip.row_homogeneity_certificate(matrix)
        self.assertEqual(certificate.improper_rows, (0,))
        self.assertEqual(float(matrix.pro[0, 0].a), 1.0)


class InducedMatrixTests(unittest.TestCase):
    def test_induced_matrix_has_dimension_two_n(self):
        matrix, _ = example_12_6_1()
        induced = ip.induced_subdiff_matrix(matrix)
        self.assertEqual(induced.shape, (4, 4))

    def test_point_induced_matrix_is_the_super_matrix(self):
        matrix, _ = point_system()
        induced = ip.induced_subdiff_matrix(matrix)
        expected = np.block([
            [np.array([[4.0, 1.0], [1.0, 3.0]]), np.zeros((2, 2))],
            [np.zeros((2, 2)), np.array([[4.0, 1.0], [1.0, 3.0]])],
        ])
        np.testing.assert_allclose(interval_bounds(induced)[..., 0], expected)

    def test_positive_and_negative_parts_of_projection(self):
        matrix, _ = example_12_6_1()
        induced_bounds = interval_bounds(ip.induced_subdiff_matrix(matrix))
        expected_lower = np.array([
            [2.0, 0.0, 0.0, 0.0],
            [0.0, 2.0, 0.0, 0.0],
            [0.0, 0.0, 2.0, 0.0],
            [0.0, 0.0, 0.0, 2.0],
        ])
        expected_upper = np.array([
            [4.0, 1.0, 0.0, 2.0],
            [2.0, 4.0, 1.0, 0.0],
            [0.0, 2.0, 4.0, 1.0],
            [1.0, 0.0, 2.0, 4.0],
        ])
        np.testing.assert_allclose(induced_bounds[..., 0], expected_lower)
        np.testing.assert_allclose(induced_bounds[..., 1], expected_upper)

    def test_vertex_nonsingularity_certificate_for_point_matrix(self):
        matrix, _ = point_system()
        certificate = ip.induced_nonsingularity_certificate(
            ip.induced_subdiff_matrix(matrix)
        )
        self.assertTrue(certificate.is_certified)
        self.assertEqual(certificate.vertex_count, 1)
        self.assertGreater(certificate.min_abs_determinant, 0.0)

    def test_vertex_nonsingularity_fails_when_a_vertex_is_singular(self):
        matrix, _ = example_12_6_1()
        certificate = ip.induced_nonsingularity_certificate(
            ip.induced_subdiff_matrix(matrix)
        )
        self.assertFalse(certificate.is_certified)
        self.assertEqual(certificate.min_abs_determinant, 0.0)

    def test_vertex_enumeration_cap_reports_uncertified(self):
        matrix, _ = example_12_6_1()
        certificate = ip.induced_nonsingularity_certificate(
            ip.induced_subdiff_matrix(matrix), max_vertices=1
        )
        self.assertEqual(certificate.checked_vertices, 0)
        self.assertFalse(certificate.is_certified)

    def test_regularity_certificate_is_reported_for_point_matrix(self):
        matrix, _ = point_system()
        applicability = ip.subdiff_applicability(matrix, ip.Interval([1, 2], [1, 2]))
        self.assertTrue(applicability.induced_regularity.is_regular)
        self.assertTrue(applicability.is_convergence_certified)

    def test_theorem_convergence_is_not_claimed_for_wide_matrix(self):
        matrix, rhs = example_12_6_1()
        applicability = ip.subdiff_applicability(matrix, rhs)
        self.assertFalse(applicability.induced_nonsingularity.is_certified)
        self.assertFalse(applicability.narrowness_cone_certified)
        self.assertFalse(applicability.is_convergence_certified)


class FormalCertificateTests(unittest.TestCase):
    def test_diagonal_dominance_is_certified_for_point_matrix(self):
        matrix, _ = point_system()
        certificate = ip.formal_existence_certificate(matrix)
        np.testing.assert_allclose(certificate.diagonal_margins, [4.0, 3.0])
        np.testing.assert_allclose(certificate.off_diagonal_sums, [1.0, 1.0])
        self.assertTrue(certificate.is_existence_certified)

    def test_diagonal_dominance_is_not_certified_for_example_12_6_1(self):
        matrix, _ = example_12_6_1()
        certificate = ip.formal_existence_certificate(matrix)
        self.assertTrue(certificate.diagonal_excludes_zero)
        self.assertLessEqual(
            float(np.max(certificate.diagonal_margins)),
            float(np.min(certificate.off_diagonal_sums)),
        )
        self.assertFalse(certificate.is_existence_certified)

    def test_proper_projection_is_used_for_dominance(self):
        matrix = ip.asinterval([
            [ip.Interval(2, 1, sortQ=False), ip.Interval(0.1, 0.1)],
            [ip.Interval(-0.1, 0.1), ip.Interval(3, 2, sortQ=False)],
        ])
        certificate = ip.formal_existence_certificate(matrix)
        self.assertAlmostEqual(float(certificate.diagonal_margins[0]), 1.0)
        self.assertTrue(certificate.is_existence_certified)

    def test_midpoint_initial_matches_example_12_6_1(self):
        matrix, rhs = example_12_6_1()
        initial = ip.subdiff_midpoint_initial(matrix, rhs)
        np.testing.assert_allclose(initial, [-0.8, 0.8, -0.8, 0.8])

    def test_midpoint_initial_is_exact_for_point_system(self):
        matrix, rhs = point_system()
        initial = ip.subdiff_midpoint_initial(matrix, rhs)
        np.testing.assert_allclose(
            initial, [2 / 11, 3 / 11, 4 / 11, 6 / 11]
        )

    def test_formal_residual_of_book_solution_is_zero(self):
        matrix, rhs = example_12_6_1()
        candidate = ip.asinterval([
            ip.Interval(-1 / 3, 1 / 3, sortQ=False),
            ip.Interval(-1 / 3, 1 / 3, sortQ=False),
        ])
        certificate = ip.formal_residual_certificate(matrix, rhs, candidate)
        self.assertTrue(certificate.is_zero)
        self.assertLessEqual(certificate.max_abs, 1e-12)

    def test_formal_residual_of_zero_candidate_is_nonzero(self):
        matrix, rhs = point_system()
        candidate = ip.asinterval([ip.Interval(0, 0), ip.Interval(0, 0)])
        certificate = ip.formal_residual_certificate(matrix, rhs, candidate)
        self.assertFalse(certificate.is_zero)
        self.assertGreater(certificate.max_abs, 1.0)

    def test_midpoint_initial_dimension_mismatch_is_rejected(self):
        matrix, _ = point_system()
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            ip.subdiff_midpoint_initial(
                matrix, ip.Interval([1, 2, 3], [1, 2, 3])
            )

    def test_negative_residual_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            ip.formal_residual_certificate(
                ip.Interval(1, 1), ip.Interval(1, 1), ip.Interval(1, 1), -1.0
            )


class CertifiedSubdiffNewtonTests(unittest.TestCase):
    def test_example_12_6_1_reaches_the_book_solution(self):
        matrix, rhs = example_12_6_1()
        result = ip.certified_subdiff_newton(matrix, rhs)
        self.assertEqual(result.status, ip.EXACT_CONVERGENCE)
        self.assertTrue(result.is_certified)
        self.assertTrue(result.residual.is_zero)
        for actual, expected in zip(endpoint_pairs(result.solution),
                                   [(-1 / 3, 1 / 3), (-1 / 3, 1 / 3)]):
            self.assertAlmostEqual(actual[0], expected[0], places=10)
            self.assertAlmostEqual(actual[1], expected[1], places=10)

    def test_example_12_6_1_matches_legacy_subdiff(self):
        matrix, rhs = example_12_6_1()
        certified = ip.certified_subdiff_newton(matrix, rhs)
        legacy = ip.Subdiff(matrix, rhs, tol=1e-12, maxiter=500, tau=1)
        for actual, expected in zip(endpoint_pairs(certified.solution), endpoint_pairs(legacy)):
            self.assertAlmostEqual(actual[0], expected[0], places=10)
            self.assertAlmostEqual(actual[1], expected[1], places=10)

    def test_dualized_example_reaches_the_book_solution(self):
        matrix, rhs = dualized_12_6_1()
        result = ip.certified_subdiff_newton(matrix, rhs)
        self.assertTrue(result.is_certified)
        for pair in endpoint_pairs(result.solution):
            self.assertAlmostEqual(pair[0], -1.0, places=10)
            self.assertAlmostEqual(pair[1], 1.0, places=10)

    def test_divergent_example_is_reported_as_singular(self):
        matrix, rhs = divergent_12_6_2()
        result = ip.certified_subdiff_newton(matrix, rhs, maxiter=100)
        self.assertEqual(result.status, ip.SINGULAR_SUBGRADIENT)
        self.assertFalse(result.is_formal_solution)
        self.assertFalse(result.is_certified)

    def test_point_system_has_exact_certificate_and_uniqueness(self):
        matrix, rhs = point_system()
        result = ip.certified_subdiff_newton(matrix, rhs)
        self.assertTrue(result.is_certified)
        self.assertTrue(result.is_uniqueness_certified)
        self.assertEqual(result.status, ip.EXACT_CONVERGENCE)
        self.assertAlmostEqual(float(result.solution[0].a), 1 / 11, places=12)

    def test_relaxed_iteration_from_far_initial_stops_on_step(self):
        matrix, rhs = point_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, tau=0.5, initial=np.zeros(4),
            tolerance=1e-16, maxiter=1000,
        )
        self.assertEqual(result.status, ip.TOLERANCE_CONVERGENCE)
        self.assertGreater(result.iterations, 1)
        self.assertFalse(result.is_certified)

    def test_iteration_limit_is_reported(self):
        matrix, rhs = point_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, tau=0.5, initial=np.zeros(4),
            tolerance=1e-18, maxiter=2,
        )
        self.assertEqual(result.status, ip.ITERATION_LIMIT)
        self.assertEqual(result.iterations, 2)
        self.assertFalse(result.is_certified)

    def test_row_homogeneity_is_preserved_in_applicability(self):
        matrix, _ = dualized_12_6_1()
        rhs = ip.Interval([-2, -2], [2, 2])
        result = ip.certified_subdiff_newton(matrix, rhs)
        self.assertEqual(result.applicability.row_homogeneity.improper_rows, (0, 1))

    def test_mixed_row_is_structurally_uncertified(self):
        matrix = mixed_row_system()
        rhs = ip.Interval([1, 1], [2, 2])
        result = ip.certified_subdiff_newton(matrix, rhs, maxiter=50)
        self.assertFalse(result.applicability.row_homogeneity.is_row_homogeneous)
        self.assertFalse(result.applicability.is_convergence_certified)

    def test_invalid_tau_is_rejected(self):
        matrix, rhs = point_system()
        with self.assertRaisesRegex(ValueError, 'tau'):
            ip.certified_subdiff_newton(matrix, rhs, tau=0.0)
        with self.assertRaisesRegex(ValueError, 'tau'):
            ip.certified_subdiff_newton(matrix, rhs, tau=1.1)

    def test_invalid_iteration_budget_is_rejected(self):
        matrix, rhs = point_system()
        with self.assertRaisesRegex(ValueError, 'maxiter'):
            ip.certified_subdiff_newton(matrix, rhs, maxiter=0)

    def test_custom_initial_vector_dimension_is_checked(self):
        matrix, rhs = point_system()
        with self.assertRaisesRegex(ValueError, '2n coordinates'):
            ip.certified_subdiff_newton(matrix, rhs, initial=np.zeros(3))

    def test_dataclass_rejects_unknown_status(self):
        result = ip.certified_subdiff_newton(*point_system())
        with self.assertRaisesRegex(ValueError, 'unknown SubDiff status'):
            replace(result, status='unknown')

    def test_dataclass_rejects_negative_iterations(self):
        result = ip.certified_subdiff_newton(*point_system())
        with self.assertRaisesRegex(ValueError, 'iteration count'):
            replace(result, iterations=-1)

    def test_dataclass_rejects_certification_without_solved_status(self):
        result = ip.certified_subdiff_newton(*point_system())
        with self.assertRaisesRegex(ValueError, 'solved stopping status'):
            replace(result, status=ip.ITERATION_LIMIT)

    def test_dataclass_rejects_formal_solution_without_residual(self):
        result = ip.certified_subdiff_newton(*point_system())
        with self.assertRaisesRegex(ValueError, 'residual certificate'):
            replace(result, residual=None)

    def test_certificate_dataclass_rejects_negative_bound(self):
        with self.assertRaisesRegex(ValueError, 'residual bound'):
            ip.FormalResidualCertificate(None, -1.0, 1e-12)


class PublicApiTests(unittest.TestCase):
    def test_new_api_is_exported(self):
        for exported in (
            ip.EXACT_CONVERGENCE,
            ip.TOLERANCE_CONVERGENCE,
            ip.OSCILLATING_ITERATION,
            ip.SINGULAR_SUBGRADIENT,
            ip.ITERATION_LIMIT,
            ip.SUBDIFF_CONVERGENCE_STATUSES,
            ip.RowHomogeneityCertificate,
            ip.InducedNonsingularityCertificate,
            ip.FormalExistenceCertificate,
            ip.FormalResidualCertificate,
            ip.SubdiffApplicability,
            ip.SubdiffNewtonResult,
            ip.row_homogeneity_certificate,
            ip.induced_subdiff_matrix,
            ip.induced_nonsingularity_certificate,
            ip.formal_existence_certificate,
            ip.subdiff_midpoint_initial,
            ip.formal_residual_certificate,
            ip.subdiff_applicability,
            ip.certified_subdiff_newton,
        ):
            self.assertIsNotNone(exported)


if __name__ == '__main__':
    unittest.main()
