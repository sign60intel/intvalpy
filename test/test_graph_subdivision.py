"""Characterization tests for Shary's interval graph subdivision (§3.7)."""

import unittest

import intvalpy as ip
from intvalpy.kernel.real_intervals import Interval


class LevelEquationStatusTests(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        self.domain = ip.Interval(-2, 3)
        self.quadratic = (
            self.x_coordinate * self.x_coordinate
            - 2 * self.x_coordinate
            + 1
        )
        self.linear = 2 * self.x_coordinate + 1

    def test_range_exclusion_rejects_levels_below_the_minimum(self):
        status = ip.level_equation_status(
            self.quadratic, self.domain, ip.Interval(-11, -4), 0
        )
        self.assertTrue(status.is_inconsistent)
        self.assertIsNone(status.witness)
        self.assertEqual(status.reason, 'range exclusion')

    def test_consistency_witness_lies_inside_the_level_band(self):
        band = ip.Interval(0, 2)
        status = ip.level_equation_status(self.quadratic, self.domain, band, 0)
        self.assertTrue(status.is_consistent)
        self.assertIsNotNone(status.witness)
        self.assertGreaterEqual(status.witness, float(band.a))
        self.assertLessEqual(status.witness, float(band.b))

    def test_undecided_status_is_not_inconsistent(self):
        status = ip.level_equation_status(
            self.quadratic, self.domain, ip.Interval(-1, -0.5), 0, mute_splits=1
        )
        self.assertEqual(status.status, ip.POSSIBLE)
        self.assertFalse(status.is_inconsistent)
        self.assertFalse(status.is_consistent)
        self.assertEqual(status.reason, 'undecided')

    def test_constant_expression_certifies_its_exact_level(self):
        constant = ip.Interval(3, 3) + 0 * self.x_coordinate
        status = ip.level_equation_status(
            constant, ip.Interval(-1, 1), ip.Interval(2.5, 3.5), 0
        )
        self.assertTrue(status.is_consistent)
        self.assertEqual(status.witness, 3.0)

    def test_constant_expression_rejects_foreign_levels(self):
        constant = ip.Interval(3, 3) + 0 * self.x_coordinate
        status = ip.level_equation_status(
            constant, ip.Interval(-1, 1), ip.Interval(4, 5), 0
        )
        self.assertTrue(status.is_inconsistent)

    def test_gradient_switch_keeps_the_consistency_certificate(self):
        status = ip.level_equation_status(
            self.quadratic,
            self.domain,
            ip.Interval(0, 2),
            0,
            use_gradient=False,
        )
        self.assertTrue(status.is_consistent)
        self.assertIsNotNone(status.witness)

    def test_invalid_mute_splits_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.level_equation_status(
                self.linear, self.domain, ip.Interval(0, 1), 0, mute_splits=0
            )

    def test_non_integer_mute_index_is_rejected(self):
        with self.assertRaises(TypeError):
            ip.level_equation_status(
                self.linear, self.domain, ip.Interval(0, 1), 'zero'
            )

    def test_out_of_range_mute_index_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.level_equation_status(self.linear, self.domain, ip.Interval(0, 1), 1)

    def test_status_constants_are_distinct(self):
        self.assertEqual(len({ip.INCONSISTENT, ip.CONSISTENT, ip.POSSIBLE}), 3)


class MonotoneLevelWitnessTests(unittest.TestCase):
    def setUp(self):
        (self.x_coordinate,) = ip.interval_variables('x_coordinate')
        self.linear = 2 * self.x_coordinate + 1
        self.quadratic = (
            self.x_coordinate * self.x_coordinate
            - 2 * self.x_coordinate
            + 1
        )

    def test_increasing_line_certifies_the_lower_level_end(self):
        witness = ip.monotone_level_witness(
            self.linear, ip.Interval(2, 3), ip.Interval(0, 10), 0
        )
        self.assertEqual(witness, 5.0)

    def test_decreasing_line_certifies_the_lower_level_end(self):
        witness = ip.monotone_level_witness(
            -self.linear, ip.Interval(2, 3), ip.Interval(-10, 0), 0
        )
        self.assertEqual(witness, -7.0)

    def test_no_witness_when_derivative_changes_sign(self):
        witness = ip.monotone_level_witness(
            self.quadratic, ip.Interval(-2, 3), ip.Interval(0, 2), 0
        )
        self.assertIsNone(witness)

    def test_no_witness_for_a_band_above_the_line_range(self):
        witness = ip.monotone_level_witness(
            self.linear, ip.Interval(2, 3), ip.Interval(20, 30), 0
        )
        self.assertIsNone(witness)

    def test_no_witness_for_a_band_below_the_line_range(self):
        witness = ip.monotone_level_witness(
            self.linear, ip.Interval(2, 3), ip.Interval(-30, -20), 0
        )
        self.assertIsNone(witness)


class GraphSubdivisionTests(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        self.quadratic = (
            self.x_coordinate * self.x_coordinate
            - 2 * self.x_coordinate
            + 1
        )
        self.linear = 2 * self.x_coordinate + 1
        self.two_dimensional_quadratic = (
            self.x_coordinate * self.x_coordinate
            + self.y_coordinate * self.y_coordinate
        )

    def test_linear_function_is_certified_in_one_subdivision(self):
        result = ip.graph_subdivision(
            2 * self.x_coordinate + 1, ip.Interval(-2, 3), eps=1e-3
        )
        self.assertTrue(result.has_certified_optimum)
        self.assertEqual(result.iterations, 1)
        self.assertLessEqual(result.lower_bound, -3.0 + 1e-6)
        self.assertLessEqual(-3.0, result.upper_bound)
        self.assertLessEqual(result.upper_bound - result.lower_bound, 1e-3)

    def test_quadratic_enclosure_contains_the_true_minimum(self):
        result = ip.graph_subdivision(self.quadratic, ip.Interval(-2, 3), eps=1e-2)
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.upper_bound)

    def test_quadratic_bounds_are_ordered(self):
        result = ip.graph_subdivision(self.quadratic, ip.Interval(-2, 3), eps=1e-2)
        self.assertLessEqual(result.lower_bound, result.upper_bound)

    def test_quadratic_meets_the_requested_tolerance(self):
        result = ip.graph_subdivision(self.quadratic, ip.Interval(-2, 3), eps=1e-2)
        self.assertLessEqual(result.upper_bound - result.lower_bound, 1e-2)
        self.assertTrue(result.has_certified_optimum)

    def test_two_dimensional_linear_function(self):
        expression = 2 * self.x_coordinate + 3 * self.y_coordinate + 1
        domain = (ip.Interval(-2, 3), ip.Interval(-2, 3))
        result = ip.graph_subdivision(expression, domain, eps=1e-2, mute_index=1)
        self.assertEqual(result.mute_index, 1)
        self.assertTrue(result.has_certified_optimum)
        self.assertLessEqual(result.lower_bound, -9.0 + 1e-6)
        self.assertLessEqual(-9.0, result.upper_bound)

    def test_two_dimensional_quadratic_function(self):
        domain = (ip.Interval(-2, 3), ip.Interval(-2, 3))
        result = ip.graph_subdivision(
            self.two_dimensional_quadratic,
            domain,
            eps=0.05,
            mute_index=1,
        )
        self.assertTrue(result.has_certified_optimum)
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.upper_bound)

    def test_default_mute_index_uses_the_widest_coordinate(self):
        domain = (ip.Interval(-2, 3), ip.Interval(-1, 1))
        result = ip.graph_subdivision(
            self.two_dimensional_quadratic, domain, eps=0.2, maxiter=100
        )
        self.assertEqual(result.mute_index, 0)

    def test_zero_iteration_budget_returns_the_initial_band(self):
        result = ip.graph_subdivision(
            self.quadratic, ip.Interval(-2, 3), eps=1e-8, maxiter=0
        )
        self.assertEqual(result.iterations, 0)
        self.assertFalse(result.has_certified_optimum)
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.upper_bound)

    def test_iteration_budget_is_respected(self):
        result = ip.graph_subdivision(
            self.quadratic, ip.Interval(-2, 3), eps=1e-8, maxiter=2
        )
        self.assertLessEqual(result.iterations, 2)
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.upper_bound)

    def test_unfinished_search_keeps_retained_bands(self):
        result = ip.graph_subdivision(
            self.quadratic, ip.Interval(-2, 3), eps=1e-8, maxiter=3
        )
        self.assertGreaterEqual(result.retained_bands, 1)

    def test_result_enclosure_is_an_interval(self):
        result = ip.graph_subdivision(
            self.quadratic, ip.Interval(-2, 3), eps=1e-2
        )
        self.assertIsInstance(result.enclosure, type(Interval(0, 0)))

    def test_gradient_switch_does_not_break_certification(self):
        result = ip.graph_subdivision(
            2 * self.x_coordinate + 1,
            ip.Interval(-2, 3),
            eps=1e-3,
            use_gradient=False,
        )
        self.assertTrue(result.has_certified_optimum)
        self.assertLessEqual(result.lower_bound, -3.0 + 1e-6)
        self.assertLessEqual(-3.0, result.upper_bound)

    def test_invalid_epsilon_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.graph_subdivision(self.linear, ip.Interval(-2, 3), eps=0.0)

    def test_invalid_iteration_budget_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.graph_subdivision(self.linear, ip.Interval(-2, 3), maxiter=-1)

    def test_invalid_mute_index_type_is_rejected(self):
        with self.assertRaises(TypeError):
            ip.graph_subdivision(
                self.linear, ip.Interval(-2, 3), mute_index='zero'
            )

    def test_out_of_range_mute_index_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.graph_subdivision(self.linear, ip.Interval(-2, 3), mute_index=3)

    def test_public_api_is_exported(self):
        for exported in (
            ip.level_equation_status,
            ip.monotone_level_witness,
            ip.graph_subdivision,
            ip.LevelStatus,
            ip.GraphSubdivisionResult,
        ):
            self.assertTrue(callable(exported))


if __name__ == '__main__':
    unittest.main()
