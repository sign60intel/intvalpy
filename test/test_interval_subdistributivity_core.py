"""Tests for the rational interval subdistributivity algebraic core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def subdistributivity_payload():
    """Return a proper interval triple with a holding subdistributivity case."""
    return {
        'left_endpoints': ['-1', '1'],
        'right_left_endpoints': ['1', '2'],
        'right_right_endpoints': ['3', '4'],
        'sum_endpoints': ['4', '6'],
        'left_product_endpoints': ['-2', '2'],
        'right_product_endpoints': ['-4', '4'],
        'product_sum_endpoints': ['-6', '6'],
        'composite_product_endpoints': ['-6', '6'],
        'inclusion_preserved': True,
        'intervals_proper': True,
        'sum_recomputed': True,
        'left_product_recomputed': True,
        'right_product_recomputed': True,
        'product_sum_recomputed': True,
        'composite_product_recomputed': True,
        'inclusion_recomputed': True,
    }


def subdistributivity_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.interval_subdistributivity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else subdistributivity_payload()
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
        claim=ip.INTERVAL_SUBDISTRIBUTIVITY_CLAIM,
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


class IntervalSubdistributivityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_SUBDISTRIBUTIVITY_CLAIM,
            ip.interval_subdistributivity_spec_facts,
            ip.interval_subdistributivity_core_facts,
            ip.check_interval_subdistributivity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_SUBDISTRIBUTIVITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_subdistributivity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'irMul_add_subdistributive'
        )
        for excluded in (
            'equality_distributivity',
            'improper_kaucher_intervals',
            'division_support',
            'integer_power_support',
            'machine_checked_mean_value_theorem',
            'solution_set_inclusion',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class IntervalSubdistributivityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = subdistributivity_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_interval_subdistributivity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_composite_product_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'composite_product_endpoints', ['-5', '5']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('composite_product_endpoints', ' '.join(report.errors))

    def test_wrong_sum_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('sum_endpoints', ['4', '7']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('sum_endpoints', ' '.join(report.errors))

    def test_wrong_inclusion_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inclusion_preserved', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inclusion flag does not match', ' '.join(report.errors))

    def test_false_contract_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inclusion_recomputed', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('does not match the subdistributivity contract', ' '.join(report.errors))

    def test_improper_interval_is_rejected(self):
        payload = subdistributivity_payload()
        payload['right_left_endpoints'] = ['2', '1']
        report = ip.check_certificate_by_trusted_base(
            subdistributivity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('right left interval is not proper', ' '.join(report.errors))

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.other_subdistributivity.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
