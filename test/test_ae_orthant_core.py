"""Tests for the P3.2 orthant convexity Lean core (book theorem 5.2.5)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def ae_orthant_payload():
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
        'sign': [1, 1],
        'left': [1, 1],
        'right': ['1/2', '1/2'],
        'weight': '1/2',
        'orthant_membership': True,
        'ae_membership': True,
        'convexity_holds': True,
    }


def ae_orthant_certificate(payload=None):
    specification = ip.ae_orthant_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else ae_orthant_payload()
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
        claim=ip.AE_ORTHANT_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class AeOrthantExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.AE_ORTHANT_CLAIM,
            ip.ae_orthant_spec_facts,
            ip.ae_orthant_facts,
            ip.check_ae_orthant_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.AE_ORTHANT_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.ae_orthant_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'vertex_characterization_5_2_5',
            'polyhedral_algorithms',
            'ae_set_enumeration',
            'controllable_set_5_4',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_orthant_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.AE_ORTHANT_CLAIM),
            ('5.2.5',),
        )


class AeOrthantFacts(unittest.TestCase):
    def test_recomputes_convexity_witness(self):
        facts = ip.ae_orthant_facts(ae_orthant_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['orthant_membership'])
        self.assertTrue(facts['ae_membership'])
        self.assertTrue(facts['convexity_holds'])

    def test_point_outside_the_orthant_is_reported(self):
        payload = ae_orthant_payload()
        payload['left'] = [-1, -1]
        facts = ip.ae_orthant_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['orthant_membership'])

    def test_weight_outside_unit_interval_is_rejected(self):
        payload = ae_orthant_payload()
        payload['weight'] = '3/2'
        facts = ip.ae_orthant_facts(payload)
        self.assertIn('weight', ' '.join(facts['errors']))

    def test_inconsistent_dimensions_are_rejected(self):
        payload = ae_orthant_payload()
        payload['sign'] = [1]
        facts = ip.ae_orthant_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class AeOrthantContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = ae_orthant_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_ae_orthant_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = ae_orthant_payload()
        payload['left'] = [-1, -1]
        report = ip.check_certificate_by_trusted_base(
            ae_orthant_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(self.certificate, claim='kernel.ae_orthant_other.v1')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
