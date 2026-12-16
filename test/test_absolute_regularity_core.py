"""Tests for the absolute-regularity Lean core (book theorem 12.2.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def absolute_regularity_payload():
    return {
        'matrix': [['1', '2'], ['3', '4']],
        'matrix_nonsingular_recomputed': True,
        'abs_matrix_nonsingular_recomputed': True,
        'endpoint_map_nonsingular_recomputed': True,
        'sign_block_nonsingular_recomputed': True,
        'sign_block_determinant_identity_recomputed': True,
        'embedding_isomorphism_recomputed': True,
        'absolute_regularity_equivalences_hold': True,
    }


def absolute_regularity_certificate(payload=None):
    specification = ip.absolute_regularity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else absolute_regularity_payload()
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
        claim=ip.ABSOLUTE_REGULARITY_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class AbsoluteRegularityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.ABSOLUTE_REGULARITY_CLAIM,
            ip.absolute_regularity_spec_facts,
            ip.absolute_regularity_facts,
            ip.check_absolute_regularity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.ABSOLUTE_REGULARITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.absolute_regularity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertNotIn(
            'sign_block_determinant_identity', specification['excluded_claims']
        )
        self.assertNotIn(
            'kaucher_arithmetic_embedding_isomorphism',
            specification['excluded_claims'],
        )
        self.assertIn(
            'sign_block_determinant_identity_recomputed',
            specification['checked_facts'],
        )
        self.assertIn(
            'embedding_isomorphism_recomputed',
            specification['checked_facts'],
        )

    def test_the_slice_backs_the_12_2_2_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.ABSOLUTE_REGULARITY_CLAIM),
            ('12.2.2',),
        )


class AbsoluteRegularityFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.absolute_regularity_facts(absolute_regularity_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.absolute_regularity_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_singular_matrix_keeps_the_equivalences(self):
        payload = absolute_regularity_payload()
        payload['matrix'] = [['1', '2'], ['2', '4']]
        facts = ip.absolute_regularity_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['matrix_nonsingular_recomputed'])
        self.assertFalse(facts['abs_matrix_nonsingular_recomputed'])
        self.assertFalse(facts['sign_block_nonsingular_recomputed'])
        self.assertTrue(facts['absolute_regularity_equivalences_hold'])

    def test_absolute_regularity_is_not_classical_regularity(self):
        payload = absolute_regularity_payload()
        payload['matrix'] = [['1', '1'], ['-1', '1']]
        facts = ip.absolute_regularity_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['matrix_nonsingular_recomputed'])
        self.assertFalse(facts['abs_matrix_nonsingular_recomputed'])
        self.assertFalse(facts['sign_block_nonsingular_recomputed'])
        self.assertTrue(facts['absolute_regularity_equivalences_hold'])

    def test_nonsquare_matrix_is_rejected(self):
        payload = absolute_regularity_payload()
        payload['matrix'] = [['1', '2']]
        facts = ip.absolute_regularity_facts(payload)
        self.assertIn('square', ' '.join(facts['errors']))


class AbsoluteRegularityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = absolute_regularity_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_absolute_regularity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = absolute_regularity_payload()
        payload['sign_block_nonsingular_recomputed'] = False
        report = ip.check_certificate_by_trusted_base(
            absolute_regularity_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
