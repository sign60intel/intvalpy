"""Tests for the polynomial DAG Lipschitz Lean core (book theorem 3.2.2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def dag_payload():
    return {
        'dag': {
            'kind': 'binary',
            'operation': 'multiplication',
            'left': {'kind': 'variable', 'index': 0},
            'right': {
                'kind': 'binary',
                'operation': 'addition',
                'left': {'kind': 'variable', 'index': 1},
                'right': {'kind': 'constant', 'endpoints': ['1', '2']},
            },
        },
        'inner_box': [['0', '1'], ['0', '1']],
        'outer_box': [['0', '2'], ['0', '2']],
        'point': ['1/2', '1/2'],
        'source_data_proper': True,
        'box_included': True,
        'partial_bound_nonnegative': True,
        'lipschitz_bound': True,
        'point_distance_bound': True,
    }


def dag_certificate(payload=None):
    specification = ip.polynomial_dag_lipschitz_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else dag_payload())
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
        claim=ip.POLYNOMIAL_DAG_LIPSCHITZ_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class DagLipschitzExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.POLYNOMIAL_DAG_LIPSCHITZ_CLAIM,
            ip.polynomial_dag_lipschitz_spec_facts,
            ip.polynomial_dag_lipschitz_facts,
            ip.check_polynomial_dag_lipschitz_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.POLYNOMIAL_DAG_LIPSCHITZ_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.polynomial_dag_lipschitz_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn('real_completeness', specification['excluded_claims'])

    def test_the_slice_backs_the_3_2_2_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.POLYNOMIAL_DAG_LIPSCHITZ_CLAIM),
            ('3.2.2',),
        )


class DagLipschitzFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.polynomial_dag_lipschitz_facts(dag_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.polynomial_dag_lipschitz_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_point_outside_the_box_is_reported(self):
        payload = dag_payload()
        payload['point'] = ['5', '5']
        facts = ip.polynomial_dag_lipschitz_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_distance_bound'])

    def test_inner_box_not_included_is_reported(self):
        payload = dag_payload()
        payload['inner_box'] = [['0', '3'], ['0', '1']]
        facts = ip.polynomial_dag_lipschitz_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['box_included'])

    def test_division_node_is_rejected(self):
        payload = dag_payload()
        payload['dag'] = {
            'kind': 'binary',
            'operation': 'division',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'variable', 'index': 1},
        }
        facts = ip.polynomial_dag_lipschitz_facts(payload)
        self.assertIn('cannot be evaluated', ' '.join(facts['errors']))


class DagLipschitzContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = dag_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_polynomial_dag_lipschitz_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = dag_payload()
        payload['lipschitz_bound'] = False
        report = ip.check_certificate_by_trusted_base(dag_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
