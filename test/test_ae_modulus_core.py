"""Tests for the P3.2 Rohn modulus characterization (book theorem 5.2.4)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def ae_modulus_payload():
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
        'inclusion_holds': True,
        'modulus_holds': True,
        'characterization_agrees': True,
    }


def ae_modulus_certificate(payload=None):
    specification = ip.ae_modulus_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else ae_modulus_payload()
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
        claim=ip.AE_MODULUS_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class AeModulusExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.AE_MODULUS_CLAIM,
            ip.ae_modulus_spec_facts,
            ip.ae_modulus_facts,
            ip.check_ae_modulus_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.AE_MODULUS_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.ae_modulus_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'ae_set_enumeration',
            'orthant_intersection_5_2_5',
            'controllable_set_5_4',
            'complexity_of_ae_sets',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_rohn_characterization(self):
        self.assertEqual(
            ip.claim_book_references(ip.AE_MODULUS_CLAIM),
            ('5.2.4',),
        )


class AeModulusFacts(unittest.TestCase):
    def test_recomputes_inclusion_and_modulus(self):
        facts = ip.ae_modulus_facts(ae_modulus_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['inclusion_holds'])
        self.assertTrue(facts['modulus_holds'])
        self.assertTrue(facts['characterization_agrees'])

    def test_narrow_exist_interval_breaks_both(self):
        payload = ae_modulus_payload()
        payload['rhsExist'] = [[0, 0], [0, 0]]
        facts = ip.ae_modulus_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['inclusion_holds'])
        self.assertFalse(facts['modulus_holds'])
        self.assertTrue(facts['characterization_agrees'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = ae_modulus_payload()
        payload['point'] = [1]
        facts = ip.ae_modulus_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class AeModulusContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = ae_modulus_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_ae_modulus_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_modulus_is_rejected(self):
        payload = ae_modulus_payload()
        payload['modulus_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            ae_modulus_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('modulus_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(self.certificate, claim='kernel.ae_modulus_other.v1')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
