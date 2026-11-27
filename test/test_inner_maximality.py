"""Certificates for maximality of formal inner estimates (Shary §11.4)."""

import copy
import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip
from intvalpy.kernel.preprocessing import asinterval
from intvalpy.linear.inner_maximality import characteristic_inner_maximality_certificate


def matrix_from_endpoints(lower, upper):
    """Build a Kaucher matrix with explicitly ordered endpoints."""
    values = [
        [ip.Interval(low, high, sortQ=False) for low, high in zip(lower_row, upper_row)]
        for lower_row, upper_row in zip(lower, upper)
    ]
    return asinterval(np.array(values, dtype=object))


def vector_from_intervals(*intervals):
    """Build a genuine interval vector even when it has one component."""
    return asinterval(np.array(list(intervals), dtype=object))


def certificate_for(matrix, solution):
    """Certify a characteristic system whose right side is ``matrix @ solution``."""
    return characteristic_inner_maximality_certificate(matrix, matrix @ solution, solution)


def sample_system():
    """A regular system whose quantifier split is easy to inspect."""
    matrix = ip.asinterval([
        [ip.Interval(2, 4), ip.Interval(-2, 1)],
        [ip.Interval(-1, 2), ip.Interval(2, 4)],
    ])
    rhs = ip.asinterval([ip.Interval(-2, 2), ip.Interval(-2, 2)])
    return matrix, rhs


class PublicApiTests(unittest.TestCase):
    def test_certificate_classes_are_exported(self):
        self.assertIsNotNone(ip.ColumnMaximalityCertificate)
        self.assertIsNotNone(ip.InnerMaximalityCertificate)

    def test_certificate_functions_are_exported(self):
        self.assertIsNotNone(ip.inner_maximality_certificate)
        self.assertIsNotNone(ip.characteristic_inner_maximality_certificate)
        self.assertIsNotNone(ip.characteristic_system)

    def test_proof_carrying_formal_ae_symbols_are_exported(self):
        for exported in (
            ip.FORMAL_AE_INNER_CLAIM,
            ip.FORMAL_AE_MAXIMALITY_CLAIM,
            ip.ProofCarryingFormalAECertificate,
            ip.proof_carrying_formal_ae_inner_certificate,
            ip.proof_carrying_formal_ae_maximality_certificate,
            ip.check_formal_ae_proof,
        ):
            self.assertIsNotNone(exported)

    def test_unknown_tolerance_is_rejected(self):
        matrix = matrix_from_endpoints([[2]], [[4]])
        solution = vector_from_intervals(ip.Interval(0, 0))
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            characteristic_inner_maximality_certificate(
                matrix, matrix @ solution, solution, tolerance=-1.0
            )

    def test_formal_solution_dimension_is_checked(self):
        matrix = matrix_from_endpoints([[2, 1], [0, 3]], [[4, 2], [0, 4]])
        rhs = matrix @ vector_from_intervals(ip.Interval(1, 1), ip.Interval(1, 1))
        with self.assertRaisesRegex(ValueError, 'formal solution dimension'):
            characteristic_inner_maximality_certificate(
                matrix, rhs, vector_from_intervals(ip.Interval(1, 1))
            )

    def test_right_hand_side_dimension_is_checked(self):
        matrix = matrix_from_endpoints([[2, 1], [0, 3]], [[4, 2], [0, 4]])
        with self.assertRaisesRegex(ValueError, 'right-hand side dimension'):
            characteristic_inner_maximality_certificate(
                matrix,
                vector_from_intervals(ip.Interval(1, 1)),
                vector_from_intervals(ip.Interval(1, 1), ip.Interval(1, 1)),
            )

    def test_certificate_rejects_negative_tolerance(self):
        matrix = matrix_from_endpoints([[2]], [[4]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(0, 0)))
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            replace(certificate, tolerance=-1.0)

    def test_certificate_rejects_negative_residual(self):
        matrix = matrix_from_endpoints([[2]], [[4]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(0, 0)))
        with self.assertRaisesRegex(ValueError, 'residual cannot be negative'):
            replace(certificate, max_abs_residual=-1.0)

    def test_certificate_rejects_wrong_column_count(self):
        matrix = matrix_from_endpoints([[2, 1], [0, 3]], [[4, 2], [0, 4]])
        certificate = certificate_for(
            matrix,
            vector_from_intervals(ip.Interval(1, 1), ip.Interval(1, 1)),
        )
        with self.assertRaisesRegex(ValueError, 'column certificates'):
            replace(certificate, columns=(certificate.columns[0],))


