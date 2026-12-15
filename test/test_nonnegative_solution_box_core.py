"""Tests for the nonnegative solution-box Lean core (book theorem 11.6.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def nonnegative_payload():
    return {
        'matrix': [[['1', '2']]],
        'rhs': [['0', '2']],
        'lower_point': ['0'],
        'upper_point': ['1'],
        'middle': ['1/2'],
        'source_data_proper': True,
        'matrix_nonnegative': True,
        'point_between': True,
        'lower_end_meets_rhs': True,
        'upper_end_meets_rhs': True,
        'box_point_meets_rhs': True,
        'box_property_holds': True,
    }


def nonnegative_certificate(payload=None):
    specification = ip.nonnegative_solution_box_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else nonnegative_payload())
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
        claim=ip.NONNEGATIVE_SOLUTION_BOX_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class NonnegativeBoxExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.NONNEGATIVE_SOLUTION_BOX_CLAIM,
            ip.nonnegative_solution_box_spec_facts,
            ip.nonnegative_solution_box_facts,
            ip.check_nonnegative_solution_box_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.NONNEGATIVE_SOLUTION_BOX_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.nonnegative_solution_box_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'nonnegative_algorithm_correctness',
            specification['excluded_claims'],
        )

    def test_the_slice_backs_the_11_6_1_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.NONNEGATIVE_SOLUTION_BOX_CLAIM),
            ('11.6.1',),
        )


class NonnegativeBoxFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.nonnegative_solution_box_facts(nonnegative_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.nonnegative_solution_box_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_negative_matrix_entry_is_reported(self):
        payload = nonnegative_payload()
        payload['matrix'] = [[['-1', '2']]]
        facts = ip.nonnegative_solution_box_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['matrix_nonnegative'])

    def test_bad_order_is_reported(self):
        payload = nonnegative_payload()
        payload['middle'] = ['2']
        facts = ip.nonnegative_solution_box_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_between'])

    def test_empty_lower_intersection_is_reported(self):
        payload = nonnegative_payload()
        payload['lower_point'] = ['-1']
        facts = ip.nonnegative_solution_box_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['lower_end_meets_rhs'])
        self.assertTrue(facts['upper_end_meets_rhs'])

    def test_dimension_mismatch_is_rejected(self):
        payload = nonnegative_payload()
        payload['middle'] = ['1/2', '1/2']
        facts = ip.nonnegative_solution_box_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class NonnegativeBoxContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = nonnegative_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_nonnegative_solution_box_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = nonnegative_payload()
        payload['box_point_meets_rhs'] = False
        report = ip.check_certificate_by_trusted_base(
            nonnegative_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
