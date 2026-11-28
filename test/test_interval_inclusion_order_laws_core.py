"""Tests for the interval inclusion order laws core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def inclusion_payload():
    """Return a strict inclusion chain and its recomputed law facts."""
    return {
        'left': ['-1', '2'],
        'middle': ['-2', '3'],
        'right': ['-3', '4'],
        'left_included_left': True,
        'left_included_middle': True,
        'middle_included_right': True,
        'left_included_right': True,
        'middle_included_left': False,
        'dual_left_included_dual_middle': False,
        'opp_left_included_opp_middle': False,
        'inclusion_reflexive': True,
        'inclusion_transitive': True,
        'inclusion_antisymmetric': True,
        'included_dual_reverses': True,
        'included_opp_reverses': True,
        'declared_inclusions_recomputed': True,
    }


def inclusion_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.interval_inclusion_order_laws_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else inclusion_payload())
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
        claim=ip.INTERVAL_INCLUSION_ORDER_LAWS_CLAIM,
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


class InclusionOrderLawsExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.INTERVAL_INCLUSION_ORDER_LAWS_CLAIM,
            ip.interval_inclusion_order_laws_spec_facts,
            ip.interval_inclusion_order_laws_facts,
            ip.check_interval_inclusion_order_laws_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.INTERVAL_INCLUSION_ORDER_LAWS_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.interval_inclusion_order_laws_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'interval_inclusion_order_laws')
        for excluded in (
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'division_support',
            'integer_power_support',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class InclusionOrderLawsContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = inclusion_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_interval_inclusion_order_laws_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_antisymmetric_identical_intervals_are_accepted(self):
        payload = inclusion_payload()
        payload['left'] = ['0', '1']
        payload['middle'] = ['0', '1']
        payload['right'] = ['-1', '2']
        payload['left_included_middle'] = True
        payload['middle_included_left'] = True
        payload['dual_left_included_dual_middle'] = True
        payload['opp_left_included_opp_middle'] = True
        report = ip.check_certificate_by_trusted_base(
            inclusion_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_improper_endpoints_are_accepted(self):
        payload = inclusion_payload()
        payload['left'] = ['3', '1']
        payload['middle'] = ['2', '4']
        payload['right'] = ['0', '5']
        report = ip.check_certificate_by_trusted_base(
            inclusion_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_wrong_declared_inclusion_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('left_included_middle', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'left_included_middle does not match', ' '.join(report.errors)
        )

    def test_wrong_declared_dual_relation_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'dual_left_included_dual_middle', True
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'dual_left_included_dual_middle does not match',
            ' '.join(report.errors),
        )

    def test_malformed_interval_is_rejected(self):
        payload = inclusion_payload()
        payload['left'] = ['0']
        report = ip.check_certificate_by_trusted_base(
            inclusion_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.interval_inclusion_order_laws_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the inclusion order contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.inclusion_order_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
