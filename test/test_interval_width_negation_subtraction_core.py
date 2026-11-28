"""Tests for the interval width negation/subtraction core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def width_algebra_payload():
    """Return two endpoint pairs and their recomputed width witnesses."""
    return {
        'first_endpoints': ['-1', '2'],
        'second_endpoints': ['-3', '4'],
        'negation_endpoints': ['-2', '1'],
        'subtraction_endpoints': ['-5', '5'],
        'first_width': '3',
        'negated_width': '3',
        'second_width': '7',
        'subtraction_width': '10',
        'negation_endpoints_recomputed': True,
        'subtraction_endpoints_recomputed': True,
        'first_width_recomputed': True,
        'negated_width_recomputed': True,
        'second_width_recomputed': True,
        'subtraction_width_recomputed': True,
        'width_negation_recomputed': True,
        'width_subtraction_recomputed': True,
    }


def width_algebra_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.interval_width_negation_subtraction_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else width_algebra_payload()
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
        claim=ip.INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM,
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


class WidthNegationSubtractionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM,
            ip.interval_width_negation_subtraction_spec_facts,
            ip.interval_width_negation_subtraction_facts,
            ip.check_interval_width_negation_subtraction_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_width_negation_subtraction_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'interval_width_negation_subtraction'
        )
        for excluded in (
            'solution_set_width_inclusion',
            'optimal_or_sharp_enclosure',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'division_support',
            'integer_power_support',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class WidthNegationSubtractionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = width_algebra_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_interval_width_negation_subtraction_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_improper_endpoints_are_accepted(self):
        payload = width_algebra_payload()
        payload['first_endpoints'] = ['3', '1']
        payload['second_endpoints'] = ['5', '2']
        payload['negation_endpoints'] = ['-1', '-3']
        payload['subtraction_endpoints'] = ['1', '-4']
        payload['first_width'] = '-2'
        payload['negated_width'] = '-2'
        payload['second_width'] = '-3'
        payload['subtraction_width'] = '-5'
        report = ip.check_certificate_by_trusted_base(
            width_algebra_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_wrong_negation_endpoints_are_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'negation_endpoints', ['-1', '2']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'negation_endpoints does not match', ' '.join(report.errors)
        )

    def test_wrong_subtraction_width_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('subtraction_width', '11'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'subtraction_width does not match', ' '.join(report.errors)
        )

    def test_malformed_interval_is_rejected(self):
        payload = width_algebra_payload()
        payload['second_endpoints'] = ['4']
        report = ip.check_certificate_by_trusted_base(
            width_algebra_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.interval_width_negation_subtraction_spec_facts()[
            'checked_facts'
        ]:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the width algebra contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.width_algebra_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
