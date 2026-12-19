"""Tests for the formal united-solution Lean core (book theorem 11.2.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def formal_united_payload():
    return {
        'matrix': [
            [[1, 2], [0, 1]],
            [[-1, 0], [2, 3]],
        ],
        'rhs': [[0, 4], [1, 5]],
        'point': ['1', '1'],
        'entry': [['3/2', '1/2'], ['-1/2', '5/2']],
        'pointRhs': ['2', '2'],
        'entry_member_holds': True,
        'point_rhs_member_holds': True,
        'product_holds': True,
        'united_member_holds': True,
        'dual_row_inclusions_hold': True,
        'equivalence_holds': True,
    }


def formal_united_certificate(payload=None):
    specification = ip.formal_united_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else formal_united_payload()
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
        claim=ip.FORMAL_UNITED_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class FormalUnitedExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.FORMAL_UNITED_CLAIM,
            ip.formal_united_spec_facts,
            ip.formal_united_facts,
            ip.check_formal_united_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.FORMAL_UNITED_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.formal_united_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'formal_solution_existence',
            'formal_solution_computation',
            'improper_source_semantics',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_inner_estimate_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.FORMAL_UNITED_CLAIM),
            ('11.2.1',),
        )


class FormalUnitedFacts(unittest.TestCase):
    def test_recomputes_the_point_characterization(self):
        facts = ip.formal_united_facts(formal_united_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['product'], [2, 2])
        self.assertEqual(facts['row_products'], [(1, 3), (1, 3)])
        self.assertEqual(facts['dual_products'], [(3, 1), (3, 1)])
        for field in ip.formal_united_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_point_is_reported(self):
        payload = formal_united_payload()
        del payload['point']
        facts = ip.formal_united_facts(payload)
        self.assertIn('point has the wrong shape', facts['errors'])


class FormalUnitedContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = formal_united_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_formal_united_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_entry_outside_matrix_is_rejected(self):
        payload = formal_united_payload()
        payload['entry'] = [['9', '1/2'], ['-1/2', '5/2']]
        report = ip.check_certificate_by_trusted_base(
            formal_united_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('entry_member_holds', ' '.join(report.errors))

    def test_inconsistent_point_rhs_is_rejected(self):
        payload = formal_united_payload()
        payload['pointRhs'] = ['2', '5']
        report = ip.check_certificate_by_trusted_base(
            formal_united_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_malformed_matrix_is_rejected(self):
        payload = formal_united_payload()
        payload['entry'] = [['3/2', '1/2'], ['-1/2']]
        report = ip.check_certificate_by_trusted_base(
            formal_united_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.formal_united_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
