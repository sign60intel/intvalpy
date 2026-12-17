"""Tests for the 7.2.2 interval M-matrix solution-sign Lean core (book §7.2.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def solution_sign_payload():
    return {
        'matrix': [[['2', '3'], ['-1', '0']], [['-1', '0'], ['2', '3']]],
        'rhs': [['0', '1'], ['0', '1']],
        'lower_witness': ['1', '1'],
        'upper_witness': ['1', '1'],
        'point_matrix': [['2', '-1'], ['-1', '2']],
        'point_rhs': ['1', '1'],
        'solution': ['1', '1'],
        'source_data_proper': True,
        'lower_z_matrix': True,
        'lower_witness_positive': True,
        'lower_image_positive': True,
        'upper_z_matrix': True,
        'upper_witness_positive': True,
        'upper_image_positive': True,
        'matrix_member': True,
        'rhs_member': True,
        'rhs_sign_definite': True,
        'solution_solves': True,
        'solution_sign_correct': True,
    }


def solution_sign_certificate(payload=None):
    specification = ip.m_matrix_solution_sign_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else solution_sign_payload()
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
        claim=ip.M_MATRIX_SOLUTION_SIGN_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class MMatrixSolutionSignExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.M_MATRIX_SOLUTION_SIGN_CLAIM,
            ip.m_matrix_solution_sign_spec_facts,
            ip.m_matrix_solution_sign_facts,
            ip.check_m_matrix_solution_sign_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.M_MATRIX_SOLUTION_SIGN_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.m_matrix_solution_sign_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'gauss_optimality',
            'solution_set_preservation',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_barth_nuding_beck_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.M_MATRIX_SOLUTION_SIGN_CLAIM),
            ('7.2.2',),
        )


class MMatrixSolutionSignFacts(unittest.TestCase):
    def test_recomputes_the_positive_sign_core(self):
        facts = ip.m_matrix_solution_sign_facts(solution_sign_payload())
        self.assertEqual(facts['errors'], ())
        for fact in (
            'lower_z_matrix',
            'lower_witness_positive',
            'lower_image_positive',
            'upper_z_matrix',
            'upper_witness_positive',
            'upper_image_positive',
            'matrix_member',
            'rhs_member',
            'rhs_sign_definite',
            'solution_solves',
            'solution_sign_correct',
        ):
            self.assertTrue(facts[fact], fact)
        self.assertTrue(facts['solution_nonnegative'])
        self.assertFalse(facts['solution_nonpositive'])

    def test_recomputes_the_negative_sign_core(self):
        payload = solution_sign_payload()
        payload['rhs'] = [['-1', '0'], ['-1', '0']]
        payload['point_rhs'] = ['-1', '-1']
        payload['solution'] = ['-1', '-1']
        facts = ip.m_matrix_solution_sign_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['rhs_sign_definite'])
        self.assertTrue(facts['solution_sign_correct'])
        self.assertTrue(facts['solution_nonpositive'])
        self.assertFalse(facts['solution_nonnegative'])


class MMatrixSolutionSignContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = solution_sign_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_m_matrix_solution_sign_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_point_matrix_outside_the_interval_matrix_is_rejected(self):
        payload = solution_sign_payload()
        payload['point_matrix'] = [['4', '-1'], ['-1', '2']]
        payload['matrix_member'] = False
        report = ip.check_certificate_by_trusted_base(
            solution_sign_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_point_rhs_outside_the_interval_rhs_is_rejected(self):
        payload = solution_sign_payload()
        payload['point_rhs'] = ['2', '1']
        payload['rhs_member'] = False
        report = ip.check_certificate_by_trusted_base(
            solution_sign_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_solution_is_rejected(self):
        payload = solution_sign_payload()
        payload['solution'] = ['-1', '-1']
        report = ip.check_certificate_by_trusted_base(
            solution_sign_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('solution_solves', ' '.join(report.errors))

    def test_sign_straddling_rhs_is_rejected(self):
        payload = solution_sign_payload()
        payload['rhs'] = [['-1', '1'], ['0', '1']]
        payload['rhs_sign_definite'] = False
        report = ip.check_certificate_by_trusted_base(
            solution_sign_certificate(payload)
        )
        self.assertFalse(report.claim_holds)

    def test_non_m_matrix_boundary_is_rejected(self):
        payload = solution_sign_payload()
        payload['matrix'] = [[['2', '3'], ['1', '2']], [['-1', '0'], ['2', '3']]]
        payload['lower_z_matrix'] = False
        payload['lower_image_positive'] = False
        report = ip.check_certificate_by_trusted_base(
            solution_sign_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_malformed_matrix_is_rejected(self):
        payload = solution_sign_payload()
        payload['matrix'] = [[['2', '3'], ['-1', '0']], [['-1', '0']]]
        report = ip.check_certificate_by_trusted_base(
            solution_sign_certificate(payload)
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
