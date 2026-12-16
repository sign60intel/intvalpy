"""Tests for the P1 interval norm and metric Lean cores (book §2.3, §1.9)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def make_certificate(claim, specification, payload):
    """Attach the public contract fields and hash the proof inputs."""
    inputs = copy.deepcopy(payload)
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
        claim=claim,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def norm_payload():
    return {
        'inner': [['0', '2'], ['-1', '1']],
        'outer': [['-1', '3'], ['-2', '2']],
        'inner_magnitudes': ['2', '1'],
        'outer_magnitudes': ['3', '2'],
        'inner_norm': '2',
        'outer_norm': '3',
        'entries_nonempty': True,
        'inner_entries_proper': True,
        'inclusion_holds': True,
        'inner_magnitudes_recomputed': True,
        'outer_magnitudes_recomputed': True,
        'inner_norm_recomputed': True,
        'outer_norm_recomputed': True,
        'norm_monotone': True,
        'matrix': [[['0', '2'], ['1', '1']], [['-1', '1'], ['2', '3']]],
        'vector': [['1', '2'], ['0', '1']],
        'right_matrix': [
            [['1', '1'], ['0', '2']],
            [['-2', '0'], ['1', '2']],
        ],
        'matvec_norm_consistency': True,
        'matrix_norm_submultiplicativity': True,
    }


def metric_payload():
    return {
        'first': ['0', '2'],
        'second': ['1', '4'],
        'third': ['-1', '3'],
        'dist_first_second': '2',
        'dist_second_first': '2',
        'dist_first_third': '1',
        'dist_second_third': '2',
        'distances_recomputed': True,
        'distance_nonnegative': True,
        'zero_iff_equal': True,
        'symmetry': True,
        'triangle_inequality': True,
        'kr_metric_formula': True,
    }


class NormMetricExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_NORM_MONOTONE_CLAIM,
            ip.interval_norm_monotone_spec_facts,
            ip.interval_norm_monotone_facts,
            ip.check_interval_norm_monotone_proof,
            ip.INTERVAL_METRIC_AXIOMS_CLAIM,
            ip.interval_metric_axioms_spec_facts,
            ip.interval_metric_axioms_facts,
            ip.check_interval_metric_axioms_proof,
        ):
            self.assertIsNotNone(exported)


class IntervalNormMonotoneTests(unittest.TestCase):
    def setUp(self):
        self.spec = ip.interval_norm_monotone_spec_facts()
        self.certificate = make_certificate(
            ip.INTERVAL_NORM_MONOTONE_CLAIM, self.spec, norm_payload()
        )

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_interval_norm_monotone_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_norm_is_rejected(self):
        certificate = make_certificate(
            ip.INTERVAL_NORM_MONOTONE_CLAIM,
            self.spec,
            {**norm_payload(), 'outer_norm': '4'},
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('outer_norm', ' '.join(report.errors))

    def test_missing_inclusion_is_rejected(self):
        payload = norm_payload()
        payload['outer'] = [['0', '0'], ['0', '0']]
        payload['outer_magnitudes'] = ['0', '0']
        payload['outer_norm'] = '0'
        certificate = make_certificate(
            ip.INTERVAL_NORM_MONOTONE_CLAIM, self.spec, payload
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


class IntervalMetricAxiomsTests(unittest.TestCase):
    def setUp(self):
        self.spec = ip.interval_metric_axioms_spec_facts()
        self.certificate = make_certificate(
            ip.INTERVAL_METRIC_AXIOMS_CLAIM, self.spec, metric_payload()
        )

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_interval_metric_axioms_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_distance_is_rejected(self):
        certificate = make_certificate(
            ip.INTERVAL_METRIC_AXIOMS_CLAIM,
            self.spec,
            {**metric_payload(), 'dist_first_third': '9'},
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('dist_first_third', ' '.join(report.errors))

    def test_false_triangle_flag_is_rejected(self):
        certificate = make_certificate(
            ip.INTERVAL_METRIC_AXIOMS_CLAIM,
            self.spec,
            {**metric_payload(), 'triangle_inequality': False},
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.metric_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
