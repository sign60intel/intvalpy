"""Tests for the Bekker characterization Lean core (book theorem 7.1.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def beck_payload():
    return {
        'matrix': [[['2', '3']]],
        'rhs': [['1', '2']],
        'point': ['1/2'],
        'witness_matrix': [['3']],
        'witness_rhs': ['3/2'],
        'source_data_proper': True,
        'united_member_recomputed': True,
        'intersection_nonempty_recomputed': True,
        'zero_membership_recomputed': True,
        'characterization_agrees': True,
    }


def beck_certificate(payload=None):
    specification = ip.beck_characterization_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else beck_payload())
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
        claim=ip.BECK_CHARACTERIZATION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class BeckExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BECK_CHARACTERIZATION_CLAIM,
            ip.beck_characterization_spec_facts,
            ip.beck_characterization_facts,
            ip.check_beck_characterization_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.BECK_CHARACTERIZATION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.beck_characterization_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'np_hardness_of_membership', specification['excluded_claims']
        )

    def test_the_slice_backs_the_7_1_1_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.BECK_CHARACTERIZATION_CLAIM),
            ('7.1.1',),
        )


class BeckFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.beck_characterization_facts(beck_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.beck_characterization_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_wrong_witness_rhs_breaks_the_chain(self):
        payload = beck_payload()
        payload['witness_rhs'] = ['2']
        facts = ip.beck_characterization_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['united_member_recomputed'])
        self.assertFalse(facts['intersection_nonempty_recomputed'])
        self.assertTrue(facts['zero_membership_recomputed'])
        self.assertFalse(facts['characterization_agrees'])

    def test_witness_matrix_must_belong_to_the_interval_matrix(self):
        payload = beck_payload()
        payload['witness_matrix'] = [['4']]
        facts = ip.beck_characterization_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['united_member_recomputed'])

    def test_dimension_mismatch_is_rejected(self):
        payload = beck_payload()
        payload['point'] = ['1/2', '1/2']
        facts = ip.beck_characterization_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class BeckContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = beck_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_beck_characterization_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = beck_payload()
        payload['zero_membership_recomputed'] = False
        report = ip.check_certificate_by_trusted_base(beck_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
