"""Tests for the Kaucher Newton inclusion core (book theorem 10.1.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def formal_newton_inclusion_payload():
    return {
        'matrixAll': [
            [[1, 2], [0, 1]],
            [[-1, 0], [2, 3]],
        ],
        'matrixExist': [
            [[0, 1], [-1, 0]],
            [[1, 1], [0, 1]],
        ],
        'rhsAll': [[0, 4], [1, 5]],
        'rhsExist': [[-3, 3], [-4, 5]],
        'point': [1, 1],
        'identity_row_holds': True,
        'kaucher_sub_row_holds': True,
        'ae_member_holds': True,
        'newton_inclusion_holds': True,
        'inclusion_agrees': True,
    }


def formal_newton_inclusion_certificate(payload=None):
    specification = ip.formal_newton_inclusion_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else formal_newton_inclusion_payload()
    )
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return ip.Certificate(
        claim=ip.FORMAL_NEWTON_INCLUSION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class FormalNewtonInclusionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.FORMAL_NEWTON_INCLUSION_CLAIM,
            ip.formal_newton_inclusion_spec_facts,
            ip.formal_newton_inclusion_facts,
            ip.check_formal_newton_inclusion_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.FORMAL_NEWTON_INCLUSION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.formal_newton_inclusion_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'improper_source_semantics',
            'characteristic_system_solver',
            'formal_solution_existence',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_newton_inclusion_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.FORMAL_NEWTON_INCLUSION_CLAIM),
            ('10.1.1',),
        )


class FormalNewtonInclusionFacts(unittest.TestCase):
    def test_recomputes_both_inclusions(self):
        facts = ip.formal_newton_inclusion_facts(
            formal_newton_inclusion_payload()
        )
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['identity_row_holds'])
        self.assertTrue(facts['kaucher_sub_row_holds'])
        self.assertTrue(facts['ae_member_holds'])
        self.assertTrue(facts['newton_inclusion_holds'])
        self.assertTrue(facts['inclusion_agrees'])

    def test_narrow_exist_interval_breaks_both(self):
        payload = formal_newton_inclusion_payload()
        payload['rhsExist'] = [[0, 0], [0, 0]]
        facts = ip.formal_newton_inclusion_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['ae_member_holds'])
        self.assertFalse(facts['newton_inclusion_holds'])
        self.assertTrue(facts['inclusion_agrees'])

    def test_negative_point_exercises_the_kaucher_branch(self):
        payload = formal_newton_inclusion_payload()
        payload['point'] = [-1, -2]
        facts = ip.formal_newton_inclusion_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['kaucher_sub_row_holds'])
        self.assertTrue(facts['inclusion_agrees'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = formal_newton_inclusion_payload()
        payload['rhsAll'] = [[0, 4]]
        facts = ip.formal_newton_inclusion_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class FormalNewtonInclusionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = formal_newton_inclusion_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_formal_newton_inclusion_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = formal_newton_inclusion_payload()
        payload['newton_inclusion_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            formal_newton_inclusion_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('newton_inclusion_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.formal_newton_inclusion_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
