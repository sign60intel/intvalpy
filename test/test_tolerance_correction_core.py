"""Tests for the P2.4 §6.6 correction Lean core (RHS widening)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def tolerance_correction_payload():
    return {
        'matrix': [
            [[1, 2], [0, 1]],
            [[-1, 0], [2, 3]],
        ],
        'rhs': [[0, 4], [1, 5]],
        'point': [1, 1],
        'radius': '1/2',
        'inner_sub_balanced': True,
        'tol_value_shift': True,
        'widened_membership': True,
        'correction_applies': True,
    }


def tolerance_correction_certificate(payload=None):
    specification = ip.tolerance_correction_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else tolerance_correction_payload()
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
        claim=ip.TOLERANCE_CORRECTION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ToleranceCorrectionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.TOLERANCE_CORRECTION_CLAIM,
            ip.tolerance_correction_spec_facts,
            ip.tolerance_correction_facts,
            ip.check_tolerance_correction_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.TOLERANCE_CORRECTION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.tolerance_correction_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'maximum_attainment',
            'scaling_vector_general_case',
            'matrix_correction_linear_program',
            'book_index_position',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_no_book_reference_because_section_6_6_is_not_indexed(self):
        self.assertEqual(
            ip.claim_book_references(ip.TOLERANCE_CORRECTION_CLAIM),
            (),
        )
        self.assertIsNone(
            ip.claim_metadata(ip.TOLERANCE_CORRECTION_CLAIM)['book_reference']
        )


class ToleranceCorrectionFacts(unittest.TestCase):
    def test_recomputes_shift_and_membership(self):
        facts = ip.tolerance_correction_facts(tolerance_correction_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['inner_sub_balanced'])
        self.assertTrue(facts['tol_value_shift'])
        self.assertTrue(facts['widened_membership'])
        self.assertTrue(facts['correction_applies'])

    def test_uncorrected_point_reports_false_membership(self):
        # Tol(0, A, b) = -1 < 0 for the witness matrix, and the radius 1/2
        # is too small to make the origin a member of the widened problem.
        payload = tolerance_correction_payload()
        payload['point'] = [0, 0]
        payload['radius'] = '1/2'
        facts = ip.tolerance_correction_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['tol_value_shift'])
        self.assertFalse(facts['widened_membership'])
        self.assertTrue(facts['correction_applies'])

    def test_sufficient_radius_makes_the_point_a_member(self):
        payload = tolerance_correction_payload()
        payload['point'] = [0, 0]
        payload['radius'] = '1'
        facts = ip.tolerance_correction_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['widened_membership'])
        self.assertTrue(facts['correction_applies'])

    def test_negative_radius_is_rejected(self):
        payload = tolerance_correction_payload()
        payload['radius'] = '-1'
        facts = ip.tolerance_correction_facts(payload)
        self.assertIn('radius', ' '.join(facts['errors']))

    def test_inner_sub_checked_against_entry_radius(self):
        facts = ip.tolerance_correction_facts(
            {
                'matrix': [[[-1, 3]]],
                'rhs': [[0, 1]],
                'point': [0],
                'radius': '2',
            }
        )
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['inner_sub_balanced'])


class ToleranceCorrectionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = tolerance_correction_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_tolerance_correction_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = tolerance_correction_payload()
        payload['tol_value_shift'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_correction_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('tol_value_shift', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = tolerance_correction_payload()
        payload['matrix'] = [[[1, 2], [0, 1]], [[-1, 0]]]
        report = ip.check_certificate_by_trusted_base(
            tolerance_correction_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.tolerance_correction_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
