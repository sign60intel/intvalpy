"""Tests for the P2.5 box-radius Lean core (book theorem 6.7.1)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def tolerance_box_radius_payload():
    return {
        'matrix': [
            [[1, 2], [0, 1]],
            [[-1, 0], [2, 3]],
        ],
        'rhs': [[-1, 5], [-1, 7]],
        'center': [1, 1],
        'box_radius': '2/3',
        'center_membership': True,
        'radius_nonnegative': True,
        'corner_inclusions_hold': True,
    }


def tolerance_box_radius_certificate(payload=None):
    specification = ip.tolerance_box_radius_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else tolerance_box_radius_payload()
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
        claim=ip.TOLERANCE_BOX_RADIUS_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ToleranceBoxRadiusExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.TOLERANCE_BOX_RADIUS_CLAIM,
            ip.tolerance_box_radius_spec_facts,
            ip.tolerance_box_radius_facts,
            ip.check_tolerance_box_radius_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.TOLERANCE_BOX_RADIUS_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.tolerance_box_radius_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'weighted_scaling_vector',
            'neumaier_procedure',
            'shaydurov_procedure',
            'optimal_center_choice',
            'numerical_radius_optimization',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_box_radius_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.TOLERANCE_BOX_RADIUS_CLAIM),
            ('6.7.1',),
        )


class ToleranceBoxRadiusFacts(unittest.TestCase):
    def test_recomputes_radius_and_corners(self):
        facts = ip.tolerance_box_radius_facts(tolerance_box_radius_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['box_radius'], Fraction(2, 3))
        self.assertTrue(facts['center_membership'])
        self.assertTrue(facts['radius_nonnegative'])
        self.assertTrue(facts['corner_inclusions_hold'])

    def test_center_outside_the_set_is_reported(self):
        payload = tolerance_box_radius_payload()
        payload['center'] = [10, 10]
        facts = ip.tolerance_box_radius_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['center_membership'])

    def test_radius_formula_matches_minimum_vertex_term(self):
        # One row, one column: A = [1, 2], b = [0, 4], center = 1.
        # Terms: a = 1 -> (2 - |2 - 1|)/1 = 1 ; a = 2 -> (2 - |2 - 2|)/2 = 1.
        facts = ip.tolerance_box_radius_facts(
            {
                'matrix': [[[1, 2]]],
                'rhs': [[0, 4]],
                'center': [1],
            }
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['box_radius'], Fraction(1))
        self.assertTrue(facts['corner_inclusions_hold'])

    def test_too_many_columns_is_rejected(self):
        payload = tolerance_box_radius_payload()
        payload['matrix'] = [[[0, 1]] * 11]
        payload['rhs'] = [[0, 1]]
        payload['center'] = [0] * 11
        facts = ip.tolerance_box_radius_facts(payload)
        self.assertIn('ten columns', ' '.join(facts['errors']))


class ToleranceBoxRadiusContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = tolerance_box_radius_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_tolerance_box_radius_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_radius_is_rejected(self):
        payload = tolerance_box_radius_payload()
        payload['box_radius'] = '1'
        report = ip.check_certificate_by_trusted_base(
            tolerance_box_radius_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('box_radius', ' '.join(report.errors))

    def test_wrong_center_flag_is_rejected(self):
        payload = tolerance_box_radius_payload()
        payload['center'] = [10, 10]
        report = ip.check_certificate_by_trusted_base(
            tolerance_box_radius_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_malformed_rhs_is_rejected(self):
        payload = tolerance_box_radius_payload()
        payload['rhs'] = [[-1, 5]]
        report = ip.check_certificate_by_trusted_base(
            tolerance_box_radius_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.tolerance_box_radius_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
