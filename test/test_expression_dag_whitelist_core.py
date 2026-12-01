"""Tests for WP-L4-1 slice 25: fail-closed builder-side DAG evaluation.

The builder-side evaluator used to compute silently wrong results for
unknown operations (a binary ``sin`` with an integer constant behaved like
``power``; any unary operation behaved like ``negation``). The checker-side
evaluator always whitelisted. These tests pin the fail-closed behavior on
both builder paths.
"""

import unittest

from intvalpy.kernel.expression_dag_certificates import _evaluate_dag
from intvalpy.kernel.expression_form_certificates import _validate_dyadic_dag


def box():
    from fractions import Fraction

    return [(Fraction(1), Fraction(2))]


def hostile_binary(operation='sin'):
    return {
        'kind': 'binary',
        'operation': operation,
        'left': {'kind': 'variable', 'index': 0},
        'right': {'kind': 'constant', 'endpoints': ['2', '2']},
    }


def hostile_unary(operation='exp'):
    return {
        'kind': 'unary',
        'operation': operation,
        'operand': {'kind': 'variable', 'index': 0},
    }


class BuilderDagWhitelistTest(unittest.TestCase):
    def test_unknown_binary_operation_is_rejected_not_computed(self):
        # Regression: 'sin' with integer constant used to fall through
        # to the power branch and silently compute x**2.
        with self.assertRaises(ValueError):
            _evaluate_dag(hostile_binary('sin'), box())

    def test_unknown_unary_operation_is_rejected_not_negated(self):
        # Regression: any unary operation used to be computed as negation.
        with self.assertRaises(ValueError):
            _evaluate_dag(hostile_unary('exp'), box())

    def test_unknown_node_kind_is_rejected(self):
        with self.assertRaises((KeyError, ValueError, TypeError)):
            _evaluate_dag({'kind': 'mystery'}, box())

    def test_non_integer_power_is_rejected(self):
        dag = {
            'kind': 'binary',
            'operation': 'power',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': ['1/2', '1/2']},
        }
        with self.assertRaises(ValueError):
            _evaluate_dag(dag, box())

    def test_variable_exponent_is_rejected(self):
        dag = {
            'kind': 'binary',
            'operation': 'power',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'variable', 'index': 0},
        }
        with self.assertRaises((ValueError, TypeError)):
            _evaluate_dag(dag, box())

    def test_all_whitelisted_binary_operations_still_compute(self):
        from fractions import Fraction

        cases = {
            'addition': ('1', '2', (Fraction(2), Fraction(4))),
            'subtraction': ('1', '2', (Fraction(-1), Fraction(1))),
            'multiplication': ('1', '2', (Fraction(1), Fraction(4))),
            'division': ('1', '2', (Fraction(1, 2), Fraction(2))),
            'power': ('2', '2', (Fraction(1), Fraction(4))),
        }
        for operation, (lo, hi, expected) in cases.items():
            with self.subTest(operation=operation):
                dag = {
                    'kind': 'binary',
                    'operation': operation,
                    'left': {'kind': 'variable', 'index': 0},
                    'right': {'kind': 'constant', 'endpoints': [lo, hi]},
                }
                self.assertEqual(_evaluate_dag(dag, box()), expected)

    def test_negation_still_computes(self):
        from fractions import Fraction

        self.assertEqual(
            _evaluate_dag(hostile_unary('negation'), box()),
            (Fraction(-2), Fraction(-1)),
        )


class FormDagValidationTest(unittest.TestCase):
    def test_unknown_binary_operation_is_rejected(self):
        with self.assertRaises(ValueError):
            _validate_dyadic_dag(hostile_binary('tan'))

    def test_unknown_unary_operation_is_rejected(self):
        with self.assertRaises(ValueError):
            _validate_dyadic_dag(hostile_unary('cos'))

    def test_unknown_node_kind_is_rejected(self):
        with self.assertRaises((ValueError, TypeError)):
            _validate_dyadic_dag({'kind': 'mystery'})

    def test_whitelisted_dag_validates(self):
        dag = {
            'kind': 'binary',
            'operation': 'addition',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': ['1', '2']},
        }
        # Must not raise.
        _validate_dyadic_dag(dag)


if __name__ == '__main__':
    unittest.main()
