"""Tests for theorem contracts over Oettli cells and checked-cell prefixes."""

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
    """Return an Oettli orthant-cell proof for the supplied sign pattern."""
    matrix, right_hand_side = scalar_interval_system()
    return ip.rohn_cell_certificate(matrix, right_hand_side, sign_pattern)


def jansson_guarantee_base_certificate(max_cells=None):
    """Return a complete or interrupted checked-cell prefix proof."""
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
            ip.ORTHANT_CELL_THEOREM_CLAIM,
            ip.CELL_ENUMERATION_THEOREM_CLAIM,
            ip.oettli_membership_theorem_certificate,
            ip.rohn_cell_feasibility_theorem_certificate,
            ip.jansson_guarantee_theorem_certificate,
        )
        self.assertTrue(all(item is not None for item in exported))
        self.assertIs(ip.ROHN_THEOREM_CLAIM, ip.ORTHANT_CELL_THEOREM_CLAIM)
        self.assertIs(ip.JANSSON_THEOREM_CLAIM, ip.CELL_ENUMERATION_THEOREM_CLAIM)

    def test_claim_registry_contains_enumeration_contracts(self):
        self.assertEqual(
            ip.SOLVER_THEOREM_CLAIMS[2:5],
            (
                ip.OETTLI_THEOREM_CLAIM,
                ip.ORTHANT_CELL_THEOREM_CLAIM,
                ip.CELL_ENUMERATION_THEOREM_CLAIM,
            ),
        )

    def test_enumeration_facts_name_external_and_excluded_claims(self):
        for claim in (
            ip.OETTLI_THEOREM_CLAIM,
            ip.ORTHANT_CELL_THEOREM_CLAIM,
            ip.CELL_ENUMERATION_THEOREM_CLAIM,
        ):
            with self.subTest(claim=claim):
                facts = ip.solver_theorem_contract_facts(claim)
                self.assertIsInstance(facts, dict)
                self.assertIsInstance(facts['external_hypotheses'], tuple)
                if claim == ip.CELL_ENUMERATION_THEOREM_CLAIM:
                    self.assertEqual(facts['external_hypotheses'], ())
                self.assertTrue(facts['checked_facts'])
                self.assertIn('lp_solver_verification', facts['excluded_claims'])
                self.assertIn(
                    'compiled_kernel_verification', facts['excluded_claims']
                )
                self.assertNotIn('base_checker', facts)

    def test_enumeration_claims_do_not_declare_verification(self):
        for claim in (
            ip.OETTLI_THEOREM_CLAIM,
            ip.ORTHANT_CELL_THEOREM_CLAIM,
            ip.CELL_ENUMERATION_THEOREM_CLAIM,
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
        self.assertEqual(self.contract.external_hypotheses, ())
        self.assertIn('united_solution_set', self.contract.checked_facts)
        self.assertIn(
            'source_radii_nonnegative', self.contract.checked_facts
        )
        self.assertIn(
            'source_system_serialized_exactly', self.contract.checked_facts
        )
        self.assertIn(
            'complete_solution_set_enumeration', self.contract.excluded_claims
        )
        self.assertIn('tolerance_condition_recomputed', self.contract.checked_facts)
        self.assertIn(
            'batch_residual_linkage_recomputed', self.contract.checked_facts
        )

    def test_canonical_linkage_inputs_are_present(self):
        inputs = self.contract.proof['inputs']
        self.assertTrue(inputs['oettli_batch_linkage'])

    def test_tampered_linkage_flag_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['oettli_batch_linkage'] = False
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('oettli batch linkage flag', ' '.join(report.errors))

    def test_missing_linkage_inputs_are_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs'].pop('oettli_batch_linkage', None)
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)

    def test_linkage_is_skipped_for_inconclusive_base(self):
        base = oettli_membership_base_certificate((1.2,))
        contract = ip.oettli_membership_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertNotIn('linkage', ' '.join(report.errors))

    def test_tolerance_kind_is_outside_the_theorem_contract(self):
        matrix, right_hand_side = scalar_interval_system()
        base = ip.oettli_membership_certificate(
            matrix, right_hand_side, [0.5], solution_set_kind='tolerance'
        )
        contract = ip.oettli_membership_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('united solution set', ' '.join(report.errors))
        self.assertTrue(base.is_certified)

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
        self.assertEqual(self.contract.claim, ip.ORTHANT_CELL_THEOREM_CLAIM)

    def test_missing_base_certificate_is_rejected(self):
        contract = replace(self.contract, base_certificate=None)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('no base certificate', ' '.join(report.errors))

    def test_elimination_trace_witness_is_certified(self):
        contract = ip.rohn_cell_feasibility_theorem_certificate(
            self.infeasible_base
        )
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(contract.is_certified)

    def test_multi_step_elimination_trace_is_certified(self):
        matrix = ip.asinterval([
            [ip.Interval(1, 3), ip.Interval(1, 2)],
            [ip.Interval(1, 2), ip.Interval(1, 3)],
        ])
        right_hand_side = ip.asinterval(
            [ip.Interval(1, 2), ip.Interval(1, 2)]
        )
        base = ip.rohn_cell_certificate(matrix, right_hand_side, (-1, -1))
        trace = base.proof['witness']['trace']
        self.assertGreaterEqual(len(trace), 2)
        contract = ip.rohn_cell_feasibility_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_contract_states_elimination_hypothesis_and_exclusions(self):
        self.assertEqual(
            self.contract.theorem_name,
            'oettli_section_9_1_orthant_cell_feasibility',
        )
        self.assertEqual(
            self.contract.conclusion,
            'orthant_cell_feasibility_decided_by_the_witness',
        )
        self.assertEqual(self.contract.external_hypotheses, ())
        for excluded in (
            'rohn_theorem_9_3_1_extremal_hull',
            'global_solution_set_hull_from_one_cell',
            'complete_orthant_enumeration',
        ):
            self.assertIn(excluded, self.contract.excluded_claims)
        self.assertIn(
            'elimination_trace_replayed', self.contract.checked_facts
        )
        self.assertIn(
            'fm_step_soundness_linkage_recomputed',
            self.contract.checked_facts,
        )
        self.assertIn(
            'orthant_oettli_linkage_recomputed',
            self.contract.checked_facts,
        )

    def test_canonical_linkage_inputs_are_present(self):
        self.assertTrue(self.contract.proof['inputs']['fm_step_linkage'])
        self.assertTrue(
            self.contract.proof['inputs']['orthant_oettli_linkage']
        )

    def test_point_witness_skips_linkage_without_errors(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertNotIn('linkage', ' '.join(report.errors))

    def test_trace_witness_verifies_linkage(self):
        contract = ip.rohn_cell_feasibility_theorem_certificate(
            self.infeasible_base
        )
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_tampered_linkage_flag_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['fm_step_linkage'] = False
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('fm step linkage flag', ' '.join(report.errors))

    def test_missing_linkage_inputs_are_rejected(self):
        contract = ip.rohn_cell_feasibility_theorem_certificate(
            self.infeasible_base
        )
        proof = copy.deepcopy(contract.proof)
        proof['inputs'].pop('fm_step_linkage', None)
        tampered = replace(
            contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = tampered.check()
        self.assertFalse(report.is_valid)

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

    def test_claim_does_not_name_the_rohn_extremal_hull_theorem(self):
        self.assertNotIn('rohn', self.contract.claim.lower())
        self.assertNotIn('global', self.contract.claim.lower())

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
        self.assertEqual(self.contract.claim, ip.CELL_ENUMERATION_THEOREM_CLAIM)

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
        self.assertEqual(
            self.contract.theorem_name, 'checked_cell_prefix_sequential_guarantee'
        )
        self.assertEqual(
            self.contract.conclusion, 'sequential_guarantee_from_checked_cells'
        )
        self.assertEqual(self.contract.external_hypotheses, ())
        self.assertNotIn(
            'checked_orthant_cell_witnesses_are_sound',
            self.contract.external_hypotheses,
        )
        self.assertNotIn(
            'distinct_sign_patterns_cover_the_enumerated_cells',
            self.contract.external_hypotheses,
        )
        for excluded in (
            'jansson_stop_theorem',
            'canonical_itertools_product_order',
            'global_hull_before_full_enumeration',
            'complete_solution_set_without_full_enumeration',
        ):
            self.assertIn(excluded, self.contract.excluded_claims)
        self.assertIn(
            'sign_patterns_distinct_and_in_range', self.contract.checked_facts
        )
        self.assertIn(
            'cell_points_batch_linkage_recomputed',
            self.contract.checked_facts,
        )
        self.assertIn(
            'orthant_cell_theorem_contracts_rechecked',
            self.contract.checked_facts,
        )

    def test_canonical_linkage_inputs_are_present(self):
        self.assertTrue(
            self.contract.proof['inputs']['cell_points_batch_linkage']
        )

    def test_feasible_batch_linkage_is_verified(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertNotIn('linkage', ' '.join(report.errors))

    def test_infeasible_only_prefix_skips_linkage_without_errors(self):
        base = jansson_guarantee_base_certificate(max_cells=1)
        contract = ip.jansson_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertNotIn('linkage', ' '.join(report.errors))

    def test_tampered_linkage_flag_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['cell_points_batch_linkage'] = False
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('cell points batch linkage flag', ' '.join(report.errors))

    def test_missing_linkage_inputs_are_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs'].pop('cell_points_batch_linkage', None)
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)

    def test_noncanonical_cell_order_is_accepted(self):
        matrix, right_hand_side = scalar_interval_system()
        cells = [
            ip.rohn_cell_certificate(matrix, right_hand_side, (-1,)),
            ip.rohn_cell_certificate(matrix, right_hand_side, (1,)),
        ]
        base = ip.jansson_guarantee_certificate(matrix, right_hand_side, cells)
        report = base.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(base.is_finally_guaranteed)

    def test_contract_kind_is_no_longer_applicability(self):
        self.assertEqual(
            ip.claim_kind(ip.CELL_ENUMERATION_THEOREM_CLAIM), 'contract'
        )

    def test_exhaustive_patterns_cover_the_orthant(self):
        patterns = {
            tuple(pattern)
            for pattern in self.complete_base.proof['inputs']['sign_patterns']
        }
        self.assertEqual(patterns, {(-1,), (1,)})
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)

    def test_incomplete_prefix_declared_exhaustive_is_rejected(self):
        base = jansson_guarantee_base_certificate(max_cells=1)
        proof = copy.deepcopy(base.proof)
        proof['inputs']['is_exhaustive'] = True
        base = replace(
            base,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        contract = ip.jansson_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('cell pattern coverage', ' '.join(report.errors))

    def test_duplicate_cell_pattern_is_rejected(self):
        matrix, right_hand_side = scalar_interval_system()
        cells = [
            ip.rohn_cell_certificate(matrix, right_hand_side, (1,)),
            ip.rohn_cell_certificate(matrix, right_hand_side, (1,)),
        ]
        base = ip.jansson_guarantee_certificate(matrix, right_hand_side, cells)
        report = base.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn('sign patterns must be distinct', ' '.join(report.errors))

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
