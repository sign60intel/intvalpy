"""Tests for Baumann's necessity direction (book theorem 2.5.3)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def baumann_necessity_payload():
    return {
        'lower': [[-1, 0], [0, -1]],
        'upper': [[1, 0], [0, 1]],
        'positive': [[0, 0], [0, 0]],
        'negative': [[1, 0], [0, 0]],
        'root': [['1/2', 0], [0, 0]],
        'positive_is_vertex': True,
        'negative_is_vertex': True,
        'opposite_signs': True,
        'root_in_cube': True,
        'root_singular': True,
    }


def baumann_necessity_certificate(payload=None):
    specification = ip.baumann_necessity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else baumann_necessity_payload()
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
        claim=ip.BAUMANN_NECESSITY_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class BaumannNecessityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BAUMANN_NECESSITY_CLAIM,
            ip.baumann_necessity_spec_facts,
            ip.baumann_necessity_facts,
            ip.check_baumann_necessity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.BAUMANN_NECESSITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.baumann_necessity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'bolzano_cauchy_segment_argument',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_baumann_criterion(self):
        self.assertEqual(
            ip.claim_book_references(ip.BAUMANN_NECESSITY_CLAIM),
            ('2.5.3',),
        )


class BaumannNecessityFacts(unittest.TestCase):
    def test_recomputes_the_singular_member(self):
        facts = ip.baumann_necessity_facts(baumann_necessity_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.baumann_necessity_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_same_sign_vertices_are_not_opposite(self):
        payload = baumann_necessity_payload()
        payload['negative'] = [[0, 1], [1, 0]]
        facts = ip.baumann_necessity_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['opposite_signs'])

    def test_non_vertex_choice_is_rejected_by_the_flag(self):
        payload = baumann_necessity_payload()
        payload['positive'] = [['1/2', 0], [0, 0]]
        facts = ip.baumann_necessity_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['positive_is_vertex'])

    def test_root_outside_the_cube(self):
        payload = baumann_necessity_payload()
        payload['root'] = [[2, 0], [0, 0]]
        facts = ip.baumann_necessity_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['root_in_cube'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = baumann_necessity_payload()
        payload['root'] = [[0]]
        facts = ip.baumann_necessity_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class BaumannNecessityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = baumann_necessity_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_baumann_necessity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = baumann_necessity_payload()
        payload['root_singular'] = False
        report = ip.check_certificate_by_trusted_base(
            baumann_necessity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('root_singular', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.baumann_necessity_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
