"""Tests for the centered-form enclosure Lean core (book theorem 3.3.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def centered_form_payload():
    return {
        'box': [['0', '1'], ['-1', '2']],
        'center': ['1/2', '0'],
        'slope_enclosure': [['0', '2'], ['-3', '-1']],
        'point': ['1/4', '1'],
        'slope': ['1', '-2'],
        'function_center': '5',
        'function_value': '11/4',
        'outer': ['-1', '8'],
        'source_data_proper': True,
        'center_belongs_to_box': True,
        'point_belongs_to_box': True,
        'slope_belongs_to_enclosure': True,
        'mean_value_identity_recomputed': True,
        'centered_form_encloses_value': True,
        'outer_contains_value': True,
        'outer_included_in_centered': True,
        'endpoint_gaps_within_bound': True,
        'distance_within_bound': True,
    }


def centered_form_certificate(payload=None):
    specification = ip.centered_form_enclosure_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else centered_form_payload()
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
        claim=ip.CENTERED_FORM_ENCLOSURE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class CenteredFormExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.CENTERED_FORM_ENCLOSURE_CLAIM,
            ip.centered_form_enclosure_spec_facts,
            ip.centered_form_enclosure_facts,
            ip.check_centered_form_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.CENTERED_FORM_ENCLOSURE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.centered_form_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'machine_checked_mean_value_theorem',
            'centered_form_mean_value_identity_for_the_supplied_expression',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_the_slice_backs_the_3_3_2_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.CENTERED_FORM_ENCLOSURE_CLAIM),
            ('3.3.2',),
        )


class CenteredFormFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.centered_form_enclosure_facts(centered_form_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.centered_form_enclosure_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_point_outside_the_box_breaks_membership(self):
        payload = centered_form_payload()
        payload['point'] = ['2', '1']
        facts = ip.centered_form_enclosure_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_belongs_to_box'])
        self.assertTrue(facts['center_belongs_to_box'])

    def test_slope_outside_the_enclosure_breaks_membership(self):
        payload = centered_form_payload()
        payload['slope'] = ['3', '-2']
        facts = ip.centered_form_enclosure_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['slope_belongs_to_enclosure'])

    def test_wrong_function_value_breaks_the_identity(self):
        payload = centered_form_payload()
        payload['function_value'] = '3'
        facts = ip.centered_form_enclosure_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['mean_value_identity_recomputed'])

    def test_outer_interval_must_be_included(self):
        payload = centered_form_payload()
        payload['outer'] = ['-4', '8']
        facts = ip.centered_form_enclosure_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['outer_included_in_centered'])

    def test_improper_box_is_rejected(self):
        payload = centered_form_payload()
        payload['box'] = [['1', '0'], ['-1', '2']]
        facts = ip.centered_form_enclosure_facts(payload)
        self.assertIn('proper', ' '.join(facts['errors']))


class CenteredFormContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = centered_form_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_centered_form_enclosure_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = centered_form_payload()
        payload['endpoint_gaps_within_bound'] = False
        report = ip.check_certificate_by_trusted_base(
            centered_form_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
