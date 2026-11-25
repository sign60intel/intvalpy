"""Tests for gradient tests, modifications and randomized interval globopt."""

import unittest

import intvalpy as ip


class MonotonicityCertificateTests(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        self.domain = (ip.Interval(0, 2), ip.Interval(1, 3))

    def test_increasing_derivative_produces_corner_certificate(self):
        expression = self.x_coordinate + 2 * self.y_coordinate

        certificate = ip.monotonicity_test(expression, self.domain, 0)

        self.assertEqual(certificate.direction, 'increasing')
        self.assertEqual(certificate.minimizing_endpoint, 'a')
        self.assertEqual(certificate.derivative, ip.Interval(1, 1))
        self.assertTrue(certificate.excludes_interior_extremum)

    def test_decreasing_derivative_selects_upper_endpoint(self):
        expression = -3 * self.x_coordinate + self.y_coordinate

        certificate = ip.monotonicity_test(expression, self.domain, 0)

        self.assertEqual(certificate.direction, 'decreasing')
        self.assertEqual(certificate.minimizing_endpoint, 'b')
        self.assertTrue(certificate.excludes_interior_extremum)

    def test_derivative_containing_zero_is_unknown(self):
        expression = self.x_coordinate * self.x_coordinate

        certificate = ip.monotonicity_test(expression, (ip.Interval(-1, 1),), 0)

        self.assertEqual(certificate.direction, 'unknown')
        self.assertIsNone(certificate.minimizing_endpoint)
        self.assertFalse(certificate.excludes_interior_extremum)

    def test_interior_monotone_box_permits_pruning(self):
        expression = self.x_coordinate + self.y_coordinate
        interior = (ip.Interval(0.5, 0.6), ip.Interval(1.2, 1.3))

        certificate = ip.monotonicity_test(expression, interior, 0, self.domain)

        self.assertTrue(certificate.interior_to_domain)
        self.assertTrue(certificate.permits_pruning)

    def test_boundary_monotone_box_does_not_permit_pruning(self):
        expression = self.x_coordinate + self.y_coordinate
        boundary = (ip.Interval(0, 0.5), ip.Interval(1.2, 1.3))

        certificate = ip.monotonicity_test(expression, boundary, 0, self.domain)

        self.assertFalse(certificate.interior_to_domain)
        self.assertFalse(certificate.permits_pruning)

    def test_invalid_coordinate_is_rejected(self):
        expression = self.x_coordinate + self.y_coordinate

        with self.assertRaises(ValueError):
            ip.monotonicity_test(expression, self.domain, 2)


class MonotonicityReductionTests(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        self.domain = (ip.Interval(0, 2), ip.Interval(1, 3))

    def test_monotone_coordinates_are_collapsed_to_minimizing_endpoints(self):
        expression = self.x_coordinate + 2 * self.y_coordinate

        reduction = ip.reduce_monotone_box(expression, self.domain, self.domain)

        self.assertFalse(reduction.pruned)
        self.assertEqual(reduction.box[0], ip.Interval(0, 0))
        self.assertEqual(reduction.box[1], ip.Interval(1, 1))
        self.assertEqual(len(reduction.certificates), 2)

    def test_collapsed_box_cannot_increase_the_objective(self):
        expression = self.x_coordinate + 2 * self.y_coordinate
        midpoint = (ip.Interval(1, 1), ip.Interval(2, 2))
        reduction = ip.reduce_monotone_box(expression, self.domain, self.domain)

        reduced_value = ip.natural_form(expression, tuple(reduction.box))
        midpoint_value = ip.natural_form(expression, midpoint)

        self.assertLessEqual(reduced_value.a, midpoint_value.a)

    def test_interior_monotone_box_is_pruned(self):
        expression = self.x_coordinate + self.y_coordinate
        interior = (ip.Interval(0.5, 0.6), ip.Interval(1.2, 1.3))

        reduction = ip.reduce_monotone_box(expression, interior, self.domain)

        self.assertTrue(reduction.pruned)
        self.assertIsNone(reduction.box)

    def test_nonmonotone_coordinate_is_kept(self):
        expression = self.x_coordinate * self.x_coordinate
        bound = (ip.Interval(-1, 1),)

        reduction = ip.reduce_monotone_box(expression, bound, bound)

        self.assertFalse(reduction.pruned)
        self.assertEqual(reduction.box[0], bound[0])
        self.assertEqual(reduction.certificates[0].direction, 'unknown')


class SplittingRuleTests(unittest.TestCase):
    def test_derivative_weighted_rule_prefers_sensitive_coordinate(self):
        x_coordinate, y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        expression = 10 * x_coordinate + y_coordinate
        box = (ip.Interval(0, 0.5), ip.Interval(0, 1))

        coordinate = ip.derivative_weighted_split_coordinate(expression, box)

        self.assertEqual(coordinate, 0)

    def test_constant_expression_falls_back_to_widest_coordinate(self):
        x_coordinate, y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        expression = ip.Interval(3, 3) * x_coordinate * 0 + 7
        box = (ip.Interval(0, 0.2), ip.Interval(0, 2))

        coordinate = ip.derivative_weighted_split_coordinate(expression, box)

        self.assertEqual(coordinate, 1)


class ModifiedGloboptTests(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )

    def test_expression_variant_certifies_two_dimensional_minimum(self):
        expression = self.x_coordinate * self.x_coordinate - 2 * self.x_coordinate + 1
        expression = expression + self.y_coordinate * self.y_coordinate + 4 * self.y_coordinate + 4
        objective = lambda bounds: (bounds[0] - 1) ** 2 + (bounds[1] + 2) ** 2

        result = ip.globopt(
            objective,
            ip.Interval([-2, -2], [3, 3]),
            expression=expression,
        )

        self.assertTrue(result.has_certified_optimum)
        self.assertLess(abs(result.incumbent), 1e-6)
        self.assertLess(abs(result.box[0].mid - 1), 1e-5)
        self.assertLess(abs(result.box[1].mid + 2), 1e-5)

    def test_monotonicity_reduction_is_counted(self):
        expression = self.x_coordinate + 2 * self.y_coordinate

        result = ip.globopt(
            lambda bounds: bounds[0] + 2 * bounds[1],
            ip.Interval([0, 1], [1, 3]),
            expression=expression,
        )

        self.assertGreater(result.monotone_reductions, 0)
        self.assertAlmostEqual(result.incumbent, 2.0)

    def test_two_sided_bounds_bracket_incumbent(self):
        expression = self.x_coordinate * self.x_coordinate - 2 * self.x_coordinate + 1

        result = ip.globopt(
            lambda bounds: (bounds[0] - 1) ** 2,
            ip.Interval(-2, 3),
            expression=expression,
        )

        self.assertLessEqual(result.lower_bound, result.incumbent + 1e-12)
        self.assertTrue(result.has_certified_optimum)

    def test_monotonicity_switch_can_be_disabled(self):
        expression = self.x_coordinate + 2 * self.y_coordinate

        result = ip.globopt(
            lambda bounds: bounds[0] + 2 * bounds[1],
            ip.Interval([0, 1], [1, 3]),
            expression=expression,
            use_monotonicity=False,
        )

        self.assertEqual(result.monotone_reductions, 0)
        self.assertTrue(result.has_certified_optimum)

    def test_splitting_and_pruning_switches_keep_certification(self):
        expression = self.x_coordinate * self.x_coordinate - 2 * self.x_coordinate + 1

        result = ip.globopt(
            lambda bounds: (bounds[0] - 1) ** 2,
            ip.Interval(-2, 3),
            expression=expression,
            use_derivative_splitting=False,
            use_value_pruning=False,
        )

        self.assertTrue(result.has_certified_optimum)


class RandomizedGloboptTests(unittest.TestCase):
    def setUp(self):
        self.objective = lambda bounds: (bounds[0] - 1) ** 2
        self.domain = ip.Interval(-2, 3)

    def test_seed_makes_results_reproducible(self):
        first = ip.randomized_globopt(self.objective, self.domain, trials=12, seed=41)
        second = ip.randomized_globopt(self.objective, self.domain, trials=12, seed=41)

        self.assertEqual(first.incumbent, second.incumbent)
        self.assertEqual(first.lower_bound, second.lower_bound)
        self.assertEqual(first.box, second.box)
        self.assertEqual(first.partition_size, second.partition_size)

    def test_two_sided_bounds_bracket_known_minimum(self):
        result = ip.randomized_globopt(
            self.objective, self.domain, trials=15, seed=5
        )

        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertGreaterEqual(result.incumbent, 0.0)
        self.assertEqual(result.gap, result.incumbent - result.lower_bound)

    def test_uniform_selection_returns_rigorous_bounds(self):
        result = ip.randomized_globopt(
            self.objective,
            self.domain,
            trials=10,
            seed=9,
            selection='uniform',
        )

        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertGreaterEqual(result.incumbent, 0.0)

    def test_expression_guided_splitting_keeps_bounds_rigorous(self):
        optimum_coordinate, = ip.interval_variables('optimum_coordinate')
        expression = optimum_coordinate * optimum_coordinate - 2 * optimum_coordinate + 1

        result = ip.randomized_globopt(
            self.objective,
            self.domain,
            trials=10,
            seed=4,
            expression=expression,
        )

        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertGreaterEqual(result.incumbent, 0.0)

    def test_zero_trials_returns_initial_partition(self):
        result = ip.randomized_globopt(self.objective, self.domain, trials=0)

        self.assertEqual(result.trials, 0)
        self.assertEqual(result.partition_size, 1)
        self.assertAlmostEqual(result.incumbent, 0.25)

    def test_trials_are_capped(self):
        result = ip.randomized_globopt(self.objective, self.domain, trials=7, seed=2)

        self.assertEqual(result.trials, 7)
        self.assertEqual(result.partition_size, 8)

    def test_gap_tolerance_can_certify_early(self):
        linear = lambda bounds: bounds[0]

        result = ip.randomized_globopt(linear, ip.Interval(0, 1), tol=1.0)

        self.assertTrue(result.has_certified_optimum)
        self.assertEqual(result.trials, 0)

    def test_enclosure_matches_box_evaluation(self):
        result = ip.randomized_globopt(self.objective, self.domain, trials=6, seed=1)

        self.assertEqual(result.enclosure.a, self.objective(tuple(result.box)).a)

    def test_invalid_selection_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.randomized_globopt(self.objective, self.domain, selection='unknown')
        with self.assertRaises(ValueError):
            ip.randomized_globopt(self.objective, self.domain, trials=-1)


class IntervalAnnealingTests(unittest.TestCase):
    def setUp(self):
        self.objective = lambda bounds: (bounds[0] - 1) ** 2
        self.domain = ip.Interval(-2, 3)

    def test_seed_makes_annealing_reproducible(self):
        first = ip.interval_annealing_globopt(
            self.objective,
            self.domain,
            trials_per_temperature=5,
            seed=11,
        )
        second = ip.interval_annealing_globopt(
            self.objective,
            self.domain,
            trials_per_temperature=5,
            seed=11,
        )

        self.assertEqual(first.incumbent, second.incumbent)
        self.assertEqual(first.partition_size, second.partition_size)
        self.assertEqual(first.temperature_steps, second.temperature_steps)

    def test_annealing_bounds_are_rigorous(self):
        result = ip.interval_annealing_globopt(
            self.objective,
            self.domain,
            trials_per_temperature=6,
            initial_temperature=2.0,
            cooling=0.5,
            seed=13,
        )

        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertGreaterEqual(result.incumbent, 0.0)
        self.assertGreater(result.temperature_steps, 0)
        self.assertGreater(result.trials, 0)

    def test_temperature_schedule_is_recorded(self):
        result = ip.interval_annealing_globopt(
            self.objective,
            self.domain,
            trials_per_temperature=1,
            initial_temperature=1.0,
            final_temperature=0.2,
            cooling=0.5,
            seed=17,
        )

        self.assertEqual(result.temperature_steps, 3)

    def test_invalid_annealing_parameters_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.interval_annealing_globopt(self.objective, self.domain, cooling=1.0)
        with self.assertRaises(ValueError):
            ip.interval_annealing_globopt(self.objective, self.domain, boltzmann=0.0)
        with self.assertRaises(ValueError):
            ip.interval_annealing_globopt(
                self.objective, self.domain, trials_per_temperature=0
            )


if __name__ == '__main__':
    unittest.main()
