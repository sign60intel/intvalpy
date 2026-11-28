"""Tests for the promoted inclusion transitivity helper."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def transitive_payload():
    """Return three nested rational intervals and their inclusion facts."""
    return {
        'inner': ['0', '2'],
        'middle': ['-1', '3'],
        'outer': ['-2', '4'],
        'inner_middle_holds': True,
        'middle_outer_holds': True,
        'transitive_inclusion_recomputed': True,
    }


def transitive_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.included_transitive_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else transitive_payload()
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
        claim=ip.INCLUDED_TRANSITIVE_CLAIM,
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


class IncludedTransitiveExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INCLUDED_TRANSITIVE_CLAIM,
            ip.included_transitive_spec_facts,
            ip.included_transitive_facts,
            ip.check_included_transitive_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INCLUDED_TRANSITIVE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.included_transitive_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'included_transitive')
        for excluded in (
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class IncludedTransitiveContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = transitive_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_included_transitive_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_improper_intervals_are_accepted(self):
        payload = transitive_payload()
        payload['inner'] = ['3', '1']
        payload['middle'] = ['2', '2']
        payload['outer'] = ['0', '4']
        report = ip.check_certificate_by_trusted_base(
            transitive_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_fractional_endpoints_are_accepted(self):
        payload = transitive_payload()
        payload['inner'] = ['-3/2', '1/2']
        payload['middle'] = ['-2', '1']
        payload['outer'] = ['-5/2', '3/2']
        report = ip.check_certificate_by_trusted_base(
            transitive_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_missing_first_inclusion_is_rejected(self):
        payload = transitive_payload()
        payload['middle'] = ['1', '3']
        report = ip.check_certificate_by_trusted_base(
            transitive_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('inner_middle_holds', ' '.join(report.errors))

    def test_missing_second_inclusion_is_rejected(self):
        payload = transitive_payload()
        payload['outer'] = ['-1/2', '3/2']
        report = ip.check_certificate_by_trusted_base(
            transitive_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('middle_outer_holds', ' '.join(report.errors))

    def test_false_conclusion_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'transitive_inclusion_recomputed', False
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'transitive_inclusion_recomputed does not match',
            ' '.join(report.errors),
        )

    def test_malformed_endpoint_is_rejected(self):
        payload = transitive_payload()
        payload['outer'] = ['not-rational', '4']
        report = ip.check_certificate_by_trusted_base(
            transitive_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.included_transitive_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the inclusion transitivity contract',
                    ' '.join(report.errors),
                )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.INCLUDED_TRANSITIVE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'included transitive inputs must be a dictionary',
            ' '.join(report.errors),
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.included_transitive_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
