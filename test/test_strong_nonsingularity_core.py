"""Tests for the P1.7 strong-nonsingularity Lean core (book §2.6.1)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def strong_nonsingularity_payload():
    return {
        'mid': [['2', '0'], ['0', '3']],
        'inverseMid': [['1/2', '0'], ['0', '1/3']],
        'radius': [['1/4', '1/4'], ['1/4', '1/4']],
        'deviation': [['1/4', '0'], ['0', '-1/4']],
        'inverse': [['4/9', '0'], ['0', '4/11']],
        'mid_left_inverse_holds': True,
        'radius_nonnegative': True,
        'row_sum_contraction_holds': True,
        'deviation_within_radius': True,
        'right_inverse_holds': True,
        'left_inverse_holds': True,
    }


def strong_nonsingularity_certificate(payload=None):
    specification = ip.strong_nonsingularity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else strong_nonsingularity_payload()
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
        claim=ip.STRONG_NONSINGULARITY_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class StrongNonsingularityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.STRONG_NONSINGULARITY_CLAIM,
            ip.strong_nonsingularity_spec_facts,
            ip.strong_nonsingularity_facts,
            ip.check_strong_nonsingularity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.STRONG_NONSINGULARITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.strong_nonsingularity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'spectral_radius_conformance',
            'exact_book_criterion_necessity',
            'interval_arithmetic_mid_rad_construction',
            'interval_inverse_enclosure',
            'solution_set_preservation',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_strong_nonsingularity_proposition(self):
        self.assertEqual(
            ip.claim_book_references(ip.STRONG_NONSINGULARITY_CLAIM),
            ('2.6.1',),
        )


class StrongNonsingularityFacts(unittest.TestCase):
    def test_recomputes_the_row_sum_criterion(self):
        facts = ip.strong_nonsingularity_facts(
            strong_nonsingularity_payload()
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(
            facts['row_sum_norm'], Fraction(1, 4)
        )
        self.assertEqual(
            facts['perturbed'],
            [[Fraction(9, 4), Fraction(0)],
             [Fraction(0), Fraction(11, 4)]],
        )
        self.assertTrue(facts['mid_left_inverse_holds'])
        self.assertTrue(facts['radius_nonnegative'])
        self.assertTrue(facts['row_sum_contraction_holds'])
        self.assertTrue(facts['deviation_within_radius'])
        self.assertTrue(facts['right_inverse_holds'])
        self.assertTrue(facts['left_inverse_holds'])


class StrongNonsingularityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = strong_nonsingularity_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_strong_nonsingularity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_non_contractive_radius_is_rejected(self):
        payload = strong_nonsingularity_payload()
        payload['radius'] = [['4', '0'], ['0', '4']]
        report = ip.check_certificate_by_trusted_base(
            strong_nonsingularity_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_deviation_outside_radius_is_rejected(self):
        payload = strong_nonsingularity_payload()
        payload['deviation'] = [['1/4', '1'], ['0', '-1/4']]
        report = ip.check_certificate_by_trusted_base(
            strong_nonsingularity_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_inverse_is_rejected(self):
        payload = strong_nonsingularity_payload()
        payload['inverse'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            strong_nonsingularity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('right_inverse_holds', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = strong_nonsingularity_payload()
        payload['mid'] = [['2', '0'], ['1']]
        report = ip.check_certificate_by_trusted_base(
            strong_nonsingularity_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.strong_nonsingularity_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
