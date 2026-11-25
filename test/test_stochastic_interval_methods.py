"""Characterization tests for Shary §3.8 stochastic interval methods."""

import unittest

import intvalpy as ip


class ContinuousIntervalContinuationTests(unittest.TestCase):
    def setUp(self):
        self.extension = lambda bounds: (bounds[0] - 1) ** 2
        self.box = ip.Interval(-2, 3)

    def test_scale_one_reproduces_the_interval_enclosure(self):
        continuation = ip.continuous_interval_continuation(self.extension, 1.0)
        self.assertEqual(continuation(self.box), self.extension((self.box,)))

    def test_scale_zero_collapses_to_the_midpoint_value(self):
        continuation = ip.continuous_interval_continuation(self.extension, 0.0)
        value = continuation(self.box)
        self.assertEqual(float(value.a), float(value.b))
        self.assertAlmostEqual(float(value.a), 4.5)

    def test_scaled_radius_shrinks_by_the_requested_factor(self):
        continuation = ip.continuous_interval_continuation(self.extension, 0.25)
        value = continuation(self.box)
        enclosure = self.extension((self.box,))
        self.assertAlmostEqual(float(value.rad), 0.25 * float(enclosure.rad))

    def test_continuation_width_tends_to_zero_with_the_box(self):
        continuation = ip.continuous_interval_continuation(self.extension, 0.5)
        wide = continuation(ip.Interval(0.9, 1.1))
        narrow = continuation(ip.Interval(0.99, 1.01))
        self.assertLess(float(narrow.rad), float(wide.rad))

    def test_invalid_scale_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.continuous_interval_continuation(self.extension, -0.1)
        with self.assertRaises(ValueError):
            ip.continuous_interval_continuation(self.extension, 1.1)


class ContinuousIntervalGloboptTests(unittest.TestCase):
    def setUp(self):
        self.objective = lambda bounds: (bounds[0] - 1) ** 2
        self.domain = ip.Interval(-2, 3)

    def test_seed_makes_the_search_reproducible(self):
        first = ip.continuous_interval_globopt(
            self.objective, self.domain, trials=9, seed=7
        )
        second = ip.continuous_interval_globopt(
            self.objective, self.domain, trials=9, seed=7
        )
        self.assertEqual(first.estimate, second.estimate)
        self.assertEqual(first.lower_bound, second.lower_bound)
        self.assertEqual(first.incumbent, second.incumbent)
        self.assertEqual(first.box, second.box)

    def test_certified_bounds_bracket_the_known_minimum(self):
        result = ip.continuous_interval_globopt(
            self.objective, self.domain, trials=10, seed=11
        )
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertGreaterEqual(result.incumbent, 0.0)
        self.assertEqual(result.gap, result.incumbent - result.lower_bound)

    def test_optimistic_estimate_is_not_below_the_certified_bound(self):
        result = ip.continuous_interval_globopt(
            self.objective, self.domain, trials=10, seed=13,
            continuation_scale=0.5,
        )
        self.assertGreaterEqual(result.estimate, result.lower_bound)
        self.assertFalse(result.estimate_is_rigorous)

    def test_scale_one_makes_the_estimate_rigorous(self):
        result = ip.continuous_interval_globopt(
            self.objective, self.domain, trials=6, seed=17,
            continuation_scale=1.0,
        )
        self.assertTrue(result.estimate_is_rigorous)
        self.assertEqual(result.estimate, result.lower_bound)
        self.assertLessEqual(result.estimate, 0.0)

    def test_zero_trials_returns_the_initial_partition(self):
        result = ip.continuous_interval_globopt(self.objective, self.domain, trials=0)
        self.assertEqual(result.trials, 0)
        self.assertEqual(result.partition_size, 1)
        self.assertAlmostEqual(result.incumbent, 0.25)

    def test_trials_are_capped(self):
        result = ip.continuous_interval_globopt(
            self.objective, self.domain, trials=5, seed=19
        )
        self.assertEqual(result.trials, 5)
        self.assertEqual(result.partition_size, 6)

    def test_tolerance_can_certify_without_any_trial(self):
        linear = lambda bounds: bounds[0]
        result = ip.continuous_interval_globopt(
            linear, ip.Interval(0, 1), tol=1.0
        )
        self.assertTrue(result.is_certified)
        self.assertEqual(result.trials, 0)

    def test_expression_guided_split_keeps_certification(self):
        variable, = ip.interval_variables('variable')
        expression = variable * variable - 2 * variable + 1
        result = ip.continuous_interval_globopt(
            self.objective, self.domain, trials=8, seed=23,
            expression=expression,
        )
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.incumbent)

    def test_enclosure_matches_the_sampled_best_box(self):
        result = ip.continuous_interval_globopt(
            self.objective, self.domain, trials=6, seed=29
        )
        self.assertEqual(
            result.enclosure.a, self.objective(tuple(result.box)).a
        )

    def test_invalid_arguments_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.continuous_interval_globopt(self.objective, self.domain, trials=-1)
        with self.assertRaises(ValueError):
            ip.continuous_interval_globopt(self.objective, self.domain, tol=-1.0)
        with self.assertRaises(ValueError):
            ip.continuous_interval_globopt(
                self.objective, self.domain, continuation_scale=1.5
            )


