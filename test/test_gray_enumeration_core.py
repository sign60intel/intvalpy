"""Tests for the P2.6 Gray enumeration Lean core (book proposition 6.8.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def gray_enumeration_payload():
    return {
        'dimension': 3,
        'start_vertex': [1, 0, 1],
        'visits_each_vertex_once': True,
        'consecutive_vertices_adjacent': True,
        'arbitrary_start_covered': True,
        'vertices_checked': 8,
    }


def gray_enumeration_certificate(payload=None):
    specification = ip.gray_enumeration_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else gray_enumeration_payload()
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
        claim=ip.GRAY_ENUMERATION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class GrayEnumerationExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.GRAY_ENUMERATION_CLAIM,
            ip.gray_enumeration_spec_facts,
            ip.gray_enumeration_facts,
            ip.check_gray_enumeration_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.GRAY_ENUMERATION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.gray_enumeration_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'incremental_sums_6_38_6_39',
            'numerical_box_realization',
            'floating_point_error_accumulation',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_enumeration_proposition(self):
        self.assertEqual(
            ip.claim_book_references(ip.GRAY_ENUMERATION_CLAIM),
            ('6.8.1',),
        )


class GrayEnumerationFacts(unittest.TestCase):
    def test_recomputes_both_properties(self):
        facts = ip.gray_enumeration_facts(gray_enumeration_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['visits_each_vertex_once'])
        self.assertTrue(facts['consecutive_vertices_adjacent'])
        self.assertTrue(facts['arbitrary_start_covered'])
        self.assertEqual(facts['vertices_checked'], 8)

    def test_all_supported_dimensions(self):
        for dimension in range(1, 13):
            with self.subTest(dimension=dimension):
                facts = ip.gray_enumeration_facts({
                    'dimension': dimension,
                    'start_vertex': [index % 2 for index in range(dimension)],
                })
                self.assertEqual(facts['errors'], ())
                self.assertTrue(facts['visits_each_vertex_once'])
                self.assertTrue(facts['consecutive_vertices_adjacent'])
                self.assertTrue(facts['arbitrary_start_covered'])
                self.assertEqual(facts['vertices_checked'], 1 << dimension)

    def test_invalid_start_vertex_is_rejected(self):
        for start in ([0, 1], [0, 1, 2], 'abc'):
            with self.subTest(start=start):
                facts = ip.gray_enumeration_facts({
                    'dimension': 3, 'start_vertex': start,
                })
                self.assertIn('start vertex', ' '.join(facts['errors']))

    def test_invalid_dimension_is_rejected(self):
        for dimension in (0, 13, -1, '3', True):
            with self.subTest(dimension=dimension):
                facts = ip.gray_enumeration_facts({'dimension': dimension})
                self.assertIn('dimension', ' '.join(facts['errors']))


class GrayEnumerationContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = gray_enumeration_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_gray_enumeration_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_vertex_count_is_rejected(self):
        payload = gray_enumeration_payload()
        payload['vertices_checked'] = 7
        report = ip.check_certificate_by_trusted_base(
            gray_enumeration_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('vertices_checked', ' '.join(report.errors))

    def test_false_declared_flag_is_rejected(self):
        payload = gray_enumeration_payload()
        payload['consecutive_vertices_adjacent'] = False
        report = ip.check_certificate_by_trusted_base(
            gray_enumeration_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.gray_enumeration_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
