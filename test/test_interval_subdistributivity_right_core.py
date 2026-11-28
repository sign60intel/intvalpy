"""Tests for the right interval subdistributivity core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def subdistributivity_payload():
    """Return three proper intervals and their recomputed product endpoints."""
    return {
        'left_left_endpoints': ['0', '2'],
        'left_right_endpoints': ['1', '3'],
        'right_endpoints': ['-1', '4'],
        'sum_endpoints': ['1', '5'],
        'left_product_endpoints': ['-2', '8'],
        'right_product_endpoints': ['-3', '12'],
        'product_sum_endpoints': ['-5', '20'],
        'composite_product_endpoints': ['-5', '20'],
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
    specification = ip.interval_subdistributivity_right_spec_facts()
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
        claim=ip.INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM,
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


class SubdistributivityRightExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM,
            ip.interval_subdistributivity_right_spec_facts,
            ip.interval_subdistributivity_right_facts,
            ip.check_interval_subdistributivity_right_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_subdistributivity_right_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'irMul_add_subdistributive_right',
        )
        for excluded in (
            'equality_distributivity',
            'improper_kaucher_intervals',
            'solution_set_inclusion',
            'global_range_optimality',
            'division_support',
            'integer_power_support',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class SubdistributivityRightContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = subdistributivity_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_interval_subdistributivity_right_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_degenerate_point_intervals_are_accepted(self):
        payload = subdistributivity_payload()
        payload['left_left_endpoints'] = ['2', '2']
        payload['left_right_endpoints'] = ['3', '3']
        payload['right_endpoints'] = ['4', '4']
        payload['sum_endpoints'] = ['5', '5']
        payload['left_product_endpoints'] = ['8', '8']
        payload['right_product_endpoints'] = ['12', '12']
        payload['product_sum_endpoints'] = ['20', '20']
        payload['composite_product_endpoints'] = ['20', '20']
        report = ip.check_certificate_by_trusted_base(
            subdistributivity_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_wrong_composite_product_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'composite_product_endpoints', ['-4', '20']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'composite_product_endpoints does not match', ' '.join(report.errors)
        )

    def test_wrong_sum_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('sum_endpoints', ['1', '4']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('sum_endpoints does not match', ' '.join(report.errors))

    def test_improper_interval_is_rejected(self):
        payload = subdistributivity_payload()
        payload['right_endpoints'] = ['4', '-1']
        report = ip.check_certificate_by_trusted_base(
            subdistributivity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('not proper', ' '.join(report.errors))

    def test_malformed_interval_is_rejected(self):
        payload = subdistributivity_payload()
        payload['left_left_endpoints'] = ['0']
        report = ip.check_certificate_by_trusted_base(
            subdistributivity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.interval_subdistributivity_right_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the right subdistributivity contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.subdistributivity_right_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
