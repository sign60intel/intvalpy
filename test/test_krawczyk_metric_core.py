"""Tests for the Krawczyk metric-contraction Lean core (book theorem 7.6.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def krawczyk_payload():
    return {
        'matrix': [
            [['0', '1/4'], ['0', '0']],
            [['0', '0'], ['0', '1/4']],
        ],
        'rhs': [['0', '1'], ['0', '1']],
        'left': [['0', '1'], ['0', '1']],
        'right': [['1', '2'], ['1', '2']],
        'error': ['1', '1'],
        'step': ['4', '4'],
        'source_data_proper': True,
        'distance_contraction': True,
        'norm_contraction': True,
        'residual_inequality': True,
        'error_factor': True,
    }


def krawczyk_certificate(payload=None):
    specification = ip.krawczyk_metric_contraction_spec_facts()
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
        claim=ip.KRAWCZYK_METRIC_CONTRACTION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class KrawczykMetricExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KRAWCZYK_METRIC_CONTRACTION_CLAIM,
            ip.krawczyk_metric_contraction_spec_facts,
            ip.krawczyk_metric_contraction_facts,
            ip.check_krawczyk_metric_contraction_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.KRAWCZYK_METRIC_CONTRACTION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.krawczyk_metric_contraction_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'solution_hull_radius_comparison',
            specification['excluded_claims'],
        )

    def test_the_slice_backs_the_7_6_2_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.KRAWCZYK_METRIC_CONTRACTION_CLAIM),
            ('7.6.2',),
        )


class KrawczykMetricFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.krawczyk_metric_contraction_facts(krawczyk_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.krawczyk_metric_contraction_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_eta_at_least_one_blocks_the_error_factor(self):
        payload = krawczyk_payload()
        payload['matrix'] = [[['0', '1']]]
        payload['rhs'] = [['0', '1']]
        payload['left'] = [['0', '1']]
        payload['right'] = [['1', '2']]
        payload['error'] = ['1']
        payload['step'] = ['4']
        facts = ip.krawczyk_metric_contraction_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['distance_contraction'])
        self.assertTrue(facts['residual_inequality'])
        self.assertFalse(facts['error_factor'])

    def test_bad_residual_inequality_is_reported(self):
        payload = krawczyk_payload()
        payload['error'] = ['2', '2']
        facts = ip.krawczyk_metric_contraction_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['residual_inequality'])
        self.assertFalse(facts['error_factor'])

    def test_dimension_mismatch_is_rejected(self):
        payload = krawczyk_payload()
        payload['error'] = ['1']
        facts = ip.krawczyk_metric_contraction_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class KrawczykMetricContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = krawczyk_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_krawczyk_metric_contraction_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = krawczyk_payload()
        payload['error_factor'] = False
        report = ip.check_certificate_by_trusted_base(krawczyk_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
