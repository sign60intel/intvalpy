"""Tests for the interval metric and topology contracts of §1.9."""

import unittest

import intvalpy as ip


class IntervalMetricPropertiesTests(unittest.TestCase):
    def test_all_metric_identities_hold_for_proper_intervals(self):
        result = ip.interval_metric_properties(
            ip.Interval(1, 2),
            ip.Interval(2, 4),
            ip.Interval(1, 5),
            ip.Interval(2, 3),
        )
        self.assertTrue(result.is_certified)

    def test_chain_monotonicity_is_checked_only_for_nested_chain(self):
        result = ip.interval_metric_properties(
            ip.Interval(0, 2),
            ip.Interval(1, 2),
            ip.Interval(0, 4),
            ip.Interval(1, 1),
        )
        self.assertTrue(result.chain_monotone)

    def test_chain_monotonicity_is_not_claimed_for_arbitrary_intervals(self):
        result = ip.interval_metric_properties(
            ip.Interval(0, 2),
            ip.Interval(5, 6),
            ip.Interval(1, 4),
            ip.Interval(1, 1),
        )
        self.assertTrue(result.chain_monotone)

    def test_dual_invariance_holds_for_improper_intervals(self):
        result = ip.interval_metric_properties(
            ip.Interval(3, 2, sortQ=False),
            ip.Interval(4, 1, sortQ=False),
            ip.Interval(1, 5),
            ip.Interval(2, 3),
        )
        self.assertTrue(result.dual_invariant)

    def test_metric_contract_rejects_interval_arrays(self):
        with self.assertRaisesRegex(ValueError, 'scalar intervals'):
            ip.interval_metric_properties(
                ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)]),
                ip.Interval(1, 2),
                ip.Interval(1, 3),
                ip.Interval(1, 1),
            )


class HausdorffAndNestedIntervalTests(unittest.TestCase):
    def test_hausdorff_enclosure_uses_minimal_symmetric_radius(self):
        result = ip.hausdorff_enclosure_certificate(ip.Interval(1, 2), ip.Interval(3, 5))
        self.assertEqual(result.distance, 3.0)
        self.assertTrue(result.is_certified)

    def test_identical_intervals_have_zero_hausdorff_distance(self):
        result = ip.hausdorff_enclosure_certificate(ip.Interval(1, 2), ip.Interval(1, 2))
        self.assertEqual(result.distance, 0.0)
        self.assertTrue(result.is_certified)

    def test_nested_interval_sequence_limit_equals_intersection(self):
        result = ip.nested_interval_certificate(
            [ip.Interval(0, 4), ip.Interval(1, 3), ip.Interval(1.5, 2.5)]
        )
        self.assertTrue(result.is_nested)
        self.assertTrue(result.is_certified)
        self.assertEqual((result.limit.a, result.limit.b), (1.5, 2.5))

    def test_non_nested_sequence_is_reported(self):
        result = ip.nested_interval_certificate(
            [ip.Interval(0, 4), ip.Interval(1, 5)]
        )
        self.assertFalse(result.is_nested)
        self.assertFalse(result.is_certified)

    def test_nested_sequence_with_empty_intersection_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'empty intersection'):
            ip.nested_interval_certificate(
                [ip.Interval(0, 1), ip.Interval(2, 3)]
            )

    def test_empty_sequence_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'must not be empty'):
            ip.nested_interval_certificate(())


class IntervalContinuityTests(unittest.TestCase):
    def test_shift_mapping_is_continuous(self):
        result = ip.interval_continuity_certificate(
            lambda value: value + 1,
            [ip.Interval(0.5, 0.5 + 1e-10), ip.Interval(0.5, 0.5 + 5e-11)],
            ip.Interval(0.5, 0.5),
        )
        self.assertTrue(result.is_certified)
        self.assertEqual(result.sampled_points, 2)

    def test_discontinuous_mapping_is_detected(self):
        def jump(value):
            return (
                ip.Interval(0, 1)
                if value.b < 0.5 + 5e-11
                else ip.Interval(2, 3)
            )

        result = ip.interval_continuity_certificate(
            jump,
            [ip.Interval(0.5, 0.5 + 1e-10), ip.Interval(0.5, 0.5 + 5e-11)],
            ip.Interval(0.5, 0.5),
        )
        self.assertFalse(result.is_certified)
        self.assertGreater(result.maximum_image_distance, 1.0)


if __name__ == '__main__':
    unittest.main()
