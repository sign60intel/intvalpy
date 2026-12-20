"""Tests for the endpoint distance properties (book proposition 1.9.3)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def interval_metric_payload():
    return {
        'a': [1, 2],
        'b': [0, 3],
        'c': [-1, 4],
        'd': [-2, 0],
        'translation_invariance_holds': True,
        'add_subadditivity_holds': True,
        'dual_invariance_holds': True,
        'neg_invariance_holds': True,
        'projection_holds': True,
        'nested_inclusion_holds': True,
        'kr_lipschitz_holds': True,
    }


def interval_metric_certificate(payload=None):
    specification = ip.interval_metric_properties_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else interval_metric_payload()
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
        claim=ip.INTERVAL_METRIC_PROPERTIES_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class IntervalMetricExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_METRIC_PROPERTIES_CLAIM,
            ip.interval_metric_properties_spec_facts,
            ip.interval_metric_properties_facts,
            ip.check_interval_metric_properties_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_METRIC_PROPERTIES_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_metric_properties_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn('kr_lipschitz_holds', specification['checked_facts'])
        for excluded in (
            'topological_completeness',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_dist_properties_proposition(self):
        self.assertEqual(
            ip.claim_book_references(ip.INTERVAL_METRIC_PROPERTIES_CLAIM),
            ('1.9.3',),
        )


class IntervalMetricFacts(unittest.TestCase):
    def test_recomputes_the_distance_properties(self):
        facts = ip.interval_metric_properties_facts(interval_metric_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.interval_metric_properties_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_improper_intervals_satisfy_the_identities(self):
        payload = interval_metric_payload()
        payload.update({'a': [2, 1], 'b': [3, 0], 'c': [4, -1], 'd': [0, -2]})
        facts = ip.interval_metric_properties_facts(payload)
        self.assertEqual(facts['errors'], ())
        for field in ip.interval_metric_properties_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_wrong_shape_is_rejected(self):
        payload = interval_metric_payload()
        payload['a'] = [1]
        facts = ip.interval_metric_properties_facts(payload)
        self.assertIn('wrong shape', ' '.join(facts['errors']))


class IntervalMetricContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = interval_metric_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_interval_metric_properties_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = interval_metric_payload()
        payload['nested_inclusion_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            interval_metric_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('nested_inclusion_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.interval_metric_properties_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