class IntervalGeneticGloboptTests(unittest.TestCase):
    def setUp(self):
        self.objective = lambda bounds: (bounds[0] - 1) ** 2
        self.domain = ip.Interval(-2, 3)

    def test_seed_makes_the_genetic_search_reproducible(self):
        first = ip.interval_genetic_globopt(
            self.objective, self.domain, generations=3, seed=5
        )
        second = ip.interval_genetic_globopt(
            self.objective, self.domain, generations=3, seed=5
        )
        self.assertEqual(first.lower_bound, second.lower_bound)
        self.assertEqual(first.incumbent, second.incumbent)
        self.assertEqual(first.population_size, second.population_size)
        self.assertEqual(first.box, second.box)

    def test_rigorous_bounds_bracket_the_known_minimum(self):
        result = ip.interval_genetic_globopt(
            self.objective, self.domain, generations=3, seed=7
        )
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertGreaterEqual(result.incumbent, 0.0)
        self.assertEqual(result.gap, result.incumbent - result.lower_bound)

    def test_zero_generations_keeps_the_initial_population(self):
        result = ip.interval_genetic_globopt(
            self.objective, self.domain, generations=0, initial_population=4
        )
        self.assertEqual(result.generations, 0)
        self.assertEqual(result.trials, 0)
        self.assertEqual(result.population_size, 4)

    def test_initial_population_is_normalized_to_one_box(self):
        result = ip.interval_genetic_globopt(
            self.objective, self.domain, generations=0, initial_population=1
        )
        self.assertEqual(result.population_size, 1)

    def test_population_grows_with_generations(self):
        result = ip.interval_genetic_globopt(
            self.objective,
            self.domain,
            generations=4,
            initial_population=4,
            seed=11,
        )
        self.assertGreater(result.population_size, 4)
        self.assertEqual(result.trials, result.population_size - 4)

    def test_zero_crossover_rate_splits_one_parent_per_event(self):
        result = ip.interval_genetic_globopt(
            self.objective,
            self.domain,
            generations=1,
            initial_population=4,
            crossover_rate=0.0,
            seed=13,
        )
        self.assertEqual(result.trials, 2)
        self.assertEqual(result.population_size, 6)

    def test_full_crossover_rate_splits_both_parents_per_event(self):
        result = ip.interval_genetic_globopt(
            self.objective,
            self.domain,
            generations=1,
            initial_population=4,
            crossover_rate=1.0,
            tournament_size=1,
            seed=17,
        )
        self.assertEqual(result.trials, 4)
        self.assertEqual(result.population_size, 8)

    def test_mutation_rate_does_not_break_the_bounds(self):
        result = ip.interval_genetic_globopt(
            self.objective,
            self.domain,
            generations=2,
            mutation_rate=1.0,
            seed=19,
        )
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.incumbent)

    def test_tournament_size_does_not_break_the_bounds(self):
        result = ip.interval_genetic_globopt(
            self.objective,
            self.domain,
            generations=2,
            tournament_size=1,
            seed=23,
        )
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.incumbent)

    def test_expression_guided_mutation_keeps_certification(self):
        variable, = ip.interval_variables('variable')
        expression = variable * variable - 2 * variable + 1
        result = ip.interval_genetic_globopt(
            self.objective,
            self.domain,
            generations=2,
            expression=expression,
            seed=29,
        )
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.incumbent)

    def test_explicit_lower_bound_is_honored(self):
        result = ip.interval_genetic_globopt(
            self.objective,
            self.domain,
            generations=0,
            lower_bound=lambda bounds: -100.0,
        )
        self.assertEqual(result.lower_bound, -100.0)
        self.assertFalse(result.has_certified_optimum)

    def test_tolerance_can_certify_without_generations(self):
        linear = lambda bounds: bounds[0]
        result = ip.interval_genetic_globopt(
            linear, ip.Interval(0, 1), generations=5, tol=1.0
        )
        self.assertTrue(result.has_certified_optimum)
        self.assertEqual(result.generations, 0)

    def test_enclosure_matches_the_best_box(self):
        result = ip.interval_genetic_globopt(
            self.objective, self.domain, generations=2, seed=31
        )
        self.assertEqual(
            result.enclosure.a, self.objective(tuple(result.box)).a
        )

    def test_best_box_is_an_interval(self):
        result = ip.interval_genetic_globopt(
            self.objective, self.domain, generations=1, seed=37
        )
        self.assertTrue(hasattr(result.box, 'a') and hasattr(result.box, 'b'))

    def test_invalid_arguments_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.interval_genetic_globopt(self.objective, self.domain, generations=-1)
        with self.assertRaises(ValueError):
            ip.interval_genetic_globopt(self.objective, self.domain, initial_population=0)
        with self.assertRaises(ValueError):
            ip.interval_genetic_globopt(self.objective, self.domain, crossover_rate=1.2)
        with self.assertRaises(ValueError):
            ip.interval_genetic_globopt(self.objective, self.domain, mutation_rate=-0.1)
        with self.assertRaises(ValueError):
            ip.interval_genetic_globopt(self.objective, self.domain, tournament_size=0)
        with self.assertRaises(ValueError):
            ip.interval_genetic_globopt(self.objective, self.domain, tol=-1.0)

    def test_new_public_api_is_exported(self):
        for exported in (
            ip.continuous_interval_continuation,
            ip.continuous_interval_globopt,
            ip.ContinuousIntervalResult,
            ip.interval_genetic_globopt,
            ip.IntervalGeneticResult,
        ):
            self.assertTrue(callable(exported))


if __name__ == '__main__':
    unittest.main()
