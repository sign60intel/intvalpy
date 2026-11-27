"""Tests for proof-carrying expression DAG inclusion witnesses."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def expression_and_boxes():
    """Return the affine example used across the inclusion tests."""
    x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
    expression = x_coordinate * y_coordinate - x_coordinate + 3
    inner_box = (ip.Interval(1.25, 1.5), ip.Interval(1.25, 1.5))
    outer_box = (ip.Interval(1, 2), ip.Interval(1, 2))
    return expression, inner_box, outer_box


class ExpressionDagCertificateExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.EXPRESSION_INCLUSION_CLAIM,
            ip.check_expression_inclusion_proof,
            ip.ExpressionInclusionCertificate,
            ip.serialize_expression_dag,
            ip.expression_inclusion_certificate,
        ):
            self.assertIsNotNone(exported)

    def test_claim_is_not_labelled_verified(self):
        self.assertIn('expression', ip.EXPRESSION_INCLUSION_CLAIM)
        self.assertNotIn('verified', ip.EXPRESSION_INCLUSION_CLAIM)


class ExpressionDagSerialization(unittest.TestCase):
    def test_variables_constants_and_binary_nodes_are_serialized(self):
        expression, _, _ = expression_and_boxes()
        dag = ip.serialize_expression_dag(expression)
        self.assertEqual(dag['kind'], 'binary')
        self.assertEqual(dag['operation'], 'addition')
        self.assertEqual(dag['right'], {'kind': 'constant', 'endpoints': ['3', '3']})
        self.assertEqual(
            dag['left']['left'],
            {
                'kind': 'binary',
                'operation': 'multiplication',
                'left': {'kind': 'variable', 'index': 0},
                'right': {'kind': 'variable', 'index': 1},
            },
        )

    def test_negation_power_and_division_are_serialized(self):
        x_coordinate, _ = ip.interval_variables('x_coordinate', 'y_coordinate')
        expression = -(x_coordinate ** 3) / 2
        dag = ip.serialize_expression_dag(expression)
        self.assertEqual(dag['operation'], 'division')
        self.assertEqual(dag['left']['operation'], 'negation')
        self.assertEqual(dag['left']['operand']['operation'], 'power')
        self.assertEqual(
            dag['left']['operand']['right'],
            {'kind': 'constant', 'endpoints': ['3', '3']},
        )

    def test_interval_constants_keep_their_endpoints(self):
        x_coordinate, _ = ip.interval_variables('x_coordinate', 'y_coordinate')
        expression = x_coordinate + ip.Interval(1.25, 2.5)
        dag = ip.serialize_expression_dag(expression)
        self.assertEqual(
            dag['right']['endpoints'], ['5/4', '5/2']
        )

    def test_transcendental_operations_are_rejected(self):
        x_coordinate, _ = ip.interval_variables('x_coordinate', 'y_coordinate')
        for operation in ('exp', 'log', 'sin', 'cos'):
            with self.subTest(operation=operation):
                with self.assertRaisesRegex(ValueError, 'exact rational DAG'):
                    ip.serialize_expression_dag(getattr(x_coordinate, operation)())

    def test_variable_exponents_are_rejected_before_serialization(self):
        x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
        with self.assertRaises(TypeError):
            x_coordinate ** y_coordinate


class ExpressionInclusionCertificates(unittest.TestCase):
    def setUp(self):
        expression, inner_box, outer_box = expression_and_boxes()
        self.certificate = ip.expression_inclusion_certificate(
            expression, inner_box, outer_box
        )

    def test_certificate_is_a_generic_certificate(self):
        self.assertIsInstance(self.certificate, ip.Certificate)
        self.assertEqual(self.certificate.claim, ip.EXPRESSION_INCLUSION_CLAIM)
        self.assertEqual(
            self.certificate.checker_version, ip.CERTIFICATE_CHECKER_VERSION
        )
        self.assertEqual(
            self.certificate.inputs_hash,
            ip.canonical_digest(self.certificate.proof['inputs']),
        )

    def test_nested_boxes_produce_accepted_inclusion_witness(self):
        report = self.certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.certificate.is_certified)
        self.assertEqual(self.certificate.inner_value, ('49/16', '4'))
        self.assertEqual(self.certificate.outer_value, ('2', '6'))

    def test_certified_values_match_the_natural_extension(self):
        expression, inner_box, outer_box = expression_and_boxes()
        inner_natural = ip.natural_form(expression, inner_box)
        outer_natural = ip.natural_form(expression, outer_box)
        self.assertAlmostEqual(
            float(Fraction(self.certificate.inner_value[0])), float(inner_natural.a)
        )
        self.assertAlmostEqual(
            float(Fraction(self.certificate.inner_value[1])), float(inner_natural.b)
        )
        self.assertAlmostEqual(
            float(Fraction(self.certificate.outer_value[0])), float(outer_natural.a)
        )
        self.assertAlmostEqual(
            float(Fraction(self.certificate.outer_value[1])), float(outer_natural.b)
        )

    def test_division_power_and_negation_are_certified(self):
        x_coordinate, _ = ip.interval_variables('x_coordinate', 'y_coordinate')
        expression = -(x_coordinate ** 3) / 2
        certificate = ip.expression_inclusion_certificate(
            expression,
            (ip.Interval(1, 2),),
            (ip.Interval(0.5, 3),),
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_non_nested_boxes_are_rejected_by_the_constructor(self):
        expression, _, outer_box = expression_and_boxes()
        with self.assertRaisesRegex(ValueError, 'not included'):
            ip.expression_inclusion_certificate(
                expression, (ip.Interval(0, 3), ip.Interval(0, 3)), outer_box
            )

    def test_division_by_an_interval_containing_zero_is_rejected(self):
        x_coordinate, _ = ip.interval_variables('x_coordinate', 'y_coordinate')
        with self.assertRaisesRegex(ValueError, 'containing zero'):
            ip.expression_inclusion_certificate(
                x_coordinate / ip.Interval(-1, 1),
                (ip.Interval(1, 2),),
                (ip.Interval(0, 3),),
            )

    def test_tampered_dag_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['dag']['right']['endpoints'] = ['4', '4']
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn(
            'inner value does not match', ' '.join(report.errors)
        )

    def test_tampered_value_with_recomputed_hash_is_rejected(self):
        certificate = replace(self.certificate, inner_value=('0', '0'))
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn(
            'inner value does not match', ' '.join(report.errors)
        )

    def test_tampered_box_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['inner_box'][0] = ['3', '2']
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn('not a proper interval', ' '.join(report.errors))

    def test_tampered_inclusion_flag_is_rejected(self):
        certificate = replace(self.certificate, inclusion_preserved=False)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn('inclusion flag does not match', ' '.join(report.errors))

    def test_tampered_dag_operation_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['dag']['operation'] = 'exp'
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn('cannot be evaluated', ' '.join(report.errors))

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='0' * 64)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_incompatible_checker_version_is_rejected(self):
        certificate = replace(self.certificate, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_wrong_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='expression.other_claim.v1'
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('claim has no trusted-base checker', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_expression_inclusion_proof(
            self.certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
