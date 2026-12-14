"""Tests for theorem contracts over formal AE inner estimates."""

import copy
from dataclasses import replace
import unittest

import numpy as np

import intvalpy as ip


def scalar_system():
    """Return the scalar system with an exact formal AE solution."""
    matrix = ip.asinterval([[ip.Interval(2, 3)]])
    right_hand_side = ip.asinterval([ip.Interval(1, 2)])
    return matrix, right_hand_side


def inner_base_certificate(solution=(('1/3', '1'),), distribution=None):
    """Build a formal AE inner-estimate proof."""
    matrix, right_hand_side = scalar_system()
    kwargs = {} if distribution is None else {'distribution': distribution}
    return ip.proof_carrying_formal_ae_inner_certificate(
        matrix, right_hand_side, [list(solution[0])], **kwargs
    )


def maximality_base_certificate(solution=(('1/3', '1'),), distribution=None):
    """Build a formal AE inner-maximality proof."""
    matrix, right_hand_side = scalar_system()
    kwargs = {} if distribution is None else {'distribution': distribution}
    return ip.proof_carrying_formal_ae_maximality_certificate(
        matrix, right_hand_side, [list(solution[0])], **kwargs
    )


class FormalAETheoremContractExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        exported = (
            ip.FORMAL_AE_INNER_THEOREM_CLAIM,
            ip.FORMAL_AE_MAXIMALITY_THEOREM_CLAIM,
            ip.formal_ae_inner_theorem_certificate,
            ip.formal_ae_maximality_theorem_certificate,
        )
        self.assertTrue(all(item is not None for item in exported))

    def test_claim_registry_ends_with_formal_ae_contracts(self):
        self.assertEqual(
            ip.SOLVER_THEOREM_CLAIMS[-2:],
            (
                ip.FORMAL_AE_INNER_THEOREM_CLAIM,
                ip.FORMAL_AE_MAXIMALITY_THEOREM_CLAIM,
            ),
        )

    def test_facts_name_external_and_excluded_claims(self):
        for claim, excluded in (
            (ip.FORMAL_AE_INNER_THEOREM_CLAIM, 'maximality_of_the_inner_box'),
            (
                ip.FORMAL_AE_MAXIMALITY_THEOREM_CLAIM,
                'maximality_for_undeclared_quantifier_distributions',
            ),
        ):
            with self.subTest(claim=claim):
                facts = ip.solver_theorem_contract_facts(claim)
                self.assertIsInstance(facts, dict)
                self.assertNotIn(
                    'ae_characterization_matches_the_declared_solution_set',
                    facts['external_hypotheses'],
                )
                self.assertIn('source_data_proper', facts['checked_facts'])
                self.assertIn('max_abs_residual_recomputed', facts['checked_facts'])
                self.assertIn(excluded, facts['excluded_claims'])
                self.assertIn('correctness_of_lp_fe_solver', facts['excluded_claims'])
                self.assertIn(
                    'compiled_kernel_verification', facts['excluded_claims']
                )
                self.assertNotIn('base_checker', facts)

    def test_claims_do_not_declare_verification(self):
        for claim in (
            ip.FORMAL_AE_INNER_THEOREM_CLAIM,
            ip.FORMAL_AE_MAXIMALITY_THEOREM_CLAIM,
        ):
            with self.subTest(claim=claim):
                self.assertIn('theorem', claim)
                self.assertNotIn('verified', claim)


def mixed_quantifier_system():
    """Return a system whose second column changes quantifier by row."""
    matrix = ip.asinterval([
        [ip.Interval(2, 2), ip.Interval(1, 2)],
        [ip.Interval(0, 0), ip.Interval(2, 4)],
    ])
    right_hand_side = ip.asinterval([
        ip.Interval(3, 4), ip.Interval(2, 4)
    ])
    distribution = ip.ae_distribution_from_matrix_quantifiers(
        (('forall', 'exists'), ('forall', 'forall')),
        ('forall', 'exists'),
    )
    return matrix, right_hand_side, distribution


def proper_subset_certificate(rows, solution):
    """Certify maximality with characteristic coefficients equal to ``rows``."""
    matrix = ip.asinterval(np.array([
        [ip.Interval(row[0], row[1], sortQ=False)] for row in rows
    ], dtype=object))
    solution_vector = ip.asinterval(np.array([
        ip.Interval(solution[0], solution[1], sortQ=False)
    ], dtype=object))
    distribution = ip.AEUncertaintyDistribution(
        ('forall',), tuple('exists' for _ in rows)
    )
    return ip.proof_carrying_formal_ae_maximality_certificate(
        matrix, matrix @ solution_vector, solution_vector,
        distribution=distribution,
    )


