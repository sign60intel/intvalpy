"""Tests for the polynomial DAG exact point evaluation core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def point_evaluation_dag():
    """Return a polynomial DAG with one degenerate fractional constant."""
    return {
        'kind': 'binary',
        'operation': 'multiplication',
        'left': {
            'kind': 'binary',
            'operation': 'addition',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': ['1/2', '1/2']},
        },
        'right': {
            'kind': 'unary',
            'operation': 'negation',
            'operand': {'kind': 'variable', 'index': 1},
        },
    }


def point_evaluation_payload():
    """Return a polynomial DAG whose point value is exactly ``-1/3``."""
    return {
        'dag': point_evaluation_dag(),
        'point': ['-1/3', '2'],
        'point_box': [['-1/3', '-1/3'], ['2', '2']],
        'point_box_value': ['-1/3', '-1/3'],
        'scalar_value': '-1/3',
        'dag_uses_only_polynomial_operations': True,
        'constant_intervals_degenerate': True,
        'point_box_proper': True,
        'point_evaluation_recomputed': True,
        'scalar_evaluation_recomputed': True,
        'evaluation_exact': True,
    }


def point_evaluation_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.polynomial_dag_point_evaluation_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else point_evaluation_payload()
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
        claim=ip.POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class PolynomialDagPointEvaluationExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM,
            ip.polynomial_dag_point_evaluation_spec_facts,
            ip.polynomial_dag_point_evaluation_facts,
            ip.check_polynomial_dag_point_evaluation_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.polynomial_dag_point_evaluation_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'polynomial_dag_point_evaluation_exact'
        )
        for excluded in (
            'non_degenerate_constant_support',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'division_support',
            'integer_power_support',
            'transcendental_operations',
            'machine_checked_mean_value_theorem',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class PolynomialDagPointEvaluationContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = point_evaluation_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_polynomial_dag_point_evaluation_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_zero_dimensional_constant_dag_is_accepted(self):
        payload = point_evaluation_payload()
        payload['dag'] = {'kind': 'constant', 'endpoints': ['3/4', '3/4']}
        payload['point'] = []
        payload['point_box'] = []
        payload['point_box_value'] = ['3/4', '3/4']
        payload['scalar_value'] = '3/4'
        report = ip.check_certificate_by_trusted_base(
            point_evaluation_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_subtraction_is_exact(self):
        payload = point_evaluation_payload()
        payload['dag'] = {
            'kind': 'binary',
            'operation': 'subtraction',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': ['1/4', '1/4']},
        }
        payload['point'] = ['5/2']
        payload['point_box'] = [['5/2', '5/2']]
        payload['point_box_value'] = ['9/4', '9/4']
        payload['scalar_value'] = '9/4'
        report = ip.check_certificate_by_trusted_base(
            point_evaluation_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_non_degenerate_constant_is_rejected(self):
        payload = point_evaluation_payload()
        payload['dag']['left']['right']['endpoints'] = ['1/2', '3/4']
        report = ip.check_certificate_by_trusted_base(
            point_evaluation_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('degenerate-constant', ' '.join(report.errors))

    def test_variable_index_out_of_range_is_rejected(self):
        payload = point_evaluation_payload()
        payload['dag']['left']['left']['index'] = 2
        report = ip.check_certificate_by_trusted_base(
            point_evaluation_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('outside the degenerate-constant', ' '.join(report.errors))

    def test_wrong_point_box_value_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'point_box_value', ['-1/2', '-1/2']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'point box value does not match', ' '.join(report.errors)
        )

    def test_wrong_scalar_value_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('scalar_value', '1/3'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('scalar value does not match', ' '.join(report.errors))

    def test_false_contract_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('evaluation_exact', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'does not match the point evaluation contract', ' '.join(report.errors)
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='expression.point_evaluation_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
