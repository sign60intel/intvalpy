"""Characterization tests for the chapter-8 operator certificates."""

import math
import unittest

import numpy as np

import intvalpy as ip
from intvalpy.kernel.interval_expressions import interval_variables
from intvalpy.kernel.preprocessing import asinterval


IDENTITY_MATRIX = [[[1, 1], [0, 0]], [[0, 0], [1, 1]]]


def scalar_derivative(value):
    """Return the constant derivative enclosure [1, 1] for f(x) = x - 1."""
    return ip.Interval(1, 1)


class Chapter8UnivariateTests(unittest.TestCase):
    def test_univariate_newton_certifies_unique_root_and_sample_witness(self):
        result = ip.newton_univariate_certificate(
            lambda point: point[0] ** 2 - 2,
            lambda box: 2 * box,
            ip.Interval(1, 2),
            sample_roots=[math.sqrt(2.0)],
        )
        self.assertEqual(result.method, 'newton')
        self.assertEqual(result.status, 'unique_existence')
        self.assertTrue(result.is_certified)
        self.assertFalse(result.kahan_division_certified)
        self.assertEqual(result.samples_checked, 1)
        self.assertEqual(result.samples_contained, 1)
        self.assertEqual(result.sample_residuals_containing_zero, 1)
        lower, upper, left_open, right_open = result.operator_pieces[0]
        self.assertFalse(left_open)
        self.assertFalse(right_open)
        self.assertLessEqual(lower, math.sqrt(2.0))
        self.assertGreaterEqual(upper, math.sqrt(2.0))

    def test_univariate_newton_excludes_root_by_empty_intersection(self):
        result = ip.newton_univariate_certificate(
            lambda point: point[0] - 1,
            lambda box: asinterval(1),
            ip.Interval(0, 0.5),
        )
        self.assertEqual(result.status, 'no_solution')
        self.assertTrue(result.is_certified)
        self.assertEqual(result.enclosure_pieces, ())

    def test_zero_containing_derivative_uses_kahan_without_overclaim(self):
        result = ip.newton_univariate_certificate(
            lambda point: point[0] ** 2 - 2,
            lambda box: 2 * box,
            ip.Interval(0, 1.3),
            sample_roots=[math.sqrt(2.0)],
        )
        self.assertEqual(result.derivative_bounds, (0.0, 2.6))
        self.assertTrue(result.kahan_division_certified)
        self.assertNotEqual(result.status, 'unique_existence')
        self.assertFalse(result.is_certified)

    def test_slope_newton_uses_endpoint_divided_difference(self):
        x_variable, = interval_variables('x')
        expression = x_variable ** 2 - 2
        result = ip.slope_univariate_newton_certificate(
            expression,
            ip.Interval(1, 2),
            sample_roots=[math.sqrt(2.0)],
        )
        self.assertEqual(result.method, 'slope_newton')
        self.assertEqual(result.status, 'unique_existence')
        self.assertEqual(result.samples_contained, 1)

    def test_univariate_center_must_lie_in_box(self):
        with self.assertRaisesRegex(ValueError, 'center must lie in the box'):
            ip.newton_univariate_certificate(
                lambda point: point[0], lambda box: box, ip.Interval(0, 1), center=2
            )


