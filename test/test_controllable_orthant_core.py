"""Tests for the P3.7 controllable-orthant Lean core (book theorem 5.4.3)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def controllable_orthant_payload():
    return {
        'matrix': [[[3, 4]]],
        'rhs': [[1, 2]],
        'row': 0,
        'point': ['2/5'],
        'narrowness_condition': True,
        'same_side_products': True,
        'no_member_in_orthant': True,
    }


def controllable_orthant_certificate(payload=None):
    specification = ip.controllable_orthant_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else controllable_orthant_payload()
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
        claim=ip.CONTROLLABLE_ORTHANT_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ControllableOrthantExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.CONTROLLABLE_ORTHANT_CLAIM,
            ip.controllable_orthant_spec_facts,
            ip.controllable_orthant_facts,
            ip.check_controllable_orthant_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.CONTROLLABLE_ORTHANT_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.controllable_orthant_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'np_hardness_of_emptiness',
            'full_matrix_orthant_intersection',
            'orthant_enumeration',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_theorem_5_4_3_has_no_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.CONTROLLABLE_ORTHANT_CLAIM), ()
        )


class ControllableOrthantFacts(unittest.TestCase):
    def test_recomputes_the_narrowness_exclusion(self):
        facts = ip.controllable_orthant_facts(controllable_orthant_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['narrowness_condition'])
        self.assertTrue(facts['same_side_products'])
        self.assertFalse(facts['row_member'])
        self.assertTrue(facts['no_member_in_orthant'])

    def test_opposite_orthant_is_covered(self):
        payload = controllable_orthant_payload()
        payload['point'] = ['-2/5']
        facts = ip.controllable_orthant_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['narrowness_condition'])
        self.assertTrue(facts['same_side_products'])
        self.assertFalse(facts['row_member'])
        self.assertTrue(facts['no_member_in_orthant'])

    def test_wide_entry_breaks_the_narrowness_condition(self):
        payload = controllable_orthant_payload()
        payload['matrix'] = [[[2, 5]]]
        facts = ip.controllable_orthant_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['narrowness_condition'])
        self.assertTrue(facts['no_member_in_orthant'])

    def test_malformed_witness_is_rejected(self):
        payload = controllable_orthant_payload()
        payload['row'] = 3
        facts = ip.controllable_orthant_facts(payload)
        self.assertIn('row', ' '.join(facts['errors']))


class ControllableOrthantContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = controllable_orthant_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_controllable_orthant_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = controllable_orthant_payload()
        payload['matrix'] = [[[2, 5]]]
        report = ip.check_certificate_by_trusted_base(
            controllable_orthant_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.controllable_orthant_empty_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