class CharacteristicSystemTests(unittest.TestCase):
    def test_united_distribution_uses_dual_matrix_and_original_rhs(self):
        matrix, rhs = sample_system()
        characteristic, characteristic_rhs, distribution = ip.characteristic_system(
            matrix, rhs
        )
        self.assertEqual(distribution.canonical_kind, ip.UNITED_SOLUTION_SET)
        np.testing.assert_array_equal(characteristic.a, matrix.dual.a)
        np.testing.assert_array_equal(characteristic.b, matrix.dual.b)
        np.testing.assert_array_equal(characteristic_rhs.a, rhs.a)
        np.testing.assert_array_equal(characteristic_rhs.b, rhs.b)

    def test_tolerance_distribution_keeps_matrix_and_rhs(self):
        matrix, rhs = sample_system()
        distribution = ip.ae_distribution_from_kind(
            ip.TOLERANCE_SOLUTION_SET, 2, 2
        )
        characteristic, characteristic_rhs, _ = ip.characteristic_system(
            matrix, rhs, distribution
        )
        np.testing.assert_array_equal(characteristic.a, matrix.a)
        np.testing.assert_array_equal(characteristic.b, matrix.b)
        np.testing.assert_array_equal(characteristic_rhs.a, rhs.a)
        np.testing.assert_array_equal(characteristic_rhs.b, rhs.b)

    def test_controlled_distribution_dualizes_both_matrix_and_rhs(self):
        matrix, rhs = sample_system()
        distribution = ip.ae_distribution_from_kind(
            ip.CONTROLLED_SOLUTION_SET, 2, 2
        )
        characteristic, characteristic_rhs, _ = ip.characteristic_system(
            matrix, rhs, distribution
        )
        np.testing.assert_array_equal(characteristic.a, matrix.dual.a)
        np.testing.assert_array_equal(characteristic.b, matrix.dual.b)
        np.testing.assert_array_equal(characteristic_rhs.a, rhs.dual.a)
        np.testing.assert_array_equal(characteristic_rhs.b, rhs.dual.b)

    def test_mixed_distribution_dualizes_only_existential_columns(self):
        matrix, rhs = sample_system()
        distribution = ip.ae_distribution_from_index_sets([0], [1], 2, 2)
        characteristic, characteristic_rhs, _ = ip.characteristic_system(
            matrix, rhs, distribution
        )
        np.testing.assert_allclose(characteristic.a[:, 0], matrix.a[:, 0])
        np.testing.assert_allclose(characteristic.b[:, 0], matrix.b[:, 0])
        np.testing.assert_allclose(characteristic.a[:, 1], matrix.b[:, 1])
        np.testing.assert_allclose(characteristic.b[:, 1], matrix.a[:, 1])
        np.testing.assert_allclose(characteristic_rhs.a, [rhs.a[0], rhs.b[1]])
        np.testing.assert_allclose(characteristic_rhs.b, [rhs.b[0], rhs.a[1]])

    def test_characteristic_midpoints_match_original_midpoints(self):
        matrix, rhs = sample_system()
        for kind in ip.SOLUTION_SET_KINDS if hasattr(ip, 'SOLUTION_SET_KINDS') else (
            ip.UNITED_SOLUTION_SET,
            ip.TOLERANCE_SOLUTION_SET,
            ip.CONTROLLED_SOLUTION_SET,
        ):
            distribution = ip.ae_distribution_from_kind(kind, 2, 2)
            characteristic, characteristic_rhs, _ = ip.characteristic_system(
                matrix, rhs, distribution
            )
            np.testing.assert_allclose(characteristic.mid, matrix.mid, atol=1e-12)
            np.testing.assert_allclose(
                characteristic_rhs.mid, rhs.mid, atol=1e-12
            )

    def test_mismatched_distribution_is_rejected(self):
        matrix, rhs = sample_system()
        distribution = ip.ae_distribution_from_index_sets([0], [], 1, 2)
        with self.assertRaisesRegex(ValueError, 'coefficient quantifiers'):
            ip.characteristic_system(matrix, rhs, distribution)

    def test_rhs_dimension_is_checked(self):
        matrix, _ = sample_system()
        with self.assertRaisesRegex(ValueError, 'right-hand side dimension'):
            ip.characteristic_system(matrix, ip.asinterval([ip.Interval(1, 2)]))


