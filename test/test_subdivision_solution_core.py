"""Tests for the subdivision solution core (book theorem 9.4.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def subdivision_solution_payload():
    return {
        'matrix': [[[1, 2]]],
        'rhs': [[1, 1]],
        'box': [[-1, 1]],
        'point': ['1/2'],
        'slope': [[2]],
        'rhsEntry': [1],
        'coordinate': 0,
        'cut': 0,
        'point_member_holds': True,
        'slope_member_holds': True,
        'rhs_member_holds': True,
        'equation_holds': True,
        'cut_ordered': True,
        'residual_contains_zero': True,
        'left_child_excluded': True,
        'point_in_right_child': True,
    }


def subdivision_solution_certificate(payload=None):
    specification = ip.subdivision_solution_core_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else subdivision_solution_payload()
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
        claim=ip.SUBDIVISION_SOLUTION_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class SubdivisionSolutionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SUBDIVISION_SOLUTION_CORE_CLAIM,
            ip.subdivision_solution_core_spec_facts,
            ip.subdivision_solution_facts,
            ip.check_subdivision_solution_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.SUBDIVISION_SOLUTION_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.subdivision_solution_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'omega_lower_semicontinuity',
            'compactness_minimum_attainment',
            'uniform_continuity',
            'pss_pps_convergence',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_subdivision_convergence_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.SUBDIVISION_SOLUTION_CORE_CLAIM),
            ('9.4.1',),
        )


class SubdivisionSolutionFacts(unittest.TestCase):
    def test_recomputes_the_surviving_child_step(self):
        facts = ip.subdivision_solution_facts(subdivision_solution_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.subdivision_solution_core_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_point_in_left_child_is_not_in_right_child(self):
        payload = subdivision_solution_payload()
        payload['point'] = ['-1/2']
        facts = ip.subdivision_solution_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_in_right_child'])

    def test_wrong_rhs_entry_breaks_the_equation(self):
        payload = subdivision_solution_payload()
        payload['rhsEntry'] = [0]
        facts = ip.subdivision_solution_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['equation_holds'])
        self.assertFalse(facts['rhs_member_holds'])

    def test_cut_outside_the_box_is_rejected(self):
        payload = subdivision_solution_payload()
        payload['cut'] = 2
        facts = ip.subdivision_solution_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['cut_ordered'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = subdivision_solution_payload()
        payload['point'] = ['1/2', '1/2']
        facts = ip.subdivision_solution_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class SubdivisionSolutionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = subdivision_solution_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_subdivision_solution_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = subdivision_solution_payload()
        payload['left_child_excluded'] = False
        report = ip.check_certificate_by_trusted_base(
            subdivision_solution_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('left_child_excluded', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.subdivision_solution_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
