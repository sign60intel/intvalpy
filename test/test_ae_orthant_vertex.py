"""Tests for the orthant vertex equations (book theorem 5.2.5)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def ae_orthant_vertex_payload():
    return {
        'matrixAll': [[[1, 3]]],
        'matrixExist': [[[2, 4]]],
        'rhsAll': [[1, 3]],
        'rhsExist': [[2, 4]],
        'sign': [True],
        'point': [1],
        'row': 0,
        'orthant_holds': True,
        'lower_active': True,
        'upper_active': True,
        'vertex_slope_lower_member': True,
        'vertex_slope_upper_member': True,
        'lower_vertex_equation_holds': True,
        'upper_vertex_equation_holds': True,
    }


def ae_orthant_vertex_certificate(payload=None):
    specification = ip.ae_orthant_vertex_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else ae_orthant_vertex_payload()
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
        claim=ip.AE_ORTHANT_VERTEX_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class AeOrthantVertexExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.AE_ORTHANT_VERTEX_CLAIM,
            ip.ae_orthant_vertex_spec_facts,
            ip.ae_orthant_vertex_facts,
            ip.check_ae_orthant_vertex_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.AE_ORTHANT_VERTEX_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.ae_orthant_vertex_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'vertex_extraction_from_active_set',
            'polyhedral_algorithm',
            'complete_orthant_enumeration',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_orthant_intersection_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.AE_ORTHANT_VERTEX_CLAIM),
            ('5.2.5',),
        )


class AeOrthantVertexFacts(unittest.TestCase):
    def test_recomputes_the_vertex_equations(self):
        facts = ip.ae_orthant_vertex_facts(ae_orthant_vertex_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.ae_orthant_vertex_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_point_outside_the_orthant_breaks_membership(self):
        payload = ae_orthant_vertex_payload()
        payload['point'] = [-1]
        facts = ip.ae_orthant_vertex_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['orthant_holds'])
        self.assertFalse(facts['lower_active'])
        self.assertFalse(facts['lower_vertex_equation_holds'])

    def test_wrong_rhs_breaks_the_equation(self):
        payload = ae_orthant_vertex_payload()
        payload['rhsAll'] = [[0, 0]]
        facts = ip.ae_orthant_vertex_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['lower_active'])
        self.assertFalse(facts['lower_vertex_equation_holds'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = ae_orthant_vertex_payload()
        payload['point'] = [1, 1]
        facts = ip.ae_orthant_vertex_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class AeOrthantVertexContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = ae_orthant_vertex_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_ae_orthant_vertex_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = ae_orthant_vertex_payload()
        payload['upper_active'] = False
        report = ip.check_certificate_by_trusted_base(
            ae_orthant_vertex_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('upper_active', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.ae_orthant_vertex_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
