"""Tests for the P3.1 AE characterization Lean core (book theorem 5.2.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def ae_characterization_payload():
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
        'challenges': [
            {'am': [[1, 0], [-1, 2]], 'bm': [0, 1]},
            {'am': [[2, 1], [0, 3]], 'bm': [4, 5]},
        ],
        'inclusion_holds': True,
        'challenge_answers_valid': True,
    }


def ae_characterization_certificate(payload=None):
    specification = ip.ae_characterization_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else ae_characterization_payload()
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
        claim=ip.AE_CHARACTERIZATION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class AeCharacterizationExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.AE_CHARACTERIZATION_CLAIM,
            ip.ae_characterization_spec_facts,
            ip.ae_characterization_facts,
            ip.check_ae_characterization_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.AE_CHARACTERIZATION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.ae_characterization_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'ae_set_enumeration',
            'rohn_characterization_5_2_4',
            'orthant_intersection_5_2_5',
            'controllable_set_5_4',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_ae_characterization(self):
        self.assertEqual(
            ip.claim_book_references(ip.AE_CHARACTERIZATION_CLAIM),
            ('5.2.2',),
        )


class AeCharacterizationFacts(unittest.TestCase):
    def test_recomputes_inclusion_and_challenge_answers(self):
        facts = ip.ae_characterization_facts(ae_characterization_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['inclusion_holds'])
        self.assertTrue(facts['challenge_answers_valid'])

    def test_challenge_outside_the_all_matrix_is_rejected(self):
        payload = ae_characterization_payload()
        payload['challenges'] = [{'am': [[9, 0], [-1, 2]], 'bm': [0, 1]}]
        facts = ip.ae_characterization_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['challenge_answers_valid'])

    def test_narrow_exist_interval_breaks_the_inclusion(self):
        payload = ae_characterization_payload()
        payload['rhsExist'] = [[0, 0], [0, 0]]
        facts = ip.ae_characterization_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['inclusion_holds'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = ae_characterization_payload()
        payload['rhsAll'] = [[0, 4]]
        facts = ip.ae_characterization_facts(payload)
        self.assertIn('inconsistent', ' '.join(facts['errors']))


class AeCharacterizationContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = ae_characterization_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_ae_characterization_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_false_declared_inclusion_is_rejected(self):
        payload = ae_characterization_payload()
        payload['rhsExist'] = [[0, 0], [0, 0]]
        report = ip.check_certificate_by_trusted_base(
            ae_characterization_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('inclusion_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.ae_characterization_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