class FormalAEProperSubsetContracts(unittest.TestCase):
    """Theorem 11.4.2 uses proper inclusion ``⊂``, not strict interior."""

    def test_zero_endpoint_counts_as_proper_subset(self):
        certificate = proper_subset_certificate([[0, 1]], (0, 0))
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.column_conditions, ('(iii)',))
        self.assertTrue(certificate.is_maximal)
        self.assertTrue(report.claim_holds)

    def test_improper_zero_crossing_is_not_a_proper_subset(self):
        certificate = proper_subset_certificate([[1, -1]], (0, 0))
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.column_conditions, (None,))
        self.assertFalse(certificate.is_maximal)
        self.assertFalse(report.claim_holds)

    def test_subset_of_zero_accepts_zero_endpoint(self):
        certificate = proper_subset_certificate([[0, 1], [1, 0]], (1, 2))
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.column_conditions, ('(ii)',))
        self.assertTrue(report.claim_holds)

    def test_chi_witness_accepts_zero_endpoint(self):
        certificate = proper_subset_certificate([[0, 1]], (0, 1))
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.column_conditions, ('(iv)',))
        self.assertTrue(report.claim_holds)

    def test_tampered_proper_subset_condition_is_rejected(self):
        certificate = proper_subset_certificate([[1, -1]], (0, 0))
        proof = copy.deepcopy(certificate.proof)
        certificate = replace(
            certificate,
            column_conditions=('(iii)',),
            is_maximal=True,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('column conditions', ' '.join(report.errors))
        self.assertFalse(certificate.is_certified)


class FormalAEMatrixQuantifierContracts(unittest.TestCase):
    """Only an m x n quantifier matrix accepts definition 5.2.1 systems."""

    def setUp(self):
        matrix, right_hand_side, distribution = mixed_quantifier_system()
        self.certificate = ip.proof_carrying_formal_ae_inner_certificate(
            matrix, right_hand_side, [[1, 1], [1, 1]], distribution=distribution
        )

    def test_mixed_quantifier_matrix_is_certified(self):
        report = self.certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.certificate.is_certified)
        self.assertEqual(
            self.certificate.a_quantifier_matrix,
            (('forall', 'exists'), ('forall', 'forall')),
        )
        self.assertEqual(self.certificate.a_quantifiers, ())

    def test_characteristic_system_uses_per_element_duals(self):
        self.assertEqual(
            self.certificate.characteristic_matrix,
            ((('2', '2'), ('2', '1')), (('0', '0'), ('2', '4'))),
        )
        self.assertEqual(
            self.certificate.characteristic_rhs, (('4', '3'), ('2', '4'))
        )

    def test_tampered_quantifier_matrix_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['a_quantifier_matrix'][0][1] = 'forall'
        tampered = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = tampered.check()
        self.assertFalse(report.is_valid)
        self.assertIn('coefficient quantifier matrix', ' '.join(report.errors))
        self.assertFalse(tampered.is_certified)

    def test_column_uniform_approximations_cannot_certify_the_system(self):
        matrix, right_hand_side, _ = mixed_quantifier_system()
        for column_quantifiers in (('forall', 'forall'), ('forall', 'exists')):
            with self.subTest(column_quantifiers=column_quantifiers):
                distribution = ip.AEUncertaintyDistribution(
                    column_quantifiers, ('forall', 'exists')
                )
                certificate = ip.proof_carrying_formal_ae_inner_certificate(
                    matrix, right_hand_side, [[1, 1], [1, 1]],
                    distribution=distribution,
                )
                self.assertFalse(certificate.is_certified)


