"""Tests for fuzzy/probabilistic comparisons and limit results from §1.12."""

import unittest

import intvalpy as ip


class IntervalAndFuzzyMembershipTests(unittest.TestCase):
    def test_crisp_membership_is_one_inside_and_zero_outside(self):
        interval_value = ip.Interval(1, 2)
        self.assertEqual(ip.interval_membership(interval_value, 1.5), 1.0)
        self.assertEqual(ip.interval_membership(interval_value, 0.5), 0.0)
        self.assertEqual(ip.interval_membership(interval_value, 3.0), 0.0)

    def test_crisp_fuzzy_description_is_consistent(self):
        points = ((1.5, 1.0), (3.0, 0.0), (0.0, 0.0))
        self.assertTrue(ip.fuzzy_membership_consistency(ip.Interval(1, 2), points))

    def test_inconsistent_membership_is_rejected(self):
        points = ((1.5, 0.5),)
        self.assertFalse(ip.fuzzy_membership_consistency(ip.Interval(1, 2), points))

    def test_membership_outside_unit_interval_is_rejected(self):
        points = ((1.5, 1.5),)
        self.assertFalse(ip.fuzzy_membership_consistency(ip.Interval(1, 2), points))

    def test_interval_description_uses_fewer_values(self):
        cost = ip.uncertainty_description_cost(5)
        self.assertEqual(cost.interval_values, 2)
        self.assertEqual(cost.fuzzy_membership_values, 5)
        self.assertEqual(cost.probability_values, 5)
        self.assertTrue(cost.interval_is_leanest)

    def test_cost_check_rejects_too_few_samples(self):
        with self.assertRaisesRegex(ValueError, 'at least two'):
            ip.uncertainty_description_cost(1)


class KreinovichLimitTests(unittest.TestCase):
    def test_minkowski_sum_of_intervals(self):
        summed = ip.minkowski_sum_of_intervals((ip.Interval(1, 2), ip.Interval(3, 4)))
        self.assertEqual((summed.a, summed.b), (4, 6))

    def test_minkowski_sum_rejects_empty_input(self):
        with self.assertRaisesRegex(ValueError, 'at least one'):
            ip.minkowski_sum_of_intervals(())

    def test_kreinovich_bound_holds_for_intervals(self):
        result = ip.kreinovich_bound_certificate((ip.Interval(1, 2), ip.Interval(3, 4)))
        self.assertTrue(result.bound_holds)
        self.assertEqual(result.component_count, 2)

    def test_kreinovich_bound_holds_for_multiinterval(self):
        result = ip.kreinovich_multiinterval_certificate(
            (ip.Interval(1, 2), ip.Interval(4, 5))
        )
        self.assertTrue(result.bound_holds)
        self.assertEqual(result.hausdorff_distance_to_hull, 1.0)

    def test_kreinovich_bound_rejects_empty_input(self):
        with self.assertRaisesRegex(ValueError, 'at least one'):
            ip.kreinovich_bound_certificate(())


class ConvexityTests(unittest.TestCase):
    def test_square_vertices_are_convex(self):
        result = ip.convexity_certificate(((0, 0), (1, 0), (1, 1), (0, 1)))
        self.assertTrue(result.is_convex)

    def test_concave_vertex_is_detected(self):
        result = ip.convexity_certificate(((0, 0), (2, 0), (1, 1), (2, 2), (0, 2)))
        self.assertFalse(result.is_convex)

    def test_convexity_requires_at_least_three_points(self):
        with self.assertRaisesRegex(ValueError, 'at least three'):
            ip.convexity_certificate(((0, 0), (1, 1)))


if __name__ == '__main__':
    unittest.main()
