"""Tests for the P2.1 row-vertex description Lean core (book §6.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def tolerance_row_vertex_payload():
    return {
        'matrix': [
            [[1, 2], [0, 1]],
            [[-1, 0], [2, 3]],
        ],
        'rhs': [[0, 4], [1, 5]],
        'point': [1, 1],
        'row_inclusions_hold': True,
        'vertex_conditions_hold': True,
        'description_agrees': True,
        'vertex_row_count_bound': True,
        'vertex_rows_checked': 8,
    }


def tolerance_row_vertex_certificate(payload=None):
    specification = ip.tolerance_row_vertex_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else tolerance_row_vertex_payload()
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
        claim=ip.TOLERANCE_ROW_VERTEX_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ToleranceRowVertexExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.TOLERANCE_ROW_VERTEX_CLAIM,
            ip.tolerance_row_vertex_spec_facts,
            ip.tolerance_row_vertex_facts,
            ip.check_tolerance_row_vertex_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.TOLERANCE_ROW_VERTEX_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.tolerance_row_vertex_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'matrix_vertex_form',
            'polyhedrality',
            'boundedness',
            'rohn_linear_programming_representation',
            'solution_set_enumeration',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_structure_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.TOLERANCE_ROW_VERTEX_CLAIM),
            ('6.2.1',),
        )


class ToleranceRowVertexFacts(unittest.TestCase):
    def test_recomputes_membership_and_vertex_conditions(self):
        facts = ip.tolerance_row_vertex_facts(tolerance_row_vertex_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['row_inclusions_hold'])
        self.assertTrue(facts['vertex_conditions_hold'])
        self.assertTrue(facts['description_agrees'])
        self.assertTrue(facts['vertex_row_count_bound'])
        self.assertEqual(facts['vertex_rows_checked'], 8)

    def test_nonmember_point_fails_both_conditions(self):
        payload = tolerance_row_vertex_payload()
        payload['point'] = [3, 3]
        facts = ip.tolerance_row_vertex_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['row_inclusions_hold'])
        self.assertFalse(facts['vertex_conditions_hold'])
        self.assertTrue(facts['description_agrees'])

    def test_vertex_enumeration_count_is_rows_times_powers_of_two(self):
        payload = tolerance_row_vertex_payload()
        payload['matrix'] = [
            [[1, 2], [0, 1], [-2, -1]],
        ]
        payload['rhs'] = [[-3, 4]]
        payload['point'] = [1, -1, 2]
        facts = ip.tolerance_row_vertex_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertEqual(
            facts['vertex_rows_checked'], 1 * (2 ** 3)
        )
        self.assertTrue(facts['description_agrees'])

    def test_too_many_columns_is_rejected(self):
        payload = tolerance_row_vertex_payload()
        payload['matrix'] = [[[0, 1]] * 13]
        payload['rhs'] = [[0, 1]]
        payload['point'] = [0] * 13
        facts = ip.tolerance_row_vertex_facts(payload)
        self.assertIn('twelve columns', ' '.join(facts['errors']))


class ToleranceRowVertexContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = tolerance_row_vertex_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_nonmember_witness_is_accepted(self):
        payload = tolerance_row_vertex_payload()
        payload['point'] = [3, 3]
        payload['row_inclusions_hold'] = False
        payload['vertex_conditions_hold'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_row_vertex_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_tolerance_row_vertex_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = tolerance_row_vertex_payload()
        payload['vertex_conditions_hold'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_row_vertex_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('vertex_conditions_hold', ' '.join(report.errors))

    def test_wrong_vertex_count_is_rejected(self):
        payload = tolerance_row_vertex_payload()
        payload['vertex_rows_checked'] = 7
        report = ip.check_certificate_by_trusted_base(
            tolerance_row_vertex_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_malformed_matrix_is_rejected(self):
        payload = tolerance_row_vertex_payload()
        payload['matrix'] = [[[1, 2], [0, 1]], [[-1, 0]]]
        report = ip.check_certificate_by_trusted_base(
            tolerance_row_vertex_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.tolerance_row_vertex_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
