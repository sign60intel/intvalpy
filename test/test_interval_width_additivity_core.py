"""Tests for the interval width additivity core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def width_additivity_payload():
    """Return a proper rational payload with an exact width identity."""
    return {
        'left_interval': ['1', '4'],
        'right_interval': ['2', '6'],
        'sum_interval': ['3', '10'],
        'left_width': '3',
        'right_width': '4',
        'sum_width': '7',
        'left_interval_proper': True,
        'right_interval_proper': True,
        'sum_interval_proper_recomputed': True,
        'sum_endpoints_recomputed': True,
        'left_width_recomputed': True,
        'right_width_recomputed': True,
        'sum_width_recomputed': True,
        'width_additivity_recomputed': True,
        'width_additivity': True,
    }


def width_additivity_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.interval_width_additivity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else width_additivity_payload()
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
        claim=ip.INTERVAL_WIDTH_ADDITIVITY_CLAIM,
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


class IntervalWidthAdditivityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_WIDTH_ADDITIVITY_CLAIM,
            ip.interval_width_additivity_spec_facts,
            ip.interval_width_additivity_facts,
            ip.check_interval_width_additivity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_WIDTH_ADDITIVITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_width_additivity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'interval_width_additivity')
        for excluded in (
            'solution_set_width_inclusion',
            'optimal_or_sharp_enclosure',
            'division_support',
            'integer_power_support',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class IntervalWidthAdditivityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = width_additivity_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_interval_width_additivity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_fractional_rational_endpoints_are_accepted(self):
        payload = width_additivity_payload()
        payload.update(
            {
                'left_interval': ['1/3', '4/3'],
                'right_interval': ['1/6', '5/6'],
                'sum_interval': ['1/2', '13/6'],
                'left_width': '1',
                'right_width': '2/3',
                'sum_width': '5/3',
            }
        )
        report = ip.check_certificate_by_trusted_base(
            width_additivity_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_wrong_sum_endpoints_are_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('sum_interval', ['3', '9']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('sum_interval does not match', ' '.join(report.errors))

    def test_wrong_width_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('sum_width', '8'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('sum_width does not match', ' '.join(report.errors))

    def test_false_additivity_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('width_additivity', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'width additivity flag does not match', ' '.join(report.errors)
        )

    def test_false_contract_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('sum_endpoints_recomputed', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'does not match the width additivity contract', ' '.join(report.errors)
        )

    def test_nonproper_input_interval_is_rejected(self):
        payload = width_additivity_payload()
        payload['left_interval'] = ['4', '1']
        report = ip.check_certificate_by_trusted_base(
            width_additivity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('must be proper', ' '.join(report.errors))

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.interval_width_additivity_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
