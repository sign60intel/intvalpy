"""Tests for the single proof-checker trusted base."""

from dataclasses import fields, replace
import unittest

import intvalpy as ip
import intvalpy.kernel.proof_carrying as proof_carrying


def centered_form_certificate():
    """Return a small accepted proof-carrying certificate."""
    x_coordinate, = ip.interval_variables('x_coordinate')
    return ip.centered_form_certificate(
        x_coordinate ** 2 - 2, (ip.Interval(1, 2),)
    )


class TrustedBaseRegistry(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.trusted_base_claims,
            ip.trusted_base_checkers,
            ip.trusted_base_boundary_facts,
            ip.check_certificate_by_trusted_base,
        ):
            self.assertIsNotNone(exported)

    def test_every_proof_carrying_claim_is_registered(self):
        expected = {
            ip.PRECONDITIONING_CLAIM,
            ip.EXISTENCE_UNIQUENESS_CLAIM,
            ip.OETTLI_MEMBERSHIP_CLAIM,
            ip.ROHN_CELL_CLAIM,
            ip.JANSSON_GUARANTEE_CLAIM,
            ip.SUBDIVISION_GUARANTEE_CLAIM,
            ip.FORMAL_AE_INNER_CLAIM,
            ip.FORMAL_AE_MAXIMALITY_CLAIM,
            ip.EXPRESSION_INCLUSION_CLAIM,
            ip.EXPRESSION_CENTERED_FORM_CLAIM,
            ip.EXPRESSION_SLOPE_FORM_CLAIM,
            ip.EXPRESSION_BICENTRIC_FORM_CLAIM,
            ip.EXPRESSION_POLYNOMIAL_CORE_CLAIM,
            ip.INTERVAL_SUBDISTRIBUTIVITY_CLAIM,
            ip.POLYNOMIAL_DAG_WIDTH_CLAIM,
            ip.SPLIT_REFINEMENT_ENCLOSURE_CLAIM,
            ip.MULTI_BOX_HULL_ENCLOSURE_CLAIM,
            ip.INTERVAL_WIDTH_ADDITIVITY_CLAIM,
            ip.FAMILY_HULL_MONOTONICITY_CLAIM,
            ip.FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM,
            ip.BOX_LATTICE_LAWS_CLAIM,
            ip.POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM,
            ip.SPLIT_HULL_EQUALITY_CLAIM,
            ip.SPLIT_WIDTH_ADDITIVITY_CLAIM,
            ip.FAMILY_HULL_JOIN_OF_TWO_CLAIM,
            ip.SPLIT_TREE_HULL_EQUALITY_CLAIM,
            ip.INTERVAL_INCLUSION_ORDER_LAWS_CLAIM,
            ip.INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM,
            ip.INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM,
            ip.INTERVAL_LATTICE_DUALITY_CLAIM,
            ip.INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM,
            ip.INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM,
            ip.RATIONAL_MIDPOINT_BISECTION_CLAIM,
            ip.INTERVAL_WIDTH_MONO_CLAIM,
            ip.ADD_PROPER_CLAIM,
            ip.FAMILY_HULL_CONTAINS_MEMBER_CLAIM,
            ip.SPLIT_BOXES_SUBSET_PARENT_CLAIM,
            ip.INCLUDED_TRANSITIVE_CLAIM,
            ip.RATIONAL_DIVISION_ZERO_FREE_CLAIM,
            ip.IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM,
            ip.ZERO_FREE_PRODUCT_NONZERO_CLAIM,
            ip.IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM,
            ip.NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM,
            ip.DECORATED_MUL_BOUNDARY_POLICY_CLAIM,
            ip.IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM,
            ip.DECORATED_ADD_BOUNDARY_POLICY_CLAIM,
            ip.POSITIVE_PROPER_NEGATIVE_POWER_CLAIM,
            ip.NEGATIVE_PROPER_NATURAL_POWER_CLAIM,
            ip.ZERO_FREE_IMPROPER_DIVISION_CLAIM,
            ip.NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM,
            ip.PROPER_ZERO_DIVISOR_BOUNDARY_CLAIM,
            ip.PROPER_ZERO_INVERSE_BOUNDARY_CLAIM,
            ip.TRUE_ZERO_INTERVAL_DIVISION_CLAIM,
            ip.KAUCHER_ZERO_DIVISOR_IFF_CLAIM,
            ip.BINARY64_POSITIVE_NORMAL_DECODE_CLAIM,
            ip.BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM,
            ip.BINARY64_POSITIVE_NORMAL_ADDITION_CLAIM,
            ip.BINARY64_NEGATIVE_NORMAL_ADDITION_CLAIM,
            ip.BINARY64_POSITIVE_SAME_BINADE_ADDITION_CLAIM,
            ip.BINARY64_NEGATIVE_NORMAL_SUBTRACTION_CLAIM,
            ip.BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM,
            ip.BINARY64_POSITIVE_SAME_BINADE_SUBTRACTION_POSITIVE_CLAIM,
            ip.BINARY64_POSITIVE_NORMAL_SUBTRACTION_NEGATIVE_CLAIM,
            ip.BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM,
            ip.BINARY64_POSITIVE_SAME_BINADE_MULTIPLICATION_CLAIM,
            ip.BINARY64_NEGATIVE_NORMAL_DIVISION_CLAIM,
            ip.BINARY64_POSITIVE_SAME_BINADE_DIVISION_CLAIM,
            ip.BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_CLAIM,
            ip.BINARY64_POSITIVE_NORMAL_ZERO_DIFFERENCE_CLAIM,
            ip.BINARY64_MIXED_SIGN_ZERO_SUM_CLAIM,
            ip.BINARY64_MIXED_SIGN_ADDITION_POSITIVE_CLAIM,
            ip.BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM,
            ip.BINARY64_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM,
            ip.BINARY64_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM,
            ip.BINARY64_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM,
            ip.BINARY64_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM,
            ip.BINARY64_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM,
            ip.BINARY64_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM,
            ip.BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_ADDITION_CLAIM,
            ip.BINARY64_CROSS_BINADE_NEGATIVE_ADDITION_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_ADDITION_CLAIM,
            ip.BINARY64_CROSS_BINADE_SUBTRACTION_POSITIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_NEGATIVE_SUBTRACTION_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_CLAIM,
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_POSITIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_POSITIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM,
            ip.BINARY64_CROSS_BINADE_MULTIPLICATION_CLAIM,
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM,
            ip.BINARY64_CROSS_BINADE_DIVISION_CLAIM,
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_MULTIPLICATION_CLAIM,
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_DIVISION_CLAIM,
            ip.BINARY64_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM,
            ip.BINARY64_POSITIVE_NORMAL_SUBTRACTION_CLAIM,
            ip.BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM,
            ip.BINARY64_POSITIVE_NORMAL_DIVISION_CLAIM,
            ip.BINARY64_ZERO_SUBNORMAL_CLAIM,
            ip.BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM,
            ip.BINARY64_INFINITY_NAN_EXCLUSION_CLAIM,
            ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM,
            ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            ip.SQRT_OUTWARD_ROUNDING_CLAIM,
            ip.EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            ip.EXP_OUTWARD_ROUNDING_CLAIM,
            ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM,
            ip.LOG_OUTWARD_ROUNDING_CLAIM,
            ip.COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            ip.COS_OUTWARD_ROUNDING_CLAIM,
            ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            ip.SIN_OUTWARD_ROUNDING_CLAIM,
            ip.SIN_COS_PERIOD_REDUCTION_CLAIM,
            ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM,
            ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM,
            ip.SIN_COS_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.SIN_COS_MONOTONE_RING_CLAIM,
            ip.SIN_COS_MONOTONE_RING_Q_CLAIM,
            ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM,
            ip.EXP_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.EXP_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.LOG_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.SQRT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.SQRT_TIGHT_OUTWARD_ENCLOSURE_CLAIM,
            ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
            ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM,
            ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM,
            ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
            ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM,
            ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
            ip.END_TO_END_PIPELINE_CLAIM,
            ip.REGRESSION_BASELINE_CLAIM,
            ip.KERNEL_ARITHMETIC_CLAIM,
            ip.KERNEL_INCLUSION_CLAIM,
            ip.KERNEL_KAUCHER_LAW_CLAIM,
            ip.KERNEL_ZERO_DIVISOR_CLAIM,
            ip.KERNEL_LATTICE_LAW_CLAIM,
            ip.KERNEL_OUTWARD_FUNCTION_CLAIM,
            ip.KERNEL_OUTWARD_ARITHMETIC_CLAIM,
            ip.KERNEL_ROUNDING_CONTEXT_CLAIM,
            ip.KERNEL_STAGE5_REFERENCE_CLAIM,
            ip.KERNEL_BRIDGE_CLAIM,
            ip.INTERVAL_NORM_MONOTONE_CLAIM,
            ip.INTERVAL_METRIC_AXIOMS_CLAIM,
            ip.NEUMANN_REGULARITY_CLAIM,
            ip.NEUMANN_INVERSE_BOUND_CLAIM,
            ip.M_MATRIX_NORMALIZED_CLAIM,
            ip.H_MATRIX_REGULAR_CLAIM,
            ip.STRONG_NONSINGULARITY_CLAIM,
            ip.TOLERANCE_RECOGNIZING_FUNCTIONAL_CLAIM,
            ip.TOLERANCE_INCONSISTENCY_CLAIM,
            ip.TOLERANCE_ROW_VERTEX_CLAIM,
            ip.TOLERANCE_ROHN_CLAIM,
            ip.TOLERANCE_CORRECTION_CLAIM,
            ip.TOLERANCE_BOX_RADIUS_CLAIM,
            ip.GRAY_ENUMERATION_CLAIM,
            ip.BRANCH_AND_BOUND_BOUNDS_CLAIM,
            ip.AE_CHARACTERIZATION_CLAIM,
            ip.AE_MODULUS_CLAIM,
            ip.AE_ORTHANT_CLAIM,
            ip.CONTROLLABLE_MIDPOINT_CLAIM,
            ip.AE_KAUCHER_CLAIM,
            ip.NEUMANN_INITIAL_ESTIMATE_CLAIM,
            ip.LAKAEV_MULTIPLICATION_CLAIM,
            ip.LAKEEV_NOSKOV_CLAIM,
            ip.CONTROLLABLE_ORTHANT_CLAIM,
            ip.KAUCHER_ORDERED_GROUP_CLAIM,
            ip.FORMAL_AE_INNER_ESTIMATE_CLAIM,
            ip.CENTERED_FORM_ENCLOSURE_CLAIM,
            ip.KRAWCZYK_UNIQUENESS_CORE_CLAIM,
            ip.ROHN_EXTREMAL_CORE_CLAIM,
            ip.ABSOLUTE_REGULARITY_CLAIM,
            ip.BECK_CHARACTERIZATION_CLAIM,
            ip.TOLERANCE_FORMAL_INNER_CLAIM,
            ip.NONNEGATIVE_SOLUTION_BOX_CLAIM,
            ip.NARROW_FORMAL_SOLUTION_CLAIM,
            ip.KRAWCZYK_METRIC_CONTRACTION_CLAIM,
            ip.POLYNOMIAL_DAG_LIPSCHITZ_CLAIM,
            ip.COMPLEX_INTERVAL_MAIN_CLAIM,
            ip.PARAMETER_CORRECTION_CLAIM,
            ip.MAYER_WARNKE_CORE_CLAIM,
            ip.HBR_PARAMETERS_CORE_CLAIM,
            ip.ALEFELD_SCHUR_CLAIM,
            ip.M_MATRIX_SOLUTION_SIGN_CLAIM,
            ip.STATIONARY_SPLITTING_CLAIM,
            ip.H_MATRIX_RADIUS_CLAIM,
            ip.STRONG_H_MATRIX_CLAIM,
            ip.BECK_NONSINGULARITY_CLAIM,
            ip.NEWTON_ZERO_UNIQUENESS_CLAIM,
            ip.HANSEN_SENGUPTA_CORE_CLAIM,
            ip.BAUMANN_VERTEX_SIGN_CLAIM,
            ip.ZYUZIN_FORMAL_CONTRACTION_CLAIM,
            ip.CENTERED_INNER_CLAIM,
            ip.SUBDIFF_CONE_CLAIM,
            ip.GAUSS_SEIDEL_LIMIT_CLAIM,
            ip.GLOBOPT_WIDTH_CLAIM,
            ip.GLOBOPT_CONVERGENCE_CLAIM,
            ip.FORMAL_UNITED_CLAIM,
            ip.FORMAL_NEWTON_INCLUSION_CLAIM,
            ip.FORMAL_NEWTON_FIXED_POINT_CLAIM,
            ip.KRAWCZYK_EXISTENCE_CORE_CLAIM,
            ip.SUBDIVISION_SOLUTION_CORE_CLAIM,
            ip.NONNEGATIVE_HULL_CORE_CLAIM,
            ip.INTERVAL_METRIC_PROPERTIES_CLAIM,
            ip.KRAWCZYK_STRONG_REGULARITY_CLAIM,
            ip.AE_ORTHANT_VERTEX_CLAIM,
            ip.RATIONAL_DIVISION_DAG_CLAIM,
            ip.BAUMANN_NECESSITY_CLAIM,
            ip.HULL_NONPOSITIVE_CORE_CLAIM,
            ip.FORMAL_TOLERANCE_NONLINEAR_CLAIM,
            ip.PARAMETER_CORRECTION_GENERAL_CLAIM,
            ip.POLYHEDRAL_VERTEX_CORE_CLAIM,
            ip.KAUCHER_SUBDISTRIBUTIVITY_CLAIM,
            ip.BAUMANN_CENTER_CORE_CLAIM,
            ip.KAUCHER_STRICT_MONOTONICITY_CLAIM,
            ip.OETTLI_SUFFICIENT_CORE_CLAIM,
            ip.BRIDGE_CASE_CORE_CLAIM,
            ip.PRECONDITIONING_CORE_CLAIM,
            ip.PRECONDITIONING_ITERATE_CORE_CLAIM,
            ip.KRAWCZYK_ITERATION_CORE_CLAIM,
            ip.KRAWCZYK_NSTEP_CORE_CLAIM,
            ip.AFFINE_NSTEP_CORE_CLAIM,
            ip.OETTLI_CORE_CLAIM,
            ip.OETTLI_BATCH_CORE_CLAIM,
            ip.ORTHANT_ELIMINATION_CORE_CLAIM,
            ip.FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
            ip.ELIMINATION_TRACE_CORE_CLAIM,
            ip.OETTLI_ORTHANT_CORE_CLAIM,
            ip.SUBDIVISION_HULL_CORE_CLAIM,
            ip.FORMAL_AE_CORE_CLAIM,
        }
        expected.update(ip.SOLVER_THEOREM_CLAIMS)
        self.assertEqual(set(ip.trusted_base_claims()), expected)

    def test_registered_checkers_live_in_the_checker_module(self):
        for claim, checker in ip.trusted_base_checkers().items():
            with self.subTest(claim=claim):
                self.assertTrue(callable(checker))
                self.assertEqual(
                    checker.__module__, 'intvalpy.kernel.proof_carrying'
                )

    def test_no_registered_claim_is_labelled_verified(self):
        for claim in ip.trusted_base_claims():
            with self.subTest(claim=claim):
                self.assertNotIn('verified', claim)

    def test_registry_snapshot_does_not_mutate_the_trusted_base(self):
        snapshot = ip.trusted_base_checkers()
        snapshot.clear()
        self.assertEqual(
            set(ip.trusted_base_claims()),
            set(proof_carrying._TRUSTED_BASE_CHECKERS),
        )
        self.assertTrue(ip.trusted_base_claims())

    def test_checker_snapshot_is_reusable_after_mutation(self):
        snapshot = ip.trusted_base_checkers()
        checker = snapshot[ip.EXPRESSION_CENTERED_FORM_CLAIM]
        certificate = centered_form_certificate()
        report = checker(certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_unknown_claim_is_rejected(self):
        certificate = ip.Certificate(
            'pipeline.unregistered.v1',
            {'inputs': {}},
            ip.CERTIFICATE_CHECKER_VERSION,
            ip.canonical_digest({}),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertEqual(report.errors, ('claim has no trusted-base checker',))
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)

    def test_non_string_claim_is_rejected(self):
        certificate = ip.Certificate(
            None,
            {'inputs': {}},
            ip.CERTIFICATE_CHECKER_VERSION,
            ip.canonical_digest({}),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertEqual(report.errors, ('claim has no trusted-base checker',))

    def test_expected_inputs_hash_is_forwarded(self):
        certificate = centered_form_certificate()
        accepted = ip.check_certificate_by_trusted_base(
            certificate, certificate.inputs_hash
        )
        self.assertTrue(accepted.is_valid, accepted.errors)
        rejected = ip.check_certificate_by_trusted_base(
            certificate, '0' * 64
        )
        self.assertFalse(rejected.is_valid)
        self.assertIn('expected inputs', ' '.join(rejected.errors))

    def test_boundary_declares_external_hypotheses_and_exclusions(self):
        boundary = ip.trusted_base_boundary_facts()
        self.assertEqual(boundary['checker_module'], 'intvalpy.kernel.proof_carrying')
        self.assertIn('check_certificate_by_trusted_base', boundary['decision_rule'])
        self.assertTrue(boundary['external_hypotheses'])
        self.assertIn(
            'other_transcendental_paths_are_outside_machine_checked_kernel_scope',
            boundary['external_hypotheses'],
        )
        self.assertNotIn(
            'rational_enclosures_for_exp_log_sin_and_cos_are_sound',
            boundary['external_hypotheses'],
        )
        self.assertEqual(
            boundary['external_hypotheses'],
            (
                'legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path',
                'other_transcendental_paths_are_outside_machine_checked_kernel_scope',
            ),
        )
        self.assertNotIn(
            'proof_inputs_faithfully_serialize_the_mathematical_objects',
            boundary['external_hypotheses'],
        )
        self.assertNotIn(
            'cython_conformance_is_a_regression_bridge_not_a_kernel_proof',
            boundary['external_hypotheses'],
        )
        self.assertIn(
            'machine_checked_transcendental_theorems',
            boundary['excluded_claims'],
        )
        self.assertIn('verified_compiled_kernel', boundary['excluded_claims'])
        for excluded in (
            'machine_checked_series_remainders',
            'verified_libm_conformance',
            'global_argument_reduction',
        ):
            self.assertIn(excluded, boundary['excluded_claims'])
        self.assertIn(
            'solver_decides_its_own_acceptance', boundary['excluded_claims']
        )
        attestation = boundary['stage5_native_attestation']
        self.assertEqual(attestation['claim'], ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM)
        self.assertEqual(attestation['pin'], 'STAGE5_NATIVE_BUILD_PIN')
        self.assertIn('proof.inputs', attestation['channel'])

    def test_boundary_snapshot_does_not_mutate_the_specification(self):
        boundary = ip.trusted_base_boundary_facts()
        boundary['excluded_claims'] = ()
        self.assertTrue(ip.trusted_base_boundary_facts()['excluded_claims'])


class CertificateDelegation(unittest.TestCase):
    def test_accepted_certificate_is_still_accepted(self):
        certificate = centered_form_certificate()
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_unknown_claim_is_rejected_by_certificate_check(self):
        certificate = replace(
            centered_form_certificate(), claim='pipeline.unregistered.v1'
        )
        report = certificate.check()
        self.assertEqual(report.errors, ('claim has no trusted-base checker',))
        self.assertFalse(certificate.is_certified)

    def test_every_proof_carrying_class_consults_the_registry(self):
        classes = [
            value
            for value in vars(ip).values()
            if isinstance(value, type)
            and issubclass(value, ip.Certificate)
            and value is not ip.Certificate
            and hasattr(value, 'check')
        ]
        self.assertEqual(len(classes), 20)
        claims = tuple(ip.trusted_base_claims())
        calls = []

        def spy(certificate, expected_inputs_hash=None):
            calls.append((certificate.claim, expected_inputs_hash))
            return ip.CertificateCheck(True, (), True)

        original = dict(proof_carrying._TRUSTED_BASE_CHECKERS)
        try:
            proof_carrying._TRUSTED_BASE_CHECKERS.update(
                {claim: spy for claim in original}
            )
            for certificate_class in classes:
                with self.subTest(certificate_class=certificate_class.__name__):
                    certificate = object.__new__(certificate_class)
                    object.__setattr__(certificate, 'claim', claims[0])
                    object.__setattr__(
                        certificate, 'checker_version', ip.CERTIFICATE_CHECKER_VERSION
                    )
                    object.__setattr__(certificate, 'inputs_hash', '')
                    object.__setattr__(certificate, 'proof', {'inputs': {}})
                    self.assertTrue(certificate.is_certified)
        finally:
            proof_carrying._TRUSTED_BASE_CHECKERS.clear()
            proof_carrying._TRUSTED_BASE_CHECKERS.update(original)

        self.assertEqual(len(calls), len(classes))
        self.assertTrue(all(claim == claims[0] for claim, _ in calls))
        self.assertTrue(all(expected is None for _, expected in calls))

    def test_proof_carrying_class_default_claims_are_registered(self):
        registered = set(ip.trusted_base_claims())
        checked = 0
        for value in vars(ip).values():
            if not (
                isinstance(value, type)
                and issubclass(value, ip.Certificate)
                and value is not ip.Certificate
                and hasattr(value, 'check')
            ):
                continue
            claim_fields = [
                field.default
                for field in fields(value)
                if field.name == 'claim'
                and isinstance(field.default, str)
                and field.default
            ]
            for claim in claim_fields:
                with self.subTest(certificate_class=value.__name__, claim=claim):
                    self.assertIn(claim, registered)
                    checked += 1
        self.assertGreaterEqual(checked, 13)


if __name__ == '__main__':
    unittest.main()
