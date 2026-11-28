"""Tests for the polynomial DAG width monotonicity algebraic core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def width_core_payload():
    """Return a polynomial DAG with a strictly smaller inner width."""
    dag = {
        'kind': 'binary',
        'operation': 'multiplication',
        'left': {
            'kind': 'binary',
            'operation': 'addition',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': ['1', '1']},
        },
        'right': {
            'kind': 'binary',
            'operation': 'subtraction',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': ['2', '2']},
        },
    }
    return {
        'dag': dag,
        'inner_box': [['0', '0']],
        'outer_box': [['-1', '1']],
        'inner_box_proper': True,
        'outer_box_proper': True,
        'inner_box_included_in_outer_box': True,
        'constant_intervals_proper': True,
        'dag_uses_only_polynomial_operations': True,
        'inner_value_recomputed': True,
        'outer_value_recomputed': True,
        'value_inclusion_recomputed': True,
        'inner_width_recomputed': True,
        'outer_width_recomputed': True,
        'width_monotonicity_recomputed': True,
        'inner_value': ['-2', '-2'],
        'outer_value': ['-6', '0'],
        'inclusion_preserved': True,
        'inner_width': '0',
        'outer_width': '6',
        'width_monotonicity_preserved': True,
    }


def width_core_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.polynomial_dag_width_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else width_core_payload())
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
        claim=ip.POLYNOMIAL_DAG_WIDTH_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_width_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class PolynomialDagWidthExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.POLYNOMIAL_DAG_WIDTH_CLAIM,
            ip.polynomial_dag_width_spec_facts,
            ip.polynomial_dag_width_facts,
            ip.check_polynomial_dag_width_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.POLYNOMIAL_DAG_WIDTH_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.polynomial_dag_width_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'rational_polynomial_dag_width_monotonicity',
        )
        for excluded in (
            'solution_set_width_inclusion',
            'optimal_or_sharp_enclosure',
            'division_support',
            'integer_power_support',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class PolynomialDagWidthContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = width_core_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_polynomial_dag_width_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_inner_width_is_rejected(self):
        certificate = recompute_width_certificate(
            self.certificate, lambda inputs: inputs.__setitem__('inner_width', '1')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inner width does not match', ' '.join(report.errors))

    def test_wrong_outer_width_is_rejected(self):
        certificate = recompute_width_certificate(
            self.certificate, lambda inputs: inputs.__setitem__('outer_width', '5')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('outer width does not match', ' '.join(report.errors))

    def test_false_width_flag_is_rejected(self):
        certificate = recompute_width_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('width_monotonicity_preserved', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'width monotonicity flag does not match', ' '.join(report.errors)
        )

    def test_false_contract_flag_is_rejected(self):
        certificate = recompute_width_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('width_monotonicity_recomputed', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'does not match the width monotonicity contract', ' '.join(report.errors)
        )

    def test_false_inclusion_flag_is_rejected(self):
        certificate = recompute_width_certificate(
            self.certificate, lambda inputs: inputs.__setitem__('inclusion_preserved', False)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inclusion flag does not match', ' '.join(report.errors))

    def test_non_polynomial_dag_is_rejected(self):
        payload = width_core_payload()
        payload['dag']['operation'] = 'division'
        report = ip.check_certificate_by_trusted_base(width_core_certificate(payload))
        self.assertFalse(report.is_valid)
        self.assertIn(
            'DAG is outside the proper rational polynomial fragment',
            ' '.join(report.errors),
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='expression.polynomial_dag_width_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
