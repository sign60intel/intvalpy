"""Tests for the rational polynomial DAG algebraic core and its form bridge."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def polynomial_core_payload():
    """Return a polynomial DAG whose point value lies in its box value."""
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
        'inner_value': ['-2', '-2'],
        'outer_value': ['-6', '0'],
        'inclusion_preserved': True,
    }


def polynomial_core_certificate(payload=None):
    """Attach the polynomial core contract fields and hash them into a proof."""
    specification = ip.expression_polynomial_core_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else polynomial_core_payload())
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
        claim=ip.EXPRESSION_POLYNOMIAL_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_core_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


def polynomial_form_certificate():
    """Return a centered-form proof over a polynomial expression."""
    x_coordinate, = ip.interval_variables('x_coordinate')
    expression = x_coordinate * x_coordinate - 2 * x_coordinate + 1
    return ip.centered_form_certificate(
        expression, (ip.Interval(-1, 1),), center=0
    )


class RationalPolynomialCoreExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        exported = (
            ip.EXPRESSION_POLYNOMIAL_CORE_CLAIM,
            ip.expression_polynomial_core_spec_facts,
            ip.expression_polynomial_core_facts,
            ip.check_expression_polynomial_core_proof,
            ip.expression_polynomial_core_inputs_from_form,
            ip.proof_carrying_expression_polynomial_core_from_form,
            ip.check_expression_polynomial_core_from_form,
        )
        self.assertTrue(all(item is not None for item in exported))

    def test_core_claim_does_not_use_verified_in_its_name(self):
        self.assertNotIn('verified', ip.EXPRESSION_POLYNOMIAL_CORE_CLAIM)
        specification = ip.expression_polynomial_core_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertTrue(specification['checked_facts'])
        self.assertIn('division_support', specification['excluded_claims'])
        self.assertIn('integer_power_support', specification['excluded_claims'])
        self.assertIn(
            'machine_checked_mean_value_theorem', specification['excluded_claims']
        )
        self.assertIn(
            'compiled_kernel_verification', specification['excluded_claims']
        )


class RationalPolynomialCoreContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = polynomial_core_certificate()

    def test_valid_polynomial_dag_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_zero_dimensional_constant_dag_is_accepted(self):
        payload = polynomial_core_payload()
        payload['dag'] = {'kind': 'constant', 'endpoints': ['3', '5']}
        payload['inner_box'] = []
        payload['outer_box'] = []
        payload['inner_value'] = ['3', '5']
        payload['outer_value'] = ['3', '5']
        report = ip.check_certificate_by_trusted_base(
            polynomial_core_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_zero_dimensional_variable_dag_is_rejected(self):
        payload = polynomial_core_payload()
        payload['dag'] = {'kind': 'variable', 'index': 0}
        payload['inner_box'] = []
        payload['outer_box'] = []
        report = ip.check_certificate_by_trusted_base(
            polynomial_core_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('variable DAG requires a nonempty box', ' '.join(report.errors))

    def test_wrong_inner_value_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.__setitem__('inner_value', ['-3', '-3'])
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inner value does not match', ' '.join(report.errors))

    def test_wrong_inclusion_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.__setitem__('inclusion_preserved', False)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inclusion flag does not match', ' '.join(report.errors))

    def test_false_contract_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('dag_uses_only_polynomial_operations', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('does not match the polynomial core contract', ' '.join(report.errors))

    def test_improper_constant_is_rejected(self):
        payload = polynomial_core_payload()
        payload['dag']['right']['right']['endpoints'] = ['2', '1']
        report = ip.check_certificate_by_trusted_base(polynomial_core_certificate(payload))
        self.assertFalse(report.is_valid)
        self.assertIn('polynomial fragment', ' '.join(report.errors))

    def test_division_dag_is_rejected(self):
        payload = polynomial_core_payload()
        payload['dag']['operation'] = 'division'
        report = ip.check_certificate_by_trusted_base(polynomial_core_certificate(payload))
        self.assertFalse(report.is_valid)
        self.assertIn('polynomial fragment', ' '.join(report.errors))

    def test_power_dag_is_rejected(self):
        payload = polynomial_core_payload()
        payload['dag']['operation'] = 'power'
        report = ip.check_certificate_by_trusted_base(polynomial_core_certificate(payload))
        self.assertFalse(report.is_valid)
        self.assertIn('polynomial fragment', ' '.join(report.errors))

    def test_outer_box_not_enclosing_center_is_rejected(self):
        payload = polynomial_core_payload()
        payload['outer_box'] = [['1', '2']]
        report = ip.check_certificate_by_trusted_base(polynomial_core_certificate(payload))
        self.assertFalse(report.is_valid)
        self.assertIn('not included in outer box', ' '.join(report.errors))

    def test_malformed_box_is_rejected(self):
        payload = polynomial_core_payload()
        payload['outer_box'] = [['-1']]
        report = ip.check_certificate_by_trusted_base(polynomial_core_certificate(payload))
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))


class PolynomialCoreFormBridge(unittest.TestCase):
    def setUp(self):
        self.source = polynomial_form_certificate()

    def test_form_bridge_recomputes_holding_core_payload(self):
        inputs = ip.expression_polynomial_core_inputs_from_form(self.source)
        self.assertEqual(inputs['inner_box'], [['0', '0']])
        self.assertEqual(inputs['outer_box'], [['-1', '1']])
        report = ip.check_expression_polynomial_core_from_form(self.source)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_bridge_checker_matches_the_trusted_base_decision(self):
        certificate = ip.proof_carrying_expression_polynomial_core_from_form(self.source)
        self.assertEqual(
            ip.check_certificate_by_trusted_base(certificate).is_valid,
            ip.check_expression_polynomial_core_from_form(self.source).is_valid,
        )

    def test_bridge_ignores_declared_form_conclusion(self):
        source = replace(self.source, conclusion='a fabricated analytic theorem')
        report = ip.check_expression_polynomial_core_from_form(source)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_bridge_rejects_non_form_certificate_and_stale_hash(self):
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_form(
                ip.Certificate(
                    claim='expression.other_form.v1',
                    proof=self.source.proof,
                    checker_version=self.source.checker_version,
                    inputs_hash=self.source.inputs_hash,
                )
            )
        stale = replace(self.source, inputs_hash='stale-hash')
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_form(stale)

    def test_bridge_rejects_division_expression(self):
        x_coordinate, y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        source = ip.centered_form_certificate(
            x_coordinate / y_coordinate,
            (ip.Interval(1, 2), ip.Interval(1, 2)),
        )
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_form(source)

    def test_bridged_core_does_not_promote_form_theorem_claims(self):
        inputs = ip.expression_polynomial_core_inputs_from_form(self.source)
        self.assertIn(
            'machine_checked_mean_value_theorem', inputs['excluded_claims']
        )
        self.assertNotIn('mean_value_identity', inputs['checked_facts'])


if __name__ == '__main__':
    unittest.main()
