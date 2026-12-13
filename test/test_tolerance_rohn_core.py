"""Tests for the P2.1 Rohn representation Lean core (book §6.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def tolerance_rohn_payload():
    return {
        'matrix': [
            [[1, 2], [0, 1]],
            [[-1, 0], [2, 3]],
        ],
        'rhs': [[0, 4], [1, 5]],
        'point': [1, 1],
        'decomposition_holds': True,
        'rohn_inclusion_holds': True,
        'tolerance_membership': True,
        'representation_agrees': True,
    }


def tolerance_rohn_certificate(payload=None):
    specification = ip.tolerance_rohn_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else tolerance_rohn_payload()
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
        claim=ip.TOLERANCE_ROHN_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ToleranceRohnExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.TOLERANCE_ROHN_CLAIM,
            ip.tolerance_rohn_spec_facts,
            ip.tolerance_rohn_facts,
            ip.check_tolerance_rohn_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.TOLERANCE_ROHN_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.tolerance_rohn_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'polyhedrality',
            'boundedness',
            'solution_set_enumeration',
            'linear_programming_algorithms',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_rohn_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.TOLERANCE_ROHN_CLAIM),
            ('6.2.2',),
        )


class ToleranceRohnFacts(unittest.TestCase):
    def test_recomputes_membership_and_representation(self):
        facts = ip.tolerance_rohn_facts(tolerance_rohn_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['decomposition_holds'])
        self.assertTrue(facts['rohn_inclusion_holds'])
        self.assertTrue(facts['tolerance_membership'])
        self.assertTrue(facts['representation_agrees'])

    def test_nonmember_point_fails_both_sides(self):
        payload = tolerance_rohn_payload()
        payload['point'] = [3, 3]
        facts = ip.tolerance_rohn_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['rohn_inclusion_holds'])
        self.assertFalse(facts['tolerance_membership'])
        self.assertTrue(facts['representation_agrees'])

    def test_mixed_sign_point(self):
        payload = tolerance_rohn_payload()
        payload['point'] = [-1, 2]
        facts = ip.tolerance_rohn_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['decomposition_holds'])
        self.assertFalse(facts['rohn_inclusion_holds'])
        self.assertFalse(facts['tolerance_membership'])
        self.assertTrue(facts['representation_agrees'])

    def test_malformed_matrix_is_rejected(self):
        payload = tolerance_rohn_payload()
        payload['matrix'] = [[[1, 2], [0, 1]], [[-1, 0]]]
        facts = ip.tolerance_rohn_facts(payload)
        self.assertIn('matrix', ' '.join(facts['errors']))


class ToleranceRohnContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = tolerance_rohn_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_nonmember_witness_is_accepted(self):
        payload = tolerance_rohn_payload()
        payload['point'] = [3, 3]
        payload['rohn_inclusion_holds'] = False
        payload['tolerance_membership'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_rohn_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_tolerance_rohn_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = tolerance_rohn_payload()
        payload['rohn_inclusion_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_rohn_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('rohn_inclusion_holds', ' '.join(report.errors))

    def test_wrong_membership_is_rejected(self):
        payload = tolerance_rohn_payload()
        payload['point'] = [3, 3]
        payload['rohn_inclusion_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_rohn_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.tolerance_rohn_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
