"""Tests for the P2.3 recognizing-functional Lean core (book §6.5.1)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def tolerance_recognizing_functional_payload():
    return {
        'matrix': [
            [['1', '2'], ['0', '1']],
            [['-1', '0'], ['2', '3']],
        ],
        'rhs': [['0', '4'], ['1', '5']],
        'point': ['1', '1'],
        'secondPoint': ['0', '0'],
        'weight': '1/2',
        'tolerance_value': '0',
        'row_inclusions_hold': True,
        'functional_nonnegative': True,
        'characterization_agrees': True,
        'concavity_holds': True,
    }


def tolerance_recognizing_functional_certificate(payload=None):
    specification = ip.tolerance_recognizing_functional_spec_facts()
    inputs = copy.deepcopy(
        payload
        if payload is not None
        else tolerance_recognizing_functional_payload()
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
        claim=ip.TOLERANCE_RECOGNIZING_FUNCTIONAL_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ToleranceRecognizingFunctionalExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.TOLERANCE_RECOGNIZING_FUNCTIONAL_CLAIM,
            ip.tolerance_recognizing_functional_spec_facts,
            ip.tolerance_recognizing_functional_facts,
            ip.check_tolerance_recognizing_functional_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.TOLERANCE_RECOGNIZING_FUNCTIONAL_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.tolerance_recognizing_functional_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'polyhedral_piecewise_form',
            'maximum_attainment',
            'interior_characterization',
            'solution_set_enumeration',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_tolerance_theorem(self):
        self.assertEqual(
            ip.claim_book_references(
                ip.TOLERANCE_RECOGNIZING_FUNCTIONAL_CLAIM
            ),
            ('6.5.1',),
        )


class ToleranceRecognizingFunctionalFacts(unittest.TestCase):
    def test_recomputes_the_functional_and_flags(self):
        facts = ip.tolerance_recognizing_functional_facts(
            tolerance_recognizing_functional_payload()
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['tolerance_value'], Fraction(0))
        self.assertTrue(facts['row_inclusions_hold'])
        self.assertTrue(facts['functional_nonnegative'])
        self.assertTrue(facts['characterization_agrees'])
        self.assertTrue(facts['concavity_holds'])

    def test_infeasible_point_has_negative_value(self):
        payload = tolerance_recognizing_functional_payload()
        payload['point'] = ['0', '0']
        facts = ip.tolerance_recognizing_functional_facts(payload)
        self.assertEqual(facts['tolerance_value'], Fraction(-1))
        self.assertFalse(facts['row_inclusions_hold'])
        self.assertFalse(facts['functional_nonnegative'])
        self.assertTrue(facts['characterization_agrees'])


class ToleranceRecognizingFunctionalContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = tolerance_recognizing_functional_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_tolerance_recognizing_functional_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_value_is_rejected(self):
        payload = tolerance_recognizing_functional_payload()
        payload['tolerance_value'] = '1/3'
        report = ip.check_certificate_by_trusted_base(
            tolerance_recognizing_functional_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('tolerance_value', ' '.join(report.errors))

    def test_false_membership_flag_is_rejected(self):
        payload = tolerance_recognizing_functional_payload()
        payload['row_inclusions_hold'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_recognizing_functional_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_weight_outside_unit_interval_is_rejected(self):
        payload = tolerance_recognizing_functional_payload()
        payload['weight'] = '2'
        report = ip.check_certificate_by_trusted_base(
            tolerance_recognizing_functional_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_malformed_rhs_is_rejected(self):
        payload = tolerance_recognizing_functional_payload()
        payload['rhs'] = [['0', '4']]
        report = ip.check_certificate_by_trusted_base(
            tolerance_recognizing_functional_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.tolerance_recognizing_functional_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
