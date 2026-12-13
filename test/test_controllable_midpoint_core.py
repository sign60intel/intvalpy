"""Tests for the P3.4 controllable-set midpoint Lean core (book theorem 5.4.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def controllable_midpoint_payload():
    return {
        'matrix': [
            [[1, 2], [0, 1]],
            [[0, 1], [1, 2]],
        ],
        'rhs': [[1, 1], [1, 1]],
        'point': ['1/2', '1/2'],
        'criterion_applies': True,
        'controllable_membership': True,
        'conclusion_agrees': True,
    }


def controllable_midpoint_certificate(payload=None):
    specification = ip.controllable_midpoint_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else controllable_midpoint_payload()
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
        claim=ip.CONTROLLABLE_MIDPOINT_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ControllableMidpointExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.CONTROLLABLE_MIDPOINT_CLAIM,
            ip.controllable_midpoint_spec_facts,
            ip.controllable_midpoint_facts,
            ip.check_controllable_midpoint_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.CONTROLLABLE_MIDPOINT_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.controllable_midpoint_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'emptiness_np_hardness',
            'lakes_noskov_representation_5_31',
            'orthant_emptiness_criteria',
            'recognizing_functional_maximum',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_characterization_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.CONTROLLABLE_MIDPOINT_CLAIM),
            ('5.4.2',),
        )


class ControllableMidpointFacts(unittest.TestCase):
    def test_recomputes_criterion_and_membership(self):
        facts = ip.controllable_midpoint_facts(controllable_midpoint_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['criterion_applies'])
        self.assertTrue(facts['controllable_membership'])
        self.assertTrue(facts['conclusion_agrees'])

    def test_wrong_midpoint_solution_fails_the_criterion(self):
        payload = controllable_midpoint_payload()
        payload['point'] = [1, 1]
        facts = ip.controllable_midpoint_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['criterion_applies'])
        self.assertTrue(facts['conclusion_agrees'])

    def test_wide_rhs_fails_the_narrowness_condition(self):
        payload = controllable_midpoint_payload()
        payload['rhs'] = [[-5, 5], [1, 1]]
        facts = ip.controllable_midpoint_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['criterion_applies'])

    def test_malformed_matrix_is_rejected(self):
        payload = controllable_midpoint_payload()
        payload['matrix'] = [[[1, 2], [0, 1]], [[0, 1]]]
        facts = ip.controllable_midpoint_facts(payload)
        self.assertIn('matrix', ' '.join(facts['errors']))


class ControllableMidpointContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = controllable_midpoint_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_controllable_midpoint_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = controllable_midpoint_payload()
        payload['point'] = [1, 1]
        report = ip.check_certificate_by_trusted_base(
            controllable_midpoint_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.controllable_midpoint_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
