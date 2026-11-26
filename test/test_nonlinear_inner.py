"""Certificates for the formal nonlinear approach of Shary §11.3."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip
from intvalpy.kernel.interval_expressions import interval_variables
from intvalpy.linear.nonlinear_inner import formal_inner_certificate


def book_example():
    """The nonlinear equation ``[1, 2] x1² + x2² = [4, 10]`` from §11.3."""
    a, x1, x2 = interval_variables('a', 'x1', 'x2')
    expression = a * x1 ** 2 + x2 ** 2
    solution = ip.asinterval([ip.Interval(0, 1), ip.Interval(2, 3)])
    return a, x1, x2, expression, solution


class PublicApiTests(unittest.TestCase):
    def test_certificate_class_is_exported(self):
        self.assertIsNotNone(ip.NonlinearFormalCertificate)

    def test_certificate_function_is_exported(self):
        self.assertIsNotNone(ip.formal_inner_certificate)

    def test_supported_kinds_are_exported(self):
        self.assertEqual(
            ip.FORMAL_INNER_SOLUTION_SET_KINDS,
            (
                ip.UNITED_SOLUTION_SET,
                ip.TOLERANCE_SOLUTION_SET,
                ip.CONTROLLED_SOLUTION_SET,
            ),
        )

    def test_unknown_solution_set_kind_is_rejected(self):
        _, _, _, expression, solution = book_example()
        with self.assertRaisesRegex(ValueError, 'unknown solution set kind'):
            formal_inner_certificate(
                [expression], ip.Interval(1, 2), solution,
                ip.asinterval([ip.Interval(4, 10)]), 'unknown',
            )

    def test_negative_tolerance_is_rejected(self):
        _, _, _, expression, solution = book_example()
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            formal_inner_certificate(
                [expression], ip.Interval(1, 2), solution,
                ip.asinterval([ip.Interval(4, 10)]), tolerance=-1.0,
            )

    def test_nonfinite_tolerance_is_rejected(self):
        _, _, _, expression, solution = book_example()
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            formal_inner_certificate(
                [expression], ip.Interval(1, 2), solution,
                ip.asinterval([ip.Interval(4, 10)]), tolerance=np.inf,
            )

    def test_non_expression_component_is_rejected(self):
        with self.assertRaisesRegex(TypeError, 'IntervalExpression'):
            formal_inner_certificate(
                [42], ip.Interval(1, 2), ip.asinterval([ip.Interval(1, 1)]),
                ip.asinterval([ip.Interval(2, 2)]),
            )

    def test_empty_expression_list_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'at least one component'):
            formal_inner_certificate(
                [], ip.Interval(1, 2), ip.asinterval([ip.Interval(1, 1)]),
                ip.asinterval([ip.Interval(2, 2)]),
            )

    def test_right_hand_side_dimension_is_checked(self):
        _, _, _, expression, solution = book_example()
        with self.assertRaisesRegex(ValueError, 'right-hand side dimension'):
            formal_inner_certificate(
                [expression], ip.Interval(1, 2), solution,
                ip.asinterval([ip.Interval(4, 10), ip.Interval(0, 1)]),
            )

    def test_improper_parameter_is_rejected(self):
        _, _, _, expression, solution = book_example()
        with self.assertRaisesRegex(ValueError, 'proper intervals'):
            formal_inner_certificate(
                [expression], ip.Interval(2, 1, sortQ=False), solution,
                ip.asinterval([ip.Interval(4, 10)]),
            )

    def test_nonfinite_solution_is_rejected(self):
        _, _, _, expression, _ = book_example()
        bad_solution = ip.asinterval([
            ip.Interval(0, 1), ip.Interval(2, np.inf)
        ])
        with self.assertRaisesRegex(ValueError, 'finite endpoints'):
            formal_inner_certificate(
                [expression], ip.Interval(1, 2), bad_solution,
                ip.asinterval([ip.Interval(4, 10)]),
            )

    def test_certificate_rejects_negative_tolerance(self):
        _, _, _, expression, solution = book_example()
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2), solution,
            ip.asinterval([ip.Interval(4, 10)]),
        )
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            replace(certificate, tolerance=-1.0)

    def test_certificate_rejects_negative_residual(self):
        _, _, _, expression, solution = book_example()
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2), solution,
            ip.asinterval([ip.Interval(4, 10)]),
        )
        with self.assertRaisesRegex(ValueError, 'residual must be finite'):
            replace(certificate, max_abs_residual=-1.0)


class ParameterStructureTests(unittest.TestCase):
    def test_single_first_power_parameter_is_accepted(self):
        _, _, _, expression, solution = book_example()
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2), solution,
            ip.asinterval([ip.Interval(4, 10)]),
        )
        self.assertEqual(certificate.parameter_occurrences, (1,))
        self.assertTrue(certificate.parameters_single_first_power)

    def test_repeated_parameter_is_counted(self):
        a, x1, _, _, _ = book_example()
        expression = a * x1 + a * x1
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2),
            ip.asinterval([ip.Interval(1, 1)]),
            ip.asinterval([ip.Interval(2, 4)]),
            ip.TOLERANCE_SOLUTION_SET,
        )
        self.assertEqual(certificate.parameter_occurrences, (2,))
        self.assertFalse(certificate.parameters_single_first_power)

    def test_nonlinear_parameter_power_is_rejected(self):
        a, x1, _, _, _ = book_example()
        expression = a ** 2 * x1
        with self.assertRaisesRegex(ValueError, 'power other than one'):
            formal_inner_certificate(
                [expression], ip.Interval(1, 2),
                ip.asinterval([ip.Interval(1, 1)]),
                ip.asinterval([ip.Interval(1, 4)]),
            )

    def test_explicit_first_power_is_accepted(self):
        a, x1, _, _, _ = book_example()
        expression = (a ** 1) * x1
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2),
            ip.asinterval([ip.Interval(1, 1)]),
            ip.asinterval([ip.Interval(1, 2)]),
        )
        self.assertEqual(certificate.parameter_occurrences, (1,))
        self.assertTrue(certificate.parameters_single_first_power)

    def test_unused_parameter_satisfies_at_most_once(self):
        _, _, y1, y2 = interval_variables('p1', 'p2', 'y1', 'y2')
        expression = y1 ** 2 + y2 ** 2
        solution = ip.asinterval([ip.Interval(0, 1), ip.Interval(2, 3)])
        certificate = formal_inner_certificate(
            [expression],
            ip.asinterval([ip.Interval(1, 2), ip.Interval(3, 4)]),
            solution,
            ip.asinterval([ip.Interval(4, 10)]),
        )
        self.assertEqual(certificate.parameter_occurrences, (0, 0))
        self.assertTrue(certificate.parameters_single_first_power)

    def test_variable_index_outside_data_is_rejected(self):
        a, x1, x2, expression, _ = book_example()
        del a, x1, x2
        with self.assertRaisesRegex(ValueError, 'outside the supplied data'):
            formal_inner_certificate(
                [expression], ip.Interval(1, 2),
                ip.asinterval([ip.Interval(0, 1)]),
                ip.asinterval([ip.Interval(4, 10)]),
            )


class FormalEquationTests(unittest.TestCase):
    def test_united_book_example_is_certified(self):
        _, _, _, expression, solution = book_example()
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2), solution,
            ip.asinterval([ip.Interval(4, 10)]),
            ip.UNITED_SOLUTION_SET, tolerance=1e-9,
        )
        self.assertTrue(certificate.has_natural_extension)
        self.assertTrue(certificate.formal_solution_is_proper)
        self.assertTrue(certificate.is_formal_solution)
        self.assertLess(certificate.max_abs_residual, 1e-9)
        self.assertTrue(certificate.is_inner_certified)

    def test_controlled_scalar_example_is_certified(self):
        a, x1, _, _, _ = book_example()
        expression = a * x1
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2),
            ip.asinterval([ip.Interval(3, 3)]),
            ip.asinterval([ip.Interval(6, 3, sortQ=False)]),
            ip.CONTROLLED_SOLUTION_SET,
        )
        self.assertTrue(certificate.is_formal_solution)
        self.assertTrue(certificate.is_inner_certified)

    def test_tolerance_example_does_not_need_single_occurrence(self):
        a, x1, _, _, _ = book_example()
        expression = a * x1 + a * x1
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2),
            ip.asinterval([ip.Interval(1, 1)]),
            ip.asinterval([ip.Interval(2, 4)]),
            ip.TOLERANCE_SOLUTION_SET,
        )
        self.assertFalse(certificate.parameters_single_first_power)
        self.assertTrue(certificate.is_formal_solution)
        self.assertTrue(certificate.is_inner_certified)

    def test_repeated_parameter_blocks_united_claim(self):
        a, x1, _, _, _ = book_example()
        expression = a * x1 + a * x1
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2),
            ip.asinterval([ip.Interval(1, 1)]),
            ip.asinterval([ip.Interval(4, 2, sortQ=False)]),
            ip.UNITED_SOLUTION_SET,
        )
        self.assertTrue(certificate.is_formal_solution)
        self.assertFalse(certificate.parameters_single_first_power)
        self.assertFalse(certificate.is_inner_certified)

    def test_large_residual_is_not_formal(self):
        _, _, _, expression, solution = book_example()
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2), solution,
            ip.asinterval([ip.Interval(5, 11)]),
        )
        self.assertFalse(certificate.is_formal_solution)
        self.assertFalse(certificate.is_inner_certified)
        self.assertGreater(certificate.max_abs_residual, certificate.tolerance)

    def test_evaluated_values_have_one_entry_per_equation(self):
        _, _, _, expression, solution = book_example()
        certificate = formal_inner_certificate(
            [expression], ip.Interval(1, 2), solution,
            ip.asinterval([ip.Interval(4, 10)]),
        )
        self.assertEqual(certificate.evaluated_values.shape[0], 1)

    def test_multiple_components_are_evaluated_independently(self):
        a, x1, x2, _, _ = book_example()
        first = a * x1
        second = x2
        certificate = formal_inner_certificate(
            [first, second], ip.Interval(1, 2),
            ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)]),
            ip.asinterval([
                ip.Interval(2, 1, sortQ=False), ip.Interval(2, 2)
            ]),
        )
        self.assertEqual(certificate.evaluated_values.shape[0], 2)
        self.assertTrue(certificate.is_inner_certified)

    def test_improper_solution_is_rejected(self):
        a, x1, _, _, _ = book_example()
        expression = a * x1
        bad_solution = ip.asinterval([ip.Interval(1, 0, sortQ=False)])
        with self.assertRaisesRegex(ValueError, 'proper intervals'):
            formal_inner_certificate(
                [expression], ip.Interval(1, 2), bad_solution,
                ip.asinterval([ip.Interval(2, 1, sortQ=False)]),
            )


if __name__ == '__main__':
    unittest.main()
