"""Tests for the Krawczyk strong-regularity core (book proposition 8.3.3)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def krawczyk_strong_regularity_payload():
    return {
        'slopeMatrix': [
            [['1/4', '1/2'], [0, 0]],
            [[0, 0], ['1/4', '1/2']],
        ],
        'preconditioner': [[1, 0], [0, 1]],
        'witness': [1, 1],
        'slopeEntries': [['1/4', 0], [0, '1/4']],
        'point': [0, 0],
        'witness_positive': True,
        'collatz_holds': True,
        'member_holds': True,
        'fixed_point_holds': True,
        'slope_zero_holds': True,
        'conclusion_holds': True,
    }


def krawczyk_strong_regularity_certificate(payload=None):
    specification = ip.krawczyk_strong_regularity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else krawczyk_strong_regularity_payload()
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
        claim=ip.KRAWCZYK_STRONG_REGULARITY_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class KrawczykStrongRegularityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KRAWCZYK_STRONG_REGULARITY_CLAIM,
            ip.krawczyk_strong_regularity_spec_facts,
            ip.krawczyk_strong_regularity_facts,
            ip.check_krawczyk_strong_regularity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.KRAWCZYK_STRONG_REGULARITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.krawczyk_strong_regularity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'brouwer_fixed_point',
            'existence_of_solution',
            'spectral_radius_criterion',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_strict_krawczyk_test(self):
        self.assertEqual(
            ip.claim_book_references(ip.KRAWCZYK_STRONG_REGULARITY_CLAIM),
            ('8.3.3',),
        )


class KrawczykStrongRegularityFacts(unittest.TestCase):
    def test_recomputes_the_regularity_witness(self):
        facts = ip.krawczyk_strong_regularity_facts(
            krawczyk_strong_regularity_payload()
        )
        self.assertEqual(facts['errors'], ())
        for field in ip.krawczyk_strong_regularity_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_nonzero_point_breaks_the_fixed_point(self):
        payload = krawczyk_strong_regularity_payload()
        payload['point'] = [1, 0]
        facts = ip.krawczyk_strong_regularity_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['fixed_point_holds'])
        self.assertFalse(facts['slope_zero_holds'])
        self.assertFalse(facts['conclusion_holds'])

    def test_outside_member_breaks_the_membership(self):
        payload = krawczyk_strong_regularity_payload()
        payload['slopeEntries'] = [['3/4', 0], [0, '1/4']]
        facts = ip.krawczyk_strong_regularity_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['member_holds'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = krawczyk_strong_regularity_payload()
        payload['point'] = [0]
        facts = ip.krawczyk_strong_regularity_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class KrawczykStrongRegularityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = krawczyk_strong_regularity_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_krawczyk_strong_regularity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = krawczyk_strong_regularity_payload()
        payload['collatz_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            krawczyk_strong_regularity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('collatz_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.krawczyk_strong_regularity_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
