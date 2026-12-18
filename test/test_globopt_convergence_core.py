"""Tests for the GlobOpt convergence Lean core (book theorem 3.6.2)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def globopt_convergence_payload():
    return {
        'values': [['9/10', '11/10'], ['19/20', '21/20'], ['1', '1']],
        'minimum': '1',
        'epsilon': '1/2',
        'epsilon_positive': True,
        'minimum_contained': True,
        'widths_below_epsilon': True,
        'endpoints_within_epsilon': True,
    }


def globopt_convergence_certificate(payload=None):
    specification = ip.globopt_convergence_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else globopt_convergence_payload()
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
        claim=ip.GLOBOPT_CONVERGENCE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class GlobOptConvergenceExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.GLOBOPT_CONVERGENCE_CLAIM,
            ip.globopt_convergence_spec_facts,
            ip.globopt_convergence_facts,
            ip.check_globopt_convergence_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.GLOBOPT_CONVERGENCE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.globopt_convergence_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'real_completeness',
            'globopt_working_list',
            'natural_extension_convergence',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_globopt_convergence(self):
        self.assertEqual(
            ip.claim_book_references(ip.GLOBOPT_CONVERGENCE_CLAIM),
            ('3.6.2',),
        )


class GlobOptConvergenceFacts(unittest.TestCase):
    def test_recomputes_the_epsilon_witness(self):
        facts = ip.globopt_convergence_facts(globopt_convergence_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(
            facts['widths'],
            [Fraction(1, 5), Fraction(1, 10), Fraction(0)],
        )
        self.assertEqual(
            facts['endpoint_distances'],
            [(Fraction(1, 10), Fraction(1, 10)),
             (Fraction(1, 20), Fraction(1, 20)),
             (Fraction(0), Fraction(0))],
        )
        for field in ip.globopt_convergence_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_minimum_is_reported(self):
        payload = globopt_convergence_payload()
        del payload['minimum']
        facts = ip.globopt_convergence_facts(payload)
        self.assertIn('minimum has the wrong shape', facts['errors'])


class GlobOptConvergenceContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = globopt_convergence_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_globopt_convergence_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_estimate_without_minimum_is_rejected(self):
        payload = globopt_convergence_payload()
        payload['values'] = [[2, 3], ['19/20', '21/20'], [1, 1]]
        report = ip.check_certificate_by_trusted_base(
            globopt_convergence_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('minimum_contained', ' '.join(report.errors))

    def test_wide_estimate_is_rejected(self):
        payload = globopt_convergence_payload()
        payload['values'] = [[0, 2], ['19/20', '21/20'], [1, 1]]
        report = ip.check_certificate_by_trusted_base(
            globopt_convergence_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('widths_below_epsilon', ' '.join(report.errors))

    def test_nonpositive_epsilon_is_rejected(self):
        payload = globopt_convergence_payload()
        payload['epsilon'] = '0'
        report = ip.check_certificate_by_trusted_base(
            globopt_convergence_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_malformed_values_are_rejected(self):
        payload = globopt_convergence_payload()
        payload['values'] = [['9/10', '11/10'], [1]]
        report = ip.check_certificate_by_trusted_base(
            globopt_convergence_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.globopt_convergence_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