class Chapter8MultivariateOperatorTests(unittest.TestCase):
    def test_newton_operator_uses_outer_estimate_and_sample_witness(self):
        residual = lambda point: asinterval([point[0], point[1]]) - asinterval([2, 3])
        jacobian = lambda point: ip.Interval(IDENTITY_MATRIX)
        result = ip.newton_multivariate_certificate(
            residual,
            jacobian,
            ip.Interval([[1, 3], [2, 4]]),
            sample_roots=[(2, 3)],
        )
        self.assertEqual(result.status, 'unique_existence')
        self.assertTrue(result.is_certified)
        self.assertEqual(result.samples_contained, 1)
        self.assertEqual(result.sample_residuals_containing_zero, 1)

    def test_newton_operator_accepts_custom_enclosure(self):
        calls = []

        def custom_enclosure(matrix, rhs, x0):
            calls.append((matrix, rhs))
            return x0.copy()

        result = ip.newton_multivariate_certificate(
            lambda point: asinterval([point[0], point[1]]) - asinterval([2, 3]),
            lambda point: ip.Interval(IDENTITY_MATRIX),
            ip.Interval([[1, 3], [2, 4]]),
            enclosure=custom_enclosure,
        )
        self.assertEqual(len(calls), 1)
        self.assertEqual(result.status, 'unique_existence')

    def test_newton_operator_reports_enclosure_failure_without_certificate(self):
        def failing_enclosure(matrix, rhs, x0):
            raise RuntimeError('enclosure failed')

        result = ip.newton_multivariate_certificate(
            lambda point: asinterval([point[0], point[1]]) - asinterval([2, 3]),
            lambda point: ip.Interval(IDENTITY_MATRIX),
            ip.Interval([[1, 3], [2, 4]]),
            enclosure=failing_enclosure,
        )
        self.assertTrue(result.enclosure_failed)
        self.assertEqual(result.status, 'inconclusive')
        self.assertFalse(result.is_certified)

    def test_newton_operator_detects_empty_local_solution_set(self):
        result = ip.newton_multivariate_certificate(
            lambda point: asinterval([point[0], point[1]]) - asinterval([10, 10]),
            lambda point: ip.Interval(IDENTITY_MATRIX),
            ip.Interval([[0, 1], [0, 1]]),
        )
        self.assertEqual(result.status, 'no_solution')
        self.assertTrue(result.is_certified)

    def test_krawczyk_certificate_reports_inclusion_and_radius(self):
        result = ip.krawczyk_operator_certificate(
            lambda point: point[0] - 1,
            scalar_derivative,
            ip.Interval(0, 2),
        )
        self.assertEqual(result.status, 'unique_existence')
        self.assertTrue(result.has_solution)
        self.assertTrue(result.is_unique)
        self.assertEqual(result.spectral_radius_bound, 0.0)

    def test_krawczyk_certificate_detects_exclusion(self):
        result = ip.krawczyk_operator_certificate(
            lambda point: point[0] - 1,
            scalar_derivative,
            ip.Interval(0, 0.5),
        )
        self.assertEqual(result.status, 'no_solution')
        self.assertFalse(result.has_solution)

    def test_krawczyk_certificate_stays_inconclusive_for_wide_box(self):
        result = ip.krawczyk_operator_certificate(
            lambda point: point[0] ** 2 - 2,
            lambda point: 2 * point[0],
            ip.Interval(0, 1.3),
        )
        self.assertEqual(result.status, 'inconclusive')
        self.assertGreaterEqual(result.spectral_radius_bound, 1.0)
        self.assertFalse(result.is_certified)

    def test_hansen_sengupta_reports_component_narrowing(self):
        result = ip.hansen_sengupta_operator_certificate(
            lambda point: point[0] - 1,
            scalar_derivative,
            ip.Interval(0, 2),
        )
        self.assertEqual(result.status, 'unique_existence')
        self.assertEqual(result.narrowed_components, 1)
        self.assertTrue(result.strictly_interior)

    def test_hansen_sengupta_detects_empty_intersection(self):
        result = ip.hansen_sengupta_operator_certificate(
            lambda point: point[0] - 1,
            scalar_derivative,
            ip.Interval(0, 0.5),
        )
        self.assertEqual(result.status, 'no_solution')
        self.assertTrue(result.is_certified)

    def test_hansen_sengupta_reports_enclosure_failure_without_certificate(self):
        non_square_jacobian = [[[1, 1], [0, 0], [0, 0]], [[0, 0], [1, 1], [0, 0]]]
        result = ip.hansen_sengupta_operator_certificate(
            lambda point: asinterval([point[0], point[1]]) - asinterval([2, 3]),
            lambda point: ip.Interval(non_square_jacobian),
            ip.Interval([[1, 3], [2, 4]]),
            preconditioner=np.eye(2),
        )
        self.assertTrue(result.enclosure_failed)
        self.assertEqual(result.status, 'inconclusive')
        self.assertFalse(result.is_certified)

    def test_krawczyk_rejects_unknown_status_function(self):
        with self.assertRaisesRegex(ValueError, 'method must be'):
            ip.verified_zero_status(
                lambda point: point[0], scalar_derivative, method='unknown'
            )


