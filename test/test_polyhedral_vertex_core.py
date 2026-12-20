"""Tests for the polyhedral vertex core (book theorem 5.2.5)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def polyhedral_payload():
    return {
        'rows': [
            [[1, 0], 1],
            [[-1, 0], 1],
            [[0, 1], 1],
            [[0, -1], 1],
        ],
        'point': [1, 1],
        'point_member_holds': True,
        'active_normals_full_rank': True,
        'direction_free_holds': True,
    }


def polyhedral_certificate(payload=None):
    specification = ip.polyhedral_vertex_core_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else polyhedral_payload())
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
        claim=ip.POLYHEDRAL_VERTEX_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class PolyhedralVertexExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.POLYHEDRAL_VERTEX_CORE_CLAIM,
            ip.polyhedral_vertex_core_spec_facts,
            ip.polyhedral_vertex_facts,
            ip.check_polyhedral_vertex_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.POLYHEDRAL_VERTEX_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.polyhedral_vertex_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'independent_active_equation_extraction',
            'polyhedral_algorithm',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_orthant_intersection_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.POLYHEDRAL_VERTEX_CORE_CLAIM),
            ('5.2.5',),
        )


class PolyhedralVertexFacts(unittest.TestCase):
    def test_recomputes_the_active_set(self):
        facts = ip.polyhedral_vertex_facts(polyhedral_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.polyhedral_vertex_core_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_interior_point_lacks_full_rank(self):
        payload = polyhedral_payload()
        payload['point'] = ['1/2', '1/2']
        facts = ip.polyhedral_vertex_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['point_member_holds'])
        self.assertFalse(facts['active_normals_full_rank'])
        self.assertFalse(facts['direction_free_holds'])

    def test_point_outside_is_not_a_member(self):
        payload = polyhedral_payload()
        payload['point'] = [2, 1]
        facts = ip.polyhedral_vertex_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_member_holds'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = polyhedral_payload()
        payload['point'] = [1, 1, 1]
        facts = ip.polyhedral_vertex_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class PolyhedralVertexContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = polyhedral_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_polyhedral_vertex_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = polyhedral_payload()
        payload['direction_free_holds'] = False
        report = ip.check_certificate_by_trusted_base(polyhedral_certificate(payload))
        self.assertFalse(report.is_valid)
        self.assertIn('direction_free_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.polyhedral_vertex_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
