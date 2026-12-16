"""Tests for the narrow formal-solution Lean core (book theorem 12.4.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def narrow_payload():
    return {
        'matrix': [
            [['1', '5/4'], ['0', '1/4']],
            [['1/4', '1/2'], ['3/2', '7/4']],
        ],
        'point_inverse': [['52/57', '-4/57'], ['-12/57', '36/57']],
        'absolute_inverse': [['52/57', '-4/57'], ['-12/57', '36/57']],
        'lower': ['1', '1'],
        'upper': ['1', '1'],
        'source_data_proper': True,
        'nonzero_input': True,
        'midpoint_inverse': True,
        'absolute_midpoint_inverse': True,
        'narrowness_holds': True,
        'field_inequality': True,
    }


def narrow_certificate(payload=None):
    specification = ip.narrow_formal_solution_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else narrow_payload())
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
        claim=ip.NARROW_FORMAL_SOLUTION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class NarrowFormalSolutionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.NARROW_FORMAL_SOLUTION_CLAIM,
            ip.narrow_formal_solution_spec_facts,
            ip.narrow_formal_solution_facts,
            ip.check_narrow_formal_solution_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.NARROW_FORMAL_SOLUTION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.narrow_formal_solution_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'brouwer_fixed_point_theorem',
            specification['excluded_claims'],
        )
        self.assertIn(
            'existence_of_formal_solution',
            specification['excluded_claims'],
        )

    def test_the_slice_backs_the_12_4_2_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.NARROW_FORMAL_SOLUTION_CLAIM),
            ('12.4.2',),
        )


class NarrowFormalSolutionFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.narrow_formal_solution_facts(narrow_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.narrow_formal_solution_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_wide_matrix_breaks_the_narrowness_condition(self):
        payload = narrow_payload()
        payload['matrix'] = [
            [['1', '3/2'], ['0', '1/2']],
            [['1/2', '1'], ['3/2', '2']],
        ]
        payload['point_inverse'] = [['7/8', '-1/8'], ['-3/8', '5/8']]
        payload['absolute_inverse'] = [['7/8', '-1/8'], ['-3/8', '5/8']]
        facts = ip.narrow_formal_solution_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['midpoint_inverse'])
        self.assertFalse(facts['narrowness_holds'])

    def test_wrong_inverse_is_reported(self):
        payload = narrow_payload()
        payload['point_inverse'] = [['1', '0'], ['0', '1']]
        facts = ip.narrow_formal_solution_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['midpoint_inverse'])

    def test_zero_input_is_reported(self):
        payload = narrow_payload()
        payload['lower'] = ['0', '0']
        payload['upper'] = ['0', '0']
        facts = ip.narrow_formal_solution_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['nonzero_input'])

    def test_dimension_mismatch_is_rejected(self):
        payload = narrow_payload()
        payload['lower'] = ['1']
        facts = ip.narrow_formal_solution_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class NarrowFormalSolutionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = narrow_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_narrow_formal_solution_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = narrow_payload()
        payload['field_inequality'] = False
        report = ip.check_certificate_by_trusted_base(narrow_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
