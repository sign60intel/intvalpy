"""Characterization tests for the SubDiff1 external equation (Shary §12.5)."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip
from intvalpy.linear.subdiff_certificates import _subgradient_matrix, interval_bounds


def positive_point_system():
    """A point system for ``x = Cx + d`` with a nonnegative matrix."""
    matrix = ip.asinterval([
        [ip.Interval(0.1, 0.1), ip.Interval(0.02, 0.02)],
        [ip.Interval(0.03, 0.03), ip.Interval(0.2, 0.2)],
    ])
    rhs = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
    return matrix, rhs


def signed_point_system():
    """A point system with negative coefficients, exercising sign blocks."""
    matrix = ip.asinterval([
        [ip.Interval(0.0, 0.0), ip.Interval(-0.2, -0.2)],
        [ip.Interval(0.1, 0.1), ip.Interval(0.0, 0.0)],
    ])
    rhs = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
    return matrix, rhs


def narrow_interval_system():
    """A row-homogeneous interval system with negative and positive entries."""
    matrix = ip.asinterval([
        [ip.Interval(-0.3, -0.2, sortQ=False), ip.Interval(0.1, 0.2, sortQ=False)],
        [ip.Interval(0.1, 0.2, sortQ=False), ip.Interval(-0.4, -0.3, sortQ=False)],
    ])
    rhs = ip.Interval([0.9, 1.9], [1.1, 2.1])
    return matrix, rhs


def mixed_improper_system():
    """A system mixing proper and improper entries; no theorem is claimed."""
    matrix = ip.asinterval([
        [ip.Interval(0.2, -0.1, sortQ=False), ip.Interval(-0.05, 0.05)],
        [ip.Interval(0.05, -0.05), ip.Interval(0.3, -0.2, sortQ=False)],
    ])
    rhs = ip.Interval([0.9, 0.9], [1.1, 1.1])
    return matrix, rhs


def singular_external_point_system():
    """A matrix whose midpoint external equation has no unique linear solve."""
    matrix = ip.asinterval([
        [ip.Interval(1, 1), ip.Interval(0.1, 0.1)],
        [ip.Interval(0, 0), ip.Interval(0.5, 0.5)],
    ])
    rhs = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
    return matrix, rhs


def endpoint_pairs(box):
    return [(float(component.a), float(component.b)) for component in box]


class EquationSelectorTests(unittest.TestCase):
    def test_external_equation_constant_is_descriptive(self):
        self.assertEqual(ip.SUBDIFF1_EXTERNAL, 'x = Cx + d')

    def test_internal_equation_constant_is_descriptive(self):
        self.assertEqual(ip.SUBDIFF2_INTERNAL, 'Cx = d')

    def test_equation_catalogue_has_both_versions(self):
        self.assertEqual(ip.SUBDIFF_EQUATIONS, (ip.SUBDIFF1_EXTERNAL, ip.SUBDIFF2_INTERNAL))

    def test_unknown_equation_is_rejected_by_applicability(self):
        matrix, rhs = positive_point_system()
        with self.assertRaisesRegex(ValueError, 'unknown SubDiff equation'):
            ip.subdiff_applicability(matrix, rhs, equation='unknown')

    def test_unknown_equation_is_rejected_by_solver(self):
        matrix, rhs = positive_point_system()
        with self.assertRaisesRegex(ValueError, 'unknown SubDiff equation'):
            ip.certified_subdiff_newton(matrix, rhs, equation='unknown')

    def test_unknown_equation_is_rejected_by_residual(self):
        matrix, rhs = positive_point_system()
        with self.assertRaisesRegex(ValueError, 'unknown SubDiff equation'):
            ip.formal_residual_certificate(matrix, rhs, rhs, equation='unknown')

    def test_unknown_equation_is_rejected_by_initial_solver(self):
        matrix, rhs = positive_point_system()
        with self.assertRaisesRegex(ValueError, 'unknown SubDiff equation'):
            ip.subdiff_midpoint_initial(matrix, rhs, equation='unknown')

    def test_result_dataclass_rejects_unknown_equation(self):
        result = ip.certified_subdiff_newton(*positive_point_system())
        with self.assertRaisesRegex(ValueError, 'unknown SubDiff equation'):
            replace(result, equation='unknown')


class ExternalResidualTests(unittest.TestCase):
    def test_external_residual_of_exact_point_solution_is_zero(self):
        matrix, rhs = positive_point_system()
        expected = np.linalg.solve(
            np.eye(2) - np.array([[0.1, 0.02], [0.03, 0.2]]), np.array([1.0, 2.0])
        )
        candidate = ip.asinterval([
            ip.Interval(float(value), float(value)) for value in expected
        ])
        certificate = ip.formal_residual_certificate(
            matrix, rhs, candidate, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertTrue(certificate.is_zero)
        self.assertLessEqual(certificate.max_abs, 1e-12)

    def test_internal_residual_rejects_the_external_solution(self):
        matrix, rhs = positive_point_system()
        expected = np.linalg.solve(
            np.eye(2) - np.array([[0.1, 0.02], [0.03, 0.2]]), np.array([1.0, 2.0])
        )
        candidate = ip.asinterval([
            ip.Interval(float(value), float(value)) for value in expected
        ])
        certificate = ip.formal_residual_certificate(matrix, rhs, candidate)
        self.assertFalse(certificate.is_zero)
        self.assertGreater(certificate.max_abs, 1.0)

    def test_external_residual_of_zero_candidate_is_nonzero(self):
        matrix, rhs = positive_point_system()
        zero = ip.asinterval([ip.Interval(0, 0), ip.Interval(0, 0)])
        certificate = ip.formal_residual_certificate(
            matrix, rhs, zero, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertFalse(certificate.is_zero)
        self.assertAlmostEqual(certificate.max_abs, 2.0, places=12)

    def test_external_residual_defaults_to_internal_equation(self):
        matrix, rhs = positive_point_system()
        zero = ip.asinterval([ip.Interval(0, 0), ip.Interval(0, 0)])
        external = ip.formal_residual_certificate(
            matrix, rhs, zero, equation=ip.SUBDIFF1_EXTERNAL
        )
        internal = ip.formal_residual_certificate(matrix, rhs, zero)
        self.assertFalse(np.allclose(interval_bounds(external.residual),
                                     interval_bounds(internal.residual)))

    def test_external_residual_keeps_improper_endpoints_for_improper_solution(self):
        matrix, rhs = mixed_improper_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        bounds = interval_bounds(result.residual.residual)
        self.assertTrue(np.all(np.abs(bounds) <= result.residual.tolerance))


class ExternalInducedMatrixTests(unittest.TestCase):
    def test_external_induced_matrix_subtracts_identity(self):
        matrix, _ = positive_point_system()
        bounds = interval_bounds(ip.induced_external_matrix(matrix))
        block = np.array([[-0.9, 0.02], [0.03, -0.8]])
        expected = np.block([[block, np.zeros((2, 2))], [np.zeros((2, 2)), block]])
        np.testing.assert_allclose(bounds[..., 0], expected)
        np.testing.assert_allclose(bounds[..., 1], expected)

    def test_external_induced_matrix_has_dimension_two_n(self):
        matrix, _ = narrow_interval_system()
        self.assertEqual(ip.induced_external_matrix(matrix).shape, (4, 4))

    def test_external_vertex_certificate_is_congruent_to_internal_one(self):
        matrix, _ = positive_point_system()
        internal = ip.induced_nonsingularity_certificate(
            ip.induced_subdiff_matrix(matrix)
        )
        external = ip.induced_nonsingularity_certificate(
            ip.induced_external_matrix(matrix)
        )
        matrix_value = np.array([[0.1, 0.02], [0.03, 0.2]])
        self.assertAlmostEqual(
            internal.min_abs_determinant, float(np.linalg.det(matrix_value)) ** 2
        )
        self.assertAlmostEqual(
            external.min_abs_determinant,
            float(np.linalg.det(matrix_value - np.eye(2))) ** 2,
        )

    def test_singular_external_matrix_is_not_certified(self):
        matrix, _ = singular_external_point_system()
        certificate = ip.induced_nonsingularity_certificate(
            ip.induced_external_matrix(matrix)
        )
        self.assertFalse(certificate.is_certified)
        self.assertAlmostEqual(certificate.min_abs_determinant, 0.0, places=12)

    def test_applicability_selects_external_nonsingularity(self):
        matrix, rhs = singular_external_point_system()
        applicability = ip.subdiff_applicability(matrix, rhs)
        self.assertTrue(applicability.induced_nonsingularity.is_certified)
        self.assertFalse(applicability.induced_external_nonsingularity.is_certified)
        self.assertTrue(applicability.equation_nonsingularity.is_certified)
        self.assertEqual(applicability.equation, ip.SUBDIFF2_INTERNAL)

    def test_external_applicability_exposes_the_external_certificate(self):
        matrix, rhs = positive_point_system()
        applicability = ip.subdiff_applicability(
            matrix, rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertEqual(applicability.equation, ip.SUBDIFF1_EXTERNAL)
        self.assertTrue(applicability.equation_nonsingularity.is_certified)
        self.assertTrue(applicability.is_convergence_certified)

    def test_wide_matrix_does_not_claim_external_convergence(self):
        matrix, rhs = narrow_interval_system()
        applicability = ip.subdiff_applicability(
            matrix, rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertFalse(applicability.narrowness_cone_certified)
        self.assertFalse(applicability.is_convergence_certified)


class ExternalMidpointInitialTests(unittest.TestCase):
    def test_midpoint_initial_uses_identity_minus_midpoint_map(self):
        matrix, rhs = positive_point_system()
        initial = ip.subdiff1_midpoint_initial(matrix, rhs)
        coefficient = np.eye(2) - np.array([[0.1, 0.02], [0.03, 0.2]])
        np.testing.assert_allclose(
            initial[:2], np.linalg.solve(coefficient, np.array([1.0, 1.0]))
        )
        np.testing.assert_allclose(
            initial[2:], np.linalg.solve(coefficient, np.array([2.0, 2.0]))
        )

    def test_midpoint_initial_wrapper_matches_generic_selector(self):
        matrix, rhs = signed_point_system()
        np.testing.assert_allclose(
            ip.subdiff1_midpoint_initial(matrix, rhs),
            ip.subdiff_midpoint_initial(matrix, rhs, ip.SUBDIFF1_EXTERNAL),
        )

    def test_midpoint_initial_uses_exact_rhs_endpoints(self):
        matrix, rhs = narrow_interval_system()
        initial = ip.subdiff1_midpoint_initial(matrix, rhs)
        self.assertLess(initial[0], initial[2])
        self.assertLess(initial[1], initial[3])

    def test_singular_midpoint_system_is_reported(self):
        matrix, rhs = singular_external_point_system()
        with self.assertRaisesRegex(ValueError, 'singular'):
            ip.subdiff1_midpoint_initial(matrix, rhs)

    def test_midpoint_initial_dimension_is_checked(self):
        matrix, _ = positive_point_system()
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            ip.subdiff1_midpoint_initial(
                matrix, ip.Interval([1, 2, 3], [1, 2, 3])
            )

    def test_midpoint_initial_for_internal_equation_is_unchanged(self):
        matrix, rhs = positive_point_system()
        internal = ip.subdiff_midpoint_initial(matrix, rhs)
        matrix_value = np.array([[0.1, 0.02], [0.03, 0.2]])
        np.testing.assert_allclose(
            internal[:2], np.linalg.solve(matrix_value, np.array([1.0, 1.0]))
        )
        np.testing.assert_allclose(
            internal[2:], np.linalg.solve(matrix_value, np.array([2.0, 2.0]))
        )


class ExternalSubgradientTests(unittest.TestCase):
    def test_improper_region_uses_the_correct_negative_sign_block(self):
        matrix = ip.asinterval([[ip.Interval(-2, -2)]])
        derivative = _subgradient_matrix(
            interval_bounds(matrix), np.array([4.0, -3.0])
        )
        np.testing.assert_allclose(derivative, [[0.0, -2.0], [-2.0, 0.0]])

    def test_external_derivative_subtracts_identity(self):
        matrix, _ = positive_point_system()
        coordinates = np.array([0.5, 0.6, 1.5, 1.6])
        product = _subgradient_matrix(interval_bounds(matrix), coordinates)
        external = product - np.eye(4)
        result = ip.certified_subdiff_newton(
            matrix, ip.Interval([1, 2], [1, 2]),
            initial=coordinates, maxiter=1,
            equation=ip.SUBDIFF1_EXTERNAL,
        )
        self.assertEqual(result.status, ip.EXACT_CONVERGENCE)
        self.assertFalse(np.allclose(external, np.eye(4)))


class CertifiedSubdiff1NewtonTests(unittest.TestCase):
    def test_positive_point_system_reaches_the_real_solution(self):
        matrix, rhs = positive_point_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        expected = np.linalg.solve(
            np.eye(2) - np.array([[0.1, 0.02], [0.03, 0.2]]), np.array([1.0, 2.0])
        )
        self.assertEqual(result.status, ip.EXACT_CONVERGENCE)
        self.assertEqual(result.equation, ip.SUBDIFF1_EXTERNAL)
        self.assertTrue(result.is_certified)
        np.testing.assert_allclose([pair[0] for pair in endpoint_pairs(result.solution)],
                                   expected, atol=1e-12)
        np.testing.assert_allclose([pair[1] for pair in endpoint_pairs(result.solution)],
                                   expected, atol=1e-12)

    def test_midpoint_initial_solves_external_equation_in_one_step(self):
        matrix, rhs = positive_point_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertEqual(result.iterations, 1)
        self.assertTrue(result.residual.is_zero)

    def test_signed_point_system_reaches_the_real_solution(self):
        matrix, rhs = signed_point_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        expected = np.linalg.solve(
            np.eye(2) - np.array([[0.0, -0.2], [0.1, 0.0]]), np.array([1.0, 2.0])
        )
        self.assertTrue(result.is_certified)
        np.testing.assert_allclose([pair[0] for pair in endpoint_pairs(result.solution)],
                                   expected, atol=1e-12)
        np.testing.assert_allclose([pair[1] for pair in endpoint_pairs(result.solution)],
                                   expected, atol=1e-12)

    def test_narrow_interval_system_has_a_residual_certificate(self):
        matrix, rhs = narrow_interval_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertEqual(result.status, ip.EXACT_CONVERGENCE)
        self.assertTrue(result.is_formal_solution)
        self.assertTrue(result.is_certified)
        self.assertFalse(result.is_uniqueness_certified)

    def test_mixed_improper_system_converges_without_theorem_guarantee(self):
        matrix, rhs = mixed_improper_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertTrue(result.is_certified)
        self.assertGreater(result.iterations, 1)
        self.assertFalse(result.applicability.row_homogeneity.is_row_homogeneous)
        self.assertFalse(result.applicability.is_convergence_certified)

    def test_uniqueness_is_certified_for_point_matrix(self):
        matrix, rhs = positive_point_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, equation=ip.SUBDIFF1_EXTERNAL
        )
        self.assertTrue(result.is_uniqueness_certified)
        self.assertTrue(result.applicability.is_convergence_certified)

    def test_custom_initial_vector_is_accepted(self):
        matrix, rhs = positive_point_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, initial=np.zeros(4), tau=0.5, maxiter=1000,
            tolerance=1e-16, equation=ip.SUBDIFF1_EXTERNAL,
        )
        self.assertEqual(result.status, ip.TOLERANCE_CONVERGENCE)
        self.assertGreater(result.iterations, 1)
        self.assertFalse(result.is_certified)

    def test_iteration_limit_is_reported_for_slow_relaxation(self):
        matrix, rhs = positive_point_system()
        result = ip.certified_subdiff_newton(
            matrix, rhs, initial=np.zeros(4), tau=0.5, maxiter=2,
            tolerance=1e-18, equation=ip.SUBDIFF1_EXTERNAL,
        )
        self.assertEqual(result.status, ip.ITERATION_LIMIT)
        self.assertEqual(result.iterations, 2)
        self.assertFalse(result.is_certified)

    def test_custom_initial_vector_dimension_is_checked(self):
        matrix, rhs = positive_point_system()
        with self.assertRaisesRegex(ValueError, '2n coordinates'):
            ip.certified_subdiff_newton(
                matrix, rhs, initial=np.zeros(3), equation=ip.SUBDIFF1_EXTERNAL
            )

    def test_internal_solver_still_uses_its_own_equation(self):
        matrix, rhs = ip.asinterval([
            [ip.Interval(2, 4, sortQ=False), ip.Interval(-2, 1, sortQ=False)],
            [ip.Interval(-1, 2, sortQ=False), ip.Interval(2, 4, sortQ=False)],
        ]), ip.Interval([-2, -2], [2, 2])
        result = ip.certified_subdiff_newton(matrix, rhs)
        self.assertEqual(result.equation, ip.SUBDIFF2_INTERNAL)
        self.assertTrue(result.is_certified)
        self.assertAlmostEqual(float(result.solution[0].a), -1 / 3, places=10)


class ExternalPublicApiTests(unittest.TestCase):
    def test_new_symbols_are_exported(self):
        for exported in (
            ip.SUBDIFF1_EXTERNAL,
            ip.SUBDIFF2_INTERNAL,
            ip.SUBDIFF_EQUATIONS,
            ip.OSCILLATING_ITERATION,
            ip.RowHomogeneityCertificate,
            ip.InducedNonsingularityCertificate,
            ip.FormalExistenceCertificate,
            ip.FormalResidualCertificate,
            ip.SubdiffApplicability,
            ip.SubdiffNewtonResult,
            ip.row_homogeneity_certificate,
            ip.induced_subdiff_matrix,
            ip.induced_external_matrix,
            ip.induced_nonsingularity_certificate,
            ip.formal_existence_certificate,
            ip.subdiff_midpoint_initial,
            ip.subdiff1_midpoint_initial,
            ip.formal_residual_certificate,
            ip.subdiff_applicability,
            ip.certified_subdiff_newton,
        ):
            self.assertIsNotNone(exported)


if __name__ == '__main__':
    unittest.main()
