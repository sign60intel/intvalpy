"""Characterization tests for Shary §4.3--4.4 interval estimation problems."""

import unittest

import intvalpy as ip


class EstimationModeTests(unittest.TestCase):
    def test_modes_cover_three_ways_plus_mixed(self):
        self.assertEqual(
            ip.ESTIMATION_MODES,
            (
                ip.EXTERNAL_ESTIMATION,
                ip.INTERNAL_ESTIMATION,
                ip.WEAK_EXTERNAL_ESTIMATION,
                ip.MIXED_ESTIMATION,
            ),
        )

    def test_metrics_are_enumerated(self):
        self.assertEqual(
            ip.ESTIMATION_METRICS,
            (ip.HAUSDORFF_METRIC, ip.ENDPOINT_ERROR_METRIC, ip.EXCESS_WIDTH_METRIC),
        )

    def test_unknown_mode_is_rejected(self):
        solution = ip.asinterval([ip.Interval(0, 1)])
        with self.assertRaises(ValueError):
            ip.estimation_certificate(solution, solution, 'sideways')

    def test_unknown_metric_is_rejected(self):
        solution = ip.asinterval([ip.Interval(0, 1)])
        with self.assertRaises(ValueError):
            ip.estimation_error(solution, solution, 'euclidean')

    def test_certificate_validates_its_own_fields(self):
        with self.assertRaises(ValueError):
            ip.EstimationCertificate(
                'sideways', ip.INTERVAL_HULL_REPRESENTATION, 'condition', True, 0.0, 1
            )


