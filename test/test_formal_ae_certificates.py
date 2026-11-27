"""Characterization tests for Shary chapter 10 certificates."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip


def scalar_system():
    """A contractive scalar system with a sign-definite right-hand side."""
    matrix = ip.asinterval([[ip.Interval(0.5, 0.6)]])
    rhs = ip.asinterval([ip.Interval(1.0, 2.0)])
    return matrix, rhs


def point_m_matrix_system():
    """A point M-matrix whose formal hull satisfies the optimality conditions."""
    matrix = ip.asinterval([[ip.Interval(0.5, 0.5)]])
    rhs = ip.asinterval([ip.Interval(1.0, 2.0)])
    return matrix, rhs


def noncontractive_system():
    """A two-dimensional system whose characteristic contraction is too wide."""
    matrix = ip.asinterval([
        [ip.Interval(1.0, 1.0), ip.Interval(-0.2, 0.0)],
        [ip.Interval(-0.2, 0.0), ip.Interval(1.0, 1.0)],
    ])
    rhs = ip.asinterval([ip.Interval(1.0, 2.0), ip.Interval(1.0, 2.0)])
    return matrix, rhs


class FormalAEApiTests(unittest.TestCase):
    def test_new_symbols_are_exported(self):
        for exported in (
            ip.KaucherMembershipCertificate,
            ip.FormalEnclosureCertificate,
            ip.FormalHullCertificate,
            ip.GeneralizedGaussSeidelCertificate,
            ip.GaussSeidelBoundCertificate,
            ip.PreconditioningExtensionCertificate,
            ip.NaivePreconditioningCertificate,
            ip.NonlinearExternalCertificate,
            ip.AeOptimalBoundCertificate,
            ip.kaucher_membership_certificate,
            ip.formal_ae_enclosure_certificate,
            ip.formal_hull_optimality_certificate,
            ip.generalized_gauss_seidel_certificate,
            ip.gauss_seidel_bound_certificate,
            ip.preconditioning_extension_certificate,
            ip.naive_preconditioning_counterexample_certificate,
            ip.nonlinear_external_certificate,
            ip.ae_optimal_bound_certificate,
        ):
            self.assertIsNotNone(exported)

    def test_certificate_flags_are_explicit(self):
        matrix, rhs = scalar_system()
        certificate = ip.formal_ae_enclosure_certificate(matrix, rhs)
        self.assertTrue(hasattr(certificate, 'is_certified'))
        self.assertTrue(hasattr(certificate, 'is_contraction_certified'))
        self.assertFalse(hasattr(certificate, 'is_finally_guaranteed'))


class KaucherMembershipTests(unittest.TestCase):
    def test_inside_point_agrees_with_recognition_functional(self):
        matrix, rhs = scalar_system()
        certificate = ip.kaucher_membership_certificate(matrix, rhs, [1.8])
        self.assertTrue(certificate.is_kaucher_included)
        self.assertTrue(certificate.is_recognition_member)
        self.assertTrue(certificate.is_certified)
        self.assertGreater(certificate.inclusion_margins[0], 0.0)

    def test_outside_point_fails_both_checks(self):
        matrix, rhs = scalar_system()
        certificate = ip.kaucher_membership_certificate(matrix, rhs, [5.0])
        self.assertFalse(certificate.is_kaucher_included)
        self.assertFalse(certificate.is_recognition_member)
        self.assertTrue(certificate.is_certified)
        self.assertLess(certificate.inclusion_margins[0], 0.0)

    def test_default_distribution_is_used_without_quantifier_input(self):
        matrix, rhs = scalar_system()
        certificate = ip.kaucher_membership_certificate(matrix, rhs, [1.8])
        self.assertEqual(certificate.characteristic_matrix.shape, (1, 1))
        self.assertEqual(certificate.characteristic_rhs.shape[0], 1)

    def test_invalid_point_and_tolerance_are_rejected(self):
        matrix, rhs = scalar_system()
        with self.assertRaises(ValueError):
            ip.kaucher_membership_certificate(matrix, rhs, [1.0, 2.0])
        with self.assertRaises(ValueError):
            ip.kaucher_membership_certificate(matrix, rhs, [1.0], tolerance=-1.0)


class FormalEnclosureTests(unittest.TestCase):
    def test_contractive_scalar_system_is_certified(self):
        matrix, rhs = scalar_system()
        certificate = ip.formal_ae_enclosure_certificate(matrix, rhs)
        self.assertTrue(certificate.is_contraction_certified)
        self.assertLess(certificate.spectral_upper_bound, 1.0)
        self.assertTrue(certificate.converged)
        self.assertTrue(certificate.is_proper)
        self.assertTrue(certificate.is_certified)
        self.assertIsNotNone(certificate.proper_solution)

    def test_formal_solution_covers_point_witnesses(self):
        matrix, rhs = scalar_system()
        certificate = ip.formal_ae_enclosure_certificate(matrix, rhs)
        self.assertGreater(certificate.witness_count, 0)
        self.assertEqual(certificate.witness_failures, 0)
        self.assertLessEqual(certificate.residual, 1e-10)

    def test_noncontractive_system_is_not_certified(self):
        matrix, rhs = noncontractive_system()
        certificate = ip.formal_ae_enclosure_certificate(matrix, rhs)
        self.assertFalse(certificate.is_contraction_certified)
        self.assertGreaterEqual(certificate.spectral_upper_bound, 1.0)
        self.assertFalse(certificate.is_certified)

    def test_initial_box_and_iteration_budget_are_validated(self):
        matrix, rhs = scalar_system()
        box = ip.asinterval([ip.Interval(0.0, 10.0)])
        certificate = ip.formal_ae_enclosure_certificate(matrix, rhs, initial_box=box)
        self.assertTrue(certificate.is_certified)
        with self.assertRaises(ValueError):
            ip.formal_ae_enclosure_certificate(matrix, rhs, maxiter=0)


class FormalHullOptimalityTests(unittest.TestCase):
    def test_exhaustive_hull_certificate_is_final(self):
        matrix, rhs = scalar_system()
        certificate = ip.formal_hull_optimality_certificate(matrix, rhs)
        self.assertTrue(certificate.enumeration_complete)
        self.assertTrue(certificate.sign_definite_rhs)
        self.assertTrue(certificate.nonnegative_contraction)
        self.assertTrue(certificate.is_certified)
        self.assertTrue(certificate.is_finally_guaranteed)

    def test_partial_endpoint_enumeration_is_not_final(self):
        matrix, rhs = scalar_system()
        certificate = ip.formal_hull_optimality_certificate(
            matrix, rhs, max_endpoint_matrices=1
        )
        self.assertFalse(certificate.enumeration_complete)
        self.assertFalse(certificate.is_certified)
        self.assertFalse(certificate.is_finally_guaranteed)

    def test_indefinite_right_hand_side_blocks_optimality(self):
        matrix = ip.asinterval([[ip.Interval(0.5, 0.6)]])
        rhs = ip.asinterval([ip.Interval(-1.0, 2.0)])
        certificate = ip.formal_hull_optimality_certificate(matrix, rhs)
        self.assertFalse(certificate.sign_definite_rhs)
        self.assertFalse(certificate.is_certified)

    def test_m_matrix_optimality_conditions_are_reported(self):
        matrix, rhs = point_m_matrix_system()
        certificate = ip.formal_hull_optimality_certificate(matrix, rhs)
        self.assertTrue(certificate.m_matrix_certified)
        self.assertTrue(certificate.is_certified)
        self.assertTrue(certificate.is_finally_guaranteed)

    def test_endpoint_budget_must_be_positive(self):
        matrix, rhs = scalar_system()
        with self.assertRaises(ValueError):
            ip.formal_hull_optimality_certificate(
                matrix, rhs, max_endpoint_matrices=0
            )


class GeneralizedGaussSeidelTests(unittest.TestCase):
    def test_refinement_stays_inside_initial_box(self):
        matrix, rhs = scalar_system()
        box = ip.asinterval([ip.Interval(-2.0, 10.0)])
        certificate = ip.generalized_gauss_seidel_certificate(
            matrix, rhs, initial_box=box
        )
        self.assertTrue(certificate.converged)
        self.assertFalse(certificate.excluded)
        self.assertIsNotNone(certificate.refined_box)
        self.assertTrue(certificate.is_certified)

    def test_disjoint_initial_box_is_excluded(self):
        matrix, rhs = scalar_system()
        box = ip.asinterval([ip.Interval(10.0, 11.0)])
        certificate = ip.generalized_gauss_seidel_certificate(
            matrix, rhs, initial_box=box
        )
        self.assertTrue(certificate.excluded)
        self.assertEqual(certificate.exclusion_reason,
                         'empty intersection with the starting box')
        self.assertTrue(certificate.is_exclusion_certified)
        self.assertFalse(certificate.is_certified)

    def test_zero_diagonal_divisor_is_excluded(self):
        matrix = ip.asinterval([[ip.Interval(0.0, 0.0)]])
        rhs = ip.asinterval([ip.Interval(1.0, 2.0)])
        certificate = ip.generalized_gauss_seidel_certificate(matrix, rhs)
        self.assertTrue(certificate.excluded)
        self.assertGreater(certificate.denominator_failures, 0)
        self.assertEqual(certificate.exclusion_reason,
                         'zero in the projected diagonal divisor')
        self.assertTrue(certificate.is_exclusion_certified)

    def test_iteration_budget_must_be_positive(self):
        matrix, rhs = scalar_system()
        with self.assertRaises(ValueError):
            ip.generalized_gauss_seidel_certificate(matrix, rhs, maxiter=0)


class GaussSeidelBoundTests(unittest.TestCase):
    def test_comparison_and_inverse_bounds_are_certified(self):
        matrix, rhs = scalar_system()
        certificate = ip.gauss_seidel_bound_certificate(matrix, rhs)
        self.assertTrue(certificate.h_matrix_certified)
        self.assertTrue(certificate.is_bound_certified)
        self.assertGreaterEqual(certificate.comparison_margin, 0.0)
        self.assertGreaterEqual(certificate.inverse_bound_margin, 0.0)
        self.assertTrue(certificate.is_certified)

    def test_optimality_requires_m_matrix_sign_and_hull(self):
        matrix, rhs = point_m_matrix_system()
        certificate = ip.gauss_seidel_bound_certificate(matrix, rhs)
        self.assertTrue(certificate.m_matrix_certified)
        self.assertTrue(certificate.sign_definite_rhs)
        self.assertTrue(certificate.is_optimal_certified)

    def test_excluded_refinement_has_no_bounds(self):
        matrix, rhs = scalar_system()
        refinement = ip.generalized_gauss_seidel_certificate(
            matrix, rhs, initial_box=ip.asinterval([ip.Interval(10.0, 11.0)])
        )
        certificate = ip.gauss_seidel_bound_certificate(
            matrix, rhs, refinement=refinement
        )
        self.assertTrue(np.isinf(certificate.comparison_margin))
        self.assertFalse(certificate.is_bound_certified)
        self.assertFalse(certificate.is_optimal_certified)
        self.assertFalse(certificate.is_certified)


class PreconditioningTests(unittest.TestCase):
    def test_identity_preconditioner_preserves_certificate(self):
        matrix, rhs = scalar_system()
        certificate = ip.preconditioning_extension_certificate(
            matrix, rhs, np.array([[1.0]])
        )
        self.assertTrue(certificate.is_contraction_certified)
        self.assertTrue(certificate.is_inclusion_certified)
        self.assertTrue(certificate.is_certified)
        self.assertEqual(certificate.witness_failures, 0)

    def test_positive_scaling_changes_the_characteristic_bound(self):
        matrix, rhs = scalar_system()
        certificate = ip.preconditioning_extension_certificate(
            matrix, rhs, np.array([[2.0]])
        )
        self.assertTrue(certificate.is_certified)
        self.assertLess(certificate.spectral_upper_bound, 0.5)

    def test_preconditioner_shape_and_nonsingularity_are_checked(self):
        matrix, rhs = scalar_system()
        with self.assertRaises(ValueError):
            ip.preconditioning_extension_certificate(
                matrix, rhs, np.array([1.0, 2.0])
            )
        with self.assertRaises(ValueError):
            ip.preconditioning_extension_certificate(
                matrix, rhs, np.array([[0.0]])
            )

    def test_naive_preconditioning_reports_no_counterexample_for_valid_map(self):
        matrix, rhs = scalar_system()
        certificate = ip.naive_preconditioning_counterexample_certificate(
            matrix, rhs, np.array([[1.0]]), [1.8]
        )
        self.assertTrue(certificate.original_member)
        self.assertTrue(certificate.preconditioned_member)
        self.assertFalse(certificate.is_counterexample)


class NonlinearExternalTests(unittest.TestCase):
    def test_point_parameter_tolerance_formal_solution_is_sample_consistent(self):
        parameter, solution = ip.interval_variables('parameter', 'solution')
        expression = parameter * solution
        certificate = ip.nonlinear_external_certificate(
            [expression],
            ip.asinterval([ip.Interval(0.5, 0.5)]),
            ip.asinterval([ip.Interval(1.0, 2.0)]),
            solution_set_kind='tolerance',
        )
        self.assertTrue(certificate.parameters_single_first_power)
        self.assertEqual(certificate.parameter_occurrences, (1,))
        self.assertTrue(certificate.is_formal_solution)
        self.assertTrue(certificate.is_sample_consistent)
        self.assertFalse(certificate.is_certified)

    def test_wide_parameter_interval_fails_witness_check(self):
        parameter, solution = ip.interval_variables('parameter', 'solution')
        expression = parameter * solution
        certificate = ip.nonlinear_external_certificate(
            [expression],
            ip.asinterval([ip.Interval(0.5, 0.6)]),
            ip.asinterval([ip.Interval(1.0, 2.0)]),
            solution_set_kind='tolerance',
        )
        self.assertTrue(certificate.is_formal_solution)
        self.assertGreater(certificate.witness_failures, 0)
        self.assertFalse(certificate.is_sample_consistent)
        self.assertFalse(certificate.is_certified)

    def test_empty_controlled_set_is_not_sample_consistent(self):
        parameter, solution = ip.interval_variables('parameter', 'solution')
        certificate = ip.nonlinear_external_certificate(
            [parameter * solution],
            ip.asinterval([ip.Interval(0.5, 0.6)]),
            ip.asinterval([ip.Interval(1.0, 2.0)]),
            solution_set_kind='controlled',
        )
        self.assertFalse(certificate.is_formal_solution)
        self.assertIsNone(certificate.proper_solution)
        self.assertFalse(certificate.is_sample_consistent)
        self.assertFalse(certificate.is_certified)

    def test_zero_samples_never_claim_consistency_or_certification(self):
        parameter, solution = ip.interval_variables('parameter', 'solution')
        certificate = ip.nonlinear_external_certificate(
            [parameter * solution],
            ip.asinterval([ip.Interval(0.5, 0.5)]),
            ip.asinterval([ip.Interval(1.0, 2.0)]),
            solution_set_kind='tolerance',
            sample_count=0,
        )
        self.assertEqual(certificate.witness_count, 0)
        self.assertFalse(certificate.is_sample_consistent)
        self.assertFalse(certificate.is_certified)

    def test_negative_sample_count_is_rejected(self):
        parameter, solution = ip.interval_variables('parameter', 'solution')
        with self.assertRaisesRegex(ValueError, 'sample_count'):
            ip.nonlinear_external_certificate(
                [parameter * solution],
                ip.asinterval([ip.Interval(0.5, 0.5)]),
                ip.asinterval([ip.Interval(1.0, 2.0)]),
                sample_count=-1,
            )

    def test_certified_flag_cannot_be_forced_on_a_sample_certificate(self):
        parameter, solution = ip.interval_variables('parameter', 'solution')
        certificate = ip.nonlinear_external_certificate(
            [parameter * solution],
            ip.asinterval([ip.Interval(0.5, 0.5)]),
            ip.asinterval([ip.Interval(1.0, 2.0)]),
            solution_set_kind='tolerance',
        )
        tampered = replace(certificate, is_certified=True)
        self.assertFalse(tampered.is_certified)
        self.assertTrue(tampered.is_sample_consistent)

    def test_unknown_solution_set_kind_is_rejected(self):
        parameter, solution = ip.interval_variables('parameter', 'solution')
        with self.assertRaises(ValueError):
            ip.nonlinear_external_certificate(
                [parameter * solution],
                ip.asinterval([ip.Interval(0.5, 0.6)]),
                ip.asinterval([ip.Interval(1.0, 2.0)]),
                solution_set_kind='ae',
            )

    def test_nonlinear_parameter_power_is_rejected(self):
        parameter, solution = ip.interval_variables('parameter', 'solution')
        with self.assertRaises(ValueError):
            ip.nonlinear_external_certificate(
                [parameter ** 2 * solution],
                ip.asinterval([ip.Interval(0.5, 0.6)]),
                ip.asinterval([ip.Interval(1.0, 2.0)]),
            )


class AeOptimalBoundTests(unittest.TestCase):
    def test_scalar_orthant_enumeration_is_final(self):
        matrix, rhs = scalar_system()
        certificate = ip.ae_optimal_bound_certificate(matrix, rhs, 0)
        self.assertEqual(certificate.orthants_enumerated, 2)
        self.assertEqual(certificate.orthants_unresolved, 0)
        self.assertTrue(certificate.is_certified)
        self.assertTrue(certificate.is_finally_guaranteed)
        self.assertIsNotNone(certificate.hull)
        self.assertAlmostEqual(certificate.lower_bound, 5.0 / 3.0, places=6)
        self.assertAlmostEqual(certificate.upper_bound, 4.0, places=6)

    def test_initial_box_prunes_orthants_without_losing_finality(self):
        matrix, rhs = scalar_system()
        box = ip.asinterval([ip.Interval(1.5, 4.5)])
        certificate = ip.ae_optimal_bound_certificate(
            matrix, rhs, 0, initial_box=box
        )
        self.assertTrue(certificate.is_certified)
        self.assertTrue(certificate.is_finally_guaranteed)

    def test_component_index_is_validated(self):
        matrix, rhs = scalar_system()
        with self.assertRaises(ValueError):
            ip.ae_optimal_bound_certificate(matrix, rhs, 1)

    def test_orthant_enumeration_is_dimension_limited(self):
        entries = np.array([
            [ip.Interval(1.0, 1.0) if row == column else ip.Interval(0.0, 0.0)
             for column in range(9)]
            for row in range(9)
        ], dtype=object)
        matrix = ip.asinterval(entries)
        rhs = ip.asinterval([ip.Interval(1.0, 2.0)] * 9)
        with self.assertRaises(ValueError):
            ip.ae_optimal_bound_certificate(matrix, rhs, 0)


if __name__ == '__main__':
    unittest.main()
