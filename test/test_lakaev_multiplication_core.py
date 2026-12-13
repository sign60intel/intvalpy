"""Tests for the P8.1 Lakaev multiplication Lean core (book proposition 1.7.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def lakaev_multiplication_payload():
    return {
        'left': [1, 2],
        'right': [4, 3],
        'general_formula_agrees': True,
        'one_proper_formula_agrees': True,
        'mixed_formula_agrees': True,
    }


def lakaev_multiplication_certificate(payload=None):
    specification = ip.lakaev_multiplication_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else lakaev_multiplication_payload()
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
        claim=ip.LAKAEV_MULTIPLICATION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class LakaevMultiplicationExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.LAKAEV_MULTIPLICATION_CLAIM,
            ip.lakaev_multiplication_spec_facts,
            ip.lakaev_multiplication_facts,
            ip.check_lakaev_multiplication_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.LAKAEV_MULTIPLICATION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.lakaev_multiplication_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'kaucher_division_formulas',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_lakaev_proposition(self):
        self.assertEqual(
            ip.claim_book_references(ip.LAKAEV_MULTIPLICATION_CLAIM),
            ('1.7.1',),
        )


class LakaevMultiplicationFacts(unittest.TestCase):
    def test_recomputes_the_three_formulas(self):
        facts = ip.lakaev_multiplication_facts(lakaev_multiplication_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['left_proper'])
        self.assertFalse(facts['right_proper'])
        self.assertTrue(facts['general_formula_agrees'])
        self.assertTrue(facts['one_proper_formula_agrees'])
        self.assertTrue(facts['mixed_formula_agrees'])

    def test_mixed_formula_needs_exactly_one_proper_factor(self):
        # Both factors proper: (1.71) does not hold in general, while the
        # general formula and (1.70) still do.
        facts = ip.lakaev_multiplication_facts(
            {'left': [-2, 3], 'right': [-1, 2]}
        )
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['left_proper'])
        self.assertTrue(facts['right_proper'])
        self.assertTrue(facts['general_formula_agrees'])
        self.assertTrue(facts['one_proper_formula_agrees'])
        self.assertFalse(facts['mixed_formula_agrees'])

    def test_one_proper_formula_needs_a_proper_factor(self):
        # Both factors improper: neither (1.70) nor (1.71) holds in general.
        facts = ip.lakaev_multiplication_facts(
            {'left': [3, -2], 'right': [4, -3]}
        )
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['left_proper'])
        self.assertFalse(facts['right_proper'])
        self.assertTrue(facts['general_formula_agrees'])
        self.assertFalse(facts['one_proper_formula_agrees'])
        self.assertFalse(facts['mixed_formula_agrees'])

    def test_malformed_witness_is_rejected(self):
        facts = ip.lakaev_multiplication_facts({'left': [1], 'right': [1, 2]})
        self.assertIn('left', ' '.join(facts['errors']))


class LakaevMultiplicationContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = lakaev_multiplication_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_lakaev_multiplication_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = lakaev_multiplication_payload()
        payload['mixed_formula_agrees'] = False
        report = ip.check_certificate_by_trusted_base(
            lakaev_multiplication_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.lakaev_multiplication_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
