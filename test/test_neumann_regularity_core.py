"""Tests for the P1.3 Neumann regularity Lean core (book §2.5)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def neumann_payload():
    return {
        'preconditioner': [['1', '0'], ['0', '1']],
        'matrix': [['1/2', '0'], ['0', '1/2']],
        'vector': ['0', '0'],
        'matrices_square_and_nonempty': True,
        'contraction_holds': True,
        'annihilator_is_zero': True,
        'vector_is_zero': True,
    }


def neumann_certificate(payload=None):
    specification = ip.neumann_regularity_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else neumann_payload())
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
        claim=ip.NEUMANN_REGULARITY_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class NeumannExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.NEUMANN_REGULARITY_CLAIM,
            ip.neumann_regularity_spec_facts,
            ip.neumann_regularity_facts,
            ip.check_neumann_regularity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.NEUMANN_REGULARITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.neumann_regularity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'spectral_radius_conformance',
            'inverse_matrix_enclosure',
            'solution_set_preservation',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class NeumannContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = neumann_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_neumann_regularity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_non_contraction_is_rejected(self):
        payload = neumann_payload()
        payload['preconditioner'] = [['0', '0'], ['0', '0']]
        payload['matrix'] = [['1', '0'], ['0', '1']]
        report = ip.check_certificate_by_trusted_base(neumann_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_non_annihilating_vector_is_rejected(self):
        payload = neumann_payload()
        payload['vector'] = ['1', '0']
        payload['annihilator_is_zero'] = False
        payload['vector_is_zero'] = False
        report = ip.check_certificate_by_trusted_base(neumann_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_wrong_matrix_is_rejected(self):
        payload = neumann_payload()
        payload['matrix'] = [['0', '0'], ['0', '0']]
        report = ip.check_certificate_by_trusted_base(neumann_certificate(payload))
        self.assertFalse(report.is_valid)
        self.assertIn('contraction_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.neumann_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