class FormalAEInnerTheoremContracts(unittest.TestCase):
    def setUp(self):
        self.base_certificate = inner_base_certificate()
        self.contract = ip.formal_ae_inner_theorem_certificate(
            self.base_certificate
        )

    def test_exact_inner_estimate_is_certified(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.contract.is_certified)
        self.assertEqual(self.contract.claim, ip.FORMAL_AE_INNER_THEOREM_CLAIM)

    def test_contract_states_external_and_excluded_claims(self):
        self.assertEqual(self.contract.theorem_name, 'formal_ae_inner_estimate')
        self.assertEqual(
            self.contract.conclusion, 'inner_box_from_exact_residual_free_system'
        )
        self.assertIn(
            'kaucher_arithmetic_is_sound_for_the_declared_quantifiers',
            self.contract.external_hypotheses,
        )
        self.assertIn(
            'maximality_of_the_inner_box', self.contract.excluded_claims
        )
        self.assertIn('inner_estimate_flag_recomputed', self.contract.checked_facts)
        self.assertIn(
            'formal_ae_core_linkage_recomputed', self.contract.checked_facts
        )

    def test_canonical_linkage_inputs_are_present(self):
        self.assertTrue(self.contract.proof['inputs']['formal_ae_core_linkage'])

    def test_tampered_linkage_flag_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['formal_ae_core_linkage'] = False
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('formal ae core linkage flag', ' '.join(report.errors))

    def test_missing_linkage_inputs_are_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs'].pop('formal_ae_core_linkage', None)
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)

    def test_tolerance_distribution_is_certified_with_its_own_solution(self):
        distribution = ip.ae_distribution_from_kind(
            ip.TOLERANCE_SOLUTION_SET, 1, 1
        )
        base = inner_base_certificate(
            solution=(('1/2', '2/3'),), distribution=distribution
        )
        contract = ip.formal_ae_inner_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(contract.is_certified)
        self.assertEqual(base.a_quantifiers, ('forall',))
        self.assertEqual(base.b_quantifiers, ('exists',))

    def test_tampered_solution_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.base_certificate.proof)
        proof['inputs']['formal_solution_endpoints'][0][0] = '1'
        base = replace(
            self.base_certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        contract = ip.formal_ae_inner_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        errors = ' '.join(report.errors)
        self.assertIn('base proof: formal solution', errors)
        self.assertIn('base proof: is_formal_solution', errors)

    def test_tampered_quantifier_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.base_certificate.proof)
        proof['inputs']['a_quantifiers'] = ['forall']
        base = replace(
            self.base_certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        contract = ip.formal_ae_inner_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'base proof: coefficient quantifiers', ' '.join(report.errors)
        )

    def test_nonzero_residual_tolerance_is_rejected_by_the_base_proof(self):
        matrix, right_hand_side = scalar_system()
        with self.assertRaisesRegex(ValueError, 'zero residual tolerance'):
            ip.proof_carrying_formal_ae_inner_certificate(
                matrix, right_hand_side, [['1/3', '1']], tolerance='1/1000'
            )

    def test_missing_base_certificate_is_rejected(self):
        report = replace(self.contract, base_certificate=None).check()
        self.assertFalse(report.is_valid)
        self.assertIn('no base certificate', ' '.join(report.errors))

    def test_wrong_base_claim_constructor_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'claim does not match the theorem'):
            ip.formal_ae_inner_theorem_certificate(
                maximality_base_certificate()
            )

    def test_unknown_claim_is_rejected(self):
        contract = replace(
            self.contract, claim='solver.theorem.unknown_formal_ae.v1'
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('claim has no trusted-base checker', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_solver_theorem_contract_proof(
            self.contract, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


class FormalAEMaximalityTheoremContracts(unittest.TestCase):
    def setUp(self):
        self.base_certificate = maximality_base_certificate()
        self.contract = ip.formal_ae_maximality_theorem_certificate(
            self.base_certificate
        )

    def test_zero_free_column_maximality_is_certified(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.contract.is_certified)
        self.assertEqual(
            self.contract.claim, ip.FORMAL_AE_MAXIMALITY_THEOREM_CLAIM
        )
        self.assertEqual(self.base_certificate.column_conditions, ('(i)',))

    def test_missing_base_certificate_is_rejected(self):
        report = replace(self.contract, base_certificate=None).check()
        self.assertFalse(report.is_valid)
        self.assertIn('no base certificate', ' '.join(report.errors))

    def test_contract_discharges_theorem_11_4_2_hypothesis(self):
        self.assertEqual(
            self.contract.theorem_name, 'formal_ae_inner_maximality'
        )
        self.assertEqual(
            self.contract.conclusion,
            'maximal_inner_box_from_checked_column_conditions',
        )
        self.assertNotIn(
            'theorem_11_4_2_column_conditions_imply_maximality',
            self.contract.external_hypotheses,
        )
        self.assertIn(
            'formal_ae.inner_maximality.v1', ip.trusted_base_claims()
        )
        self.assertIn(
            'maximality_for_undeclared_quantifier_distributions',
            self.contract.excluded_claims,
        )
        self.assertIn('column_conditions_recomputed', self.contract.checked_facts)
        self.assertIn(
            'formal_ae_core_linkage_recomputed', self.contract.checked_facts
        )

    def test_canonical_linkage_inputs_are_present(self):
        self.assertTrue(self.contract.proof['inputs']['formal_ae_core_linkage'])

    def test_tampered_linkage_flag_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['formal_ae_core_linkage'] = False
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('formal ae core linkage flag', ' '.join(report.errors))

    def test_missing_linkage_inputs_are_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs'].pop('formal_ae_core_linkage', None)
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)

    def test_inner_estimate_without_maximality_is_not_conclusive(self):
        matrix = ip.asinterval([[ip.Interval(0, 1)]])
        right_hand_side = ip.asinterval([ip.Interval(0, 1)])
        distribution = ip.ae_distribution_from_kind(
            ip.TOLERANCE_SOLUTION_SET, 1, 1
        )
        base = ip.proof_carrying_formal_ae_maximality_certificate(
            matrix, right_hand_side, [['1', '1']], distribution=distribution
        )
        contract = ip.formal_ae_maximality_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertFalse(contract.is_certified)
        self.assertEqual(base.column_conditions, (None,))

    def test_tampered_column_condition_with_recomputed_hash_is_rejected(self):
        base = replace(self.base_certificate, column_conditions=('(iv)',))
        contract = ip.formal_ae_maximality_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'base proof: column conditions', ' '.join(report.errors)
        )

    def test_tampered_maximality_flag_with_consistent_binding_is_rejected(self):
        base = replace(self.base_certificate, is_maximal=False)
        contract = ip.formal_ae_maximality_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'base proof: is_maximal does not match', ' '.join(report.errors)
        )

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_solver_theorem_contract_proof(
            self.contract, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
