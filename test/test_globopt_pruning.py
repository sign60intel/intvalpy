"""Tests for interval global optimization with pruning and certificates."""

import unittest

import intvalpy as ip


class OptimizationResultContract(unittest.TestCase):
    def test_result_exposes_box_enclosure_incumbent_and_certificate(self):
        result = ip.globopt(
            lambda bounds: (bounds[0] - 1) ** 2, ip.Interval(-2, 3)
        )
        self.assertIsInstance(result, ip.OptimizationResult)
        self.assertLess(abs(result.box[0].mid - 1), 1e-6)
        self.assertLess(abs(result.incumbent), 1e-6)
        self.assertTrue(result.has_certified_optimum)
        self.assertGreater(result.iterations, 0)

    def test_result_enclosure_matches_box_evaluation(self):
        objective = lambda bounds: (bounds[0] - 1) ** 2
        result = ip.globopt(objective, ip.Interval(-2, 3))
        self.assertEqual(result.enclosure.a, objective(tuple(result.box)).a)


class GloboptReferenceFunctions(unittest.TestCase):
    def test_quadratic_minimum_is_certified(self):
        result = ip.globopt(
            lambda bounds: (bounds[0] - 1) ** 2, ip.Interval(-2, 3)
        )
        self.assertTrue(result.has_certified_optimum)
        self.assertAlmostEqual(result.incumbent, 0.0, places=6)

    def test_two_dimensional_minimum_is_certified(self):
        def objective(bounds):
            return (bounds[0] - 1) ** 2 + (bounds[1] + 2) ** 2

        result = ip.globopt(objective, ip.Interval([-3, -3], [3, 3]))
        self.assertTrue(result.has_certified_optimum)
        self.assertLess(abs(result.box[0].mid - 1), 1e-5)
        self.assertLess(abs(result.box[1].mid + 2), 1e-5)

    def test_maxiter_stops_without_certificate(self):
        result = ip.globopt(
            lambda bounds: (bounds[0] - 1) ** 2,
            ip.Interval(-5, 5),
            maxiter=1,
        )
        self.assertEqual(result.iterations, 1)
        self.assertFalse(result.has_certified_optimum)


class CustomLowerBounds(unittest.TestCase):
    def test_centered_lower_bound_is_tighter_for_dependency_example(self):
        x_coordinate, y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        expression = x_coordinate * y_coordinate - x_coordinate + 3
        box = (ip.Interval(1, 2), ip.Interval(1, 2))
        natural_lower = ip.natural_form(expression, box).a
        centered_lower = ip.centered_lower_bound(expression)(box)
        self.assertGreater(centered_lower, natural_lower)

    def test_globopt_accepts_centered_lower_bound(self):
        optimum_coordinate, = ip.interval_variables('optimum_coordinate')
        expression = optimum_coordinate * optimum_coordinate - 2 * optimum_coordinate + 1
        objective = lambda bounds: ip.natural_form(expression, bounds)
        result = ip.globopt(
            objective,
            ip.Interval(-2, 3),
            lower_bound=ip.centered_lower_bound(expression),
        )
        self.assertTrue(result.has_certified_optimum)
        self.assertAlmostEqual(result.incumbent, 0.0, places=6)


class BoxSplitting(unittest.TestCase):
    def test_split_interval_box_divides_widest_coordinate(self):
        box = ip.asinterval([ip.Interval(0, 4)])
        lower_half, upper_half = ip.split_interval_box(box, 0)
        self.assertAlmostEqual(lower_half[0].a, 0.0)
        self.assertAlmostEqual(lower_half[0].b, 2.0)
        self.assertAlmostEqual(upper_half[0].a, 2.0)
        self.assertAlmostEqual(upper_half[0].b, 4.0)


if __name__ == '__main__':
    unittest.main()
