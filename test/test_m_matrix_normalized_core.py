"""Tests for the P1.5 normalized M-matrix Lean core (book §2.8.2)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def m_matrix_payload():
    return {
        'matrix': [['2', '-1'], ['-1', '2']],
        'inverse': [['2/3', '1/3'], ['1/3', '2/3']],
        'z_matrix': True,
        'positive_row_sums': True,
        'right_inverse_holds': True,
        'left_inverse_holds': True,
        'inverse_nonnegative': True,
    }


def m_matrix_certificate(payload=None):
    specification = ip.m_matrix_normalized_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else m_matrix_payload())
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
        claim=ip.M_MATRIX_NORMALIZED_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class MMatrixNormalizedExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.M_MATRIX_NORMALIZED_CLAIM,
            ip.m_matrix_normalized_spec_facts,
            ip.m_matrix_normalized_facts,
            ip.check_m_matrix_normalized_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.M_MATRIX_NORMALIZED_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.m_matrix_normalized_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'general_positive_vector_criterion',
            'interval_matrix_m_matrix_criterion',
            'solution_set_preservation',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_m_matrix_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.M_MATRIX_NORMALIZED_CLAIM), ('2.8.2',)
        )


class MMatrixNormalizedFacts(unittest.TestCase):
    def test_recomputes_the_normalized_criterion(self):
        facts = ip.m_matrix_normalized_facts(m_matrix_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['z_matrix'])
        self.assertTrue(facts['positive_row_sums'])
        self.assertTrue(facts['right_inverse_holds'])
        self.assertTrue(facts['left_inverse_holds'])
        self.assertTrue(facts['inverse_nonnegative'])


class MMatrixNormalizedContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = m_matrix_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_m_matrix_normalized_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_non_z_matrix_is_rejected(self):
        payload = m_matrix_payload()
        payload['matrix'] = [['2', '1'], ['-1', '2']]
        payload['z_matrix'] = False
        report = ip.check_certificate_by_trusted_base(
            m_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_non_positive_row_sums_are_rejected(self):
        payload = m_matrix_payload()
        payload['matrix'] = [['-2', '1'], ['1', '-2']]
        payload['inverse'] = [['-2/3', '-1/3'], ['-1/3', '-2/3']]
        payload['z_matrix'] = False
        payload['positive_row_sums'] = False
        payload['inverse_nonnegative'] = False
        report = ip.check_certificate_by_trusted_base(
            m_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_inverse_is_rejected(self):
        payload = m_matrix_payload()
        payload['inverse'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            m_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('right_inverse_holds', ' '.join(report.errors))

    def test_negative_inverse_is_rejected(self):
        payload = m_matrix_payload()
        payload['inverse'] = [['-2/3', '1/3'], ['1/3', '-2/3']]
        payload['inverse_nonnegative'] = False
        report = ip.check_certificate_by_trusted_base(
            m_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_malformed_matrix_is_rejected(self):
        payload = m_matrix_payload()
        payload['matrix'] = [['2', '-1'], ['-1']]
        report = ip.check_certificate_by_trusted_base(
            m_matrix_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.m_matrix_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
