"""Tests for the complex interval main-theorem Lean core (book theorem 1.8.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def complex_payload():
    return {
        'dag': {
            'kind': 'binary',
            'operation': 'multiplication',
            'left': {'kind': 'variable', 'index': 0},
            'right': {
                'kind': 'binary',
                'operation': 'addition',
                'left': {'kind': 'variable', 'index': 1},
                'right': {'kind': 'constant', 'value': ['1', '2']},
            },
        },
        'box': [
            [['0', '1'], ['0', '1']],
            [['0', '1'], ['0', '1']],
        ],
        'point': [['1/2', '1/2'], ['1/2', '1/2']],
        'source_data_proper': True,
        'point_member': True,
        'dag_uses_only_rectangular_operations': True,
        'interval_value_member': True,
    }


def complex_certificate(payload=None):
    specification = ip.complex_interval_main_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else complex_payload())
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
        claim=ip.COMPLEX_INTERVAL_MAIN_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ComplexIntervalExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.COMPLEX_INTERVAL_MAIN_CLAIM,
            ip.complex_interval_main_spec_facts,
            ip.complex_interval_main_facts,
            ip.check_complex_interval_main_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.COMPLEX_INTERVAL_MAIN_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.complex_interval_main_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn('circular_complex_arithmetic', specification['excluded_claims'])

    def test_the_slice_backs_the_1_8_1_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.COMPLEX_INTERVAL_MAIN_CLAIM),
            ('1.8.1',),
        )


class ComplexIntervalFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.complex_interval_main_facts(complex_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.complex_interval_main_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_division_node_is_rejected(self):
        payload = complex_payload()
        payload['dag'] = {
            'kind': 'binary',
            'operation': 'division',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'variable', 'index': 1},
        }
        facts = ip.complex_interval_main_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['dag_uses_only_rectangular_operations'])
        self.assertFalse(facts['interval_value_member'])

    def test_point_outside_the_box_is_reported(self):
        payload = complex_payload()
        payload['point'] = [['5', '5'], ['1/2', '1/2']]
        facts = ip.complex_interval_main_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_member'])

    def test_dimension_mismatch_is_rejected(self):
        payload = complex_payload()
        payload['point'] = [['1/2', '1/2']]
        facts = ip.complex_interval_main_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class ComplexIntervalContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = complex_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_complex_interval_main_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = complex_payload()
        payload['interval_value_member'] = False
        report = ip.check_certificate_by_trusted_base(complex_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
