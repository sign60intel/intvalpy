"""Characterization tests for the certified preconditioning contracts of §7.5."""

import copy
from dataclasses import replace
import unittest

import numpy as np

import intvalpy as ip


def example_7_5_1():
    """Interval system (7.7) used throughout Shary §7.5."""
    matrix = ip.asinterval(
        [
            [ip.Interval(2, 4), ip.Interval(-2, 1)],
            [ip.Interval(-1, 2), ip.Interval(2, 4)],
        ]
    )
    right_hand_side = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
    return matrix, right_hand_side


def endpoint_pairs(matrix):
    return [
        [(float(matrix[row, column].a), float(matrix[row, column].b))
         for column in range(matrix.shape[1])]
        for row in range(matrix.shape[0])
    ]


class PreconditionerConstructionTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()

    def test_strategies_are_enumerated(self):
        self.assertEqual(
            ip.PRECONDITIONING_STRATEGIES,
            (
                ip.INVERSE_MIDPOINT_PRECONDITIONING,
                ip.DIAGONAL_DEV_PRECONDITIONING,
                ip.IDENTITY_PRECONDITIONING,
                ip.CUSTOM_PRECONDITIONING,
            ),
        )

    def test_inverse_midpoint_matches_numeric_inverse(self):
        preconditioner = ip.build_preconditioner(self.matrix)
        np.testing.assert_allclose(preconditioner, np.linalg.inv(self.matrix.mid))

    def test_diagonal_dev_uses_largest_endpoint_magnitude(self):
        preconditioner = ip.build_preconditioner(
            self.matrix, ip.DIAGONAL_DEV_PRECONDITIONING
        )
        np.testing.assert_allclose(preconditioner, np.diag([0.25, 0.25]))

    def test_identity_preconditioner_is_identity(self):
        preconditioner = ip.build_preconditioner(
            self.matrix, ip.IDENTITY_PRECONDITIONING
        )
        np.testing.assert_array_equal(preconditioner, np.eye(2))

    def test_custom_matrix_is_used_verbatim(self):
        custom = np.array([[0.272, 0.044], [-0.028, 0.326]])
        preconditioner = ip.build_preconditioner(
            self.matrix, ip.CUSTOM_PRECONDITIONING, custom
        )
        np.testing.assert_array_equal(preconditioner, custom)

    def test_custom_vector_becomes_a_diagonal_matrix(self):
        preconditioner = ip.build_preconditioner(
            self.matrix, ip.CUSTOM_PRECONDITIONING, np.array([0.5, 0.25])
        )
        np.testing.assert_array_equal(preconditioner, np.diag([0.5, 0.25]))

    def test_explicit_preconditioner_overrides_the_chosen_strategy(self):
        result = ip.precondition_system(
            self.matrix,
            self.rhs,
            ip.DIAGONAL_DEV_PRECONDITIONING,
            preconditioner=np.array([[0.272, 0.044], [-0.028, 0.326]]),
        )
        self.assertEqual(result.certificate.strategy, ip.CUSTOM_PRECONDITIONING)

    def test_custom_strategy_requires_an_explicit_preconditioner(self):
        with self.assertRaisesRegex(ValueError, 'requires an explicit preconditioner'):
            ip.build_preconditioner(self.matrix, ip.CUSTOM_PRECONDITIONING)

    def test_unknown_strategy_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown preconditioning strategy'):
            ip.build_preconditioner(self.matrix, 'spectral')

    def test_singular_midpoint_is_rejected(self):
        singular = ip.asinterval([[ip.Interval(0, 0)]])
        with self.assertRaisesRegex(ValueError, 'singular'):
            ip.build_preconditioner(singular)

    def test_zero_diagonal_deviation_is_rejected(self):
        singular = ip.asinterval(
            [
                [ip.Interval(0, 0), ip.Interval(0, 0)],
                [ip.Interval(0, 0), ip.Interval(2, 3)],
            ]
        )
        with self.assertRaisesRegex(ValueError, 'deviation is zero'):
            ip.build_preconditioner(singular, ip.DIAGONAL_DEV_PRECONDITIONING)

    def test_singular_custom_preconditioner_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'nonsingular'):
            ip.build_preconditioner(
                self.matrix, ip.CUSTOM_PRECONDITIONING, np.ones((2, 2))
            )

    def test_wrong_preconditioner_shape_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'match the matrix order'):
            ip.build_preconditioner(
                self.matrix, ip.CUSTOM_PRECONDITIONING, np.eye(3)
            )

    def test_nonfinite_preconditioner_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'finite'):
            ip.build_preconditioner(
                self.matrix,
                ip.CUSTOM_PRECONDITIONING,
                np.array([[np.nan, 0.0], [0.0, 1.0]]),
            )

    def test_rectangular_matrix_is_rejected(self):
        rectangular = ip.asinterval([[ip.Interval(1, 2), ip.Interval(0, 1)]])
        with self.assertRaisesRegex(ValueError, 'square'):
            ip.precondition_system(
                rectangular, ip.asinterval([ip.Interval(1, 2)])
            )

    def test_rhs_dimension_is_checked(self):
        with self.assertRaisesRegex(ValueError, 'dimension'):
            ip.precondition_system(
                self.matrix, ip.asinterval([ip.Interval(1, 2)])
            )


class ConditionContractTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()

    def test_condition_matrix_matches_the_book_example(self):
        condition, _ = ip.condition_matrix_bound(self.matrix, np.linalg.inv(self.matrix.mid))
        expected = np.array([[15.0, 20.0], [20.0, 15.0]]) / 37.0
        np.testing.assert_allclose(condition, expected)

    def test_spectral_bound_matches_35_over_37(self):
        result = ip.precondition_system(self.matrix, self.rhs)
        self.assertAlmostEqual(result.certificate.spectral_radius_bound, 35.0 / 37.0)
        self.assertTrue(result.certificate.is_applicable)

    def test_wide_matrix_fails_condition_7_38_under_identity(self):
        result = ip.precondition_system(
            self.matrix, self.rhs, ip.IDENTITY_PRECONDITIONING
        )
        self.assertGreater(result.certificate.spectral_radius_bound, 1.0)
        self.assertFalse(result.certificate.is_applicable)

    def test_diagonal_dev_preconditioner_does_not_satisfy_condition(self):
        result = ip.precondition_system(
            self.matrix, self.rhs, ip.DIAGONAL_DEV_PRECONDITIONING
        )
        self.assertAlmostEqual(result.certificate.spectral_radius_bound, 1.0)
        self.assertFalse(result.certificate.is_applicable)

    def test_custom_preconditioner_from_example_7_5_3_is_applicable(self):
        preconditioner = np.array([[0.272, 0.044], [-0.028, 0.326]])
        result = ip.precondition_system(
            self.matrix, self.rhs, preconditioner=preconditioner
        )
        self.assertLess(result.certificate.spectral_radius_bound, 1.0)
        self.assertTrue(result.certificate.is_applicable)

    def test_condition_bound_rejects_wrong_preconditioner_shape(self):
        with self.assertRaisesRegex(ValueError, 'match the matrix order'):
            ip.condition_matrix_bound(self.matrix, np.eye(3))

    def test_condition_bound_rejects_negative_tolerance(self):
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            ip.condition_matrix_bound(
                self.matrix, np.linalg.inv(self.matrix.mid), tolerance=-1.0
            )

    def test_nonfinite_matrix_endpoints_are_rejected(self):
        broken = ip.asinterval([[ip.Interval(float('nan'), float('nan'))]])
        with self.assertRaisesRegex(ValueError, 'finite'):
            ip.precondition_system(broken, ip.asinterval([ip.Interval(1, 2)]))


class TransformedSystemTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()

    def test_inverse_midpoint_gives_unit_midpoint(self):
        result = ip.precondition_system(self.matrix, self.rhs)
        self.assertAlmostEqual(float(result.matrix[0, 0].mid), 1.0)
        self.assertAlmostEqual(float(result.matrix[1, 1].mid), 1.0)
        self.assertAlmostEqual(float(result.matrix[0, 1].mid), 0.0)
        self.assertAlmostEqual(float(result.matrix[1, 0].mid), 0.0)

    def test_transformed_radius_equals_absolute_preconditioner_times_radius(self):
        result = ip.precondition_system(self.matrix, self.rhs)
        preconditioner = result.preconditioner
        expected = np.abs(preconditioner) @ np.asarray(self.matrix.rad, dtype=float)
        actual = np.array(
            [
                [float(result.matrix[row, column].rad) for column in range(2)]
                for row in range(2)
            ]
        )
        np.testing.assert_allclose(actual, expected)

    def test_right_hand_side_is_transformed_exactly(self):
        result = ip.precondition_system(self.matrix, self.rhs)
        preconditioner = result.preconditioner
        expected_center = preconditioner @ np.asarray(self.rhs.mid, dtype=float)
        expected_radius = np.abs(preconditioner) @ np.asarray(self.rhs.rad, dtype=float)
        for index in range(2):
            self.assertAlmostEqual(float(result.right_hand_side[index].mid), expected_center[index])
            self.assertAlmostEqual(float(result.right_hand_side[index].rad), expected_radius[index])

    def test_identity_preconditioner_leaves_the_system_unchanged(self):
        result = ip.precondition_system(
            self.matrix, self.rhs, ip.IDENTITY_PRECONDITIONING
        )
        self.assertEqual(endpoint_pairs(result.matrix), endpoint_pairs(self.matrix))
        self.assertEqual(
            [(float(result.right_hand_side[i].a), float(result.right_hand_side[i].b))
             for i in range(2)],
            [(1.0, 2.0), (1.0, 2.0)],
        )

    def test_diagonal_preconditioner_scales_each_row(self):
        preconditioner = np.diag([0.5, 0.25])
        result = ip.precondition_system(
            self.matrix, self.rhs, preconditioner=preconditioner
        )
        self.assertAlmostEqual(float(result.matrix[0, 1].a), -1.0)
        self.assertAlmostEqual(float(result.matrix[0, 1].b), 0.5)
        self.assertAlmostEqual(float(result.matrix[1, 0].a), -0.25)
        self.assertAlmostEqual(float(result.matrix[1, 0].b), 0.5)

    def test_transformed_intervals_are_proper(self):
        result = ip.precondition_system(self.matrix, self.rhs)
        self.assertTrue(result.matrix.is_proper)
        self.assertTrue(result.right_hand_side.is_proper)

    def test_fractional_endpoints_are_not_truncated(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(2, 3), ip.Interval(0.3, 0.5)],
                [ip.Interval(0, 0), ip.Interval(2, 3)],
            ]
        )
        rhs = ip.asinterval([ip.Interval(0.1, 0.2), ip.Interval(0.1, 0.2)])
        result = ip.precondition_system(matrix, rhs, ip.IDENTITY_PRECONDITIONING)
        self.assertAlmostEqual(float(result.matrix[0, 1].a), 0.3)
        self.assertAlmostEqual(float(result.matrix[0, 1].b), 0.5)

    def test_preconditioner_property_exposes_the_certificate_matrix(self):
        result = ip.precondition_system(self.matrix, self.rhs)
        np.testing.assert_array_equal(result.preconditioner, result.certificate.preconditioner)


class SolutionSetWitnessTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()

    def test_all_vertex_solutions_belong_to_preconditioned_system(self):
        result = ip.precondition_system(self.matrix, self.rhs)
        certificate = result.certificate
        self.assertTrue(certificate.is_inclusion_verified)
        self.assertEqual(certificate.inclusion_failures, 0)

    def test_two_dimensional_system_produces_64_witnesses(self):
        result = ip.precondition_system(self.matrix, self.rhs)
        self.assertEqual(result.certificate.inclusion_witnesses, 64)

    def test_diagonal_preconditioner_preserves_the_solution_set(self):
        result = ip.precondition_system(
            self.matrix, self.rhs, ip.DIAGONAL_DEV_PRECONDITIONING
        )
        certificate = result.certificate
        self.assertTrue(certificate.is_diagonal)
        self.assertTrue(certificate.preserves_solution_set)
        self.assertEqual(certificate.reverse_witnesses, 64)
        self.assertEqual(certificate.reverse_failures, 0)

    def test_identity_preconditioner_preserves_the_solution_set(self):
        result = ip.precondition_system(
            self.matrix, self.rhs, ip.IDENTITY_PRECONDITIONING
        )
        self.assertTrue(result.certificate.preserves_solution_set)

    def test_nondiagonal_preconditioner_skips_the_reverse_check(self):
        result = ip.precondition_system(self.matrix, self.rhs)
        self.assertFalse(result.certificate.is_diagonal)
        self.assertFalse(result.certificate.preserves_solution_set)
        self.assertEqual(result.certificate.reverse_witnesses, 0)

    def test_disabled_witness_checks_record_zero_counts(self):
        result = ip.precondition_system(
            self.matrix, self.rhs, check_witnesses=False
        )
        certificate = result.certificate
        self.assertFalse(certificate.witness_checks_enabled)
        self.assertEqual(certificate.inclusion_witnesses, 0)
        self.assertEqual(certificate.reverse_witnesses, 0)
        self.assertFalse(certificate.is_inclusion_verified)
        self.assertFalse(certificate.preserves_solution_set)
        self.assertTrue(certificate.is_applicable)

    def test_scalar_system_has_four_vertex_witnesses(self):
        result = ip.precondition_system(
            ip.asinterval([[ip.Interval(2, 3)]]),
            ip.asinterval([ip.Interval(1, 2)]),
        )
        self.assertEqual(result.certificate.inclusion_witnesses, 4)
        self.assertEqual(result.certificate.reverse_witnesses, 4)

    def test_a_narrower_target_system_fails_the_witness_check(self):
        narrow_rhs = ip.asinterval([ip.Interval(1.3, 1.4), ip.Interval(1.3, 1.4)])
        witnesses, failures = ip.solution_set_witnesses(
            self.matrix, self.rhs, self.matrix, narrow_rhs
        )
        self.assertEqual(witnesses, 64)
        self.assertGreater(failures, 0)

    def test_four_dimensional_sampling_limit_is_enforced(self):
        matrix = ip.asinterval(
            [[ip.Interval(2, 3) if row == column else ip.Interval(0, 0)
              for column in range(4)] for row in range(4)]
        )
        rhs = ip.asinterval([ip.Interval(1, 2)] * 4)
        with self.assertRaisesRegex(ValueError, 'limited to small systems'):
            ip.precondition_system(matrix, rhs)


