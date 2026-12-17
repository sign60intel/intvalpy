"""Tests for the P1.4 Neumann inverse norm-bound Lean core (book §2.7)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def inverse_payload():
    return {
        'matrix': [['1/2', '0'], ['0', '1/2']],
        'inverse': [['2', '0'], ['0', '2']],
        'power': 2,
        'schulz_start': [['1', '0'], ['0', '1']],
        'schulz_steps': 3,
        'matrices_square_and_nonempty': True,
        'contraction_holds': True,
        'right_inverse_holds': True,
        'left_inverse_holds': True,
        'norm_bound_holds': True,
        'power_contraction_holds': True,
        'geometric_identity_holds': True,
        'power_norm_bound_holds': True,
        'schulz_square_holds': True,
        'schulz_error_bound_holds': True,
    }


def inverse_certificate(payload=None):
    specification = ip.neumann_inverse_bound_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else inverse_payload())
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
        claim=ip.NEUMANN_INVERSE_BOUND_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class NeumannInverseExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.NEUMANN_INVERSE_BOUND_CLAIM,
            ip.neumann_inverse_bound_spec_facts,
            ip.neumann_inverse_bound_facts,
            ip.check_neumann_inverse_bound_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.NEUMANN_INVERSE_BOUND_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.neumann_inverse_bound_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'spectral_radius_conformance',
            'interval_matrix_inverse_enclosure',
            'solution_set_preservation',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_inverse_section(self):
        self.assertEqual(
            ip.claim_book_references(ip.NEUMANN_INVERSE_BOUND_CLAIM), ('2.7',)
        )


class NeumannInverseFacts(unittest.TestCase):
    def test_recomputes_the_contraction_and_bound(self):
        facts = ip.neumann_inverse_bound_facts(inverse_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['residual_norm'], Fraction(1, 2))
        self.assertEqual(facts['inverse_norm'], Fraction(2))
        self.assertEqual(facts['bound'], Fraction(2))
        self.assertTrue(facts['contraction_holds'])
        self.assertTrue(facts['right_inverse_holds'])
        self.assertTrue(facts['left_inverse_holds'])
        self.assertTrue(facts['norm_bound_holds'])


class NeumannInverseContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = inverse_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_neumann_inverse_bound_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_non_contraction_is_rejected(self):
        payload = inverse_payload()
        payload['matrix'] = [['-1', '0'], ['0', '1']]
        payload['inverse'] = [['-1', '0'], ['0', '1']]
        payload['contraction_holds'] = False
        payload['norm_bound_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            inverse_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_inverse_is_rejected(self):
        payload = inverse_payload()
        payload['inverse'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            inverse_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('right_inverse_holds', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = inverse_payload()
        payload['matrix'] = [['1/2', '0'], ['0']]
        report = ip.check_certificate_by_trusted_base(
            inverse_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.neumann_inverse_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
