"""Tests for the P2.7 bounds-tracking Lean core (book §6.9)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def branch_and_bound_payload():
    return {
        'box': [[0, 2], [1, 3]],
        'coefficient': [1, -2],
        'point': ['1/2', '5/2'],
        'constant': 10,
        'center': 3,
        'theta_box': 5,
        'theta_maximum_attained': True,
        'linear_bounds_hold': True,
        'phi_bound_holds': True,
    }


def branch_and_bound_certificate(payload=None):
    specification = ip.branch_and_bound_bounds_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else branch_and_bound_payload()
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
        claim=ip.BRANCH_AND_BOUND_BOUNDS_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class BranchAndBoundExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BRANCH_AND_BOUND_BOUNDS_CLAIM,
            ip.branch_and_bound_bounds_spec_facts,
            ip.branch_and_bound_bounds_facts,
            ip.check_branch_and_bound_bounds_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.BRANCH_AND_BOUND_BOUNDS_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.branch_and_bound_bounds_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'branch_and_bound_algorithm',
            'two_l_step_finiteness',
            'leading_estimate_monotonicity',
            'bound_exactness_on_argument_intersection',
            'book_index_position',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_no_book_reference_because_section_6_9_is_not_indexed(self):
        self.assertEqual(
            ip.claim_book_references(ip.BRANCH_AND_BOUND_BOUNDS_CLAIM), ()
        )


class BranchAndBoundFacts(unittest.TestCase):
    def test_recomputes_theta_and_bounds(self):
        facts = ip.branch_and_bound_bounds_facts(branch_and_bound_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['theta_box'], Fraction(5))
        self.assertTrue(facts['theta_maximum_attained'])
        self.assertTrue(facts['linear_bounds_hold'])
        self.assertTrue(facts['phi_bound_holds'])

    def test_point_outside_the_box_is_rejected(self):
        payload = branch_and_bound_payload()
        payload['point'] = [3, 3]
        facts = ip.branch_and_bound_bounds_facts(payload)
        self.assertIn('point must lie in the box', ' '.join(facts['errors']))

    def test_degenerate_point_is_rejected(self):
        payload = branch_and_bound_payload()
        payload['box'] = [[-1, 1], [-1, 1]]
        payload['point'] = [0, 0]
        facts = ip.branch_and_bound_bounds_facts(payload)
        self.assertIn('nonzero', ' '.join(facts['errors']))

    def test_negative_psi_is_vacuous(self):
        payload = branch_and_bound_payload()
        payload['constant'] = 1
        facts = ip.branch_and_bound_bounds_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['phi_bound_holds'])


class BranchAndBoundContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = branch_and_bound_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_branch_and_bound_bounds_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_theta_is_rejected(self):
        payload = branch_and_bound_payload()
        payload['theta_box'] = 4
        report = ip.check_certificate_by_trusted_base(
            branch_and_bound_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('theta_box', ' '.join(report.errors))

    def test_false_declared_flag_is_rejected(self):
        payload = branch_and_bound_payload()
        payload['linear_bounds_hold'] = False
        report = ip.check_certificate_by_trusted_base(
            branch_and_bound_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.branch_and_bound_bounds_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
