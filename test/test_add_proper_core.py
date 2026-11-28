"""Tests for the promoted addition properness helper."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def add_proper_payload():
    """Return two proper intervals and their endpointwise sum."""
    return {
        'left': ['0', '2'],
        'right': ['1', '3'],
        'sum': ['1', '5'],
        'left_interval_proper': True,
        'right_interval_proper': True,
        'sum_endpoints_recomputed': True,
        'sum_interval_proper': True,
    }


def add_proper_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.add_proper_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else add_proper_payload())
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
        claim=ip.ADD_PROPER_CLAIM,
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


class AddProperExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.ADD_PROPER_CLAIM,
            ip.add_proper_spec_facts,
            ip.add_proper_facts,
            ip.check_add_proper_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.ADD_PROPER_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.add_proper_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'add_proper')
        for excluded in (
            'improper_kaucher_intervals',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class AddProperContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = add_proper_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_add_proper_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_degenerate_point_intervals_are_accepted(self):
        payload = add_proper_payload()
        payload['left'] = ['2', '2']
        payload['right'] = ['3', '3']
        payload['sum'] = ['5', '5']
        report = ip.check_certificate_by_trusted_base(
            add_proper_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_improper_interval_is_rejected(self):
        payload = add_proper_payload()
        payload['right'] = ['3', '1']
        report = ip.check_certificate_by_trusted_base(
            add_proper_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('must be proper', ' '.join(report.errors))

    def test_wrong_sum_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('sum', ['1', '4']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('sum_endpoints_recomputed', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.add_proper_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the addition properness contract',
                    ' '.join(report.errors),
                )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.ADD_PROPER_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'addition properness inputs must be a dictionary',
            ' '.join(report.errors),
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.add_proper_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