class EstimationRelationTests(unittest.TestCase):
    def setUp(self):
        self.solution = ip.asinterval(
            [ip.Interval(0, 1), ip.Interval(-1, 2)]
        )
        self.outer = ip.asinterval(
            [ip.Interval(-1, 2), ip.Interval(-3, 4)]
        )
        self.inner = ip.asinterval(
            [ip.Interval(0.2, 0.8), ip.Interval(-0.5, 1.5)]
        )

    def test_external_estimate_covers_the_solution(self):
        self.assertTrue(
            ip.estimation_holds(self.solution, self.outer, ip.EXTERNAL_ESTIMATION)
        )

    def test_external_estimate_rejects_an_inner_box(self):
        self.assertFalse(
            ip.estimation_holds(self.solution, self.inner, ip.EXTERNAL_ESTIMATION)
        )

    def test_solution_hull_is_its_own_external_estimate(self):
        certificate = ip.estimation_certificate(
            self.solution, self.solution, ip.EXTERNAL_ESTIMATION
        )
        self.assertTrue(certificate.is_satisfied)
        self.assertEqual(certificate.error, 0.0)

    def test_external_certificate_records_representation_and_dimension(self):
        certificate = ip.estimation_certificate(
            self.solution, self.outer, ip.EXTERNAL_ESTIMATION
        )
        self.assertEqual(certificate.solution_representation, ip.INTERVAL_HULL_REPRESENTATION)
        self.assertEqual(certificate.dimension, 2)
        self.assertEqual(certificate.condition, 'candidate covers the solution set')

    def test_point_sample_is_covered_by_external_estimate(self):
        sample = [[0.2, -0.5], [0.8, 1.5]]
        certificate = ip.estimation_certificate(
            sample, self.outer, ip.EXTERNAL_ESTIMATION
        )
        self.assertTrue(certificate.is_satisfied)
        self.assertEqual(certificate.solution_representation, ip.POINT_SAMPLE_REPRESENTATION)

    def test_point_outside_external_estimate_is_detected(self):
        sample = [[0.2, -0.5], [3.0, 1.5]]
        self.assertFalse(
            ip.estimation_holds(sample, self.outer, ip.EXTERNAL_ESTIMATION)
        )

    def test_internal_estimate_is_contained_in_the_solution(self):
        self.assertTrue(
            ip.estimation_holds(self.solution, self.inner, ip.INTERNAL_ESTIMATION)
        )

    def test_internal_estimate_rejects_an_outer_box(self):
        self.assertFalse(
            ip.estimation_holds(self.solution, self.outer, ip.INTERNAL_ESTIMATION)
        )

    def test_internal_certificate_records_inclusion_direction(self):
        certificate = ip.estimation_certificate(
            self.solution, self.inner, ip.INTERNAL_ESTIMATION
        )
        self.assertEqual(
            certificate.condition, 'candidate is contained in the solution set'
        )

    def test_point_sample_cannot_certify_internal_estimation(self):
        with self.assertRaises(ValueError):
            ip.estimation_certificate(
                [[0.2, -0.5]], self.inner, ip.INTERNAL_ESTIMATION
            )

    def test_weak_external_estimate_lies_in_the_projections(self):
        self.assertTrue(
            ip.estimation_holds(self.solution, self.inner, ip.WEAK_EXTERNAL_ESTIMATION)
        )

    def test_weak_external_estimate_rejects_an_outer_box(self):
        self.assertFalse(
            ip.estimation_holds(self.solution, self.outer, ip.WEAK_EXTERNAL_ESTIMATION)
        )

    def test_weak_external_estimate_rejects_one_too_wide_coordinate(self):
        candidate = ip.asinterval(
            [ip.Interval(0.2, 0.8), ip.Interval(-2, 3)]
        )
        self.assertFalse(
            ip.estimation_holds(self.solution, candidate, ip.WEAK_EXTERNAL_ESTIMATION)
        )

    def test_weak_external_certificate_records_projection_condition(self):
        certificate = ip.estimation_certificate(
            self.solution, self.inner, ip.WEAK_EXTERNAL_ESTIMATION
        )
        self.assertEqual(
            certificate.condition,
            'candidate coordinates are contained in the projections',
        )

    def test_mixed_estimation_combines_inclusion_directions(self):
        candidate = ip.asinterval(
            [ip.Interval(-1, 2), ip.Interval(-0.5, 1.5)]
        )
        self.assertTrue(
            ip.estimation_holds(
                self.solution, candidate, ip.MIXED_ESTIMATION, [0]
            )
        )

    def test_mixed_estimation_defaults_to_all_internal_directions(self):
        candidate = ip.asinterval(
            [ip.Interval(-1, 2), ip.Interval(-0.5, 1.5)]
        )
        self.assertFalse(
            ip.estimation_holds(self.solution, candidate, ip.MIXED_ESTIMATION)
        )

    def test_mixed_estimation_rejects_out_of_range_index(self):
        with self.assertRaises(ValueError):
            ip.estimation_holds(
                self.solution, self.inner, ip.MIXED_ESTIMATION, [2]
            )

    def test_mixed_estimation_rejects_duplicate_index(self):
        with self.assertRaises(ValueError):
            ip.estimation_holds(
                self.solution, self.inner, ip.MIXED_ESTIMATION, [0, 0]
            )

    def test_mixed_estimation_cannot_use_a_point_sample(self):
        with self.assertRaises(ValueError):
            ip.estimation_holds(
                [[0.2, -0.5]], self.inner, ip.MIXED_ESTIMATION, [0]
            )

    def test_dimension_mismatch_is_rejected(self):
        candidate = ip.asinterval([ip.Interval(0, 1)])
        with self.assertRaises(ValueError):
            ip.estimation_holds(self.solution, candidate, ip.EXTERNAL_ESTIMATION)

    def test_nonfinite_candidate_is_rejected(self):
        candidate = ip.asinterval(
            [ip.Interval(float('nan'), 1), ip.Interval(0, 1)]
        )
        with self.assertRaises(ValueError):
            ip.estimation_holds(self.solution, candidate, ip.EXTERNAL_ESTIMATION)


