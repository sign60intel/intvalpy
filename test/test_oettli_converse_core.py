"""Tests for the Oettli united-residual converse Lean core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def oettli_converse_payload():
    return {
        'center': [['1']],
        'radius': [['1/2']],
        'rhs_center': ['0'],
        'rhs_radius': ['1/4'],
        'point': ['1/2'],
        'radius_nonnegative': True,
        'residual_holds': True,
        'witness_bounds': True,
        'witness_solves': True,
    }


def oettli_converse_certificate(payload=None):
    specification = ip.oettli_sufficient_core_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else oettli_converse_payload()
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
        claim=ip.OETTLI_SUFFICIENT_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class OettliConverseExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.OETTLI_SUFFICIENT_CORE_CLAIM,
            ip.oettli_sufficient_core_spec_facts,
            ip.oettli_sufficient_core_facts,
            ip.check_oettli_sufficient_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.OETTLI_SUFFICIENT_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.oettli_sufficient_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'oettli_characterization_for_tolerance_solution_sets',
            'oettli_characterization_for_controlled_solution_sets',
            'lp_solver_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_the_slice_has_no_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.OETTLI_SUFFICIENT_CORE_CLAIM), ()
        )


class OettliConverseFacts(unittest.TestCase):
    def test_recomputes_the_perturbed_witness(self):
        facts = ip.oettli_sufficient_core_facts(oettli_converse_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['radius_nonnegative'])
        self.assertTrue(facts['residual_holds'])
        self.assertTrue(facts['witness_bounds'])
        self.assertTrue(facts['witness_solves'])

    def test_failing_residual_breaks_the_witness(self):
        payload = oettli_converse_payload()
        payload['point'] = ['1']
        facts = ip.oettli_sufficient_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['radius_nonnegative'])
        self.assertFalse(facts['residual_holds'])
        self.assertFalse(facts['witness_bounds'])

    def test_negative_radius_is_reported(self):
        payload = oettli_converse_payload()
        payload['radius'] = [['-1/2']]
        facts = ip.oettli_sufficient_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['radius_nonnegative'])

    def test_malformed_witness_is_rejected(self):
        payload = oettli_converse_payload()
        payload['center'] = [['1', '1', '1']]
        facts = ip.oettli_sufficient_core_facts(payload)
        self.assertIn('center', ' '.join(facts['errors']))


class OettliConverseContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = oettli_converse_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_oettli_sufficient_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = oettli_converse_payload()
        payload['witness_solves'] = False
        report = ip.check_certificate_by_trusted_base(
            oettli_converse_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='solver.core.oettli_united_residual_sufficient_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
