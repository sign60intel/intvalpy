"""Tests for theorem contracts over PSS/PPS subdivision guarantees."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def shary_two_dimensional_system():
    """Return the row-homogeneous benchmark system with an exact hull."""
    return ip.Shary_system(2)


def refining_three_dimensional_system():
    """Return a system whose vertex hull refines over several PSS steps."""
    midpoint = [
        [1.690525703800356, -0.4659373705408328, 0.0328201636785844],
        [0.40751628299650783, -0.7889230286257386, 0.00206557290594813],
        [-0.0008903858579313628, -1.7547243063454208, 1.0176580056634932],
    ]
    radius = [
        [0.0900747773879324, 0.09381434609501395, 0.025732239179358175],
        [0.07579490612951274, 0.03920346227874705, 0.03641236180088199],
        [0.21798621187361858, 0.08318704678378318, 0.018582135793055763],
    ]
    rhs_midpoint = [0.2744599237599636, -1.5265245318698402, 1.6506996911864755]
    rhs_radius = [0.030867107091271606, 0.07742798865727762, 0.4058144441522224]
    matrix = ip.asinterval([
        [
            ip.Interval(midpoint[row][column] - radius[row][column],
                        midpoint[row][column] + radius[row][column])
            for column in range(3)
        ]
        for row in range(3)
    ])
    right_hand_side = ip.asinterval([
        ip.Interval(rhs_midpoint[index] - rhs_radius[index],
                    rhs_midpoint[index] + rhs_radius[index])
        for index in range(3)
    ])
    return matrix, right_hand_side


class SubdivisionTheoremContractExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        exported = (
            ip.SUBDIVISION_THEOREM_CLAIM,
            ip.subdivision_guarantee_theorem_certificate,
        )
        self.assertTrue(all(item is not None for item in exported))

    def test_claim_registry_contains_subdivision_contract(self):
        self.assertEqual(
            ip.SOLVER_THEOREM_CLAIMS[5], ip.SUBDIVISION_BOUNDS_THEOREM_CLAIM
        )
        self.assertIs(ip.SUBDIVISION_THEOREM_CLAIM, ip.SUBDIVISION_BOUNDS_THEOREM_CLAIM)

    def test_facts_name_external_and_excluded_claims(self):
        facts = ip.solver_theorem_contract_facts(ip.SUBDIVISION_THEOREM_CLAIM)
        self.assertIsInstance(facts, dict)
        self.assertIn(
            'pss_pps_methods_are_sequentially_guaranteeing',
            facts['external_hypotheses'],
        )
        self.assertIn('history_bounds_recomputed', facts['checked_facts'])
        self.assertIn(
            'correctness_of_the_legacy_pss_pps_implementation',
            facts['excluded_claims'],
        )
        self.assertIn('compiled_kernel_verification', facts['excluded_claims'])
        self.assertNotIn('base_checker', facts)

    def test_claim_does_not_declare_verification(self):
        self.assertIn('theorem', ip.SUBDIVISION_THEOREM_CLAIM)
        self.assertNotIn('verified', ip.SUBDIVISION_THEOREM_CLAIM)


class SubdivisionGuaranteeTheoremContracts(unittest.TestCase):
    def setUp(self):
        self.matrix, self.right_hand_side = shary_two_dimensional_system()
        self.base_certificate = ip.proof_carrying_pss(
            self.matrix, self.right_hand_side, maxiter=2
        )
        self.contract = ip.subdivision_guarantee_theorem_certificate(
            self.base_certificate
        )

    def test_final_guarantee_is_certified(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.contract.is_certified)
        self.assertEqual(self.contract.claim, ip.SUBDIVISION_THEOREM_CLAIM)

    def test_pps_guarantee_is_certified(self):
        base = ip.proof_carrying_pps(
            self.matrix, self.right_hand_side, maxiter=2
        )
        contract = ip.subdivision_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(contract.is_certified)

    def test_single_component_guarantee_is_certified(self):
        base = ip.proof_carrying_pss(
            self.matrix, self.right_hand_side, maxiter=2, nu=0
        )
        contract = ip.subdivision_guarantee_theorem_certificate(base)
        self.assertTrue(contract.is_certified, contract.check().errors)

    def test_interrupted_guarantee_is_sequential_only(self):
        matrix, right_hand_side = refining_three_dimensional_system()
        base = ip.proof_carrying_pss(matrix, right_hand_side, maxiter=1,
                                     trace_limit=1)
        contract = ip.subdivision_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(base.is_sequentially_guaranteed)
        self.assertFalse(base.is_finally_guaranteed)
        self.assertTrue(contract.is_certified)

    def test_contract_states_analytic_and_implementation_exclusions(self):
        self.assertEqual(
            self.contract.theorem_name, 'pss_pps_bounds_guarantee'
        )
        self.assertEqual(
            self.contract.conclusion,
            'bounds_guarantee_from_checked_history_and_cells',
        )
        self.assertIn(
            'checked_cell_enumeration_supplies_reference_bounds',
            self.contract.external_hypotheses,
        )
        for excluded in (
            'exact_optimal_hull_from_tolerance_comparison',
            'monotonicity_as_the_definition_of_sequential_guarantee',
            'optimality_outside_the_certified_hull',
        ):
            self.assertIn(excluded, self.contract.excluded_claims)
        self.assertIn('reference_hull_comparison_recomputed', self.contract.checked_facts)
        self.assertIn(
            'history_nesting_linkage_recomputed', self.contract.checked_facts
        )

    def test_canonical_linkage_inputs_are_present(self):
        self.assertTrue(self.contract.proof['inputs']['history_nesting_linkage'])

    def test_exact_history_linkage_is_verified(self):
        report = self.contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertNotIn('linkage', ' '.join(report.errors))

    def test_slack_history_skips_linkage_without_errors(self):
        matrix, right_hand_side = shary_two_dimensional_system()
        base = ip.proof_carrying_pps(matrix, right_hand_side, maxiter=2)
        contract = ip.subdivision_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertNotIn('linkage', ' '.join(report.errors))

    def test_tampered_linkage_flag_is_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs']['history_nesting_linkage'] = False
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertIn('history nesting linkage flag', ' '.join(report.errors))

    def test_missing_linkage_inputs_are_rejected(self):
        proof = copy.deepcopy(self.contract.proof)
        proof['inputs'].pop('history_nesting_linkage', None)
        contract = replace(
            self.contract,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = contract.check()
        self.assertFalse(report.is_valid)

    def test_tampered_history_bound_with_consistent_hashes_is_rejected(self):
        proof = copy.deepcopy(self.base_certificate.proof)
        proof['inputs']['history_bounds'][-1][0][0] = '100'
        base = replace(
            self.base_certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        contract = ip.subdivision_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'base proof: is_sequentially_guaranteed does not match',
            ' '.join(report.errors),
        )

    def test_tampered_final_flag_with_consistent_hashes_is_rejected(self):
        matrix, right_hand_side = refining_three_dimensional_system()
        sequential = ip.proof_carrying_pss(
            matrix, right_hand_side, maxiter=1, trace_limit=1
        )
        base = replace(sequential, is_finally_guaranteed=True)
        contract = ip.subdivision_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'base proof: is_finally_guaranteed does not match',
            ' '.join(report.errors),
        )

    def test_tampered_enumeration_witness_is_rejected(self):
        proof = copy.deepcopy(self.base_certificate.proof)
        cells = proof['inputs']['enumeration_certificate']['proof']['inputs'][
            'cell_certificates'
        ]
        cells[3]['proof']['witness']['point'][0] = '10'
        base = replace(
            self.base_certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        contract = ip.subdivision_guarantee_theorem_certificate(base)
        report = contract.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'base proof: no machine-checked solution hull is available',
            ' '.join(report.errors),
        )

    def test_missing_base_certificate_is_rejected(self):
        report = replace(self.contract, base_certificate=None).check()
        self.assertFalse(report.is_valid)
        self.assertIn('no base certificate', ' '.join(report.errors))

    def test_wrong_base_claim_constructor_is_rejected(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        right_hand_side = ip.asinterval([ip.Interval(1, 2)])
        oettli = ip.oettli_membership_certificate(
            matrix, right_hand_side, [0.5]
        )
        with self.assertRaisesRegex(ValueError, 'claim does not match the theorem'):
            ip.subdivision_guarantee_theorem_certificate(oettli)

    def test_unknown_claim_is_rejected(self):
        contract = replace(
            self.contract, claim='solver.theorem.unknown_subdivision.v1'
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


if __name__ == '__main__':
    unittest.main()
