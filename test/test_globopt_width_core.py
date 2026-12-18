"""Tests for the GlobOpt width Lean core (book theorem 3.6.1)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def globopt_width_payload():
    return {
        'box': [[0, 1], [0, 1]],
        'steps': 4,
        'epsilon': '7/10',
        'box_proper': True,
        'epsilon_positive': True,
        'every_step_widest_holds': True,
        'widths_nonincreasing': True,
        'final_width_below_epsilon': True,
    }


def globopt_width_certificate(payload=None):
    specification = ip.globopt_width_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else globopt_width_payload()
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
        claim=ip.GLOBOPT_WIDTH_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class GlobOptWidthExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.GLOBOPT_WIDTH_CLAIM,
            ip.globopt_width_spec_facts,
            ip.globopt_width_facts,
            ip.check_globopt_width_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.GLOBOPT_WIDTH_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.globopt_width_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'real_completeness',
            'globopt_working_list',
            'target_function_bounding',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_globopt_convergence(self):
        self.assertEqual(
            ip.claim_book_references(ip.GLOBOPT_WIDTH_CLAIM),
            ('3.6.1',),
        )


class GlobOptWidthFacts(unittest.TestCase):
    def test_recomputes_the_bisection_chain(self):
        facts = ip.globopt_width_facts(globopt_width_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(
            facts['width_sums'],
            [Fraction(2), Fraction(3, 2), Fraction(1), Fraction(3, 4),
             Fraction(1, 2)],
        )
        self.assertEqual(
            facts['final_box'],
            [(Fraction(0), Fraction(1, 4)),
             (Fraction(0), Fraction(1, 4))],
        )
        for field in ip.globopt_width_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_steps_is_reported(self):
        payload = globopt_width_payload()
        del payload['steps']
        facts = ip.globopt_width_facts(payload)
        self.assertIn('steps must be a nonnegative integer', facts['errors'])


class GlobOptWidthContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = globopt_width_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_globopt_width_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_too_small_epsilon_is_rejected(self):
        payload = globopt_width_payload()
        payload['epsilon'] = '1/10'
        report = ip.check_certificate_by_trusted_base(
            globopt_width_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('final_width_below_epsilon', ' '.join(report.errors))

    def test_negative_steps_are_rejected(self):
        payload = globopt_width_payload()
        payload['steps'] = -1
        report = ip.check_certificate_by_trusted_base(
            globopt_width_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_malformed_box_is_rejected(self):
        payload = globopt_width_payload()
        payload['box'] = [[0, 1], [2]]
        report = ip.check_certificate_by_trusted_base(
            globopt_width_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.globopt_width_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
