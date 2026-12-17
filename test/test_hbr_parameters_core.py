"""Tests for the HBR parameters Lean core (book theorem 7.7.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def hbr_payload():
    return {
        'matrix': [[['1', '2']]],
        'witness': ['1'],
        'comparison_inverse': [['1']],
        'rhs': [['0', '1']],
        'source_data_proper': True,
        'h_matrix_witness': True,
        'comparison_inverse_holds': True,
        'inverse_nonnegative': True,
        'diagonal_positive': True,
        'alpha_bounds': True,
        'beta_nonnegative': True,
        'denominator_margin_positive': True,
    }


def hbr_certificate(payload=None):
    specification = ip.hbr_parameters_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else hbr_payload())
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
        claim=ip.HBR_PARAMETERS_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class HBRParametersExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.HBR_PARAMETERS_CORE_CLAIM,
            ip.hbr_parameters_spec_facts,
            ip.hbr_parameters_facts,
            ip.check_hbr_parameters_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.HBR_PARAMETERS_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.hbr_parameters_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'hbr_enclosure_statement',
            specification['excluded_claims'],
        )

    def test_the_slice_backs_the_7_7_1_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.HBR_PARAMETERS_CORE_CLAIM),
            ('7.7.1',),
        )


class HBRParametersFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.hbr_parameters_facts(hbr_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.hbr_parameters_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_non_h_matrix_is_reported(self):
        payload = hbr_payload()
        payload['matrix'] = [
            [['1', '1'], ['-3', '3']],
            [['-3', '3'], ['1', '1']],
        ]
        payload['witness'] = ['1', '1']
        payload['comparison_inverse'] = [
            ['-1/8', '-3/8'],
            ['-3/8', '-1/8'],
        ]
        payload['rhs'] = [['0', '1'], ['0', '1']]
        facts = ip.hbr_parameters_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['h_matrix_witness'])
        self.assertFalse(facts['inverse_nonnegative'])

    def test_wrong_comparison_inverse_is_reported(self):
        payload = hbr_payload()
        payload['comparison_inverse'] = [['2']]
        facts = ip.hbr_parameters_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['comparison_inverse_holds'])
        self.assertTrue(facts['diagonal_positive'])
        self.assertTrue(facts['alpha_bounds'])

    def test_dimension_mismatch_is_rejected(self):
        payload = hbr_payload()
        payload['witness'] = ['1', '1']
        facts = ip.hbr_parameters_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class HBRParametersContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = hbr_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_hbr_parameters_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = hbr_payload()
        payload['beta_nonnegative'] = False
        report = ip.check_certificate_by_trusted_base(hbr_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