class ColumnConditionTests(unittest.TestCase):
    def test_condition_i_accepts_proper_zero_free_column(self):
        matrix = matrix_from_endpoints([[2]], [[4]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(0, 0)))
        column = certificate.columns[0]
        self.assertEqual(column.satisfied_condition, '(i)')
        self.assertTrue(column.has_zero_free_projection)
        self.assertTrue(certificate.is_maximal)

    def test_condition_i_accepts_improper_zero_free_column(self):
        matrix = matrix_from_endpoints([[2]], [[1]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(0, 0)))
        self.assertEqual(certificate.columns[0].satisfied_condition, '(i)')
        self.assertTrue(certificate.is_maximal)

    def test_condition_i_uses_projection_not_orientation(self):
        matrix = matrix_from_endpoints([[0]], [[1]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(0, 0)))
        column = certificate.columns[0]
        self.assertFalse(column.has_zero_free_projection)
        self.assertNotEqual(column.satisfied_condition, '(i)')
        self.assertTrue(column.has_zero_proper_subset)

    def test_condition_ii_accepts_interior_zero_and_improper_crossing(self):
        matrix = matrix_from_endpoints([[-1], [2]], [[1], [-1]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(1, 2)))
        column = certificate.columns[0]
        self.assertTrue(column.has_interior_zero)
        self.assertTrue(column.has_improper_zero_crossing)
        self.assertEqual(column.satisfied_condition, '(ii)')
        self.assertTrue(certificate.is_maximal)

    def test_condition_ii_requires_improper_crossing(self):
        matrix = matrix_from_endpoints([[-1], [-2]], [[1], [3]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(1, 2)))
        self.assertTrue(certificate.columns[0].has_interior_zero)
        self.assertFalse(certificate.columns[0].has_improper_zero_crossing)
        self.assertFalse(certificate.is_maximal)

    def test_condition_ii_requires_interior_zero(self):
        matrix = matrix_from_endpoints([[0], [0]], [[1], [2]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(1, 2)))
        self.assertIsNone(certificate.columns[0].satisfied_condition)
        self.assertFalse(certificate.is_maximal)

    def test_condition_iii_accepts_point_zero_and_interior_zero(self):
        matrix = matrix_from_endpoints([[-1], [0]], [[1], [1]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(0, 0)))
        column = certificate.columns[0]
        self.assertEqual(column.satisfied_condition, '(iii)')
        self.assertTrue(column.has_interior_zero)
        self.assertTrue(certificate.is_maximal)

    def test_condition_iii_accepts_zero_endpoint_as_proper_subset(self):
        matrix = matrix_from_endpoints([[0], [-1]], [[1], [0]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(0, 0)))
        column = certificate.columns[0]
        self.assertEqual(column.satisfied_condition, '(iii)')
        self.assertTrue(column.has_zero_proper_subset)
        self.assertTrue(column.has_interior_zero)
        self.assertTrue(certificate.is_maximal)

    def test_improper_zero_crossing_is_not_a_proper_subset_of_zero(self):
        matrix = matrix_from_endpoints([[1]], [[-1]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(0, 0)))
        column = certificate.columns[0]
        self.assertFalse(column.has_zero_proper_subset)
        self.assertTrue(column.has_proper_subset_of_zero)
        self.assertIsNone(column.satisfied_condition)
        self.assertFalse(certificate.is_maximal)

    def test_condition_ii_accepts_zero_endpoint_in_subset_of_zero(self):
        matrix = matrix_from_endpoints([[0], [1]], [[1], [0]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(1, 2)))
        column = certificate.columns[0]
        self.assertTrue(column.has_zero_proper_subset)
        self.assertTrue(column.has_proper_subset_of_zero)
        self.assertEqual(column.satisfied_condition, '(ii)')
        self.assertTrue(certificate.is_maximal)

    def test_condition_iv_accepts_zero_endpoint_chi_witness(self):
        matrix = matrix_from_endpoints([[0]], [[1]])
        solution = vector_from_intervals(ip.Interval(0, 1))
        certificate = certificate_for(matrix, solution)
        column = certificate.columns[0]
        self.assertEqual(column.chi_values, (0.0,))
        self.assertEqual(column.solution_chi, 0.0)
        self.assertEqual(column.satisfied_condition, '(iv)')
        self.assertTrue(certificate.is_maximal)

    def test_condition_iv_accepts_chi_witness(self):
        matrix = matrix_from_endpoints([[-1]], [[2]])
        solution = vector_from_intervals(ip.Interval(-2, 1))
        certificate = certificate_for(matrix, solution)
        column = certificate.columns[0]
        self.assertAlmostEqual(column.solution_chi, -0.5)
        self.assertAlmostEqual(column.chi_values[0], -0.5)
        self.assertEqual(column.satisfied_condition, '(iv)')
        self.assertTrue(certificate.is_maximal)

    def test_condition_iv_rejects_narrower_matrix_element(self):
        matrix = matrix_from_endpoints([[-1]], [[1]])
        certificate = certificate_for(
            matrix, vector_from_intervals(ip.Interval(-2, 1))
        )
        column = certificate.columns[0]
        self.assertAlmostEqual(column.chi_values[0], -1.0)
        self.assertAlmostEqual(column.solution_chi, -0.5)
        self.assertIsNone(column.satisfied_condition)
        self.assertFalse(certificate.is_maximal)

    def test_condition_iv_requires_zero_inside_solution(self):
        matrix = matrix_from_endpoints([[-1]], [[2]])
        certificate = certificate_for(
            matrix, vector_from_intervals(ip.Interval(1, 2))
        )
        self.assertIsNone(certificate.columns[0].solution_chi)
        self.assertFalse(certificate.is_maximal)

    def test_interval_columns_are_certified_independently(self):
        matrix = matrix_from_endpoints(
            [[2, -1], [0, 2]], [[4, 1], [0, 4]]
        )
        certificate = certificate_for(
            matrix,
            vector_from_intervals(ip.Interval(0, 0), ip.Interval(0, 0)),
        )
        self.assertEqual(
            [column.satisfied_condition for column in certificate.columns],
            ['(i)', '(i)'],
        )
        self.assertTrue(certificate.is_maximal)

    def test_one_uncertified_column_decertifies_the_estimate(self):
        matrix = matrix_from_endpoints(
            [[2, 1], [0, 0]], [[4, 0], [0, -1]]
        )
        certificate = certificate_for(
            matrix,
            vector_from_intervals(ip.Interval(0, 0), ip.Interval(0, 0)),
        )
        self.assertEqual(
            [column.satisfied_condition for column in certificate.columns],
            ['(i)', None],
        )
        self.assertFalse(certificate.is_maximal)

    def test_nonformal_solution_cannot_be_maximal(self):
        matrix = matrix_from_endpoints([[2]], [[4]])
        certificate = characteristic_inner_maximality_certificate(
            matrix,
            vector_from_intervals(ip.Interval(1, 1)),
            vector_from_intervals(ip.Interval(0, 0)),
        )
        self.assertFalse(certificate.is_formal_solution)
        self.assertGreater(certificate.max_abs_residual, certificate.tolerance)
        self.assertFalse(certificate.is_maximal)

    def test_improper_formal_solution_is_not_accepted(self):
        matrix = matrix_from_endpoints([[2]], [[1]])
        solution = vector_from_intervals(ip.Interval(2, 1, sortQ=False))
        certificate = characteristic_inner_maximality_certificate(
            matrix, matrix @ solution, solution
        )
        self.assertTrue(certificate.is_formal_solution)
        self.assertFalse(certificate.formal_solution_is_proper)
        self.assertFalse(certificate.is_maximal)

    def test_nonfinite_solution_is_not_accepted(self):
        matrix = matrix_from_endpoints([[2]], [[4]])
        solution = vector_from_intervals(ip.Interval(-np.inf, 0))
        certificate = characteristic_inner_maximality_certificate(
            matrix, matrix @ solution, solution
        )
        self.assertFalse(certificate.formal_solution_is_proper)
        self.assertFalse(certificate.is_maximal)


