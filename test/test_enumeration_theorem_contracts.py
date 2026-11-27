"""Tests for theorem contracts over Oettli, Rohn and Jansson witnesses."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def scalar_interval_system():
    """Return the one-dimensional interval system used by the witnesses."""
    matrix = ip.asinterval([[ip.Interval(2, 3)]])
    right_hand_side = ip.asinterval([ip.Interval(1, 2)])
    return matrix, right_hand_side


def oettli_membership_base_certificate(point=(0.5,)):
    """Return an Oettli proof for a point inside the scalar system."""
    matrix, right_hand_side = scalar_interval_system()
    return ip.oettli_membership_certificate(
        matrix, right_hand_side, list(point)
    )


def rohn_cell_base_certificate(sign_pattern=(1,)):
    """Return a Rohn cell proof for the supplied sign pattern."""
    matrix, right_hand_side = scalar_interval_system()
    return ip.rohn_cell_certificate(matrix, right_hand_side, sign_pattern)


def jansson_guarantee_base_certificate(max_cells=None):
    """Return a complete or interrupted Jansson guarantee proof."""
    matrix, right_hand_side = scalar_interval_system()
    if max_cells is None:
        return ip.proof_carrying_enumeration(matrix, right_hand_side).guarantee
    return ip.proof_carrying_enumeration(
        matrix, right_hand_side, max_cells=max_cells
    ).guarantee


class EnumerationTheoremContractExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        exported = (
            ip.OETTLI_THEOREM_CLAIM,
            ip.ROHN_THEOREM_CLAIM,
            ip.JANSSON_THEOREM_CLAIM,
            ip.oettli_membership_theorem_certificate,
            ip.rohn_cell_feasibility_theorem_certificate,
            ip.jansson_guarantee_theorem_certificate,
        )
        self.assertTrue(all(item is not None for item in exported))

    def test_claim_registry_contains_enumeration_contracts(self):
        self.assertEqual(
            ip.SOLVER_THEOREM_CLAIMS[2:5],
            (
                ip.OETTLI_THEOREM_CLAIM,
                ip.ROHN_THEOREM_CLAIM,
                ip.JANSSON_THEOREM_CLAIM,
            ),
        )

    def test_enumeration_facts_name_external_and_excluded_claims(self):
        for claim in (
            ip.OETTLI_THEOREM_CLAIM,
            ip.ROHN_THEOREM_CLAIM,
            ip.JANSSON_THEOREM_CLAIM,
        ):
            with self.subTest(claim=claim):
                facts = ip.solver_theorem_contract_facts(claim)
                self.assertIsInstance(facts, dict)
                self.assertTrue(facts['external_hypotheses'])
                self.assertTrue(facts['checked_facts'])
                self.assertIn('lp_solver_verification', facts['excluded_claims'])
                self.assertIn(
                    'compiled_kernel_verification', facts['excluded_claims']
                )
                self.assertNotIn('base_checker', facts)

    def test_enumeration_claims_do_not_declare_verification(self):
        for claim in (
            ip.OETTLI_THEOREM_CLAIM,
            ip.ROHN_THEOREM_CLAIM,
            ip.JANSSON_THEOREM_CLAIM,
        ):
            with self.subTest(claim=claim):
                self.assertIn('theorem', claim)
                self.assertNotIn('verified', claim)


class OettliMembershipTheoremContracts(unittest.TestCase):
    def setUp(self):
        self.base_certificate = oettli_membership_base_certificate()
        self.contract = ip.oettli_membership_theorem_certificate(
            self.base_certificate
        )

    def test_positive_membership_is_certified(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.contract.is_certified)
        self.assertEqual(self.contract.claim, ip.OETTLI_THEOREM_CLAIM)

    def test_contract_states_characterization_hypothesis_and_exclusions(self):
        self.assertEqual(
            self.contract.theorem_name, 'oettli_characterization_membership'
        )
        self.assertEqual(
            self.contract.conclusion,
            'point_belongs_to_the_declared_solution_set',
        )
        self.assertIn(
            'oettli_characterization_matches_the_declared_solution_set',
            self.contract.external_hypotheses,
        )
        self.assertIn(
            'complete_solution_set_enumeration', self.contract.excluded_claims
        )
        self.assertIn('tolerance_condition_recomputed', self.contract.checked_facts)

    def test_valid_nonmembership_is_not_conclusive(self):
        base = oettli_membership_base_certificate((1.2,))
        contract = ip.oettli_membership_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertFalse(contract.is_certified)

    def test_tampered_residual_with_consistent_hashes_is_rejected(self):
        proof = copy.deepcopy(self.base_certificate.proof)
        proof['left_side'][0] += 0.1
        base = replace(self.base_certificate, proof=proof)
        contract = ip.oettli_membership_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'base proof: proof left side does not match recomputation',
            ' '.join(report.errors),
        )

    def test_tampered_conclusion_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['conclusion'] = 'complete_solution_set_proved'
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
            conclusion='complete_solution_set_proved',
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        errors = ' '.join(report.errors)
        self.assertIn('conclusion does not match the theorem contract', errors)
        self.assertIn('certificate conclusion does not match', errors)

    def test_missing_base_certificate_is_rejected(self):
        report = replace(self.contract, base_certificate=None).check()
        self.assertFalse(report.is_valid)
        self.assertIn('no base certificate', ' '.join(report.errors))

    def test_wrong_base_claim_constructor_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'claim does not match the theorem'):
            ip.oettli_membership_theorem_certificate(
                rohn_cell_base_certificate()
            )

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_solver_theorem_contract_proof(
            self.contract, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


class RohnCellFeasibilityTheoremContracts(unittest.TestCase):
    def setUp(self):
        self.feasible_base = rohn_cell_base_certificate((1,))
        self.infeasible_base = rohn_cell_base_certificate((-1,))
        self.contract = ip.rohn_cell_feasibility_theorem_certificate(
            self.feasible_base
        )

    def test_point_witness_is_certified(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.contract.is_certified)
        self.assertEqual(self.contract.claim, ip.ROHN_THEOREM_CLAIM)

    def test_elimination_trace_witness_is_certified(self):
        contract = ip.rohn_cell_feasibility_theorem_certificate(
            self.infeasible_base
        )
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(contract.is_certified)

    def test_contract_states_elimination_hypothesis_and_exclusions(self):
        self.assertEqual(
            self.contract.theorem_name, 'rohn_orthant_cell_decision'
        )
        self.assertEqual(
            self.contract.conclusion, 'cell_feasibility_decided_by_the_witness'
        )
        self.assertIn(
            'fourier_motzkin_elimination_is_sound',
            self.contract.external_hypotheses,
        )
        self.assertIn(
            'complete_orthant_enumeration', self.contract.excluded_claims
        )
        self.assertIn(
            'elimination_trace_replayed', self.contract.checked_facts
        )

    def test_tampered_point_witness_with_consistent_hashes_is_rejected(self):
        proof = copy.deepcopy(self.feasible_base.proof)
        proof['witness']['point'][0] = '10'
        base = replace(self.feasible_base, proof=proof)
        contract = ip.rohn_cell_feasibility_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn('base proof: point witness', ' '.join(report.errors))

    def test_tampered_feasibility_flag_with_consistent_hashes_is_rejected(self):
        base = replace(self.feasible_base, is_feasible=False)
        contract = ip.rohn_cell_feasibility_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'base proof: cell decision flags', ' '.join(report.errors)
        )

    def test_unknown_claim_is_rejected(self):
        contract = replace(self.contract, claim='solver.theorem.unknown_cell.v1')
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('claim has no trusted-base checker', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_solver_theorem_contract_proof(
            self.contract, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


class JanssonGuaranteeTheoremContracts(unittest.TestCase):
    def setUp(self):
        self.complete_base = jansson_guarantee_base_certificate()
        self.contract = ip.jansson_guarantee_theorem_certificate(
            self.complete_base
        )

    def test_complete_enumeration_is_certified(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.contract.is_certified)
        self.assertEqual(self.contract.claim, ip.JANSSON_THEOREM_CLAIM)

    def test_interrupted_enumeration_is_sequentially_guaranteed_only(self):
        base = jansson_guarantee_base_certificate(max_cells=1)
        contract = ip.jansson_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(contract.is_certified)
        self.assertTrue(base.is_sequentially_guaranteed)
        self.assertFalse(base.is_finally_guaranteed)

    def test_contract_states_cell_hypothesis_and_exclusions(self):
        self.assertEqual(self.contract.theorem_name, 'jansson_stop_guarantee')
        self.assertEqual(
            self.contract.conclusion, 'stop_guarantee_from_checked_cell_prefix'
        )
        self.assertIn(
            'checked_rohn_cell_witnesses_are_sound',
            self.contract.external_hypotheses,
        )
        self.assertIn(
            'complete_solution_set_without_full_enumeration',
            self.contract.excluded_claims,
        )
        self.assertIn(
            'processed_cell_witnesses_rechecked', self.contract.checked_facts
        )

    def test_tampered_cell_with_consistent_hashes_is_rejected(self):
        proof = copy.deepcopy(self.complete_base.proof)
        cell = proof['inputs']['cell_certificates'][1]
        cell['proof']['witness']['point'][0] = '10'
        base = replace(
            self.complete_base,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        contract = ip.jansson_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn('base proof: cell 1 has no valid witness', ' '.join(report.errors))

    def test_tampered_final_flag_with_consistent_hashes_is_rejected(self):
        base = replace(
            jansson_guarantee_base_certificate(max_cells=1),
            is_finally_guaranteed=True,
        )
        contract = ip.jansson_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn('base proof: Jansson flags', ' '.join(report.errors))

    def test_missing_base_certificate_is_rejected(self):
        report = replace(self.contract, base_certificate=None).check()
        self.assertFalse(report.is_valid)
        self.assertIn('no base certificate', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_solver_theorem_contract_proof(
            self.contract, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
