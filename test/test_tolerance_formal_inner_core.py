"""Tests for the tolerance formal inner-estimate Lean core (11.3.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def tolerance_inner_payload():
    return {
        'matrix': [[['2', '3']]],
        'rhs': [['1', '2']],
        'solution': [['1/2', '2/3']],
        'point': ['1/2'],
        'row': 0,
        'source_data_proper': True,
        'formal_solution_row': True,
        'point_member': True,
        'tolerance_inclusion': True,
    }


def tolerance_inner_certificate(payload=None):
    specification = ip.tolerance_formal_inner_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else tolerance_inner_payload()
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
        claim=ip.TOLERANCE_FORMAL_INNER_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ToleranceFormalInnerExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.TOLERANCE_FORMAL_INNER_CLAIM,
            ip.tolerance_formal_inner_spec_facts,
            ip.tolerance_formal_inner_facts,
            ip.check_tolerance_formal_inner_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.TOLERANCE_FORMAL_INNER_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.tolerance_formal_inner_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'nonlinear_tolerance_statement_11_3_2',
            specification['excluded_claims'],
        )

    def test_the_slice_backs_the_11_3_2_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.TOLERANCE_FORMAL_INNER_CLAIM),
            ('11.3.2',),
        )


class ToleranceFormalInnerFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.tolerance_formal_inner_facts(tolerance_inner_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.tolerance_formal_inner_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_point_outside_the_solution_breaks_membership(self):
        payload = tolerance_inner_payload()
        payload['point'] = ['1']
        facts = ip.tolerance_formal_inner_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_member'])
        self.assertFalse(facts['tolerance_inclusion'])

    def test_wrong_rhs_breaks_the_formal_row(self):
        payload = tolerance_inner_payload()
        payload['rhs'] = [['1', '3']]
        facts = ip.tolerance_formal_inner_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['formal_solution_row'])

    def test_row_index_is_validated(self):
        payload = tolerance_inner_payload()
        payload['row'] = 4
        facts = ip.tolerance_formal_inner_facts(payload)
        self.assertIn('row', ' '.join(facts['errors']))


class ToleranceFormalInnerContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = tolerance_inner_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_tolerance_formal_inner_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = tolerance_inner_payload()
        payload['tolerance_inclusion'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_inner_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
