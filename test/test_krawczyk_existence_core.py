"""Tests for the Krawczyk existence core (book proposition 8.3.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def krawczyk_existence_payload():
    return {
        'box': [[-1, 1], [-1, 1]],
        'center': [0, 0],
        'point': ['1/2', '1/2'],
        'slopeMatrix': [
            [['1/2', '3/4'], [0, '1/8']],
            [[0, '1/8'], ['1/2', '3/4']],
        ],
        'slopeEntries': [['1/2', '1/16'], ['1/16', '1/2']],
        'preconditioner': [[1, 0], [0, 1]],
        'centerValue': ['-9/32', '-9/32'],
        'value': [0, 0],
        'center_member_holds': True,
        'point_member_holds': True,
        'slope_member_holds': True,
        'slope_identity_holds': True,
        'operator_subset_holds': True,
        'newton_step_mem_box_holds': True,
        'preconditioner_separating_holds': True,
        'fixed_point_holds': True,
        'zero_holds': True,
    }


def krawczyk_existence_certificate(payload=None):
    specification = ip.krawczyk_existence_core_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else krawczyk_existence_payload()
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
        claim=ip.KRAWCZYK_EXISTENCE_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class KrawczykExistenceExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KRAWCZYK_EXISTENCE_CORE_CLAIM,
            ip.krawczyk_existence_core_spec_facts,
            ip.krawczyk_existence_facts,
            ip.check_krawczyk_existence_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.KRAWCZYK_EXISTENCE_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.krawczyk_existence_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'brouwer_fixed_point',
            'fixed_point_existence',
            'machine_checked_mean_value_theorem',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_krawczyk_existence_proposition(self):
        self.assertEqual(
            ip.claim_book_references(ip.KRAWCZYK_EXISTENCE_CORE_CLAIM),
            ('8.3.2',),
        )


class KrawczykExistenceFacts(unittest.TestCase):
    def test_recomputes_the_krawczyk_step(self):
        facts = ip.krawczyk_existence_facts(krawczyk_existence_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.krawczyk_existence_core_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_small_box_breaks_the_operator_subset(self):
        payload = krawczyk_existence_payload()
        payload['box'] = [['-1/2', '1/2'], [-1, 1]]
        facts = ip.krawczyk_existence_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['operator_subset_holds'])

    def test_nonzero_value_breaks_fixed_point_and_zero(self):
        payload = krawczyk_existence_payload()
        payload['value'] = [1, 0]
        facts = ip.krawczyk_existence_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['fixed_point_holds'])
        self.assertFalse(facts['zero_holds'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = krawczyk_existence_payload()
        payload['value'] = [0]
        facts = ip.krawczyk_existence_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class KrawczykExistenceContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = krawczyk_existence_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_krawczyk_existence_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = krawczyk_existence_payload()
        payload['operator_subset_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            krawczyk_existence_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('operator_subset_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.krawczyk_existence_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
