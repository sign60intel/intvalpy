"""Tests for the S1 formal AE inner-estimate Lean core (book theorem 11.2.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def formal_ae_inner_estimate_payload():
    return {
        'matrix': [[['1', '2']]],
        'rhs': [['0', '2']],
        'solution': [['0', '1']],
        'point': ['1/2'],
        'row': 0,
        'point_member': True,
        'formal_solution_row': True,
        'row_inclusion': True,
        'inner_row_estimate': True,
    }


def formal_ae_inner_estimate_certificate(payload=None):
    specification = ip.formal_ae_inner_estimate_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else formal_ae_inner_estimate_payload()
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
        claim=ip.FORMAL_AE_INNER_ESTIMATE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class FormalAEInnerEstimateExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.FORMAL_AE_INNER_ESTIMATE_CLAIM,
            ip.formal_ae_inner_estimate_spec_facts,
            ip.formal_ae_inner_estimate_facts,
            ip.check_formal_ae_inner_estimate_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.FORMAL_AE_INNER_ESTIMATE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.formal_ae_inner_estimate_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'maximality_of_the_inner_box',
            'theorem_11_4_2_column_criterion',
            'quantifier_semantics_beyond_characteristic_inclusion',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_the_slice_has_no_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.FORMAL_AE_INNER_ESTIMATE_CLAIM), ()
        )


class FormalAEInnerEstimateFacts(unittest.TestCase):
    def test_recomputes_the_inner_estimate(self):
        facts = ip.formal_ae_inner_estimate_facts(
            formal_ae_inner_estimate_payload()
        )
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['point_member'])
        self.assertTrue(facts['formal_solution_row'])
        self.assertTrue(facts['row_inclusion'])
        self.assertTrue(facts['inner_row_estimate'])

    def test_point_outside_the_box_breaks_membership(self):
        payload = formal_ae_inner_estimate_payload()
        payload['point'] = ['3/2']
        facts = ip.formal_ae_inner_estimate_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_member'])
        self.assertTrue(facts['inner_row_estimate'])

    def test_wrong_rhs_breaks_the_formal_row(self):
        payload = formal_ae_inner_estimate_payload()
        payload['rhs'] = [['0', '3']]
        facts = ip.formal_ae_inner_estimate_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['formal_solution_row'])
        self.assertTrue(facts['inner_row_estimate'])

    def test_malformed_witness_is_rejected(self):
        payload = formal_ae_inner_estimate_payload()
        payload['row'] = 4
        facts = ip.formal_ae_inner_estimate_facts(payload)
        self.assertIn('row', ' '.join(facts['errors']))


class FormalAEInnerEstimateContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = formal_ae_inner_estimate_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_formal_ae_inner_estimate_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = formal_ae_inner_estimate_payload()
        payload['row_inclusion'] = False
        report = ip.check_certificate_by_trusted_base(
            formal_ae_inner_estimate_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.formal_ae_inner_estimate_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
