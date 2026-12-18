"""Tests for the Zyuzin formal contraction Lean core (book theorem 12.4.1)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def zyuzin_formal_contraction_payload():
    return {
        'matrix': [
            [[3, 4], [1, 1]],
            [[1, 1], [4, 5]],
        ],
        'offset': ['1', '1'],
        'x': ['16/11', '15/11'],
        'y': ['16/11', '15/11'],
        'diagonal_zero_free': True,
        'dominance_holds': True,
        'row_sum_contraction_holds': True,
        'x_fixed_point_holds': True,
        'y_fixed_point_holds': True,
        'points_coincide': True,
    }


def zyuzin_formal_contraction_certificate(payload=None):
    specification = ip.zyuzin_formal_contraction_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else zyuzin_formal_contraction_payload()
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
        claim=ip.ZYUZIN_FORMAL_CONTRACTION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ZyuzinFormalContractionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.ZYUZIN_FORMAL_CONTRACTION_CLAIM,
            ip.zyuzin_formal_contraction_spec_facts,
            ip.zyuzin_formal_contraction_facts,
            ip.check_zyuzin_formal_contraction_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.ZYUZIN_FORMAL_CONTRACTION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.zyuzin_formal_contraction_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'schroeder_fixed_point_theorem',
            'formal_solution_existence',
            'kaucher_multiplicative_algebra',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_zyuzin_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.ZYUZIN_FORMAL_CONTRACTION_CLAIM),
            ('12.4.1',),
        )


class ZyuzinFormalContractionFacts(unittest.TestCase):
    def test_recomputes_the_contraction(self):
        facts = ip.zyuzin_formal_contraction_facts(
            zyuzin_formal_contraction_payload()
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['minMagnitude'], [Fraction(3), Fraction(4)])
        self.assertEqual(
            facts['contraction'],
            [[Fraction(0), Fraction(1, 3)], [Fraction(1, 4), Fraction(0)]],
        )
        self.assertEqual(facts['row_sum'], [Fraction(1, 3), Fraction(1, 4)])
        self.assertEqual(
            facts['x_image'], [Fraction(16, 11), Fraction(15, 11)]
        )
        for field in ip.zyuzin_formal_contraction_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_x_is_reported(self):
        payload = zyuzin_formal_contraction_payload()
        del payload['x']
        facts = ip.zyuzin_formal_contraction_facts(payload)
        self.assertIn('x has the wrong shape', facts['errors'])


class ZyuzinFormalContractionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = zyuzin_formal_contraction_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_zyuzin_formal_contraction_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_non_dominant_matrix_is_rejected(self):
        payload = zyuzin_formal_contraction_payload()
        payload['matrix'] = [
            [[1, 1], [1, 1]],
            [[1, 1], [2, 2]],
        ]
        report = ip.check_certificate_by_trusted_base(
            zyuzin_formal_contraction_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('dominance_holds', ' '.join(report.errors))

    def test_wrong_offset_is_rejected(self):
        payload = zyuzin_formal_contraction_payload()
        payload['offset'] = ['2', '1']
        report = ip.check_certificate_by_trusted_base(
            zyuzin_formal_contraction_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('x_fixed_point_holds', ' '.join(report.errors))

    def test_distinct_points_are_rejected(self):
        payload = zyuzin_formal_contraction_payload()
        payload['y'] = ['1', '1']
        report = ip.check_certificate_by_trusted_base(
            zyuzin_formal_contraction_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_zero_diagonal_is_rejected(self):
        payload = zyuzin_formal_contraction_payload()
        payload['matrix'] = [
            [[0, 4], [1, 1]],
            [[1, 1], [4, 5]],
        ]
        report = ip.check_certificate_by_trusted_base(
            zyuzin_formal_contraction_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.zyuzin_formal_contraction_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
