"""Tests for explicit theorem contracts over already checked solver proofs."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def book_example_preconditioning_certificate():
    """Return the applicable §7.5 preconditioning proof used as a witness."""
    matrix = ip.asinterval(
        [
            [ip.Interval(2, 4), ip.Interval(-2, 1)],
            [ip.Interval(-1, 2), ip.Interval(2, 4)],
        ]
    )
    right_hand_side = ip.asinterval(
        [ip.Interval(1, 2), ip.Interval(1, 2)]
    )
    return ip.precondition_system(matrix, right_hand_side).certificate


def scalar_root_krawczyk_certificate():
    """Return a Krawczyk proof for the root of ``x**2 - 2`` in ``[1, 2]``."""

    def residual(bounds):
        return bounds[0] ** 2 - 2

    def jacobian(bounds):
        return 2 * bounds[0]

    return ip.krawczyk_certificate(
        residual, jacobian, (ip.Interval(1, 2),)
    )


class SolverTheoremContractExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        exported = (
            ip.PRECONDITIONING_THEOREM_CLAIM,
            ip.EXISTENCE_THEOREM_CLAIM,
            ip.SOLVER_THEOREM_CLAIMS,
            ip.solver_theorem_contract_facts,
            ip.check_solver_theorem_contract_proof,
            ip.SolverTheoremContractCertificate,
            ip.build_theorem_contract,
            ip.preconditioning_theorem_certificate,
            ip.krawczyk_uniqueness_theorem_certificate,
        )
        self.assertTrue(all(item is not None for item in exported))

    def test_claim_registry_starts_with_solver_contracts(self):
        self.assertEqual(
            ip.SOLVER_THEOREM_CLAIMS[:2],
            (ip.PRECONDITIONING_THEOREM_CLAIM, ip.EXISTENCE_THEOREM_CLAIM),
        )

    def test_facts_are_fixed_per_claim(self):
        for claim in ip.SOLVER_THEOREM_CLAIMS:
            with self.subTest(claim=claim):
                facts = ip.solver_theorem_contract_facts(claim)
                self.assertIsInstance(facts, dict)
                self.assertIsInstance(facts['external_hypotheses'], tuple)
                self.assertTrue(facts['checked_facts'])
                self.assertIn(
                    'compiled_kernel_verification', facts['excluded_claims']
                )
                self.assertNotIn('base_checker', facts)
        self.assertIsNone(ip.solver_theorem_contract_facts('unknown.claim'))

    def test_theorem_claims_do_not_declare_machine_checked_truth(self):
        for claim in ip.SOLVER_THEOREM_CLAIMS:
            with self.subTest(claim=claim):
                self.assertIn('theorem', claim)
                self.assertNotIn('verified', claim)


class TheoremContractDispatcherContracts(unittest.TestCase):
    def test_dispatch_builds_preconditioning_contract(self):
        base = book_example_preconditioning_certificate()
        contract = ip.build_theorem_contract(base)
        self.assertEqual(contract.claim, ip.PRECONDITIONING_THEOREM_CLAIM)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_dispatch_builds_oettli_contract(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        right_hand_side = ip.asinterval([ip.Interval(1, 2)])
        base = ip.oettli_membership_certificate(matrix, right_hand_side, [0.5])
        contract = ip.build_theorem_contract(base)
        self.assertEqual(contract.claim, ip.OETTLI_THEOREM_CLAIM)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_dispatch_covers_every_solver_theorem_contract(self):
        for claim in ip.SOLVER_THEOREM_CLAIMS:
            specification = ip.solver_theorem_contract_facts(claim)
            with self.subTest(claim=claim):
                stub = type('StubBase', (), {
                    'claim': specification['base_claim'],
                })()
                with self.assertRaises(ValueError) as context:
                    ip.build_theorem_contract(stub)
                self.assertNotIn(
                    'unknown base claim', str(context.exception)
                )

    def test_unknown_base_claim_is_rejected(self):
        stub = type('StubBase', (), {'claim': 'solver.unknown.v1'})()
        with self.assertRaisesRegex(ValueError, 'unknown base claim'):
            ip.build_theorem_contract(stub)

    def test_missing_base_certificate_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown base claim'):
            ip.build_theorem_contract(None)


class TheoremContractForResults(unittest.TestCase):
    def test_preconditioning_envelope_is_unwrapped(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(2, 4), ip.Interval(-2, 1)],
                [ip.Interval(-1, 2), ip.Interval(2, 4)],
            ]
        )
        right_hand_side = ip.asinterval(
            [ip.Interval(1, 2), ip.Interval(1, 2)]
        )
        result = ip.precondition_system(matrix, right_hand_side)
        self.assertIsNone(getattr(result, 'claim', None))
        contract = ip.theorem_contract_for(result)
        self.assertEqual(contract.claim, ip.PRECONDITIONING_THEOREM_CLAIM)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_jansson_enumeration_guarantee_is_unwrapped(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        right_hand_side = ip.asinterval([ip.Interval(1, 2)])
        enumeration = ip.proof_carrying_enumeration(matrix, right_hand_side)
        contract = ip.theorem_contract_for(enumeration)
        self.assertEqual(contract.claim, ip.CELL_ENUMERATION_THEOREM_CLAIM)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)

    def test_oettli_base_passes_through_directly(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        right_hand_side = ip.asinterval([ip.Interval(1, 2)])
        base = ip.oettli_membership_certificate(matrix, right_hand_side, [0.5])
        contract = ip.theorem_contract_for(base)
        self.assertEqual(contract.claim, ip.OETTLI_THEOREM_CLAIM)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_theorem_contract_is_rejected_as_input(self):
        contract = ip.krawczyk_uniqueness_theorem_certificate(
            scalar_root_krawczyk_certificate()
        )
        with self.assertRaisesRegex(ValueError, 'not base proofs'):
            ip.theorem_contract_for(contract)

    def test_unknown_objects_are_rejected(self):
        for foreign in (None, object(), ('x',)):
            with self.subTest(foreign=foreign):
                with self.assertRaisesRegex(ValueError, 'no theorem contract'):
                    ip.theorem_contract_for(foreign)

    def test_unhashable_claim_is_rejected(self):
        foreign = type('Foreign', (), {'claim': ['unhashable']})()
        with self.assertRaisesRegex(ValueError, 'no theorem contract'):
            ip.theorem_contract_for(foreign)


class PreconditioningTheoremContracts(unittest.TestCase):
    def setUp(self):
        self.base_certificate = book_example_preconditioning_certificate()
        self.contract = ip.preconditioning_theorem_certificate(
            self.base_certificate
        )

    def test_applicable_witness_yields_certified_contract(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.contract.is_certified)
        self.assertEqual(self.contract.claim, ip.PRECONDITIONING_THEOREM_CLAIM)

    def test_tampered_linkage_vector_via_builder_is_rejected(self):
        witness = list(self.base_certificate.proof['positive_witness_vector'])
        bad = [value * 100.0 for value in witness]
        contract = ip.preconditioning_theorem_certificate(
            self.base_certificate, k_step_bounded_vector=bad
        )
        report = contract.check()
        self.assertFalse(report.is_valid, report.errors)
        self.assertIn('k-step contraction fails', ' '.join(report.errors))

    def test_zero_linkage_vector_holds(self):
        dimension = len(self.base_certificate.proof['positive_witness_vector'])
        contract = ip.preconditioning_theorem_certificate(
            self.base_certificate, k_step_bounded_vector=[0.0] * dimension
        )
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_deeper_linkage_step_count_holds(self):
        contract = ip.preconditioning_theorem_certificate(
            self.base_certificate, k_step_count=5
        )
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_linkage_builder_rejects_bad_step_count(self):
        for steps in (True, '2', 2.0, -1, None):
            with self.subTest(steps=steps):
                with self.assertRaisesRegex(ValueError, 'k-step count'):
                    ip.preconditioning_theorem_certificate(
                        self.base_certificate, k_step_count=steps
                    )

    def test_linkage_builder_rejects_non_list_vector(self):
        with self.assertRaisesRegex(ValueError, 'k-step bounded vector'):
            ip.preconditioning_theorem_certificate(
                self.base_certificate, k_step_bounded_vector='not-a-vector'
            )

    def test_zero_radius_bound_skips_linkage_without_errors(self):
        matrix = ip.asinterval([[ip.Interval(1, 1)]])
        right_hand_side = ip.asinterval([ip.Interval(0, 0)])
        base = ip.precondition_system(
            matrix, right_hand_side, ip.IDENTITY_PRECONDITIONING
        ).certificate
        self.assertEqual(base.spectral_radius_bound, 0.0)
        contract = ip.preconditioning_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertNotIn('linkage', ' '.join(report.errors))

    def test_contract_states_checked_facts_and_external_hypotheses(self):
        self.assertEqual(
            self.contract.theorem_name,
            'preconditioning_section_7_5_applicability',
        )
        self.assertEqual(
            self.contract.conclusion,
            'preconditioner_applicable_by_section_7_5_condition',
        )
        self.assertIn(
            'positive_vector_bound_implies_condition_7_38',
            self.contract.external_hypotheses,
        )
        self.assertIn(
            'condition_matrix_recomputed_from_rational_inputs',
            self.contract.checked_facts,
        )
        self.assertIn(
            'positive_witness_inequality_checked_exactly',
            self.contract.checked_facts,
        )
        self.assertIn(
            'k_step_contraction_linkage_recomputed',
            self.contract.checked_facts,
        )
        self.assertIn(
            'solution_set_preservation', self.contract.excluded_claims
        )

    def test_canonical_linkage_inputs_are_present(self):
        inputs = self.contract.proof['inputs']
        self.assertTrue(inputs['k_step_linkage'])
        self.assertEqual(
            list(inputs['k_step_bounded_vector']),
            list(self.base_certificate.proof['positive_witness_vector']),
        )
        self.assertEqual(inputs['k_step_count'], 1)

    def test_custom_linkage_instance_holds(self):
        witness = list(
            self.base_certificate.proof['positive_witness_vector']
        )
        contract = ip.preconditioning_theorem_certificate(
            self.base_certificate,
            k_step_bounded_vector=witness,
            k_step_count=2,
        )
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_tampered_linkage_vector_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        bounded = list(proof['inputs']['k_step_bounded_vector'])
        bounded[0] = 4 * bounded[0] if bounded[0] else 1.0
        proof['inputs']['k_step_bounded_vector'] = bounded
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.claim_holds)

    def test_tampered_linkage_flag_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['k_step_linkage'] = False
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('k-step linkage flag', ' '.join(report.errors))

    def test_missing_linkage_inputs_are_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        for key in (
            'k_step_bounded_vector', 'k_step_count', 'k_step_linkage'
        ):
            proof['inputs'].pop(key, None)
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)

    def test_non_integer_linkage_count_is_rejected_by_builder(self):
        for steps in (True, '1', 1.0, -1):
            with self.subTest(steps=steps):
                with self.assertRaisesRegex(ValueError, 'k-step count'):
                    ip.preconditioning_theorem_certificate(
                        self.base_certificate, k_step_count=steps
                    )

    def test_valid_witness_with_failed_condition_is_not_conclusive(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(2, 4), ip.Interval(-2, 1)],
                [ip.Interval(-1, 2), ip.Interval(2, 4)],
            ]
        )
        right_hand_side = ip.asinterval(
            [ip.Interval(1, 2), ip.Interval(1, 2)]
        )
        base = ip.precondition_system(
            matrix, right_hand_side, ip.IDENTITY_PRECONDITIONING
        ).certificate
        contract = ip.preconditioning_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertFalse(contract.is_certified)

    def test_tampered_conclusion_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['conclusion'] = 'unconditional_global_solution'
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
            conclusion='unconditional_global_solution',
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        errors = ' '.join(report.errors)
        self.assertIn('conclusion does not match the theorem contract', errors)
        self.assertIn('certificate conclusion does not match', errors)

    def test_tampered_base_proof_digest_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['base_proof_digest'] = '0' * 64
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
            base_proof_digest='0' * 64,
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('base proof digest does not match', ' '.join(report.errors))

    def test_tampered_base_certificate_with_consistent_hashes_is_rejected(self):
        proof = copy.deepcopy(self.base_certificate.proof)
        proof['condition_matrix'][0][0] += 0.1
        tampered_base = replace(self.base_certificate, proof=proof)
        contract = ip.preconditioning_theorem_certificate(tampered_base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'base proof: condition matrix does not match',
            ' '.join(report.errors),
        )

    def test_missing_base_certificate_is_rejected(self):
        contract = replace(self.contract, base_certificate=None)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('no base certificate', ' '.join(report.errors))

    def test_incompatible_base_checker_version_is_rejected(self):
        base = replace(self.base_certificate, checker_version='0.0.0')
        contract = ip.preconditioning_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('base checker version is incompatible', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_solver_theorem_contract_proof(
            self.contract, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


class KrawczykUniquenessTheoremContracts(unittest.TestCase):
    def setUp(self):
        self.base_certificate = scalar_root_krawczyk_certificate()
        self.contract = ip.krawczyk_uniqueness_theorem_certificate(
            self.base_certificate
        )

    def test_dispatcher_builds_the_same_contract(self):
        contract = ip.build_theorem_contract(self.base_certificate)
        self.assertEqual(contract.claim, self.contract.claim)
        self.assertEqual(contract.inputs_hash, self.contract.inputs_hash)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_root_witness_yields_certified_contract(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.contract.is_certified)
        self.assertEqual(self.contract.claim, ip.EXISTENCE_THEOREM_CLAIM)
        self.assertEqual(
            self.contract.conclusion, 'unique_zero_in_the_supplied_box'
        )

    def test_missing_base_certificate_is_rejected(self):
        contract = replace(self.contract, base_certificate=None)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('no base certificate', ' '.join(report.errors))

    def test_external_hypotheses_name_jacobian_and_fixed_point_theorem(self):
        self.assertIn(
            'supplied_jacobian_box_encloses_the_true_jacobian',
            self.contract.external_hypotheses,
        )
        self.assertIn(
            'krawczyk_fixed_point_theorem', self.contract.external_hypotheses
        )
        self.assertIn(
            'global_uniqueness_outside_the_supplied_box',
            self.contract.excluded_claims,
        )

    def test_canonical_affine_linkage_inputs_are_present(self):
        from fractions import Fraction

        inputs = self.contract.proof['inputs']
        self.assertTrue(inputs['affine_linkage'])
        self.assertEqual(inputs['affine_step_count'], 1)
        base_inputs = self.base_certificate.proof['inputs']
        center = base_inputs['center']
        residual = base_inputs['residual_center']
        expected = [
            str(
                Fraction(center[index])
                + (
                    Fraction(residual[index][0])
                    + Fraction(residual[index][1])
                )
                / 2
            )
            for index in range(len(center))
        ]
        self.assertEqual(list(inputs['affine_translation']), expected)
        self.assertIn(
            'affine_nesting_linkage_recomputed',
            self.contract.checked_facts,
        )

    def test_custom_linkage_step_count_holds(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['affine_step_count'] = 2
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_tampered_linkage_translation_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        translated = list(proof['inputs']['affine_translation'])
        translated[0] = translated[0] + '1'
        proof['inputs']['affine_translation'] = translated
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('linkage translation', ' '.join(report.errors))

    def test_tampered_linkage_flag_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['affine_linkage'] = False
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('affine linkage flag', ' '.join(report.errors))

    def test_missing_linkage_inputs_are_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        for key in (
            'affine_translation', 'affine_step_count', 'affine_linkage'
        ):
            proof['inputs'].pop(key, None)
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)

    def test_linkage_is_skipped_for_inconclusive_base(self):
        base = ip.krawczyk_certificate(
            lambda bounds: bounds[0] ** 2 - 2,
            lambda bounds: 2 * bounds[0],
            (ip.Interval(10, 11),),
        )
        contract = ip.krawczyk_uniqueness_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertNotIn('linkage', ' '.join(report.errors))

    def test_far_box_contract_is_valid_but_not_conclusive(self):
        base = ip.krawczyk_certificate(
            lambda bounds: bounds[0] ** 2 - 2,
            lambda bounds: 2 * bounds[0],
            (ip.Interval(10, 11),),
        )
        contract = ip.krawczyk_uniqueness_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertFalse(contract.is_certified)

    def test_tampered_external_hypotheses_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['external_hypotheses'] = []
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn(
            'external_hypotheses does not match', ' '.join(report.errors)
        )

    def test_tampered_has_solution_flag_is_rejected_through_base_proof(self):
        tampered_base = replace(self.base_certificate, has_solution=False)
        contract = ip.krawczyk_uniqueness_theorem_certificate(tampered_base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn('base proof: has_solution flag', ' '.join(report.errors))

    def test_unknown_claim_is_rejected(self):
        contract = replace(self.contract, claim='solver.theorem.unknown.v1')
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('claim has no trusted-base checker', ' '.join(report.errors))

    def test_wrong_base_claim_constructor_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'claim does not match the theorem'):
            ip.preconditioning_theorem_certificate(self.base_certificate)

    def test_base_certificate_without_inputs_hash_is_rejected(self):
        base = replace(self.base_certificate, inputs_hash='')
        with self.assertRaisesRegex(ValueError, 'no valid inputs hash'):
            ip.krawczyk_uniqueness_theorem_certificate(base)


if __name__ == '__main__':
    unittest.main()
