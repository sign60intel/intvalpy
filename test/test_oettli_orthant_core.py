"""Tests for the Oettli orthant-row identity Lean core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def oettli_orthant_payload(kind='united'):
    pairs = {
        'united': ('1', '1'),
        'tolerance': ('-1', '1'),
        'controlled': ('1', '-1'),
    }
    epsilon_r, epsilon_delta = pairs[kind]
    return {
        'center_matrix': [['1', '2'], ['3', '4']],
        'radius_matrix': [['1/2', '1/4'], ['1/3', '1/5']],
        'rhs_center': ['1', '2'],
        'rhs_radius': ['1/2', '1/3'],
        'sign_pattern': ['1', '-1'],
        'solution_set_kind': kind,
        'epsilon_r': epsilon_r,
        'epsilon_delta': epsilon_delta,
        'epsilon_pair_matches_kind': True,
        'oettli_rows_recomputed': True,
        'sign_rows_recomputed': True,
        'orthant_constraints_match_oettli': True,
    }


def oettli_orthant_certificate(payload=None):
    specification = ip.oettli_orthant_core_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else oettli_orthant_payload()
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
        claim=ip.OETTLI_ORTHANT_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class OettliOrthantExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.OETTLI_ORTHANT_CORE_CLAIM,
            ip.oettli_orthant_core_spec_facts,
            ip.oettli_orthant_core_facts,
            ip.check_oettli_orthant_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.OETTLI_ORTHANT_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.oettli_orthant_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'oettli_characterization_of_solution_sets',
            specification['excluded_claims'],
        )

    def test_the_slice_has_no_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.OETTLI_ORTHANT_CORE_CLAIM), ()
        )


class OettliOrthantFacts(unittest.TestCase):
    def test_recomputes_all_three_kinds(self):
        for kind in ('united', 'tolerance', 'controlled'):
            with self.subTest(kind=kind):
                facts = ip.oettli_orthant_core_facts(
                    oettli_orthant_payload(kind)
                )
                self.assertEqual(facts['errors'], ())
                self.assertTrue(facts['epsilon_pair_matches_kind'])
                self.assertTrue(facts['oettli_rows_recomputed'])
                self.assertTrue(facts['sign_rows_recomputed'])
                self.assertTrue(facts['orthant_constraints_match_oettli'])

    def test_wrong_epsilon_pair_is_reported(self):
        payload = oettli_orthant_payload('united')
        payload['epsilon_r'] = '-1'
        facts = ip.oettli_orthant_core_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['epsilon_pair_matches_kind'])
        self.assertFalse(facts['orthant_constraints_match_oettli'])

    def test_bad_sign_pattern_is_rejected(self):
        payload = oettli_orthant_payload()
        payload['sign_pattern'] = ['1', '0']
        facts = ip.oettli_orthant_core_facts(payload)
        self.assertIn('sign pattern', ' '.join(facts['errors']))

    def test_dimension_mismatch_is_rejected(self):
        payload = oettli_orthant_payload()
        payload['radius_matrix'] = [['1/2']]
        facts = ip.oettli_orthant_core_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class OettliOrthantContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = oettli_orthant_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_oettli_orthant_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = oettli_orthant_payload()
        payload['oettli_rows_recomputed'] = False
        report = ip.check_certificate_by_trusted_base(
            oettli_orthant_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
