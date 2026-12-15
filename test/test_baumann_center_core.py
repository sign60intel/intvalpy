"""Tests for the Baumann center Lean core (book theorem 3.5.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def baumann_payload():
    return {
        'box': [['0', '2']],
        'derivative_enclosure': [['-1', '3']],
        'center': ['1'],
        'slope': ['2'],
        'function_center': '0',
        'function_baumann': '-1',
        'function_upper': '1',
        'source_data_proper': True,
        'center_member': True,
        'slope_member': True,
        'mean_value_identity_recomputed': True,
        'lower_endpoint_maximized': True,
        'radius_minimized_at_midpoint': True,
        'upper_mean_value_identity_recomputed': True,
        'upper_endpoint_minimized': True,
    }


def baumann_certificate(payload=None):
    specification = ip.baumann_center_core_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else baumann_payload())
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
        claim=ip.BAUMANN_CENTER_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class BaumannExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BAUMANN_CENTER_CORE_CLAIM,
            ip.baumann_center_core_spec_facts,
            ip.baumann_center_core_facts,
            ip.check_baumann_center_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.BAUMANN_CENTER_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.baumann_center_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'machine_checked_mean_value_theorem',
            specification['excluded_claims'],
        )
        for checked in (
            'lower_endpoint_maximized',
            'radius_minimized_at_midpoint',
            'upper_endpoint_minimized',
        ):
            self.assertIn(checked, specification['checked_facts'])

    def test_the_slice_backs_the_3_5_1_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.BAUMANN_CENTER_CORE_CLAIM),
            ('3.5.1',),
        )


class BaumannFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.baumann_center_core_facts(baumann_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.baumann_center_core_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_center_outside_the_box_is_reported(self):
        payload = baumann_payload()
        payload['center'] = ['3']
        facts = ip.baumann_center_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['center_member'])

    def test_slope_outside_the_enclosure_is_reported(self):
        payload = baumann_payload()
        payload['slope'] = ['4']
        facts = ip.baumann_center_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['slope_member'])

    def test_wrong_function_values_break_the_identity(self):
        payload = baumann_payload()
        payload['function_baumann'] = '5'
        facts = ip.baumann_center_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['mean_value_identity_recomputed'])

    def test_wrong_upper_function_value_breaks_the_upper_identity(self):
        payload = baumann_payload()
        payload['function_upper'] = '5'
        facts = ip.baumann_center_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['upper_mean_value_identity_recomputed'])

    def test_degenerate_box_is_rejected(self):
        payload = baumann_payload()
        payload['box'] = [['1', '1']]
        facts = ip.baumann_center_core_facts(payload)
        self.assertIn('positive radius', ' '.join(facts['errors']))

    def test_missing_upper_function_value_is_rejected(self):
        payload = baumann_payload()
        del payload['function_upper']
        facts = ip.baumann_center_core_facts(payload)
        self.assertIn('function_upper', ' '.join(facts['errors']))


class BaumannContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = baumann_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_baumann_center_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = baumann_payload()
        payload['lower_endpoint_maximized'] = False
        report = ip.check_certificate_by_trusted_base(
            baumann_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_radius_flag_is_rejected(self):
        payload = baumann_payload()
        payload['radius_minimized_at_midpoint'] = False
        report = ip.check_certificate_by_trusted_base(
            baumann_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
