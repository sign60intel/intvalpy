"""Tests for the nonlinear tolerance core (book theorem 11.3.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def tolerance_nonlinear_payload():
    return {
        'parameter': [[[1, 1]]],
        'rhs': [[1, 2]],
        'star': [[1, 2]],
        'box': [['3/2', '3/2']],
        'entry': [[1]],
        'star_proper': True,
        'box_within_star': True,
        'formal_holds': True,
        'entry_member': True,
        'tolerance_inclusion_holds': True,
    }


def tolerance_nonlinear_certificate(payload=None):
    specification = ip.formal_tolerance_nonlinear_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else tolerance_nonlinear_payload()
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
        claim=ip.FORMAL_TOLERANCE_NONLINEAR_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ToleranceNonlinearExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.FORMAL_TOLERANCE_NONLINEAR_CLAIM,
            ip.formal_tolerance_nonlinear_spec_facts,
            ip.formal_tolerance_nonlinear_facts,
            ip.check_formal_tolerance_nonlinear_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.FORMAL_TOLERANCE_NONLINEAR_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.formal_tolerance_nonlinear_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'concrete_nonlinear_monotonicity',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_tolerance_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.FORMAL_TOLERANCE_NONLINEAR_CLAIM),
            ('11.3.2',),
        )


class ToleranceNonlinearFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.formal_tolerance_nonlinear_facts(tolerance_nonlinear_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.formal_tolerance_nonlinear_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_box_outside_star_is_detected(self):
        payload = tolerance_nonlinear_payload()
        payload['box'] = [['5/2', '5/2']]
        facts = ip.formal_tolerance_nonlinear_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['box_within_star'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = tolerance_nonlinear_payload()
        payload['box'] = [['3/2', '3/2'], [0, 0]]
        facts = ip.formal_tolerance_nonlinear_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class ToleranceNonlinearContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = tolerance_nonlinear_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_formal_tolerance_nonlinear_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = tolerance_nonlinear_payload()
        payload['tolerance_inclusion_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_nonlinear_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('tolerance_inclusion_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.formal_tolerance_nonlinear_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
