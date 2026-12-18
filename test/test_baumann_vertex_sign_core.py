"""Tests for the Baumann vertex-sign Lean core (book theorem 2.5.3)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def baumann_vertex_sign_payload():
    return {
        'lower': [['2', '0'], ['0', '2']],
        'upper': [['3', '1'], ['1', '3']],
        'sign': '1',
        'member': [['5/2', '1/2'], ['1/2', '5/2']],
        'bounds_proper': True,
        'member_within_bounds': True,
        'vertex_signs_hold': True,
        'member_det_nonzero': True,
    }


def baumann_vertex_sign_certificate(payload=None):
    specification = ip.baumann_vertex_sign_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else baumann_vertex_sign_payload()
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
        claim=ip.BAUMANN_VERTEX_SIGN_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class BaumannVertexSignExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BAUMANN_VERTEX_SIGN_CLAIM,
            ip.baumann_vertex_sign_spec_facts,
            ip.baumann_vertex_sign_facts,
            ip.check_baumann_vertex_sign_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.BAUMANN_VERTEX_SIGN_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.baumann_vertex_sign_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'intermediate_value_theorem',
            'rational_singular_member',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_baumann_criterion(self):
        self.assertEqual(
            ip.claim_book_references(ip.BAUMANN_VERTEX_SIGN_CLAIM),
            ('2.5.3',),
        )


class BaumannVertexSignFacts(unittest.TestCase):
    def test_recomputes_all_vertex_determinants(self):
        facts = ip.baumann_vertex_sign_facts(baumann_vertex_sign_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(len(facts['vertex_determinants']), 16)
        self.assertTrue(all(value > 0 for value in facts['vertex_determinants']))
        self.assertEqual(facts['member_determinant'], Fraction(6))
        for field in ip.baumann_vertex_sign_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_member_is_reported(self):
        payload = baumann_vertex_sign_payload()
        del payload['member']
        facts = ip.baumann_vertex_sign_facts(payload)
        self.assertIn('member has the wrong shape', facts['errors'])


class BaumannVertexSignContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = baumann_vertex_sign_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_baumann_vertex_sign_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_opposite_vertex_sign_is_rejected(self):
        payload = baumann_vertex_sign_payload()
        payload['upper'] = [['3', '3'], ['3', '3']]
        report = ip.check_certificate_by_trusted_base(
            baumann_vertex_sign_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('vertex_signs_hold', ' '.join(report.errors))

    def test_wrong_sign_is_rejected(self):
        payload = baumann_vertex_sign_payload()
        payload['sign'] = '-1'
        report = ip.check_certificate_by_trusted_base(
            baumann_vertex_sign_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_member_outside_bounds_is_rejected(self):
        payload = baumann_vertex_sign_payload()
        payload['member'] = [['5', '1/2'], ['1/2', '5/2']]
        report = ip.check_certificate_by_trusted_base(
            baumann_vertex_sign_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('member_within_bounds', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = baumann_vertex_sign_payload()
        payload['upper'] = [['3', '1'], ['1']]
        report = ip.check_certificate_by_trusted_base(
            baumann_vertex_sign_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.baumann_vertex_sign_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
