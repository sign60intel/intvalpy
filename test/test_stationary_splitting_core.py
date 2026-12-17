"""Tests for the 12.7.1 TrnSplit contraction Lean core (book §12.7.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def splitting_payload():
    return {
        'm': ['4', '4', '4'],
        'a': [['0', '1', '1'], ['1', '0', '1'], ['1', '1', '0']],
        'v': ['4', '-8', '12'],
        'M': '12',
        'weight': ['1', '1', '1'],
        'm_positive': True,
        'a_nonnegative': True,
        'diagonally_dominant': True,
        'weight_positive': True,
        'weighted_contraction': True,
        's_nonnegative': True,
        's_lt_one': True,
        'v_bounded': True,
        'M_nonnegative': True,
        's_bound_holds': True,
        'w_bounded': True,
    }


def splitting_certificate(payload=None):
    specification = ip.stationary_splitting_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else splitting_payload())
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
        claim=ip.STATIONARY_SPLITTING_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class StationarySplittingExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.STATIONARY_SPLITTING_CLAIM,
            ip.stationary_splitting_spec_facts,
            ip.stationary_splitting_facts,
            ip.check_stationary_splitting_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.STATIONARY_SPLITTING_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.stationary_splitting_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'spectral_radius_convergence',
            'kr_iteration_convergence',
            'infinite_series_error_estimate',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_stationary_splitting_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.STATIONARY_SPLITTING_CLAIM),
            ('12.7.1',),
        )


class StationarySplittingFacts(unittest.TestCase):
    def test_recomputes_the_contraction_core(self):
        facts = ip.stationary_splitting_facts(splitting_payload())
        self.assertEqual(facts['errors'], ())
        for fact in (
            'm_positive',
            'a_nonnegative',
            'diagonally_dominant',
            's_nonnegative',
            's_lt_one',
            'v_bounded',
            'M_nonnegative',
            's_bound_holds',
            'w_bounded',
        ):
            self.assertTrue(facts[fact], fact)

    def test_detects_missing_diagonal_dominance(self):
        payload = splitting_payload()
        payload['m'] = ['1', '1', '1']
        facts = ip.stationary_splitting_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['diagonally_dominant'])
        self.assertFalse(facts['s_lt_one'])


class StationarySplittingContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = splitting_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_stationary_splitting_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_negative_matrix_entry_is_rejected(self):
        payload = splitting_payload()
        payload['a'] = [['0', '-1', '1'], ['1', '0', '1'], ['1', '1', '0']]
        report = ip.check_certificate_by_trusted_base(
            splitting_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('a_nonnegative', ' '.join(report.errors))

    def test_non_dominant_data_is_rejected(self):
        payload = splitting_payload()
        payload['m'] = ['1', '1', '1']
        report = ip.check_certificate_by_trusted_base(
            splitting_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('diagonally_dominant', ' '.join(report.errors))

    def test_unbounded_vector_is_rejected(self):
        payload = splitting_payload()
        payload['v'] = ['20', '0', '0']
        report = ip.check_certificate_by_trusted_base(
            splitting_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('v_bounded', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = splitting_payload()
        payload['a'] = [['0', '1', '1'], ['1', '0']]
        report = ip.check_certificate_by_trusted_base(
            splitting_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.stationary_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
