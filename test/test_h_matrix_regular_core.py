"""Tests for the P1.6 H-matrix regularity Lean core (book §2.9)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def h_matrix_payload():
    return {
        'matrix': [['2', '1'], ['-1', '2']],
        'inverse': [['2/5', '-1/5'], ['1/5', '2/5']],
        'comparant_z_matrix': True,
        'comparant_positive_row_sums': True,
        'right_inverse_holds': True,
        'left_inverse_holds': True,
    }


def h_matrix_certificate(payload=None):
    specification = ip.h_matrix_regular_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else h_matrix_payload())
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
        claim=ip.H_MATRIX_REGULAR_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class HMatrixExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.H_MATRIX_REGULAR_CLAIM,
            ip.h_matrix_regular_spec_facts,
            ip.h_matrix_regular_facts,
            ip.check_h_matrix_regular_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.H_MATRIX_REGULAR_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.h_matrix_regular_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'interval_h_matrix_regularity',
            'inverse_norm_bound_by_comparant',
            'general_positive_vector_comparant_criterion',
            'spectral_radius_conformance',
            'solution_set_preservation',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_h_matrix_section(self):
        self.assertEqual(
            ip.claim_book_references(ip.H_MATRIX_REGULAR_CLAIM), ('2.9',)
        )


class HMatrixFacts(unittest.TestCase):
    def test_recomputes_the_comparant_criterion(self):
        facts = ip.h_matrix_regular_facts(h_matrix_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(
            facts['comparant'],
            [[Fraction(2), Fraction(-1)],
             [Fraction(-1), Fraction(2)]],
        )
        self.assertTrue(facts['comparant_z_matrix'])
        self.assertTrue(facts['comparant_positive_row_sums'])
        self.assertTrue(facts['right_inverse_holds'])
        self.assertTrue(facts['left_inverse_holds'])


class HMatrixContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = h_matrix_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_h_matrix_regular_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_non_positive_comparant_row_sums_are_rejected(self):
        payload = h_matrix_payload()
        payload['matrix'] = [['1', '2'], ['2', '1']]
        payload['inverse'] = [['-1/3', '2/3'], ['2/3', '-1/3']]
        payload['comparant_positive_row_sums'] = False
        report = ip.check_certificate_by_trusted_base(
            h_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_inverse_is_rejected(self):
        payload = h_matrix_payload()
        payload['inverse'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            h_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('right_inverse_holds', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = h_matrix_payload()
        payload['matrix'] = [['2', '1'], ['-1']]
        report = ip.check_certificate_by_trusted_base(
            h_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.h_matrix_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
