"""Tests for the Gauss-Seidel limit Lean core (book theorem 7.3.1)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def gauss_seidel_limit_payload():
    return {
        'matrix': [
            [[2, 3], [0, 1]],
            [[0, 1], [4, 5]],
        ],
        'rhs': [[1, 2], [1, 2]],
        'limit': [[1 / 2, 3 / 4], [1 / 4, 5 / 16]],
        'inverse': [['4/7', '1/7'], ['1/7', '2/7']],
        'limit_proper': True,
        'diagonal_zero_free': True,
        'fixed_inclusion_holds': True,
        'comparant_bound_holds': True,
        'comparant_right_inverse_holds': True,
        'comparant_left_inverse_holds': True,
        'inverse_nonnegative': True,
        'inverse_bound_holds': True,
    }


def gauss_seidel_limit_certificate(payload=None):
    specification = ip.gauss_seidel_limit_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else gauss_seidel_limit_payload()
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
        claim=ip.GAUSS_SEIDEL_LIMIT_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class GaussSeidelLimitExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.GAUSS_SEIDEL_LIMIT_CLAIM,
            ip.gauss_seidel_limit_spec_facts,
            ip.gauss_seidel_limit_facts,
            ip.check_gauss_seidel_limit_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.GAUSS_SEIDEL_LIMIT_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.gauss_seidel_limit_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'real_completeness',
            'nested_iteration_convergence',
            'gauss_seidel_operator',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_gauss_seidel_limit(self):
        self.assertEqual(
            ip.claim_book_references(ip.GAUSS_SEIDEL_LIMIT_CLAIM),
            ('7.3.1',),
        )


class GaussSeidelLimitFacts(unittest.TestCase):
    def test_recomputes_the_comparant_bounds(self):
        facts = ip.gauss_seidel_limit_facts(gauss_seidel_limit_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(
            facts['comparant'],
            [[Fraction(2), Fraction(-1)], [Fraction(-1), Fraction(4)]],
        )
        self.assertEqual(
            facts['limit_magnitudes'], [Fraction(3, 4), Fraction(5, 16)]
        )
        self.assertEqual(facts['images'][1], (Fraction(1, 20), Fraction(1, 2)))
        for field in ip.gauss_seidel_limit_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_limit_is_reported(self):
        payload = gauss_seidel_limit_payload()
        del payload['limit']
        facts = ip.gauss_seidel_limit_facts(payload)
        self.assertIn('limit has the wrong shape', facts['errors'])


class GaussSeidelLimitContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = gauss_seidel_limit_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_gauss_seidel_limit_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_limit_outside_image_is_rejected(self):
        payload = gauss_seidel_limit_payload()
        payload['limit'] = [[1, 1], [1, 1]]
        report = ip.check_certificate_by_trusted_base(
            gauss_seidel_limit_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('fixed_inclusion_holds', ' '.join(report.errors))

    def test_zero_diagonal_is_rejected(self):
        payload = gauss_seidel_limit_payload()
        payload['matrix'] = [
            [[0, 3], [0, 1]],
            [[0, 1], [4, 5]],
        ]
        report = ip.check_certificate_by_trusted_base(
            gauss_seidel_limit_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_inverse_is_rejected(self):
        payload = gauss_seidel_limit_payload()
        payload['inverse'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            gauss_seidel_limit_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('comparant_right_inverse_holds', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = gauss_seidel_limit_payload()
        payload['matrix'] = [
            [[2, 3], [0, 1]],
            [[0, 1]],
        ]
        report = ip.check_certificate_by_trusted_base(
            gauss_seidel_limit_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.gauss_seidel_limit_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
