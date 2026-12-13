"""Tests for the P3.4b Lakaev-Noskov Lean core (book theorem 5.4.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def lakeev_noskov_payload():
    return {
        'matrix': [
            [[-2, 1], [-1, 1]],
            [[-1, 1], [-1, 2]],
        ],
        'rhs': [[-2, 1], [-1, 2]],
        'point': [-1, 2],
        'positive': [0, 2],
        'negative': [1, 0],
        'controlled_member': True,
        'decomposition_holds': True,
        'endpoint_inequalities_hold': True,
        'equivalence_holds': True,
    }


def lakeev_noskov_certificate(payload=None):
    specification = ip.lakeev_noskov_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else lakeev_noskov_payload()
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
        claim=ip.LAKEEV_NOSKOV_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class LakeevNoskovExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.LAKEEV_NOSKOV_CLAIM,
            ip.lakeev_noskov_spec_facts,
            ip.lakeev_noskov_facts,
            ip.check_lakeev_noskov_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.LAKEEV_NOSKOV_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.lakeev_noskov_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'emptiness_criteria',
            'np_hardness_of_emptiness',
            'orthant_emptiness_criteria',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_lakaev_noskov_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.LAKEEV_NOSKOV_CLAIM),
            ('5.4.1',),
        )


class LakeevNoskovFacts(unittest.TestCase):
    def test_recomputes_the_representation(self):
        facts = ip.lakeev_noskov_facts(lakeev_noskov_payload())
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['canonical_decomposition'])
        self.assertTrue(facts['controlled_member'])
        self.assertTrue(facts['decomposition_holds'])
        self.assertTrue(facts['endpoint_inequalities_hold'])
        self.assertTrue(facts['equivalence_holds'])

    def test_inconsistent_decomposition_breaks_the_equivalence(self):
        # The pair is nonnegative but does not decompose the point, so the
        # complementarity representation fails even though the endpoint
        # inequalities happen to hold.
        payload = lakeev_noskov_payload()
        payload.update(
            {
                'point': [1, 1],
                'positive': [1, 0],
                'negative': [0, 1],
            }
        )
        facts = ip.lakeev_noskov_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['canonical_decomposition'])
        self.assertTrue(facts['controlled_member'])
        self.assertFalse(facts['decomposition_holds'])
        self.assertTrue(facts['endpoint_inequalities_hold'])
        self.assertFalse(facts['equivalence_holds'])

    def test_malformed_witness_is_rejected(self):
        payload = lakeev_noskov_payload()
        payload['matrix'] = [[[-2, 1], [-1]]]
        facts = ip.lakeev_noskov_facts(payload)
        self.assertIn('matrix', ' '.join(facts['errors']))


class LakeevNoskovContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = lakeev_noskov_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_lakeev_noskov_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = lakeev_noskov_payload()
        payload['endpoint_inequalities_hold'] = False
        report = ip.check_certificate_by_trusted_base(
            lakeev_noskov_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.lakeev_noskov_decomposition_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
