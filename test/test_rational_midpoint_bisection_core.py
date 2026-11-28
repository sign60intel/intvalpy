"""Tests for the scalar rational midpoint bisection core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def midpoint_payload():
    """Return ordered rational endpoints and midpoint witnesses."""
    return {
        'lower': '-1',
        'upper': '3',
        'midpoint': '1',
        'left_distance': '2',
        'right_distance': '2',
        'total_width': '4',
        'order_holds': True,
        'midpoint_recomputed': True,
        'lower_le_midpoint': True,
        'midpoint_le_upper': True,
        'left_distance_recomputed': True,
        'right_distance_recomputed': True,
        'total_width_recomputed': True,
        'left_halves_width': True,
        'right_halves_width': True,
        'distances_sum_to_width': True,
    }


def midpoint_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.rational_midpoint_bisection_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else midpoint_payload())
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
        claim=ip.RATIONAL_MIDPOINT_BISECTION_CLAIM,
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


class RationalMidpointExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.RATIONAL_MIDPOINT_BISECTION_CLAIM,
            ip.rational_midpoint_bisection_spec_facts,
            ip.rational_midpoint_bisection_facts,
            ip.check_rational_midpoint_bisection_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.RATIONAL_MIDPOINT_BISECTION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.rational_midpoint_bisection_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'rational_midpoint_bisection_identity'
        )
        for excluded in (
            'binary64_midpoint',
            'floating_point_midpoint',
            'interval_midpoint',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class RationalMidpointContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = midpoint_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_rational_midpoint_bisection_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_negative_and_fractional_endpoints_are_accepted(self):
        payload = midpoint_payload()
        payload['lower'] = '-3/2'
        payload['upper'] = '-1/2'
        payload['midpoint'] = '-1'
        payload['left_distance'] = '1/2'
        payload['right_distance'] = '1/2'
        payload['total_width'] = '1'
        report = ip.check_certificate_by_trusted_base(
            midpoint_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_unordered_endpoints_are_rejected(self):
        payload = midpoint_payload()
        payload['lower'] = '3'
        payload['upper'] = '-1'
        report = ip.check_certificate_by_trusted_base(
            midpoint_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('ordered', ' '.join(report.errors))

    def test_wrong_midpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('midpoint', '0'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('midpoint_recomputed does not match', ' '.join(report.errors))

    def test_wrong_distance_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('right_distance', '3'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'right_distance_recomputed does not match', ' '.join(report.errors)
        )

    def test_wrong_total_width_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('total_width', '5'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'total_width_recomputed does not match', ' '.join(report.errors)
        )

    def test_malformed_endpoint_is_rejected(self):
        payload = midpoint_payload()
        payload['upper'] = 'not-rational'
        report = ip.check_certificate_by_trusted_base(
            midpoint_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('not a rational number', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.rational_midpoint_bisection_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the midpoint contract', ' '.join(report.errors)
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.midpoint_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
