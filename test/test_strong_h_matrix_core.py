"""Tests for the strong H-matrix Lean core (book theorem 2.9.4)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def strong_h_matrix_payload():
    return {
        'mid': [['2', '0'], ['0', '3']],
        'inverseMid': [['1/2', '0'], ['0', '1/3']],
        'radius': [['1/4', '1/4'], ['1/4', '1/4']],
        'weight': ['1', '1'],
        'deviation': [['1/4', '0'], ['0', '-1/4']],
        'inverse': [['4/9', '0'], ['0', '4/11']],
        'mid_left_inverse_holds': True,
        'mid_right_inverse_holds': True,
        'radius_nonnegative': True,
        'weight_positive': True,
        'radius_contraction_holds': True,
        'deviation_within_radius': True,
        'normalized_right_inverse_holds': True,
        'normalized_left_inverse_holds': True,
        'right_inverse_holds': True,
        'left_inverse_holds': True,
    }


def strong_h_matrix_certificate(payload=None):
    specification = ip.strong_h_matrix_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else strong_h_matrix_payload()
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
        claim=ip.STRONG_H_MATRIX_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class StrongHMatrixExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.STRONG_H_MATRIX_CLAIM,
            ip.strong_h_matrix_spec_facts,
            ip.strong_h_matrix_facts,
            ip.check_strong_h_matrix_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.STRONG_H_MATRIX_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.strong_h_matrix_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'spectral_radius_conformance',
            'perron_frobenius_equivalence',
            'exact_book_criterion_necessity',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_strong_nonsingularity_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.STRONG_H_MATRIX_CLAIM),
            ('2.9.4',),
        )


class StrongHMatrixFacts(unittest.TestCase):
    def test_recomputes_the_weighted_criterion(self):
        facts = ip.strong_h_matrix_facts(strong_h_matrix_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(
            facts['contraction'],
            [[Fraction(1, 8), Fraction(1, 8)],
             [Fraction(1, 12), Fraction(1, 12)]],
        )
        self.assertEqual(
            facts['contraction_image'],
            [Fraction(1, 4), Fraction(1, 6)],
        )
        self.assertEqual(
            facts['normalized'],
            [[Fraction(9, 8), Fraction(0)],
             [Fraction(0), Fraction(11, 12)]],
        )
        self.assertEqual(
            facts['normalizedInverse'],
            [[Fraction(8, 9), Fraction(0)],
             [Fraction(0), Fraction(12, 11)]],
        )
        for field in ip.strong_h_matrix_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_weight_is_reported(self):
        payload = strong_h_matrix_payload()
        del payload['weight']
        facts = ip.strong_h_matrix_facts(payload)
        self.assertIn('weight has the wrong shape', facts['errors'])


class StrongHMatrixContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = strong_h_matrix_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_strong_h_matrix_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_non_contractive_radius_is_rejected(self):
        payload = strong_h_matrix_payload()
        payload['radius'] = [['4', '0'], ['0', '4']]
        report = ip.check_certificate_by_trusted_base(
            strong_h_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_deviation_outside_radius_is_rejected(self):
        payload = strong_h_matrix_payload()
        payload['deviation'] = [['1/4', '1'], ['0', '-1/4']]
        report = ip.check_certificate_by_trusted_base(
            strong_h_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_inverse_is_rejected(self):
        payload = strong_h_matrix_payload()
        payload['inverse'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            strong_h_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('right_inverse_holds', ' '.join(report.errors))

    def test_wrong_mid_inverse_is_rejected(self):
        payload = strong_h_matrix_payload()
        payload['inverseMid'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            strong_h_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('mid_left_inverse_holds', ' '.join(report.errors))

    def test_non_positive_weight_is_rejected(self):
        payload = strong_h_matrix_payload()
        payload['weight'] = ['1', '0']
        report = ip.check_certificate_by_trusted_base(
            strong_h_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_malformed_matrix_is_rejected(self):
        payload = strong_h_matrix_payload()
        payload['mid'] = [['2', '0'], ['1']]
        report = ip.check_certificate_by_trusted_base(
            strong_h_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.strong_h_matrix_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
