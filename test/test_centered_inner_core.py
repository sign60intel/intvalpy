"""Tests for the centered inner estimate Lean core (book theorem 11.7.1)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def centered_inner_payload():
    return {
        'matrix': [
            [[1, 2], [0, 1]],
            [[-1, 0], [2, 3]],
        ],
        'rhs': [[0, 4], [1, 5]],
        'center': ['1', '3/2'],
        'slope': [['3/2', '1/2'], ['-1/2', '5/2']],
        'radius': '1/2',
        'point': ['1', '1'],
        'slope_member_holds': True,
        'radius_nonnegative': True,
        'row_bound_holds': True,
        'inside_holds': True,
        'point_rhs_member_holds': True,
        'united_member_holds': True,
    }


def centered_inner_certificate(payload=None):
    specification = ip.centered_inner_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else centered_inner_payload()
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
        claim=ip.CENTERED_INNER_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class CenteredInnerExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.CENTERED_INNER_CLAIM,
            ip.centered_inner_spec_facts,
            ip.centered_inner_facts,
            ip.check_centered_inner_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.CENTERED_INNER_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.centered_inner_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'real_valued_centered_radius',
            'maximum_over_interval_matrix',
            'quasiconcavity',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_centered_inner_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.CENTERED_INNER_CLAIM),
            ('11.7.1',),
        )


class CenteredInnerFacts(unittest.TestCase):
    def test_recomputes_the_centered_estimate(self):
        facts = ip.centered_inner_facts(centered_inner_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(
            facts['slope_center'], [Fraction(9, 4), Fraction(13, 4)]
        )
        self.assertEqual(facts['slope_point'], [2, 2])
        for field in ip.centered_inner_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_radius_is_reported(self):
        payload = centered_inner_payload()
        del payload['radius']
        facts = ip.centered_inner_facts(payload)
        self.assertIn('radius has the wrong shape', facts['errors'])


class CenteredInnerContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = centered_inner_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_centered_inner_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_point_outside_the_cube_is_rejected(self):
        payload = centered_inner_payload()
        payload['point'] = ['1', '5/2']
        report = ip.check_certificate_by_trusted_base(
            centered_inner_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('inside_holds', ' '.join(report.errors))

    def test_violated_row_bound_is_rejected(self):
        payload = centered_inner_payload()
        payload['radius'] = '1'
        report = ip.check_certificate_by_trusted_base(
            centered_inner_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('row_bound_holds', ' '.join(report.errors))

    def test_slope_outside_matrix_is_rejected(self):
        payload = centered_inner_payload()
        payload['slope'] = [['9/2', '1/2'], ['-1/2', '5/2']]
        report = ip.check_certificate_by_trusted_base(
            centered_inner_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('slope_member_holds', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = centered_inner_payload()
        payload['slope'] = [['3/2', '1/2'], ['-1/2']]
        report = ip.check_certificate_by_trusted_base(
            centered_inner_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.centered_inner_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
