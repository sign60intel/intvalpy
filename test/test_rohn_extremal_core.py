"""Tests for the Rohn extremal-solution Lean core (book theorem 9.3.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def rohn_extremal_payload():
    return {
        'center_matrix': [['1']],
        'radius_matrix': [['1/2']],
        'rhs_center': ['1/8'],
        'rhs_radius': ['1/8'],
        'sign_y': ['1'],
        'sign_x': ['1'],
        'point': ['1/2'],
        'sign_matrix_valid': True,
        'orthant_consistent': True,
        'radii_nonnegative': True,
        'characteristic_equation_recomputed': True,
        'oettli_equality_recomputed': True,
        'oettli_inequality_recomputed': True,
        'perturbed_membership_witness': True,
    }


def rohn_extremal_certificate(payload=None):
    specification = ip.rohn_extremal_core_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else rohn_extremal_payload()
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
        claim=ip.ROHN_EXTREMAL_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class RohnExtremalExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.ROHN_EXTREMAL_CORE_CLAIM,
            ip.rohn_extremal_core_spec_facts,
            ip.rohn_extremal_core_facts,
            ip.check_rohn_extremal_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.ROHN_EXTREMAL_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.rohn_extremal_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'uniqueness_of_the_sign_system_solution',
            'convex_hull_equality_with_the_solution_set',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_the_slice_backs_the_9_3_1_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.ROHN_EXTREMAL_CORE_CLAIM),
            ('9.3.1',),
        )


class RohnExtremalFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.rohn_extremal_core_facts(rohn_extremal_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.rohn_extremal_core_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_wrong_sign_matrix_is_reported(self):
        payload = rohn_extremal_payload()
        payload['sign_y'] = ['2']
        facts = ip.rohn_extremal_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['sign_matrix_valid'])

    def test_inconsistent_orthant_is_reported(self):
        payload = rohn_extremal_payload()
        payload['point'] = ['-1/2']
        facts = ip.rohn_extremal_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['orthant_consistent'])

    def test_equation_must_hold(self):
        payload = rohn_extremal_payload()
        payload['rhs_center'] = ['0']
        facts = ip.rohn_extremal_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['characteristic_equation_recomputed'])
        self.assertFalse(facts['oettli_equality_recomputed'])

    def test_negative_radius_breaks_the_witness(self):
        payload = rohn_extremal_payload()
        payload['radius_matrix'] = [['-1/2']]
        facts = ip.rohn_extremal_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['radii_nonnegative'])
        self.assertFalse(facts['perturbed_membership_witness'])

    def test_dimension_mismatch_is_rejected(self):
        payload = rohn_extremal_payload()
        payload['sign_x'] = ['1', '1']
        facts = ip.rohn_extremal_core_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class RohnExtremalContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = rohn_extremal_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_rohn_extremal_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = rohn_extremal_payload()
        payload['oettli_equality_recomputed'] = False
        report = ip.check_certificate_by_trusted_base(
            rohn_extremal_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
