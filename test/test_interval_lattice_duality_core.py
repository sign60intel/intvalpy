"""Tests for the interval lattice duality core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def duality_payload():
    """Return two endpoint pairs and their duality identity endpoints."""
    return {
        'a': ['-1', '2'],
        'b': ['-3', '4'],
        'dual_meet': ['2', '-1'],
        'dual_join': ['4', '-3'],
        'opp_meet': ['1', '-2'],
        'opp_join': ['3', '-4'],
        'dual_dual_a': ['-1', '2'],
        'opp_opp_a': ['-1', '2'],
        'dual_meet_is_join_of_duals': True,
        'dual_join_is_meet_of_duals': True,
        'opp_meet_is_join_of_opps': True,
        'opp_join_is_meet_of_opps': True,
        'dual_involution': True,
        'opp_involution': True,
        'declared_endpoints_recomputed': True,
    }


def duality_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.interval_lattice_duality_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else duality_payload())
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
        claim=ip.INTERVAL_LATTICE_DUALITY_CLAIM,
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


class LatticeDualityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_LATTICE_DUALITY_CLAIM,
            ip.interval_lattice_duality_spec_facts,
            ip.interval_lattice_duality_facts,
            ip.check_interval_lattice_duality_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_LATTICE_DUALITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_lattice_duality_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'interval_lattice_duality'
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


class LatticeDualityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = duality_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_interval_lattice_duality_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_identical_endpoints_are_accepted(self):
        payload = duality_payload()
        payload['a'] = ['0', '1']
        payload['b'] = ['0', '1']
        payload['dual_meet'] = ['1', '0']
        payload['dual_join'] = ['1', '0']
        payload['opp_meet'] = ['0', '-1']
        payload['opp_join'] = ['0', '-1']
        payload['dual_dual_a'] = ['0', '1']
        payload['opp_opp_a'] = ['0', '1']
        report = ip.check_certificate_by_trusted_base(
            duality_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_improper_endpoints_are_accepted(self):
        payload = duality_payload()
        payload['a'] = ['3', '1']
        payload['b'] = ['5', '2']
        payload['dual_meet'] = ['1', '5']
        payload['dual_join'] = ['2', '3']
        payload['opp_meet'] = ['-5', '-1']
        payload['opp_join'] = ['-3', '-2']
        payload['dual_dual_a'] = ['3', '1']
        payload['opp_opp_a'] = ['3', '1']
        report = ip.check_certificate_by_trusted_base(
            duality_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_wrong_dual_meet_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('dual_meet', ['1', '2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('dual_meet does not match', ' '.join(report.errors))

    def test_wrong_opp_join_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('opp_join', ['3', '-3']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('opp_join does not match', ' '.join(report.errors))

    def test_malformed_interval_is_rejected(self):
        payload = duality_payload()
        payload['b'] = ['0']
        report = ip.check_certificate_by_trusted_base(
            duality_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_malformed_declared_endpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('dual_join', ['4']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.interval_lattice_duality_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the lattice duality contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.lattice_duality_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
