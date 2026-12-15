"""Tests for the Krawczyk uniqueness Lean core (book proposition 8.3.3)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def krawczyk_payload():
    return {
        'box': [['0', '1']],
        'krawczyk_box': [['0', '3/4']],
        'slope_matrix': [[['1/4', '1/2']]],
        'point': ['1/2'],
        'other': ['1/2'],
        'slope_witness': [['3/8']],
        'source_data_proper': True,
        'positive_radius': True,
        'krawczyk_box_refines_radius': True,
        'collatz_radius_bound': True,
        'slope_matrix_member': True,
        'residual_identity': True,
        'strict_collatz_witness': True,
        'unique_zero': True,
    }


def krawczyk_certificate(payload=None):
    specification = ip.krawczyk_uniqueness_core_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else krawczyk_payload())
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
        claim=ip.KRAWCZYK_UNIQUENESS_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class KrawczykUniquenessExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KRAWCZYK_UNIQUENESS_CORE_CLAIM,
            ip.krawczyk_uniqueness_core_spec_facts,
            ip.krawczyk_uniqueness_core_facts,
            ip.check_krawczyk_uniqueness_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.KRAWCZYK_UNIQUENESS_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.krawczyk_uniqueness_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'krawczyk_fixed_point_existence',
            'spectral_radius_criterion',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_the_slice_backs_the_8_3_3_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.KRAWCZYK_UNIQUENESS_CORE_CLAIM),
            ('8.3.3',),
        )


class KrawczykUniquenessFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.krawczyk_uniqueness_core_facts(krawczyk_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.krawczyk_uniqueness_core_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_non_refining_box_breaks_the_radius_step(self):
        payload = krawczyk_payload()
        payload['krawczyk_box'] = [['0', '2']]
        facts = ip.krawczyk_uniqueness_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['krawczyk_box_refines_radius'])

    def test_failing_collatz_bound_is_reported(self):
        payload = krawczyk_payload()
        payload['slope_matrix'] = [[['3/4', '1']]]
        facts = ip.krawczyk_uniqueness_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['collatz_radius_bound'])

    def test_slope_witness_must_belong_to_the_matrix(self):
        payload = krawczyk_payload()
        payload['slope_witness'] = [['1']]
        facts = ip.krawczyk_uniqueness_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['slope_matrix_member'])

    def test_nonzero_difference_breaks_the_residual_identity(self):
        payload = krawczyk_payload()
        payload['point'] = ['3/4']
        facts = ip.krawczyk_uniqueness_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['residual_identity'])
        self.assertFalse(facts['unique_zero'])
        self.assertTrue(facts['strict_collatz_witness'])

    def test_dimension_mismatch_is_rejected(self):
        payload = krawczyk_payload()
        payload['krawczyk_box'] = [['0', '3/4'], ['0', '1']]
        facts = ip.krawczyk_uniqueness_core_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class KrawczykUniquenessContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = krawczyk_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_krawczyk_uniqueness_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = krawczyk_payload()
        payload['unique_zero'] = False
        report = ip.check_certificate_by_trusted_base(krawczyk_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
