"""Tests for the promoted interval width monotonicity helper."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def width_mono_payload():
    """Return two included intervals and their widths."""
    return {
        'inner': ['0', '2'],
        'outer': ['-1', '3'],
        'inner_width': '2',
        'outer_width': '4',
        'inclusion_holds': True,
        'inner_width_recomputed': True,
        'outer_width_recomputed': True,
        'width_monotone': True,
    }


def width_mono_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.interval_width_mono_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else width_mono_payload())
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
        claim=ip.INTERVAL_WIDTH_MONO_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class IntervalWidthMonoExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_WIDTH_MONO_CLAIM,
            ip.interval_width_mono_spec_facts,
            ip.interval_width_mono_facts,
            ip.check_interval_width_mono_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_WIDTH_MONO_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_width_mono_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'interval_width_mono')
        for excluded in (
            'solution_set_width_inclusion',
            'optimal_or_sharp_enclosure',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class IntervalWidthMonoContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = width_mono_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_interval_width_mono_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_included_improper_endpoint_is_accepted(self):
        payload = width_mono_payload()
        payload['inner'] = ['3', '1']
        payload['outer'] = ['2', '2']
        payload['inner_width'] = '-2'
        payload['outer_width'] = '0'
        report = ip.check_certificate_by_trusted_base(
            width_mono_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_missing_inclusion_is_rejected(self):
        payload = width_mono_payload()
        payload['outer'] = ['1', '1']
        report = ip.check_certificate_by_trusted_base(
            width_mono_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('inclusion_holds', ' '.join(report.errors))

    def test_wrong_width_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('outer_width', '5'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('outer_width_recomputed', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.interval_width_mono_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the width monotonicity contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.width_mono_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
