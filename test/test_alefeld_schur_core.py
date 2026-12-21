"""Tests for the Alefeld Schur Lean core (book theorem 7.2.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def schur_payload():
    return {
        'matrix': [['2', '-1'], ['-1', '2']],
        'witness': ['1', '1'],
        'source_data_proper': True,
        'z_matrix': True,
        'witness_positive': True,
        'image_positive': True,
        'pivot_positive': True,
        'schur_z_matrix': True,
        'schur_witness_positive': True,
        'schur_image_positive': True,
    }


def schur_certificate(payload=None):
    specification = ip.alefeld_schur_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else schur_payload())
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
        claim=ip.ALEFELD_SCHUR_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class AlefeldSchurExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.ALEFELD_SCHUR_CLAIM,
            ip.alefeld_schur_spec_facts,
            ip.alefeld_schur_facts,
            ip.check_alefeld_schur_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.ALEFELD_SCHUR_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.alefeld_schur_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertNotIn('iga_estimate', specification['excluded_claims'])

    def test_the_slice_backs_the_7_2_1_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.ALEFELD_SCHUR_CLAIM),
            ('7.2.1', '7.2.2'),
        )


class AlefeldSchurFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.alefeld_schur_facts(schur_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.alefeld_schur_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_non_z_matrix_is_reported(self):
        payload = schur_payload()
        payload['matrix'] = [['2', '1'], ['-1', '2']]
        facts = ip.alefeld_schur_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['z_matrix'])

    def test_non_positive_witness_is_reported(self):
        payload = schur_payload()
        payload['witness'] = ['0', '1']
        facts = ip.alefeld_schur_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['witness_positive'])
        self.assertFalse(facts['image_positive'])

    def test_schur_complement_can_lose_positivity(self):
        payload = schur_payload()
        payload['matrix'] = [['1', '-3'], ['-3', '1']]
        facts = ip.alefeld_schur_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['image_positive'])
        self.assertFalse(facts['schur_image_positive'])

    def test_dimension_mismatch_is_rejected(self):
        payload = schur_payload()
        payload['witness'] = ['1']
        facts = ip.alefeld_schur_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class AlefeldSchurContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = schur_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_alefeld_schur_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = schur_payload()
        payload['schur_image_positive'] = False
        report = ip.check_certificate_by_trusted_base(schur_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
