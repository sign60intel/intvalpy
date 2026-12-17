"""Tests for the 2.9.2 midpoint-radius H-matrix Lean core (book §2.9.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def radius_payload():
    return {
        'matrix': [
            [['2', '3'], ['1', '1']],
            [['1', '1'], ['2', '3']],
        ],
        'mid_witness': ['1', '1'],
        'radius_witness': ['1', '1'],
        'weight': ['1', '1'],
        'comparison_inverse': [['10/21', '4/21'], ['4/21', '10/21']],
        'source_data_proper': True,
        'mid_z_matrix': True,
        'mid_witness_positive': True,
        'mid_image_positive': True,
        'radius_z_matrix': True,
        'radius_witness_positive': True,
        'radius_image_positive': True,
        'mid_minus_radius_le_comparison': True,
        'h_matrix_witness': True,
        'mid_inverse_holds': True,
        'criterion_equality_holds': True,
        'radius_contraction_holds': True,
    }


def radius_certificate(payload=None):
    specification = ip.h_matrix_radius_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else radius_payload())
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
        claim=ip.H_MATRIX_RADIUS_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class HMatrixRadiusExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.H_MATRIX_RADIUS_CLAIM,
            ip.h_matrix_radius_spec_facts,
            ip.h_matrix_radius_facts,
            ip.check_h_matrix_radius_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.H_MATRIX_RADIUS_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.h_matrix_radius_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'spectral_radius_criterion',
            'perron_frobenius_equivalence',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_h_matrix_spectral_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.H_MATRIX_RADIUS_CLAIM), ('2.9.2',)
        )


class HMatrixRadiusFacts(unittest.TestCase):
    def test_recomputes_the_midpoint_radius_core(self):
        facts = ip.h_matrix_radius_facts(radius_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.h_matrix_radius_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_non_h_matrix_midpoint_is_reported(self):
        payload = radius_payload()
        payload['matrix'] = [
            [['0', '0'], ['1', '2']],
            [['1', '2'], ['0', '0']],
        ]
        facts = ip.h_matrix_radius_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['mid_image_positive'])
        self.assertFalse(facts['h_matrix_witness'])


class HMatrixRadiusContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = radius_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_h_matrix_radius_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = radius_payload()
        payload['mid_minus_radius_le_comparison'] = False
        report = ip.check_certificate_by_trusted_base(
            radius_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(
            'mid_minus_radius_le_comparison', ' '.join(report.errors)
        )

    def test_malformed_matrix_is_rejected(self):
        payload = radius_payload()
        payload['matrix'] = [
            [['2', '3'], ['1', '1']],
            [['1', '1']],
        ]
        report = ip.check_certificate_by_trusted_base(
            radius_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_dimension_mismatch_is_rejected(self):
        payload = radius_payload()
        payload['mid_witness'] = ['1', '1', '1']
        facts = ip.h_matrix_radius_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))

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
