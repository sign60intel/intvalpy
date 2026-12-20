"""Tests for the general parameter correction (book theorem 11.5.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def parameter_correction_payload():
    return {
        'matrix': [[[1, 2], [0, 0]], [[0, 0], [1, 2]]],
        'corrected': [[['5/4', '3/2'], [0, 0]], [[0, 0], ['5/4', '3/2']]],
        'rhs': [[0, 4], [0, 4]],
        'correctedRhs': [[-1, 5], [-1, 5]],
        'vector': [[2, 1], [1, 1]],
        'matrix_inclusion_holds': True,
        'rhs_inclusion_holds': True,
        'member_holds': True,
        'corrected_member_holds': True,
    }


def parameter_correction_certificate(payload=None):
    specification = ip.parameter_correction_general_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else parameter_correction_payload()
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
        claim=ip.PARAMETER_CORRECTION_GENERAL_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ParameterCorrectionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.PARAMETER_CORRECTION_GENERAL_CLAIM,
            ip.parameter_correction_general_spec_facts,
            ip.parameter_correction_general_facts,
            ip.check_parameter_correction_general_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.PARAMETER_CORRECTION_GENERAL_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.parameter_correction_general_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'ae_solution_set_semantics',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_parameter_correction_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.PARAMETER_CORRECTION_GENERAL_CLAIM),
            ('11.5.2',),
        )


class ParameterCorrectionFacts(unittest.TestCase):
    def test_recomputes_the_correction_step(self):
        facts = ip.parameter_correction_general_facts(
            parameter_correction_payload()
        )
        self.assertEqual(facts['errors'], ())
        for field in ip.parameter_correction_general_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_widening_instead_of_shrinking_is_detected(self):
        payload = parameter_correction_payload()
        payload['corrected'] = [[[1, 3], [0, 0]], [[0, 0], [1, 3]]]
        facts = ip.parameter_correction_general_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['matrix_inclusion_holds'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = parameter_correction_payload()
        payload['vector'] = [[1, 1]]
        facts = ip.parameter_correction_general_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class ParameterCorrectionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = parameter_correction_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_parameter_correction_general_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = parameter_correction_payload()
        payload['corrected_member_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            parameter_correction_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('corrected_member_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.parameter_correction_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