class ParametricAndGlobalTests(unittest.TestCase):
    @staticmethod
    def parametric_residual(parameters, point):
        return parameters[0] * point[0] - parameters[1]

    @staticmethod
    def parametric_jacobian(parameters, point):
        return ip.Interval([[[parameters[0].a, parameters[0].b]]])

    def test_parametric_krawczyk_checks_known_root_witness(self):
        result = ip.parametric_krawczyk_certificate(
            self.parametric_residual,
            self.parametric_jacobian,
            ip.Interval(0, 2),
            ip.Interval([[1.5, 2.5], [1, 2]]),
            known_solutions=[((2.0, 1.6), (0.8,))],
        )
        self.assertEqual(result.status, 'unique_existence')
        self.assertLess(result.spectral_radius_bound, 1.0)
        self.assertEqual(result.solutions_checked, 1)
        self.assertEqual(result.solutions_contained, 1)
        self.assertEqual(result.solution_residuals_containing_zero, 1)

    def test_parametric_krawczyk_excludes_empty_parameter_solution_set(self):
        result = ip.parametric_krawczyk_certificate(
            self.parametric_residual,
            self.parametric_jacobian,
            ip.Interval(3, 4),
            ip.Interval([[1.5, 2.5], [1, 2]]),
        )
        self.assertEqual(result.status, 'no_solution')
        self.assertTrue(result.is_certified)

    def test_natural_range_zero_status_excludes_and_retains_box(self):
        status = ip.natural_range_zero_status(lambda point: point[0] - 1)
        self.assertEqual(status(ip.Interval(2, 3)), 'empty')
        self.assertEqual(status(ip.Interval(0, 2)), 'unknown')

    def test_verified_zero_status_classifies_three_outcomes(self):
        status = ip.verified_zero_status(
            lambda point: point[0] - 1, scalar_derivative
        )
        self.assertEqual(status(ip.Interval(0, 0.5)), 'empty')
        self.assertEqual(status(ip.Interval(0, 2)), 'sure')
        uncertain = ip.verified_zero_status(
            lambda point: point[0] ** 2 - 2, lambda point: 2 * point[0]
        )
        self.assertEqual(uncertain(ip.Interval(0, 1.3)), 'unknown')

    def test_branch_and_prune_keeps_certified_terminal_boxes_and_coverage(self):
        status = ip.verified_zero_status(
            lambda point: point[0] - 1, scalar_derivative
        )
        result = ip.global_zero_branch_certificate(
            ip.Interval(0, 2), status, 0.5, known_solutions=[(1.0,)]
        )
        self.assertTrue(result.sure_boxes)
        self.assertEqual(result.possible_boxes, ())
        self.assertEqual(result.unprocessed_boxes, ())
        self.assertTrue(result.coverage_verified)
        self.assertTrue(result.is_certified)
        self.assertGreater(result.splits, 0)
        self.assertEqual(result.splits, result.splits_verified)
        self.assertEqual(result.solutions_covered, 1)

    def test_branch_and_prune_reports_possible_and_unprocessed_boxes(self):
        result = ip.global_zero_branch_certificate(
            ip.Interval(0, 2), lambda box: 'unknown', 0.5, maxiter=1
        )
        self.assertEqual(result.possible_boxes, ())
        self.assertTrue(result.unprocessed_boxes)
        self.assertFalse(result.is_certified)
        self.assertEqual(result.splits, 1)

    def test_branch_and_prune_validates_inputs(self):
        with self.assertRaisesRegex(ValueError, 'delta must be positive'):
            ip.global_zero_branch_certificate(
                ip.Interval(0, 1), lambda box: 'unknown', 0
            )
        with self.assertRaisesRegex(ValueError, 'unknown branch status'):
            ip.global_zero_branch_certificate(
                ip.Interval(0, 1), lambda box: 'sure?', 0.1
            )


class ConstraintPropagationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x_variable, cls.y_variable = interval_variables('x', 'y')

    def test_constraint_propagation_narrows_linear_system(self):
        result = ip.constraint_propagation_certificate(
            [self.x_variable + self.y_variable - 3, self.x_variable - self.y_variable - 1],
            ip.Interval([[0, 4], [0, 4]]),
        )
        self.assertFalse(result.inconsistent)
        self.assertTrue(result.monotone_widths)
        self.assertTrue(result.converged)
        self.assertGreater(result.narrowed_components, 0)
        self.assertLess(float(result.box[0].wid), 4.0)
        self.assertTrue(result.is_certified)

    def test_constraint_propagation_budget_exhaustion_is_not_certified(self):
        result = ip.constraint_propagation_certificate(
            [self.x_variable + self.y_variable - 3, self.x_variable - self.y_variable - 1],
            ip.Interval([[0, 4], [0, 4]]),
            maxiter=1,
        )
        self.assertFalse(result.converged)
        self.assertFalse(result.is_certified)

    def test_constraint_propagation_detects_inconsistent_residual(self):
        result = ip.constraint_propagation_certificate(
            [self.x_variable - 5], ip.Interval(0, 1)
        )
        self.assertTrue(result.inconsistent)
        self.assertEqual(result.residual_bounds, ((-5.0, -4.0),))

    def test_constraint_propagation_validates_inputs(self):
        with self.assertRaisesRegex(ValueError, 'at least one equation'):
            ip.constraint_propagation_certificate([], ip.Interval(0, 1))
        with self.assertRaisesRegex(ValueError, 'tolerance must be positive'):
            ip.constraint_propagation_certificate(
                [self.x_variable], ip.Interval(0, 1), tolerance=0
            )


class Chapter8ApiTests(unittest.TestCase):
    def test_public_dataclasses_and_functions_are_exported(self):
        for name in (
            'UnivariateNewtonCertificate',
            'MultivariateNewtonCertificate',
            'KrawczykOperatorCertificate',
            'HansenSenguptaCertificate',
            'ParametricKrawczykCertificate',
            'GlobalZeroBranchResult',
            'ConstraintPropagationResult',
            'newton_univariate_certificate',
            'slope_univariate_newton_certificate',
            'newton_multivariate_certificate',
            'krawczyk_operator_certificate',
            'hansen_sengupta_operator_certificate',
            'parametric_krawczyk_certificate',
            'global_zero_branch_certificate',
            'constraint_propagation_certificate',
        ):
            self.assertTrue(hasattr(ip, name), name)


if __name__ == '__main__':
    unittest.main()
