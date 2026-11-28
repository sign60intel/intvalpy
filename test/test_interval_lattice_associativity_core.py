"""Tests for the interval lattice associativity core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def lattice_payload():
    """Return three endpoint pairs with their recomputed parenthesisations."""
    return {
        'left': ['-1', '2'],
        'middle': ['-3', '4'],
        'right': ['-2', '5'],
        'meet_left_assoc': ['-1', '2'],
        'meet_right_assoc': ['-1', '2'],
        'join_left_assoc': ['-3', '5'],
        'join_right_assoc': ['-3', '5'],
        'meet_associative': True,
        'join_associative': True,
        'declared_endpoints_recomputed': True,
    }


def lattice_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.interval_lattice_associativity_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else lattice_payload())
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
        claim=ip.INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM,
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


class LatticeAssociativityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM,
            ip.interval_lattice_associativity_spec_facts,
            ip.interval_lattice_associativity_facts,
            ip.check_interval_lattice_associativity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_lattice_associativity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'interval_lattice_associativity'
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


class LatticeAssociativityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = lattice_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_interval_lattice_associativity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_identical_endpoints_are_accepted(self):
        payload = lattice_payload()
        payload['left'] = ['0', '1']
        payload['middle'] = ['0', '1']
        payload['right'] = ['0', '1']
        payload['meet_left_assoc'] = ['0', '1']
        payload['meet_right_assoc'] = ['0', '1']
        payload['join_left_assoc'] = ['0', '1']
        payload['join_right_assoc'] = ['0', '1']
        report = ip.check_certificate_by_trusted_base(
            lattice_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_improper_endpoints_are_accepted(self):
        payload = lattice_payload()
        payload['left'] = ['3', '1']
        payload['middle'] = ['5', '2']
        payload['right'] = ['4', '0']
        payload['meet_left_assoc'] = ['5', '0']
        payload['meet_right_assoc'] = ['5', '0']
        payload['join_left_assoc'] = ['3', '2']
        payload['join_right_assoc'] = ['3', '2']
        report = ip.check_certificate_by_trusted_base(
            lattice_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_wrong_declared_meet_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('meet_left_assoc', ['-2', '2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'meet_left_assoc does not match', ' '.join(report.errors)
        )

    def test_wrong_declared_join_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('join_right_assoc', ['-3', '4']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'join_right_assoc does not match', ' '.join(report.errors)
        )

    def test_malformed_interval_is_rejected(self):
        payload = lattice_payload()
        payload['right'] = ['0']
        report = ip.check_certificate_by_trusted_base(
            lattice_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_malformed_declared_endpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('meet_right_assoc', ['-1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.interval_lattice_associativity_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the lattice associativity contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.lattice_associativity_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
