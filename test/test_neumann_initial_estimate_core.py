"""Tests for the P3.5 initial-estimate Lean core (book proposition 5.8.1)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def neumann_initial_estimate_payload():
    return {
        'matrix': [[2, 1], [1, 2]],
        'precondition': [['1/5', 0], [0, '1/5']],
        'rhs': [3, 3],
        'point': [1, 1],
        'contractive': True,
        'solution_holds': True,
        'estimate_holds': True,
    }


def neumann_initial_estimate_certificate(payload=None):
    specification = ip.neumann_initial_estimate_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else neumann_initial_estimate_payload()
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
        claim=ip.NEUMANN_INITIAL_ESTIMATE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class NeumannInitialEstimateExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.NEUMANN_INITIAL_ESTIMATE_CLAIM,
            ip.neumann_initial_estimate_spec_facts,
            ip.neumann_initial_estimate_facts,
            ip.check_neumann_initial_estimate_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.NEUMANN_INITIAL_ESTIMATE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.neumann_initial_estimate_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertNotIn(
            'interval_enclosure_proposition_5_8_2',
            specification['excluded_claims'],
        )
        for excluded in (
            'krawczyk_refinement',
            'optimal_norm_choice',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_initial_estimate(self):
        self.assertEqual(
            ip.claim_book_references(ip.NEUMANN_INITIAL_ESTIMATE_CLAIM),
            ('5.8.1',),
        )


class NeumannInitialEstimateFacts(unittest.TestCase):
    def test_recomputes_contraction_and_estimate(self):
        facts = ip.neumann_initial_estimate_facts(
            neumann_initial_estimate_payload()
        )
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['contractive'])
        self.assertTrue(facts['solution_holds'])
        self.assertTrue(facts['estimate_holds'])

    def test_noncontractive_preconditioner_is_reported(self):
        payload = neumann_initial_estimate_payload()
        payload['precondition'] = [[2, 0], [0, 2]]
        facts = ip.neumann_initial_estimate_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['contractive'])

    def test_wrong_point_is_reported(self):
        payload = neumann_initial_estimate_payload()
        payload['point'] = [2, 0]
        facts = ip.neumann_initial_estimate_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['solution_holds'])

    def test_malformed_matrix_is_rejected(self):
        payload = neumann_initial_estimate_payload()
        payload['matrix'] = [[2, 1], [1]]
        facts = ip.neumann_initial_estimate_facts(payload)
        self.assertIn('matrix', ' '.join(facts['errors']))


class NeumannInitialEstimateContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = neumann_initial_estimate_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_neumann_initial_estimate_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = neumann_initial_estimate_payload()
        payload['point'] = [2, 0]
        report = ip.check_certificate_by_trusted_base(
            neumann_initial_estimate_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.neumann_initial_estimate_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
