"""Characterization tests for multi-mute graph subdivision (Shary §3.7в)."""

import unittest

import intvalpy as ip
from intvalpy.kernel.real_intervals import Interval


class MuteIndexValidationTests(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        self.expression = self.x_coordinate + self.y_coordinate
        self.domain = (ip.Interval(-2, 3), ip.Interval(-1, 1))

    def test_default_mute_index_follows_the_widest_coordinate(self):
        result = ip.graph_subdivision(self.expression, self.domain, eps=0.5)
        self.assertEqual(result.mute_indices, (0,))

    def test_single_mute_index_is_normalized_to_a_tuple(self):
        result = ip.graph_subdivision(
            self.expression, self.domain, eps=0.5, mute_index=1
        )
        self.assertEqual(result.mute_indices, (1,))
        self.assertEqual(result.mute_index, 1)

    def test_scalar_mute_indices_argument_is_accepted(self):
        result = ip.graph_subdivision(
            self.expression, self.domain, eps=0.5, mute_indices=1
        )
        self.assertEqual(result.mute_indices, (1,))

    def test_empty_mute_indices_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.graph_subdivision(
                self.expression, self.domain, eps=0.5, mute_indices=()
            )

    def test_duplicate_mute_indices_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.graph_subdivision(
                self.expression, self.domain, eps=0.5, mute_indices=(0, 0)
            )

    def test_out_of_range_mute_index_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.graph_subdivision(
                self.expression, self.domain, eps=0.5, mute_indices=(0, 2)
            )

    def test_non_integer_mute_indices_are_rejected(self):
        with self.assertRaises(TypeError):
            ip.graph_subdivision(
                self.expression, self.domain, eps=0.5, mute_indices='xy'
            )

    def test_negative_mute_index_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.graph_subdivision(
                self.expression, self.domain, eps=0.5, mute_index=-1
            )


class MuteGradientReductionTests(unittest.TestCase):
    def setUp(self):
        (
            self.x_coordinate,
            self.y_coordinate,
        ) = ip.interval_variables('x_coordinate', 'y_coordinate')
        self.domain = (ip.Interval(-2, 3), ip.Interval(1, 4))

    def test_increasing_directions_are_fixed_at_lower_endpoints(self):
        expression = 2 * self.x_coordinate + 3 * self.y_coordinate
        reduction = ip.reduce_mute_directions(
            expression, self.domain, (0, 1)
        )
        self.assertEqual(reduction.fixed_directions, (0, 1))
        self.assertEqual((float(reduction.box[0].a), float(reduction.box[1].a)), (-2.0, 1.0))
        self.assertTrue(reduction.is_reduced)

    def test_decreasing_directions_are_fixed_at_upper_endpoints(self):
        expression = -2 * self.x_coordinate - 3 * self.y_coordinate
        reduction = ip.reduce_mute_directions(
            expression, self.domain, (0, 1)
        )
        self.assertEqual((float(reduction.box[0].a), float(reduction.box[1].a)), (3.0, 4.0))

    def test_indefinite_derivative_keeps_the_full_direction(self):
        expression = self.x_coordinate * self.x_coordinate + self.y_coordinate
        reduction = ip.reduce_mute_directions(
            expression, self.domain, (0, 1)
        )
        self.assertEqual(reduction.fixed_directions, (1,))
        self.assertEqual(float(reduction.box[0].wid), 5.0)

    def test_no_reduction_when_all_derivatives_are_indefinite(self):
        expression = (
            self.x_coordinate * self.x_coordinate
            + self.y_coordinate * self.y_coordinate
        )
        symmetric_domain = (ip.Interval(-2, 3), ip.Interval(-2, 3))
        reduction = ip.reduce_mute_directions(
            expression, symmetric_domain, (0, 1)
        )
        self.assertFalse(reduction.is_reduced)
        self.assertEqual(reduction.fixed_directions, ())

    def test_certificates_cover_every_mute_direction(self):
        expression = self.x_coordinate + 2 * self.y_coordinate
        reduction = ip.reduce_mute_directions(
            expression, self.domain, (0, 1)
        )
        self.assertEqual(len(reduction.certificates), 2)
        self.assertEqual(reduction.mute_indices, (0, 1))


class MultidimensionalLevelWitnessTests(unittest.TestCase):
    def setUp(self):
        (
            self.x_coordinate,
            self.y_coordinate,
        ) = ip.interval_variables('x_coordinate', 'y_coordinate')
        self.domain = (ip.Interval(0, 2), ip.Interval(1, 3))

    def test_two_mute_directions_certify_an_attainable_level(self):
        witness = ip.multidimensional_level_witness(
            self.x_coordinate + self.y_coordinate,
            self.domain,
            ip.Interval(1.5, 3.5),
            (0, 1),
        )
        self.assertIsNotNone(witness)
        self.assertGreaterEqual(witness, 1.0)
        self.assertLessEqual(witness, 5.0)

    def test_band_above_the_attainable_values_is_rejected(self):
        witness = ip.multidimensional_level_witness(
            self.x_coordinate + self.y_coordinate,
            self.domain,
            ip.Interval(10, 20),
            (0, 1),
        )
        self.assertIsNone(witness)

    def test_band_below_the_attainable_values_is_rejected(self):
        witness = ip.multidimensional_level_witness(
            self.x_coordinate + self.y_coordinate,
            self.domain,
            ip.Interval(-20, -10),
            (0, 1),
        )
        self.assertIsNone(witness)

    def test_single_mute_coordinate_uses_the_endpoint_range(self):
        witness = ip.multidimensional_level_witness(
            2 * self.x_coordinate + 1,
            ip.Interval(2, 3),
            ip.Interval(0, 10),
            (0,),
        )
        self.assertEqual(witness, 5.0)

    def test_many_mute_directions_use_axis_probe_fallback(self):
        variables = ip.interval_variables('v0', 'v1', 'v2', 'v3', 'v4')
        expression = sum(variables)
        domain = tuple(ip.Interval(0, 1) for _ in variables)
        witness = ip.multidimensional_level_witness(
            expression, domain, ip.Interval(2, 3), tuple(range(5))
        )
        self.assertIsNotNone(witness)


class MultiMuteLevelStatusTests(unittest.TestCase):
    def setUp(self):
        (
            self.x_coordinate,
            self.y_coordinate,
        ) = ip.interval_variables('x_coordinate', 'y_coordinate')
        self.expression = self.x_coordinate + self.y_coordinate
        self.domain = (ip.Interval(-2, 3), ip.Interval(1, 4))

    def test_far_band_is_inconsistent_for_a_plane_bundle(self):
        status = ip.level_equation_status(
            self.expression, self.domain, ip.Interval(-20, -10), mute_indices=(0, 1)
        )
        self.assertTrue(status.is_inconsistent)
        self.assertEqual(status.reason, 'range exclusion')

    def test_intersecting_band_is_consistent_for_a_plane_bundle(self):
        status = ip.level_equation_status(
            self.expression, self.domain, ip.Interval(0, 2), mute_indices=(0, 1)
        )
        self.assertTrue(status.is_consistent)
        self.assertIsNotNone(status.witness)

    def test_undecided_band_is_possible(self):
        quadratic = (
            self.x_coordinate * self.x_coordinate
            + self.y_coordinate * self.y_coordinate
        )
        status = ip.level_equation_status(
            quadratic,
            (ip.Interval(-2, 3), ip.Interval(-2, 3)),
            ip.Interval(-1, -0.5),
            mute_indices=(0, 1),
            mute_splits=1,
        )
        self.assertEqual(status.status, ip.POSSIBLE)

    def test_gradient_switch_keeps_a_consistency_certificate(self):
        status = ip.level_equation_status(
            self.expression,
            self.domain,
            ip.Interval(0, 2),
            mute_indices=(0, 1),
            use_gradient=False,
        )
        self.assertTrue(status.is_consistent)

    def test_mute_gradient_reduction_tightens_the_status(self):
        status = ip.level_equation_status(
            self.expression,
            self.domain,
            ip.Interval(-1, 0),
            mute_indices=(0, 1),
            domain=self.domain,
            use_mute_gradient=True,
        )
        self.assertTrue(status.is_consistent)
        self.assertEqual(status.reason, 'monotonicity')

    def test_certified_floor_rejects_bands_below_the_minimum(self):
        status = ip.level_equation_status(
            self.expression,
            self.domain,
            ip.Interval(-2, -1),
            mute_indices=(0, 1),
            lower_floor=-1.0,
        )
        self.assertEqual(status.reason, 'certified lower bound')
        self.assertTrue(status.is_inconsistent)

    def test_invalid_mute_splits_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.level_equation_status(
                self.expression,
                self.domain,
                ip.Interval(0, 2),
                mute_indices=(0, 1),
                mute_splits=0,
            )


class MultiMuteGraphSubdivisionTests(unittest.TestCase):
    def setUp(self):
        (
            self.x_coordinate,
            self.y_coordinate,
            self.z_coordinate,
        ) = ip.interval_variables('x_coordinate', 'y_coordinate', 'z_coordinate')
        self.two_d_domain = (ip.Interval(-2, 3), ip.Interval(-2, 3))

    def test_two_mute_directions_certify_a_linear_minimum(self):
        result = ip.graph_subdivision(
            2 * self.x_coordinate + 3 * self.y_coordinate + 1,
            self.two_d_domain,
            eps=1e-2,
            mute_indices=(0, 1),
        )
        self.assertTrue(result.has_certified_optimum)
        self.assertLessEqual(result.lower_bound, -9.0)
        self.assertLessEqual(-9.0, result.upper_bound)

    def test_result_reports_all_mute_directions(self):
        result = ip.graph_subdivision(
            self.x_coordinate + self.y_coordinate,
            self.two_d_domain,
            eps=0.5,
            mute_indices=(0, 1),
        )
        self.assertEqual(result.mute_indices, (0, 1))
        self.assertEqual(result.mute_index, 0)

    def test_two_mute_directions_certify_a_quadratic_minimum(self):
        expression = (
            self.x_coordinate * self.x_coordinate
            + self.y_coordinate * self.y_coordinate
        )
        result = ip.graph_subdivision(
            expression,
            self.two_d_domain,
            eps=1.0,
            mute_indices=(0, 1),
        )
        self.assertTrue(result.has_certified_optimum)
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.upper_bound)

    def test_three_dimensional_problem_with_two_mute_directions(self):
        domain = (ip.Interval(0, 1), ip.Interval(0, 1), ip.Interval(0, 1))
        result = ip.graph_subdivision(
            self.x_coordinate + self.y_coordinate + self.z_coordinate,
            domain,
            eps=1e-3,
            mute_indices=(0, 2),
        )
        self.assertEqual(result.mute_indices, (0, 2))
        self.assertTrue(result.has_certified_optimum)
        self.assertLessEqual(result.lower_bound, 0.0)
        self.assertLessEqual(0.0, result.upper_bound)

    def test_mute_gradient_switch_does_not_break_certification(self):
        result = ip.graph_subdivision(
            self.x_coordinate + self.y_coordinate,
            self.two_d_domain,
            eps=0.5,
            mute_indices=(0, 1),
            use_mute_gradient=False,
        )
        self.assertTrue(result.has_certified_optimum)

    def test_gradient_switch_does_not_break_certification(self):
        result = ip.graph_subdivision(
            self.x_coordinate + self.y_coordinate,
            self.two_d_domain,
            eps=0.5,
            mute_indices=(0, 1),
            use_gradient=False,
        )
        self.assertTrue(result.has_certified_optimum)

    def test_zero_iteration_budget_preserves_mute_directions(self):
        result = ip.graph_subdivision(
            self.x_coordinate + self.y_coordinate,
            self.two_d_domain,
            eps=1e-8,
            mute_indices=(0, 1),
            maxiter=0,
        )
        self.assertEqual(result.iterations, 0)
        self.assertEqual(result.mute_indices, (0, 1))
        self.assertFalse(result.has_certified_optimum)

    def test_iteration_budget_is_respected(self):
        result = ip.graph_subdivision(
            self.x_coordinate + self.y_coordinate,
            self.two_d_domain,
            eps=1e-8,
            mute_indices=(0, 1),
            maxiter=2,
        )
        self.assertLessEqual(result.iterations, 2)
        self.assertLessEqual(result.lower_bound, -4.0)
        self.assertLessEqual(-4.0, result.upper_bound)

    def test_single_mute_index_and_tuple_agree(self):
        expression = self.x_coordinate + self.y_coordinate
        by_index = ip.graph_subdivision(
            expression, self.two_d_domain, eps=0.5, mute_index=1
        )
        by_tuple = ip.graph_subdivision(
            expression, self.two_d_domain, eps=0.5, mute_indices=(1,)
        )
        self.assertEqual(by_index.mute_indices, by_tuple.mute_indices)
        self.assertAlmostEqual(by_index.lower_bound, by_tuple.lower_bound)

    def test_invalid_epsilon_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.graph_subdivision(
                self.x_coordinate + self.y_coordinate,
                self.two_d_domain,
                eps=0.0,
                mute_indices=(0, 1),
            )

    def test_invalid_iteration_budget_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.graph_subdivision(
                self.x_coordinate + self.y_coordinate,
                self.two_d_domain,
                maxiter=-1,
                mute_indices=(0, 1),
            )

    def test_enclosure_is_an_interval(self):
        result = ip.graph_subdivision(
            self.x_coordinate + self.y_coordinate,
            self.two_d_domain,
            eps=0.5,
            mute_indices=(0, 1),
        )
        self.assertIsInstance(result.enclosure, type(Interval(0, 0)))

    def test_unfinished_search_keeps_retained_bands(self):
        result = ip.graph_subdivision(
            self.x_coordinate + self.y_coordinate,
            self.two_d_domain,
            eps=1e-8,
            mute_indices=(0, 1),
            maxiter=3,
        )
        self.assertGreaterEqual(result.retained_bands, 1)

    def test_new_public_api_is_exported(self):
        for exported in (
            ip.reduce_mute_directions,
            ip.multidimensional_level_witness,
            ip.MuteGradientReduction,
        ):
            self.assertTrue(callable(exported))


if __name__ == '__main__':
    unittest.main()
