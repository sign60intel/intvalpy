"""Tests for the nonnegative hull core (book theorem 10.2.3)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def nonnegative_hull_payload():
    return {
        'matrix': [[['1/2', 1], [0, 0]], [[0, 0], ['1/2', 1]]],
        'rhs': [[1, 2], [3, 4]],
        'invLower': [[2, 0], [0, 2]],
        'invUpper': [[1, 0], [0, 1]],
        'slope': [['3/4', 0], [0, '3/4']],
        'rhsEntry': ['9/8', '7/2'],
        'inverse': [['4/3', 0], [0, '4/3']],
        'point': ['3/2', '14/3'],
        'kr_mul_endpoints_hold': True,
        'product_endpoints_hold': True,
        'inverse_antitone_holds': True,
        'hull_outer_holds': True,
        'hull_attained_holds': True,
    }


def nonnegative_hull_certificate(payload=None):
    specification = ip.nonnegative_hull_core_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else nonnegative_hull_payload()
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
        claim=ip.NONNEGATIVE_HULL_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class NonnegativeHullExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.NONNEGATIVE_HULL_CORE_CLAIM,
            ip.nonnegative_hull_core_spec_facts,
            ip.nonnegative_hull_facts,
            ip.check_nonnegative_hull_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.NONNEGATIVE_HULL_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.nonnegative_hull_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'formal_solution_identification',
            'spectral_radius_contraction',
            'perron_frobenius_equivalence',
            'general_sign_right_hand_side',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_optimal_estimate_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.NONNEGATIVE_HULL_CORE_CLAIM),
            ('10.2.3',),
        )


class NonnegativeHullFacts(unittest.TestCase):
    def test_recomputes_the_hull_witness(self):
        facts = ip.nonnegative_hull_facts(nonnegative_hull_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.nonnegative_hull_core_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_point_outside_the_hull_is_rejected(self):
        payload = nonnegative_hull_payload()
        payload['point'] = ['1/2', '14/3']
        facts = ip.nonnegative_hull_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['hull_outer_holds'])

    def test_wrong_inverse_breaks_antitonicity(self):
        payload = nonnegative_hull_payload()
        payload['invLower'] = [['1/2', 0], [0, '1/2']]
        facts = ip.nonnegative_hull_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['inverse_antitone_holds'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = nonnegative_hull_payload()
        payload['rhs'] = [[1, 2]]
        facts = ip.nonnegative_hull_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class NonnegativeHullContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = nonnegative_hull_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_nonnegative_hull_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = nonnegative_hull_payload()
        payload['hull_outer_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            nonnegative_hull_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('hull_outer_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.nonnegative_hull_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
