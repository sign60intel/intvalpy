"""Tests for the Newton zero-uniqueness Lean core (book theorem 8.2.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def newton_zero_uniqueness_payload():
    return {
        'matrix': [
            [[1, 2], [0, 2]],
            [[0, 2], [3, 4]],
        ],
        'box': [[-1, 1], [-1, 1]],
        'x': ['1/2', '1'],
        'y': ['1/2', '1'],
        'point': [['2', '0'], ['0', '3']],
        'inverse': [['1/2', '0'], ['0', '1/3']],
        'singularPoint': [['1', '2'], ['2', '4']],
        'kernel': ['2', '-1'],
        'rhs': ['5', '10'],
        'solution': ['1', '2'],
        'bounds': [[-10, 10], [-10, 10]],
        'slope_member_holds': True,
        'slope_right_inverse_holds': True,
        'slope_left_inverse_holds': True,
        'slope_kernel_holds': True,
        'x_in_box': True,
        'y_in_box': True,
        'points_coincide': True,
        'singular_member_holds': True,
        'kernel_holds': True,
        'kernel_nonzero': True,
        'solution_holds': True,
        'bounds_proper': True,
        'solution_in_bounds': True,
        'escaped_point_outside_bounds': True,
    }


def newton_zero_uniqueness_certificate(payload=None):
    specification = ip.newton_zero_uniqueness_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else newton_zero_uniqueness_payload()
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
        claim=ip.NEWTON_ZERO_UNIQUENESS_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class NewtonZeroUniquenessExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.NEWTON_ZERO_UNIQUENESS_CLAIM,
            ip.newton_zero_uniqueness_spec_facts,
            ip.newton_zero_uniqueness_facts,
            ip.check_newton_zero_uniqueness_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.NEWTON_ZERO_UNIQUENESS_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.newton_zero_uniqueness_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'machine_checked_mean_value_theorem',
            'brouwer_fixed_point_theorem',
            'true_jacobian_enclosure',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_interval_newton_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.NEWTON_ZERO_UNIQUENESS_CLAIM),
            ('8.2.1',),
        )


class NewtonZeroUniquenessFacts(unittest.TestCase):
    def test_recomputes_the_slope_and_escape_witnesses(self):
        facts = ip.newton_zero_uniqueness_facts(
            newton_zero_uniqueness_payload()
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['difference'], [0, 0])
        self.assertEqual(facts['slope_image'], [0, 0])
        self.assertEqual(facts['singular_image'], [0, 0])
        for field in ip.newton_zero_uniqueness_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_kernel_is_reported(self):
        payload = newton_zero_uniqueness_payload()
        del payload['kernel']
        facts = ip.newton_zero_uniqueness_facts(payload)
        self.assertIn('kernel has the wrong shape', facts['errors'])


class NewtonZeroUniquenessContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = newton_zero_uniqueness_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_newton_zero_uniqueness_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_distinct_points_are_rejected(self):
        payload = newton_zero_uniqueness_payload()
        payload['y'] = ['0', '0']
        report = ip.check_certificate_by_trusted_base(
            newton_zero_uniqueness_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_kernel_is_rejected(self):
        payload = newton_zero_uniqueness_payload()
        payload['kernel'] = ['1', '0']
        report = ip.check_certificate_by_trusted_base(
            newton_zero_uniqueness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('kernel_holds', ' '.join(report.errors))

    def test_solution_outside_bounds_is_rejected(self):
        payload = newton_zero_uniqueness_payload()
        payload['solution'] = ['11', '2']
        payload['rhs'] = ['15', '30']
        report = ip.check_certificate_by_trusted_base(
            newton_zero_uniqueness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('solution_in_bounds', ' '.join(report.errors))

    def test_wrong_inverse_is_rejected(self):
        payload = newton_zero_uniqueness_payload()
        payload['inverse'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            newton_zero_uniqueness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('slope_right_inverse_holds', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = newton_zero_uniqueness_payload()
        payload['point'] = [['2', '0'], ['1']]
        report = ip.check_certificate_by_trusted_base(
            newton_zero_uniqueness_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.newton_zero_uniqueness_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
