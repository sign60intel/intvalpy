"""Tests for the Kaucher Newton fixed-point core (book theorem 10.1.3)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def formal_newton_fixed_point_payload():
    return {
        'matrixAll': [
            [['1/2', '1/2'], [0, 0]],
            [[0, 0], ['1/2', '1/2']],
        ],
        'matrixExist': [
            [[0, 0], [0, 0]],
            [[0, 0], [0, 0]],
        ],
        'rhsAll': [[0, 0], [0, 0]],
        'rhsExist': [[1, 2], [-1, 1]],
        'point': [3, 0],
        'star': [[2, 4], [-2, 2]],
        'q': '1/2',
        'ae_member_holds': True,
        'newton_inclusion_holds': True,
        'fixed_point_holds': True,
        'contraction_sample_holds': True,
        'containment_holds': True,
        'proper_holds': True,
    }


def formal_newton_fixed_point_certificate(payload=None):
    specification = ip.formal_newton_fixed_point_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else formal_newton_fixed_point_payload()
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
        claim=ip.FORMAL_NEWTON_FIXED_POINT_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class FormalNewtonFixedPointExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.FORMAL_NEWTON_FIXED_POINT_CLAIM,
            ip.formal_newton_fixed_point_spec_facts,
            ip.formal_newton_fixed_point_facts,
            ip.check_formal_newton_fixed_point_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.FORMAL_NEWTON_FIXED_POINT_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.formal_newton_fixed_point_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'formal_solution_existence',
            'formal_solution_uniqueness',
            'spectral_radius_contraction',
            'perron_frobenius_equivalence',
            'improper_source_semantics',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_formal_solution_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.FORMAL_NEWTON_FIXED_POINT_CLAIM),
            ('10.1.3',),
        )


class FormalNewtonFixedPointFacts(unittest.TestCase):
    def test_recomputes_the_contracting_witness(self):
        facts = ip.formal_newton_fixed_point_facts(
            formal_newton_fixed_point_payload()
        )
        self.assertEqual(facts['errors'], ())
        for field in (
            'ae_member_holds',
            'newton_inclusion_holds',
            'fixed_point_holds',
            'contraction_sample_holds',
            'containment_holds',
            'proper_holds',
        ):
            self.assertTrue(facts[field], field)

    def test_non_fixed_star_breaks_the_fixed_point_fact(self):
        payload = formal_newton_fixed_point_payload()
        payload['star'] = [[3, 3], [-2, 2]]
        facts = ip.formal_newton_fixed_point_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['fixed_point_holds'])

    def test_out_of_range_q_is_rejected(self):
        payload = formal_newton_fixed_point_payload()
        payload['q'] = 1
        facts = ip.formal_newton_fixed_point_facts(payload)
        self.assertIn('contraction factor', ' '.join(facts['errors']))

    def test_inconsistent_dimensions_are_rejected(self):
        payload = formal_newton_fixed_point_payload()
        payload['star'] = [[2, 4]]
        facts = ip.formal_newton_fixed_point_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class FormalNewtonFixedPointContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = formal_newton_fixed_point_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_formal_newton_fixed_point_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = formal_newton_fixed_point_payload()
        payload['containment_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            formal_newton_fixed_point_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('containment_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.formal_newton_fixed_point_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