class PreconditioningCertificateTests(unittest.TestCase):
    @staticmethod
    def make_certificate(**overrides):
        inputs = {
            'center': [[1.0, 0.0], [0.0, 1.0]],
            'radius': [[0.0, 0.0], [0.0, 0.0]],
            'rhs_center': [0.0, 0.0],
            'rhs_radius': [0.0, 0.0],
        }
        preconditioner = [[1.0, 0.25], [0.0, 1.0]]
        proof = {
            'inputs': inputs,
            'preconditioner': preconditioner,
            'condition_matrix': [[0.0, 0.25], [0.0, 0.0]],
            'spectral_radius_bound': 0.5,
            'positive_witness_vector': [1.0, 1.0],
            'is_diagonal': False,
            'witness_checks_enabled': False,
            'inclusion_witnesses': 0,
            'inclusion_failures': 0,
            'reverse_witnesses': 0,
            'reverse_failures': 0,
        }
        fields = dict(
            claim=ip.PRECONDITIONING_CLAIM,
            proof=proof,
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
            strategy=ip.INVERSE_MIDPOINT_PRECONDITIONING,
            preconditioner=np.array(preconditioner),
            condition_matrix=np.array([[0.0, 0.25], [0.0, 0.0]]),
            spectral_radius_bound=0.5,
            is_applicable=True,
            is_diagonal=False,
            witness_checks_enabled=False,
            inclusion_witnesses=0,
            inclusion_failures=0,
            is_inclusion_verified=False,
            reverse_witnesses=0,
            reverse_failures=0,
            preserves_solution_set=False,
        )
        fields.update(overrides)
        return ip.PreconditioningCertificate(**fields)

    def test_disabled_witnesses_certify_applicability_only(self):
        certificate = self.make_certificate()
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)
        self.assertFalse(certificate.is_inclusion_verified)
        self.assertFalse(certificate.preserves_solution_set)

    def test_disabled_witnesses_cannot_claim_inclusion(self):
        certificate = self.make_certificate(is_inclusion_verified=True)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inclusion flag', ' '.join(report.errors))

    def test_tampered_exact_witness_bound_is_rejected(self):
        certificate = self.make_certificate()
        proof = copy.deepcopy(certificate.proof)
        proof['spectral_radius_bound'] = 0.24999999999999997
        certificate = replace(
            certificate,
            proof=proof,
            spectral_radius_bound=proof['spectral_radius_bound'],
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('positive witness', ' '.join(report.errors))

    def test_nonapplicable_certificate_is_not_certified(self):
        certificate = self.make_certificate(
            spectral_radius_bound=1.5, is_applicable=False
        )
        self.assertFalse(certificate.is_certified)

    def test_unknown_strategy_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown preconditioning strategy'):
            self.make_certificate(strategy='unknown')

    def test_negative_spectral_bound_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'spectral radius bound'):
            self.make_certificate(spectral_radius_bound=-0.1, is_applicable=False)

    def test_inconsistent_applicability_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'applicability'):
            self.make_certificate(spectral_radius_bound=1.5, is_applicable=True)

    def test_negative_witness_counts_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'witness counts'):
            self.make_certificate(inclusion_witnesses=-1)

    def test_failures_cannot_exceed_witnesses(self):
        with self.assertRaisesRegex(ValueError, 'cannot exceed'):
            self.make_certificate(inclusion_witnesses=2, inclusion_failures=3)

    def test_verified_inclusion_cannot_have_failures(self):
        with self.assertRaisesRegex(ValueError, 'cannot be verified'):
            self.make_certificate(
                inclusion_witnesses=1,
                inclusion_failures=1,
                is_inclusion_verified=True,
            )

    def test_solution_set_preservation_requires_a_diagonal_map(self):
        with self.assertRaisesRegex(ValueError, 'diagonal map'):
            self.make_certificate(preserves_solution_set=True)

    def test_reverse_failures_contradict_preservation(self):
        with self.assertRaisesRegex(ValueError, 'diagonal map'):
            self.make_certificate(
                is_diagonal=True, reverse_witnesses=4, reverse_failures=1,
                preserves_solution_set=True,
            )


class ProofCarryingPreconditioningTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()
        self.result = ip.precondition_system(self.matrix, self.rhs)
        self.certificate = self.result.certificate

    def test_solver_result_carries_a_generic_certificate(self):
        self.assertIsInstance(self.certificate, ip.Certificate)
        self.assertEqual(self.certificate.claim, ip.PRECONDITIONING_CLAIM)
        self.assertEqual(
            self.certificate.claim, 'preconditioning.section_7_5_applicability.v1'
        )
        self.assertEqual(
            self.certificate.checker_version, ip.CERTIFICATE_CHECKER_VERSION
        )
        self.assertIn('positive_witness_vector', self.certificate.proof)

    def test_independent_checker_accepts_a_real_proof(self):
        report = self.certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.certificate.is_certified)

    def test_disabled_witnesses_do_not_assert_inclusion(self):
        result = ip.precondition_system(
            self.matrix, self.rhs, check_witnesses=False
        )
        certificate = result.certificate
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertFalse(certificate.is_inclusion_verified)
        self.assertFalse(certificate.preserves_solution_set)

    def test_exact_checker_rejects_a_bound_below_the_rational_requirement(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['spectral_radius_bound'] -= 1e-12
        certificate = replace(
            self.certificate,
            proof=proof,
            spectral_radius_bound=proof['spectral_radius_bound'],
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('positive witness', ' '.join(report.errors))

    def test_valid_proof_of_a_nonapplicable_system_is_not_certified(self):
        certificate = ip.precondition_system(
            self.matrix, self.rhs, ip.IDENTITY_PRECONDITIONING
        ).certificate
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertFalse(certificate.is_certified)

    def test_tampered_condition_matrix_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['condition_matrix'][0][0] += 1.0
        certificate = replace(self.certificate, proof=proof)
        self.assertFalse(certificate.is_certified)
        self.assertIn('condition matrix', certificate.check().errors[0])

    def test_changed_inputs_with_stale_hash_are_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['center'][0][0] += 1.0
        certificate = replace(self.certificate, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_incompatible_checker_version_is_rejected(self):
        certificate = replace(self.certificate, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_tampered_witness_counts_are_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inclusion_failures'] = 1
        certificate = replace(self.certificate, proof=proof)
        self.assertFalse(certificate.is_certified)
        self.assertIn('inclusion_failures', ' '.join(certificate.check().errors))

    def test_expected_inputs_hash_is_enforced_by_the_checker(self):
        report = ip.check_preconditioning_proof(
            self.certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


class PublicApiTests(unittest.TestCase):
    def test_new_api_is_exported(self):
        for exported in (
            ip.INVERSE_MIDPOINT_PRECONDITIONING,
            ip.DIAGONAL_DEV_PRECONDITIONING,
            ip.IDENTITY_PRECONDITIONING,
            ip.CUSTOM_PRECONDITIONING,
            ip.PRECONDITIONING_STRATEGIES,
            ip.Certificate,
            ip.PRECONDITIONING_CLAIM,
            ip.CERTIFICATE_CHECKER_VERSION,
            ip.canonical_digest,
            ip.check_preconditioning_proof,
            ip.PreconditioningCertificate,
            ip.PreconditioningResult,
            ip.build_preconditioner,
            ip.precondition_system,
            ip.condition_matrix_bound,
            ip.solution_set_witnesses,
        ):
            self.assertIsNotNone(exported)


if __name__ == '__main__':
    unittest.main()