class EstimationMetricTests(unittest.TestCase):
    def setUp(self):
        self.solution = ip.asinterval(
            [ip.Interval(0, 1), ip.Interval(-1, 2)]
        )
        self.outer = ip.asinterval(
            [ip.Interval(-1, 2), ip.Interval(-3, 4)]
        )
        self.inner = ip.asinterval(
            [ip.Interval(0.2, 0.8), ip.Interval(-0.5, 1.5)]
        )

    def test_hausdorff_metric_is_the_largest_endpoint_error(self):
        self.assertEqual(
            ip.estimation_error(self.solution, self.outer, ip.HAUSDORFF_METRIC), 2.0
        )

    def test_endpoint_error_sums_all_endpoint_errors(self):
        self.assertEqual(
            ip.estimation_error(self.solution, self.outer, ip.ENDPOINT_ERROR_METRIC),
            6.0,
        )

    def test_excess_width_measures_external_overestimation(self):
        self.assertEqual(
            ip.estimation_error(
                self.solution, self.outer, ip.EXCESS_WIDTH_METRIC, ip.EXTERNAL_ESTIMATION
            ),
            6.0,
        )

    def test_excess_width_measures_internal_underestimation(self):
        error = ip.estimation_error(
            self.solution, self.inner, ip.EXCESS_WIDTH_METRIC, ip.INTERNAL_ESTIMATION
        )
        self.assertAlmostEqual(error, 1.4)

    def test_exact_estimate_has_zero_error_in_every_metric(self):
        for metric in ip.ESTIMATION_METRICS:
            with self.subTest(metric=metric):
                self.assertEqual(
                    ip.estimation_error(self.solution, self.solution, metric), 0.0
                )


class EstimationOrderTests(unittest.TestCase):
    def setUp(self):
        self.small = ip.asinterval([ip.Interval(0.2, 0.8)])
        self.large = ip.asinterval([ip.Interval(-1, 2)])

    def test_smaller_external_estimate_is_not_worse(self):
        self.assertTrue(
            ip.is_not_worse(ip.EXTERNAL_ESTIMATION, self.small, self.large)
        )

    def test_larger_external_estimate_is_worse(self):
        self.assertFalse(
            ip.is_not_worse(ip.EXTERNAL_ESTIMATION, self.large, self.small)
        )

    def test_larger_internal_estimate_is_not_worse(self):
        self.assertTrue(
            ip.is_not_worse(ip.INTERNAL_ESTIMATION, self.large, self.small)
        )

    def test_smaller_internal_estimate_is_worse(self):
        self.assertFalse(
            ip.is_not_worse(ip.INTERNAL_ESTIMATION, self.small, self.large)
        )

    def test_equal_estimates_are_equivalent(self):
        for mode in ip.ESTIMATION_MODES:
            with self.subTest(mode=mode):
                self.assertTrue(ip.is_not_worse(mode, self.small, self.small))

    def test_order_rejects_unknown_mode(self):
        with self.assertRaises(ValueError):
            ip.is_not_worse('sideways', self.small, self.large)


class OptimalityTests(unittest.TestCase):
    def setUp(self):
        self.solution = ip.asinterval([ip.Interval(0, 1), ip.Interval(-1, 2)])

    def test_interval_hull_is_optimal_external_estimate(self):
        certificate = ip.external_optimality_certificate(self.solution, self.solution)
        self.assertTrue(certificate.is_optimal)
        self.assertEqual(certificate.error, 0.0)

    def test_wider_estimate_is_not_optimal(self):
        wider = ip.asinterval([ip.Interval(-1, 2), ip.Interval(-1, 2)])
        certificate = ip.external_optimality_certificate(self.solution, wider)
        self.assertFalse(certificate.is_optimal)
        self.assertEqual(certificate.error, 1.0)

    def test_negative_tolerance_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.external_optimality_certificate(self.solution, self.solution, -1.0)


