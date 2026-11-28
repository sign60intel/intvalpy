"""Tests for the interval lattice distributivity core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def distributivity_payload():
    """Return three endpoint pairs with their distributivity identities."""
    return {
        'a': ['-1', '2'],
        'b': ['-3', '4'],
        'c': ['-2', '5'],
        'meet_over_join_left': ['-1', '2'],
        'meet_over_join_right': ['-1', '2'],
        'join_over_meet_left': ['-2', '4'],
        'join_over_meet_right': ['-2', '4'],
        'meet_distributes_over_join': True,
        'join_distributes_over_meet': True,
        'declared_endpoints_recomputed': True,
    }


def distributivity_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.interval_lattice_distributivity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else distributivity_payload()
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
        claim=ip.INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM,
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


class LatticeDistributivityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM,
            ip.interval_lattice_distributivity_spec_facts,
            ip.interval_lattice_distributivity_facts,
            ip.check_interval_lattice_distributivity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_lattice_distributivity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'interval_lattice_distributivity'
        )
        for excluded in (
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'division_support',
            'integer_power_support',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class LatticeDistributivityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = distributivity_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_interval_lattice_distributivity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_identical_endpoints_are_accepted(self):
        payload = distributivity_payload()
        payload['a'] = ['0', '1']
        payload['b'] = ['0', '1']
        payload['c'] = ['0', '1']
        payload['meet_over_join_left'] = ['0', '1']
        payload['meet_over_join_right'] = ['0', '1']
        payload['join_over_meet_left'] = ['0', '1']
        payload['join_over_meet_right'] = ['0', '1']
        report = ip.check_certificate_by_trusted_base(
            distributivity_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_improper_endpoints_are_accepted(self):
        payload = distributivity_payload()
        payload['a'] = ['3', '1']
        payload['b'] = ['5', '2']
        payload['c'] = ['4', '0']
        payload['meet_over_join_left'] = ['4', '1']
        payload['meet_over_join_right'] = ['4', '1']
        payload['join_over_meet_left'] = ['3', '1']
        payload['join_over_meet_right'] = ['3', '1']
        report = ip.check_certificate_by_trusted_base(
            distributivity_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_wrong_declared_meet_over_join_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'meet_over_join_left', ['-2', '2']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'meet_over_join_left does not match', ' '.join(report.errors)
        )

    def test_wrong_declared_join_over_meet_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'join_over_meet_right', ['-3', '4']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'join_over_meet_right does not match', ' '.join(report.errors)
        )

    def test_malformed_interval_is_rejected(self):
        payload = distributivity_payload()
        payload['c'] = ['0']
        report = ip.check_certificate_by_trusted_base(
            distributivity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_malformed_declared_endpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('join_over_meet_left', ['-2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.interval_lattice_distributivity_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the lattice distributivity contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.lattice_distributivity_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
