"""Tests for the Hansen-Sengupta Lean core (book theorem 8.4.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def hansen_sengupta_payload():
    return {
        'matrix': [
            [[1, 2], [0, 1]],
            [[-1, 0], [2, 3]],
        ],
        'point': [['2', '0'], ['0', '3']],
        'center': ['0', '0'],
        'x': ['1', '1'],
        'rhs': ['2', '3'],
        'enclosure': [[1 / 2, 3 / 2], [1 / 2, 3 / 2]],
        'box': [[4, 5], [4, 5]],
        'point_member_holds': True,
        'mean_value_holds': True,
        'enclosure_proper': True,
        'solution_mem_enclosure_holds': True,
        'box_disjoint_hansen_sengupta': True,
    }


def hansen_sengupta_certificate(payload=None):
    specification = ip.hansen_sengupta_core_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else hansen_sengupta_payload()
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
        claim=ip.HANSEN_SENGUPTA_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class HansenSenguptaExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.HANSEN_SENGUPTA_CORE_CLAIM,
            ip.hansen_sengupta_core_spec_facts,
            ip.hansen_sengupta_core_facts,
            ip.check_hansen_sengupta_core_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.HANSEN_SENGUPTA_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.hansen_sengupta_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'machine_checked_mean_value_theorem',
            'brouwer_fixed_point_theorem',
            'gauss_seidel_kahan_division',
            'binary64_interval_arithmetic',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_hansen_sengupta_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.HANSEN_SENGUPTA_CORE_CLAIM),
            ('8.4.1',),
        )


class HansenSenguptaFacts(unittest.TestCase):
    def test_recomputes_the_inclusion_witness(self):
        facts = ip.hansen_sengupta_core_facts(hansen_sengupta_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['shifted'], [1, 1])
        self.assertEqual(facts['image'], [2, 3])
        self.assertEqual(
            facts['hansen_sengupta'],
            [(1 / 2, 3 / 2), (1 / 2, 3 / 2)],
        )
        for field in ip.hansen_sengupta_core_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_missing_center_is_reported(self):
        payload = hansen_sengupta_payload()
        del payload['center']
        facts = ip.hansen_sengupta_core_facts(payload)
        self.assertIn('center has the wrong shape', facts['errors'])


class HansenSenguptaContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = hansen_sengupta_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_hansen_sengupta_core_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_rhs_is_rejected(self):
        payload = hansen_sengupta_payload()
        payload['rhs'] = ['0', '0']
        report = ip.check_certificate_by_trusted_base(
            hansen_sengupta_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('mean_value_holds', ' '.join(report.errors))

    def test_solution_outside_enclosure_is_rejected(self):
        payload = hansen_sengupta_payload()
        payload['x'] = ['2', '2']
        payload['rhs'] = ['4', '6']
        report = ip.check_certificate_by_trusted_base(
            hansen_sengupta_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('solution_mem_enclosure_holds', ' '.join(report.errors))

    def test_overlapping_box_is_rejected(self):
        payload = hansen_sengupta_payload()
        payload['box'] = [[1, 2], [1, 2]]
        report = ip.check_certificate_by_trusted_base(
            hansen_sengupta_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('box_disjoint_hansen_sengupta', ' '.join(report.errors))

    def test_wrong_member_is_rejected(self):
        payload = hansen_sengupta_payload()
        payload['point'] = [['9', '0'], ['0', '3']]
        report = ip.check_certificate_by_trusted_base(
            hansen_sengupta_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('point_member_holds', ' '.join(report.errors))

    def test_malformed_matrix_is_rejected(self):
        payload = hansen_sengupta_payload()
        payload['point'] = [['2', '0'], ['1']]
        report = ip.check_certificate_by_trusted_base(
            hansen_sengupta_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.hansen_sengupta_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
