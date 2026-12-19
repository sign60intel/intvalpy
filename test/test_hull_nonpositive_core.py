"""Tests for the nonpositive hull core (book theorem 7.2.2, b <= 0 case)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def hull_nonpositive_payload():
    return {
        'matrix': [[['1/2', 1], [0, 0]], [[0, 0], ['1/2', 1]]],
        'rhs': [[-2, -1], [-4, -3]],
        'invLower': [[2, 0], [0, 2]],
        'invUpper': [[1, 0], [0, 1]],
        'slope': [['3/4', 0], [0, '3/4']],
        'rhsEntry': ['-5/4', '-13/4'],
        'inverse': [['4/3', 0], [0, '4/3']],
        'point': ['-5/3', '-13/3'],
        'rhs_nonpositive': True,
        'inverse_matrices_hold': True,
        'inverses_nonnegative': True,
        'point_is_solution': True,
        'point_in_hull': True,
    }


def hull_nonpositive_certificate(payload=None):
    specification = ip.hull_nonpositive_core_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else hull_nonpositive_payload()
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
        claim=ip.HULL_NONPOSITIVE_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class HullNonpositiveExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.HULL_NONPOSITIVE_CORE_CLAIM,
            ip.hull_nonpositive_core_spec_facts,
            ip.hull_nonpositive_facts,
            ip.check_hull_nonpositive_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.HULL_NONPOSITIVE_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.hull_nonpositive_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'interval_gauss_optimality',
            'zero_in_rhs_case',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_barth_nuding_beck_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.HULL_NONPOSITIVE_CORE_CLAIM),
            ('7.2.2',),
        )


class HullNonpositiveFacts(unittest.TestCase):
    def test_recomputes_the_nonpositive_hull(self):
        facts = ip.hull_nonpositive_facts(hull_nonpositive_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.hull_nonpositive_core_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_point_outside_the_hull_is_detected(self):
        payload = hull_nonpositive_payload()
        payload['point'] = ['1', '-13/3']
        facts = ip.hull_nonpositive_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_in_hull'])

    def test_positive_rhs_is_not_nonpositive(self):
        payload = hull_nonpositive_payload()
        payload['rhs'] = [[1, 2], [-4, -3]]
        facts = ip.hull_nonpositive_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['rhs_nonpositive'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = hull_nonpositive_payload()
        payload['point'] = [0]
        facts = ip.hull_nonpositive_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class HullNonpositiveContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = hull_nonpositive_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_hull_nonpositive_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = hull_nonpositive_payload()
        payload['point_in_hull'] = False
        report = ip.check_certificate_by_trusted_base(
            hull_nonpositive_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('point_in_hull', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.hull_nonpositive_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