class IntervalEstimationProblemTests(unittest.TestCase):
    def setUp(self):
        self.problem = ip.IntervalEstimationProblem(
            'outer approximation',
            'united solution set',
            'boxes',
            ip.EXTERNAL_ESTIMATION,
            ip.EXCESS_WIDTH_METRIC,
        )

    def test_description_records_the_quadruple(self):
        self.assertEqual(
            self.problem.description,
            'outer approximation: S=united solution set, E=boxes, '
            'M=external, rho=excess_width',
        )

    def test_evaluate_uses_the_problems_metric(self):
        solution = ip.asinterval([ip.Interval(0, 1)])
        candidate = ip.asinterval([ip.Interval(-1, 2)])
        certificate = self.problem.evaluate(solution, candidate)
        self.assertEqual(certificate.error, 2.0)

    def test_evaluate_uses_the_problems_mode(self):
        solution = ip.asinterval([ip.Interval(0, 1)])
        candidate = ip.asinterval([ip.Interval(0.2, 0.8)])
        self.assertFalse(self.problem.evaluate(solution, candidate).is_satisfied)
        internal = ip.IntervalEstimationProblem(
            'inner approximation',
            'united solution set',
            'boxes',
            ip.INTERNAL_ESTIMATION,
            ip.HAUSDORFF_METRIC,
        )
        self.assertTrue(internal.evaluate(solution, candidate).is_satisfied)

    def test_empty_name_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.IntervalEstimationProblem(
                ' ', 'S', 'boxes', ip.EXTERNAL_ESTIMATION, ip.HAUSDORFF_METRIC
            )

    def test_unknown_mode_and_metric_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.IntervalEstimationProblem(
                'P', 'S', 'boxes', 'sideways', ip.HAUSDORFF_METRIC
            )
        with self.assertRaises(ValueError):
            ip.IntervalEstimationProblem(
                'P', 'S', 'boxes', ip.EXTERNAL_ESTIMATION, 'euclidean'
            )


class ParadigmTests(unittest.TestCase):
    def test_three_paradigms_are_enumerated(self):
        self.assertEqual(
            ip.INTERVAL_PARADIGMS,
            (
                ip.STEPWISE_PARADIGM,
                ip.A_POSTERIORI_PARADIGM,
                ip.FORMAL_ALGEBRAIC_PARADIGM,
            ),
        )

    def test_stepwise_paradigm_keeps_every_step_certified(self):
        paradigm = ip.interval_paradigm(ip.STEPWISE_PARADIGM)
        self.assertTrue(paradigm.requires_directed_rounding)
        self.assertIn('every computation step', paradigm.guarantee)

    def test_a_posteriori_paradigm_needs_no_directed_rounding(self):
        paradigm = ip.interval_paradigm(ip.A_POSTERIORI_PARADIGM)
        self.assertFalse(paradigm.requires_directed_rounding)
        self.assertIn('final a posteriori procedure', paradigm.guarantee)

    def test_formal_algebraic_paradigm_uses_formal_solutions(self):
        paradigm = ip.interval_paradigm(ip.FORMAL_ALGEBRAIC_PARADIGM)
        self.assertTrue(paradigm.uses_formal_solution)
        self.assertIn('Kaucher arithmetic', paradigm.guarantee)

    def test_unknown_paradigm_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.interval_paradigm('naive')


class ComplexityTests(unittest.TestCase):
    def test_all_book_tasks_are_np_hard(self):
        for task in ip.COMPLEXITY_FACTS:
            with self.subTest(task=task):
                self.assertEqual(ip.task_complexity(task), ip.COMPLEXITY_NP_HARD)
                self.assertTrue(ip.is_np_hard(task))

    def test_recognition_and_estimation_are_both_classified(self):
        for task in (
            ip.UNITED_RECOGNITION_TASK,
            ip.UNITED_ESTIMATION_TASK,
            ip.AE_RECOGNITION_TASK,
            ip.AE_ESTIMATION_TASK,
        ):
            with self.subTest(task=task):
                self.assertTrue(ip.is_np_hard(task))

    def test_complexity_fact_keeps_its_source(self):
        fact = ip.complexity_fact(ip.FORMAL_SOLUTION_TASK)
        self.assertEqual(fact.task, ip.FORMAL_SOLUTION_TASK)
        self.assertIn('§4.4', fact.source)

    def test_unknown_task_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.task_complexity('polynomial_time_magic')

    def test_complexity_fact_rejects_another_class(self):
        with self.assertRaises(ValueError):
            ip.ComplexityFact('task', 'P', '§4.4')


class PublicApiTests(unittest.TestCase):
    def test_new_api_is_exported(self):
        for exported in (
            ip.IntervalEstimationProblem,
            ip.EstimationCertificate,
            ip.OptimalityCertificate,
            ip.estimation_certificate,
            ip.estimation_holds,
            ip.estimation_error,
            ip.is_not_worse,
            ip.external_optimality_certificate,
            ip.interval_paradigm,
            ip.complexity_fact,
            ip.task_complexity,
            ip.is_np_hard,
        ):
            self.assertIsNotNone(exported)


if __name__ == '__main__':
    unittest.main()