class SufficientConditionTests(unittest.TestCase):
    def test_zero_free_original_columns_certify_every_distribution(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        solution = vector_from_intervals(ip.Interval(0.5, 2 / 3))
        certificate = ip.inner_maximality_certificate(
            matrix,
            rhs,
            solution,
            distribution=ip.ae_distribution_from_kind(
                ip.TOLERANCE_SOLUTION_SET, 1, 1
            ),
        )
        self.assertTrue(certificate.is_formal_solution)
        self.assertTrue(certificate.is_maximal)
        self.assertEqual(certificate.original_columns_zero_free, (True,))
        self.assertTrue(certificate.is_maximal_for_all_distributions)

    def test_original_column_containing_zero_withholds_universal_claim(self):
        matrix = ip.asinterval([[ip.Interval(-1, 2)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        solution = vector_from_intervals(ip.Interval(1, 1))
        certificate = ip.inner_maximality_certificate(
            matrix,
            rhs,
            solution,
            distribution=ip.ae_distribution_from_kind(
                ip.TOLERANCE_SOLUTION_SET, 1, 1
            ),
        )
        self.assertEqual(certificate.original_columns_zero_free, (False,))
        self.assertFalse(certificate.is_maximal_for_all_distributions)

    def test_universal_claim_requires_original_matrix(self):
        matrix = matrix_from_endpoints([[2]], [[4]])
        certificate = certificate_for(matrix, vector_from_intervals(ip.Interval(0, 0)))
        self.assertEqual(certificate.original_columns_zero_free, ())
        self.assertFalse(certificate.is_maximal_for_all_distributions)

    def test_universal_claim_requires_formal_solution(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        certificate = ip.inner_maximality_certificate(
            matrix, rhs, vector_from_intervals(ip.Interval(0, 0))
        )
        self.assertFalse(certificate.is_formal_solution)
        self.assertFalse(certificate.is_maximal_for_all_distributions)


class InnerEstimationIntegrationTests(unittest.TestCase):
    def test_inner_estimation_attaches_a_maximality_certificate(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        result = ip.inner_estimation(matrix, rhs)
        self.assertIsInstance(result.maximality, ip.InnerMaximalityCertificate)
        self.assertEqual(
            result.maximality.distribution,
            result.maximality.distribution.__class__(
                a_quantifiers=('exists',), b_quantifiers=('exists',)
            ),
        )

    def test_estimation_certificate_does_not_overclaim_formality(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        result = ip.inner_estimation(matrix, rhs)
        self.assertTrue(result.is_proven_inner)
        self.assertFalse(result.maximality.is_formal_solution)
        self.assertFalse(result.maximality.is_maximal)

    def test_explicit_distribution_changes_the_characteristic_system(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        united = ip.inner_estimation(matrix, rhs)
        tolerance = ip.inner_estimation(
            matrix,
            rhs,
            distribution=ip.ae_distribution_from_kind(
                ip.TOLERANCE_SOLUTION_SET, 1, 1
            ),
        )
        self.assertEqual(
            united.maximality.characteristic_rhs.a[0], rhs.a[0]
        )
        self.assertEqual(
            tolerance.maximality.characteristic_rhs.a[0], rhs.a[0]
        )
        self.assertLess(
            tolerance.maximality.characteristic_matrix.a[0],
            united.maximality.characteristic_matrix.a[0],
        )

    def test_certificate_for_tolerance_solution_is_formal(self):
        matrix = ip.asinterval([
            [ip.Interval(2, 3), ip.Interval(0, 0)],
            [ip.Interval(0, 0), ip.Interval(4, 5)],
        ])
        rhs = ip.asinterval([ip.Interval(1, 3), ip.Interval(4, 5)])
        solution = asinterval(np.array([
            ip.Interval(0.5, 1.0),
            ip.Interval(1.0, 1.0),
        ], dtype=object))
        certificate = ip.inner_maximality_certificate(
            matrix,
            rhs,
            solution,
            distribution=ip.ae_distribution_from_kind(
                ip.TOLERANCE_SOLUTION_SET, 2, 2
            ),
        )
        self.assertTrue(certificate.is_formal_solution)
        self.assertTrue(certificate.is_maximal)
        self.assertEqual(
            [column.satisfied_condition for column in certificate.columns],
            ['(i)', '(i)'],
        )

    def test_regularity_failure_does_not_hide_certificate_fields(self):
        matrix = ip.asinterval([
            [ip.Interval(0, 2), ip.Interval(1, 3)],
            [ip.Interval(1, 3), ip.Interval(2, 4)],
        ])
        rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)])
        result = ip.inner_estimation(matrix, rhs)
        self.assertFalse(result.is_proven_inner)
        self.assertIsInstance(result.maximality, ip.InnerMaximalityCertificate)
        self.assertGreaterEqual(result.maximality.max_abs_residual, 0.0)


class ProofCarryingFormalAECertificateTests(unittest.TestCase):
    @staticmethod
    def scalar_system():
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        return matrix, rhs

    @staticmethod
    def diagonal_system():
        matrix = ip.asinterval([
            [ip.Interval(2, 3), ip.Interval(0, 0)],
            [ip.Interval(0, 0), ip.Interval(2, 3)],
        ])
        rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(3, 4)])
        return matrix, rhs

    def test_inner_certificate_is_a_generic_certificate(self):
        matrix, rhs = self.scalar_system()
        certificate = ip.proof_carrying_formal_ae_inner_certificate(
            matrix, rhs, [['1/3', '1']]
        )
        self.assertIsInstance(certificate, ip.Certificate)
        self.assertEqual(certificate.claim, ip.FORMAL_AE_INNER_CLAIM)
        self.assertEqual(
            certificate.checker_version, ip.CERTIFICATE_CHECKER_VERSION
        )
        self.assertEqual(
            certificate.inputs_hash,
            ip.canonical_digest(certificate.proof['inputs']),
        )

    def test_exact_scalar_solution_is_certified_as_inner_estimate(self):
        matrix, rhs = self.scalar_system()
        certificate = ip.proof_carrying_formal_ae_inner_certificate(
            matrix, rhs, [['1/3', '1']]
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_formal_solution)
        self.assertTrue(certificate.is_proper)
        self.assertTrue(certificate.is_inner_estimate)
        self.assertEqual(certificate.max_abs_residual, '0')
        self.assertTrue(certificate.is_certified)

    def test_maximality_claim_is_certified_for_zero_free_column(self):
        matrix, rhs = self.scalar_system()
        certificate = ip.proof_carrying_formal_ae_maximality_certificate(
            matrix, rhs, [['1/3', '1']]
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.claim, ip.FORMAL_AE_MAXIMALITY_CLAIM)
        self.assertEqual(certificate.column_conditions, ('(i)',))
        self.assertTrue(certificate.is_maximal)
        self.assertTrue(certificate.is_maximal_for_all_distributions)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_tolerance_distribution_is_certified_with_its_own_solution(self):
        matrix, rhs = self.scalar_system()
        distribution = ip.ae_distribution_from_kind(
            ip.TOLERANCE_SOLUTION_SET, 1, 1
        )
        certificate = ip.proof_carrying_formal_ae_maximality_certificate(
            matrix, rhs, [['1/2', '2/3']], distribution=distribution
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.a_quantifiers, ('forall',))
        self.assertEqual(certificate.b_quantifiers, ('exists',))
        self.assertTrue(certificate.is_inner_estimate)
        self.assertTrue(certificate.is_maximal)
        self.assertTrue(certificate.is_certified)

    def test_two_dimensional_diagonal_system_is_certified(self):
        matrix, rhs = self.diagonal_system()
        certificate = ip.proof_carrying_formal_ae_maximality_certificate(
            matrix, rhs, [['1/3', '1'], ['1', '2']]
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.column_conditions, ('(i)', '(i)'))
        self.assertTrue(certificate.is_formal_solution)
        self.assertTrue(certificate.is_maximal)
        self.assertTrue(certificate.is_certified)

    def test_inner_estimate_without_maximality_is_not_certified_as_maximal(self):
        matrix = ip.asinterval([[ip.Interval(0, 1)]])
        rhs = ip.asinterval([ip.Interval(0, 1)])
        distribution = ip.ae_distribution_from_kind(
            ip.TOLERANCE_SOLUTION_SET, 1, 1
        )
        inner = ip.proof_carrying_formal_ae_inner_certificate(
            matrix, rhs, [['1', '1']], distribution=distribution
        )
        maximal = ip.proof_carrying_formal_ae_maximality_certificate(
            matrix, rhs, [['1', '1']], distribution=distribution
        )
        self.assertTrue(inner.is_certified, inner.check().errors)
        self.assertEqual(inner.column_conditions, (None,))
        self.assertTrue(maximal.is_inner_estimate)
        self.assertFalse(maximal.is_maximal)
        self.assertFalse(maximal.is_certified)

    def test_tampered_solution_with_stale_hash_is_rejected(self):
        matrix, rhs = self.scalar_system()
        certificate = ip.proof_carrying_formal_ae_inner_certificate(
            matrix, rhs, [['1/3', '1']]
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['formal_solution_endpoints'][0][0] = '1'
        certificate = replace(certificate, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_tampered_solution_with_recomputed_hash_is_rejected(self):
        matrix, rhs = self.scalar_system()
        certificate = ip.proof_carrying_formal_ae_inner_certificate(
            matrix, rhs, [['1/3', '1']]
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['formal_solution_endpoints'][0][0] = '1'
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        errors = ' '.join(report.errors)
        self.assertIn('formal solution', errors)
        self.assertIn('is_formal_solution', errors)

    def test_tampered_quantifier_with_recomputed_hash_is_rejected(self):
        matrix, rhs = self.scalar_system()
        certificate = ip.proof_carrying_formal_ae_inner_certificate(
            matrix, rhs, [['1/3', '1']]
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['a_quantifiers'] = ['forall']
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('coefficient quantifiers', ' '.join(report.errors))

    def test_nonzero_residual_tolerance_is_rejected(self):
        matrix, rhs = self.scalar_system()
        with self.assertRaisesRegex(ValueError, 'zero residual tolerance'):
            ip.proof_carrying_formal_ae_inner_certificate(
                matrix, rhs, [['1/3', '1']], tolerance='1/1000'
            )

    def test_incompatible_checker_version_is_rejected(self):
        matrix, rhs = self.scalar_system()
        certificate = replace(
            ip.proof_carrying_formal_ae_inner_certificate(
                matrix, rhs, [['1/3', '1']]
            ),
            checker_version='0.0.0',
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        matrix, rhs = self.scalar_system()
        certificate = ip.proof_carrying_formal_ae_inner_certificate(
            matrix, rhs, [['1/3', '1']]
        )
        report = ip.check_formal_ae_proof(
            certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))

    def test_tampered_column_condition_is_rejected(self):
        matrix, rhs = self.scalar_system()
        certificate = replace(
            ip.proof_carrying_formal_ae_maximality_certificate(
                matrix, rhs, [['1/3', '1']]
            ),
            column_conditions=('(iv)',),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('column conditions', ' '.join(report.errors))

    def test_tampered_properness_flag_is_rejected(self):
        matrix, rhs = self.scalar_system()
        certificate = replace(
            ip.proof_carrying_formal_ae_inner_certificate(
                matrix, rhs, [['1/3', '1']]
            ),
            is_proper=False,
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('is_proper', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
