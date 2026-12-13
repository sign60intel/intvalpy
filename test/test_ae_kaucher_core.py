"""Tests for the P3.2c Kaucher characteristic matrix core (book theorem 5.2.3)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def ae_kaucher_payload():
    return {
        'matrixAll': [
            [[1, 2], [0, 1]],
            [[-1, 0], [2, 3]],
        ],
        'matrixExist': [
            [[0, 1], [-1, 0]],
            [[1, 1], [0, 1]],
        ],
        'rhsAll': [[0, 4], [1, 5]],
        'rhsExist': [[-3, 3], [-4, 5]],
        'point': [1, 1],
        'inclusion_holds': True,
        'kaucher_inclusion_holds': True,
        'characterization_agrees': True,
    }


def ae_kaucher_certificate(payload=None):
    specification = ip.ae_kaucher_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else ae_kaucher_payload()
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
        claim=ip.AE_KAUCHER_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class AeKaucherExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.AE_KAUCHER_CLAIM,
            ip.ae_kaucher_spec_facts,
            ip.ae_kaucher_facts,
            ip.check_ae_kaucher_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.AE_KAUCHER_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.ae_kaucher_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'polyhedral_system_5_22',
            'vertex_characterization_5_2_5',
            'book_index_position',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_no_book_reference_because_5_2_3_is_not_indexed(self):
        self.assertEqual(ip.claim_book_references(ip.AE_KAUCHER_CLAIM), ())


class AeKaucherFacts(unittest.TestCase):
    def test_recomputes_both_inclusions(self):
        facts = ip.ae_kaucher_facts(ae_kaucher_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['inclusion_holds'])
        self.assertTrue(facts['kaucher_inclusion_holds'])
        self.assertTrue(facts['characterization_agrees'])

    def test_narrow_exist_interval_breaks_both(self):
        payload = ae_kaucher_payload()
        payload['rhsExist'] = [[0, 0], [0, 0]]
        facts = ip.ae_kaucher_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['inclusion_holds'])
        self.assertFalse(facts['kaucher_inclusion_holds'])
        self.assertTrue(facts['characterization_agrees'])

    def test_negative_point_exercises_the_kaucher_branch(self):
        payload = ae_kaucher_payload()
        payload['point'] = [-1, -2]
        facts = ip.ae_kaucher_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['characterization_agrees'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = ae_kaucher_payload()
        payload['rhsAll'] = [[0, 4]]
        facts = ip.ae_kaucher_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class AeKaucherContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = ae_kaucher_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_ae_kaucher_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = ae_kaucher_payload()
        payload['kaucher_inclusion_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            ae_kaucher_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('kaucher_inclusion_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(self.certificate, claim='kernel.ae_kaucher_other.v1')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
