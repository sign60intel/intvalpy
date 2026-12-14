"""Tests for the S3 Kaucher strict-monotonicity Lean core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def strict_monotonicity_payload():
    return {
        'left': ['1', '2'],
        'inner': ['0', '0'],
        'outer': ['0', '1'],
        'left_avoids_zero': True,
        'included': True,
        'distinct': True,
        'strict_products': True,
        'strict_monotonicity': True,
    }


def strict_monotonicity_certificate(payload=None):
    specification = ip.kaucher_strict_monotonicity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else strict_monotonicity_payload()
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
        claim=ip.KAUCHER_STRICT_MONOTONICITY_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class KaucherStrictMonotonicityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KAUCHER_STRICT_MONOTONICITY_CLAIM,
            ip.kaucher_strict_monotonicity_spec_facts,
            ip.kaucher_strict_monotonicity_facts,
            ip.check_kaucher_strict_monotonicity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.KAUCHER_STRICT_MONOTONICITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.kaucher_strict_monotonicity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'strict_monotonicity_for_zero_containing_multipliers',
            'strict_monotonicity_in_the_left_argument',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_the_slice_has_no_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.KAUCHER_STRICT_MONOTONICITY_CLAIM), ()
        )


class KaucherStrictMonotonicityFacts(unittest.TestCase):
    def test_recomputes_strictness_on_a_zero_avoiding_multiplier(self):
        facts = ip.kaucher_strict_monotonicity_facts(
            strict_monotonicity_payload()
        )
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['left_avoids_zero'])
        self.assertTrue(facts['included'])
        self.assertTrue(facts['distinct'])
        self.assertTrue(facts['strict_products'])
        self.assertTrue(facts['strict_monotonicity'])

    def test_proper_nonzero_multiplier_is_not_enough(self):
        payload = strict_monotonicity_payload()
        payload['left'] = ['-3', '0']
        payload['inner'] = ['-3', '-3']
        payload['outer'] = ['-3', '-2']
        facts = ip.kaucher_strict_monotonicity_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['left_avoids_zero'])
        self.assertTrue(facts['included'])
        self.assertTrue(facts['distinct'])
        self.assertFalse(facts['strict_products'])
        self.assertTrue(facts['strict_monotonicity'])

    def test_malformed_witness_is_rejected(self):
        payload = strict_monotonicity_payload()
        payload['left'] = ['bad', '2']
        facts = ip.kaucher_strict_monotonicity_facts(payload)
        self.assertIn('left', ' '.join(facts['errors']))


class KaucherStrictMonotonicityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = strict_monotonicity_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_kaucher_strict_monotonicity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = strict_monotonicity_payload()
        payload['strict_products'] = False
        report = ip.check_certificate_by_trusted_base(
            strict_monotonicity_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.kaucher_strict_monotonicity_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
