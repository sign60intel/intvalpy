"""Live instantiation of every solver theorem contract (WP-L4-2 proof).

Each test builds a base proof with a live solver entry point, instantiates
its theorem contract through the single ``theorem_contract_for`` entry point,
and checks the result. This proves the WP-L4-2 instantiation claim: every
solver family reaches its machine-checked contract from a real run without
per-family builder plumbing.
"""

import unittest

import intvalpy as ip


def scalar_system():
    matrix = ip.asinterval([[ip.Interval(2, 3)]])
    right_hand_side = ip.asinterval([ip.Interval(1, 2)])
    return matrix, right_hand_side


class TheoremContractInstantiation(unittest.TestCase):
    def check_contract(self, contract, claim):
        self.assertEqual(contract.claim, claim)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(contract.is_certified)

    def test_preconditioning_instantiates(self):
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
        contract = ip.theorem_contract_for(result)
        self.check_contract(contract, ip.PRECONDITIONING_THEOREM_CLAIM)

    def test_krawczyk_instantiates(self):
        base = ip.krawczyk_certificate(
            lambda bounds: bounds[0] ** 2 - 2,
            lambda bounds: 2 * bounds[0],
            (ip.Interval(1, 2),),
        )
        contract = ip.theorem_contract_for(base)
        self.check_contract(contract, ip.EXISTENCE_THEOREM_CLAIM)

    def test_oettli_instantiates(self):
        matrix, right_hand_side = scalar_system()
        base = ip.oettli_membership_certificate(matrix, right_hand_side, [0.5])
        contract = ip.theorem_contract_for(base)
        self.check_contract(contract, ip.OETTLI_THEOREM_CLAIM)

    def test_rohn_instantiates(self):
        matrix, right_hand_side = scalar_system()
        base = ip.rohn_cell_certificate(matrix, right_hand_side, (1,))
        contract = ip.theorem_contract_for(base)
        self.assertEqual(contract.claim, ip.ORTHANT_CELL_THEOREM_CLAIM)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_jansson_instantiates(self):
        matrix, right_hand_side = scalar_system()
        guarantee = ip.proof_carrying_enumeration(matrix, right_hand_side)
        contract = ip.theorem_contract_for(guarantee)
        self.assertEqual(contract.claim, ip.CELL_ENUMERATION_THEOREM_CLAIM)
        report = contract.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_pss_instantiates(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(2, 4), ip.Interval(-2, 1)],
                [ip.Interval(-1, 2), ip.Interval(2, 4)],
            ]
        )
        right_hand_side = ip.asinterval(
            [ip.Interval(1, 2), ip.Interval(1, 2)]
        )
        base = ip.proof_carrying_pss(matrix, right_hand_side, maxiter=1)
        contract = ip.theorem_contract_for(base)
        self.check_contract(contract, ip.SUBDIVISION_THEOREM_CLAIM)

    def test_formal_ae_inner_instantiates(self):
        matrix, right_hand_side = scalar_system()
        base = ip.proof_carrying_formal_ae_inner_certificate(
            matrix, right_hand_side, [['1/3', '1']]
        )
        contract = ip.theorem_contract_for(base)
        self.check_contract(contract, ip.FORMAL_AE_INNER_THEOREM_CLAIM)

    def test_formal_ae_maximality_instantiates(self):
        matrix, right_hand_side = scalar_system()
        base = ip.proof_carrying_formal_ae_maximality_certificate(
            matrix, right_hand_side, [['1/3', '1']]
        )
        contract = ip.theorem_contract_for(base)
        self.check_contract(contract, ip.FORMAL_AE_MAXIMALITY_THEOREM_CLAIM)

    def test_envelope_without_known_base_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'no theorem contract'):
            ip.theorem_contract_for(object())


if __name__ == '__main__':
    unittest.main()
