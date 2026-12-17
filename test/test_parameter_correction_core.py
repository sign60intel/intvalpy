"""Tests for the parameter-correction Lean core (book theorem 11.5.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def correction_payload():
    return {
        'matrix': [[['1', '2']]],
        'corrected_matrix': [[['1', '3/2']]],
        'rhs': [['0', '2']],
        'corrected_rhs': [['0', '3']],
        'vector': [['1/2', '1']],
        'source_data_proper': True,
        'matrix_inclusion': True,
        'rhs_inclusion': True,
        'inner_membership': True,
        'corrected_membership': True,
    }


def correction_certificate(payload=None):
    specification = ip.parameter_correction_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else correction_payload())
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
        claim=ip.PARAMETER_CORRECTION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ParameterCorrectionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.PARAMETER_CORRECTION_CLAIM,
            ip.parameter_correction_spec_facts,
            ip.parameter_correction_facts,
            ip.check_parameter_correction_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.PARAMETER_CORRECTION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.parameter_correction_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'improper_kaucher_characteristic_case',
            specification['excluded_claims'],
        )

    def test_the_slice_backs_the_11_5_2_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.PARAMETER_CORRECTION_CLAIM),
            ('11.5.2',),
        )


class ParameterCorrectionFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.parameter_correction_facts(correction_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.parameter_correction_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_wider_corrected_matrix_breaks_the_inclusion(self):
        payload = correction_payload()
        payload['corrected_matrix'] = [[['0', '2']]]
        facts = ip.parameter_correction_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['matrix_inclusion'])

    def test_narrower_rhs_breaks_the_inclusion(self):
        payload = correction_payload()
        payload['corrected_rhs'] = [['0', '1']]
        facts = ip.parameter_correction_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['rhs_inclusion'])

    def test_non_member_is_reported(self):
        payload = correction_payload()
        payload['rhs'] = [['0', '1/4']]
        facts = ip.parameter_correction_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['inner_membership'])

    def test_dimension_mismatch_is_rejected(self):
        payload = correction_payload()
        payload['vector'] = [['1/2', '1'], ['0', '1']]
        facts = ip.parameter_correction_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class ParameterCorrectionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = correction_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_parameter_correction_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = correction_payload()
        payload['corrected_membership'] = False
        report = ip.check_certificate_by_trusted_base(correction_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
