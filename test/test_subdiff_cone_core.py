"""Tests for the subdifferential cone Lean core (book theorem 12.5.1)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def subdiff_cone_payload():
    return {
        'mid': [['2', '1'], ['1', '2']],
        'inverseMid': [['2/3', '-1/3'], ['-1/3', '2/3']],
        'sign': ['1', '-1'],
        'weights': ['1', '2'],
        'secondWeights': ['1/2', '1'],
        'sign_unit_holds': True,
        'mid_right_inverse_holds': True,
        'witness_is_transpose_product': True,
        'generators_positive_holds': True,
        'midpoint_margin_holds': True,
        'cone_closure_holds': True,
    }


def subdiff_cone_certificate(payload=None):
    specification = ip.subdiff_cone_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else subdiff_cone_payload()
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
        claim=ip.SUBDIFF_CONE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class SubdiffConeExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SUBDIFF_CONE_CLAIM,
            ip.subdiff_cone_spec_facts,
            ip.subdiff_cone_facts,
            ip.check_subdiff_cone_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.SUBDIFF_CONE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.subdiff_cone_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'subdiff_iteration_convergence',
            'induced_block_nonsingularity',
            'neumann_margin_extension',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_subdiff_newton(self):
        self.assertEqual(
            ip.claim_book_references(ip.SUBDIFF_CONE_CLAIM),
            ('12.5.1',),
        )


class SubdiffConeFacts(unittest.TestCase):
    def test_recomputes_the_midpoint_margin(self):
        facts = ip.subdiff_cone_facts(subdiff_cone_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['witness'], [Fraction(1), Fraction(-1)])
        self.assertEqual(
            facts['generators'],
            [[Fraction(2, 3), Fraction(-1, 3)],
             [Fraction(1, 3), Fraction(-2, 3)]],
        )
        self.assertEqual(
            facts['first_image'], [Fraction(4, 3), Fraction(-5, 3)]
        )
        self.assertEqual(
            facts['second_image'], [Fraction(2, 3), Fraction(-5, 6)]
        )
        self.assertEqual(
            facts['combined_image'], [Fraction(2), Fraction(-5, 2)]
        )
        for field in ip.subdiff_cone_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_sign_is_reported(self):
        payload = subdiff_cone_payload()
        del payload['sign']
        facts = ip.subdiff_cone_facts(payload)
        self.assertIn('sign has the wrong shape', facts['errors'])


class SubdiffConeContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = subdiff_cone_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_subdiff_cone_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_inverse_mid_is_rejected(self):
        payload = subdiff_cone_payload()
        payload['inverseMid'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            subdiff_cone_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('mid_right_inverse_holds', ' '.join(report.errors))

    def test_non_unit_sign_is_rejected(self):
        payload = subdiff_cone_payload()
        payload['sign'] = ['1', '2']
        report = ip.check_certificate_by_trusted_base(
            subdiff_cone_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('sign_unit_holds', ' '.join(report.errors))

    def test_negative_weights_are_rejected(self):
        payload = subdiff_cone_payload()
        payload['weights'] = ['-1', '2']
        report = ip.check_certificate_by_trusted_base(
            subdiff_cone_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('cone_closure_holds', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = subdiff_cone_payload()
        payload['mid'] = [['2', '1'], ['1']]
        report = ip.check_certificate_by_trusted_base(
            subdiff_cone_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.subdiff_cone_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
