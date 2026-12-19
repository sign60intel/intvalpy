"""Tests for the rational division DAG (book theorem 1.4.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def division_dag():
    return {
        'kind': 'binary',
        'operation': 'division',
        'left': {'kind': 'variable', 'index': 0},
        'right': {'kind': 'constant', 'endpoints': [1, 2]},
    }


def rational_division_payload():
    return {
        'dag': division_dag(),
        'inner_box': [[1, 1]],
        'outer_box': [[1, 2]],
        'inner_value': ['1/2', 1],
        'outer_value': ['1/2', 2],
        'inner_box_proper': True,
        'outer_box_proper': True,
        'inner_box_included_in_outer_box': True,
        'constant_intervals_proper': True,
        'dag_uses_only_rational_operations': True,
        'denominators_zero_free': True,
        'inner_value_recomputed': True,
        'outer_value_recomputed': True,
        'value_inclusion_recomputed': True,
    }


def rational_division_certificate(payload=None):
    specification = ip.rational_division_dag_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else rational_division_payload()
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
        claim=ip.RATIONAL_DIVISION_DAG_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class RationalDivisionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.RATIONAL_DIVISION_DAG_CLAIM,
            ip.rational_division_dag_spec_facts,
            ip.rational_division_dag_facts,
            ip.check_rational_division_dag_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.RATIONAL_DIVISION_DAG_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.rational_division_dag_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'equality_case_of_1_4_1',
            'non_proper_source_boxes',
            'integer_power_support',
            'transcendental_operations',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_main_interval_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.RATIONAL_DIVISION_DAG_CLAIM),
            ('1.4.1',),
        )


class RationalDivisionFacts(unittest.TestCase):
    def test_recomputes_the_division_inclusion(self):
        facts = ip.rational_division_dag_facts(rational_division_payload())
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['inner_value'], (fractions_half(), 1))
        for field in ip.rational_division_dag_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_zero_in_denominator_is_rejected(self):
        payload = rational_division_payload()
        payload['dag']['right'] = {'kind': 'constant', 'endpoints': [-1, 1]}
        facts = ip.rational_division_dag_facts(payload)
        self.assertIn('denominator', ' '.join(facts['errors']))

    def test_power_operation_is_outside_the_fragment(self):
        payload = rational_division_payload()
        payload['dag'] = {
            'kind': 'binary',
            'operation': 'power',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': [2, 2]},
        }
        facts = ip.rational_division_dag_facts(payload)
        self.assertIn('fragment', ' '.join(facts['errors']))


class RationalDivisionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = rational_division_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_rational_division_dag_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_value_is_rejected(self):
        payload = rational_division_payload()
        payload['outer_value'] = ['1/2', '3/2']
        report = ip.check_certificate_by_trusted_base(
            rational_division_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('outer value', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.rational_division_dag_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


def fractions_half():
    from fractions import Fraction
    return Fraction(1, 2)


if __name__ == '__main__':
    unittest.main()
