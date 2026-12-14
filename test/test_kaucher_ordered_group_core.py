"""Tests for the P8.1 additive Kaucher lattice-ordered group Lean core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def kaucher_ordered_group_payload():
    return {
        'left': ['3', '5'],
        'right': ['2', '8'],
        'third': ['-1', '4'],
        'addition_group_laws': True,
        'dual_add_law': True,
        'addition_distributes_over_lattice': True,
        'inclusion_monotone': True,
    }


def kaucher_ordered_group_certificate(payload=None):
    specification = ip.kaucher_ordered_group_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else kaucher_ordered_group_payload()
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
        claim=ip.KAUCHER_ORDERED_GROUP_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class KaucherOrderedGroupExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KAUCHER_ORDERED_GROUP_CLAIM,
            ip.kaucher_ordered_group_spec_facts,
            ip.kaucher_ordered_group_facts,
            ip.check_kaucher_ordered_group_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.KAUCHER_ORDERED_GROUP_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.kaucher_ordered_group_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'multiplicative_associativity',
            'full_kaucher_multiplication_algebra',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_the_slice_has_no_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.KAUCHER_ORDERED_GROUP_CLAIM), ()
        )


class KaucherOrderedGroupFacts(unittest.TestCase):
    def test_recomputes_all_laws_on_a_proper_witness(self):
        facts = ip.kaucher_ordered_group_facts(kaucher_ordered_group_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['addition_group_laws'])
        self.assertTrue(facts['dual_add_law'])
        self.assertTrue(facts['addition_distributes_over_lattice'])
        self.assertTrue(facts['inclusion_monotone'])
        self.assertTrue(facts['inclusion_premise'])

    def test_improper_witness_is_covered(self):
        payload = kaucher_ordered_group_payload()
        payload['left'] = ['5', '2']
        payload['right'] = ['8', '1']
        payload['third'] = ['4', '-1']
        facts = ip.kaucher_ordered_group_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['addition_group_laws'])
        self.assertTrue(facts['dual_add_law'])
        self.assertTrue(facts['addition_distributes_over_lattice'])

    def test_malformed_witness_is_rejected(self):
        payload = kaucher_ordered_group_payload()
        payload['third'] = ['not-a-number', '4']
        facts = ip.kaucher_ordered_group_facts(payload)
        self.assertIn('third', ' '.join(facts['errors']))


class KaucherOrderedGroupContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = kaucher_ordered_group_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_kaucher_ordered_group_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = kaucher_ordered_group_payload()
        payload['dual_add_law'] = False
        report = ip.check_certificate_by_trusted_base(
            kaucher_ordered_group_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.kaucher_ordered_group_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
