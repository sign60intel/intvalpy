"""Tests for Kahan, multiinterval, segment and distributivity contracts (§1.11)."""

import unittest

import intvalpy as ip


class KahanArithmeticTests(unittest.TestCase):
    def test_piece_uses_interval_bracket_convention(self):
        piece = ip.KahanPiece(1, 2, True, True)
        self.assertFalse(piece.contains(1))
        self.assertFalse(piece.contains(2))
        self.assertTrue(piece.contains(1.5))

    def test_piece_rejects_reversed_endpoints(self):
        with self.assertRaisesRegex(ValueError, 'ordered'):
            ip.KahanPiece(2, 1)

    def test_whole_line_is_open_at_infinity(self):
        line = ip.KahanInterval.whole_line()
        self.assertTrue(line.contains(-1e300))
        self.assertTrue(line.contains(1e300))

    def test_reciprocal_of_open_interval_at_zero_is_unbounded(self):
        reciprocal = ip.KahanInterval((ip.KahanPiece(0, 1, True, False),)).reciprocal()
        self.assertTrue(any(piece.high == float('inf') for piece in reciprocal.pieces))

    def test_reciprocal_of_negative_open_endpoint_is_negative_unbounded(self):
        reciprocal = ip.KahanInterval((ip.KahanPiece(-1, 0, False, True),)).reciprocal()
        self.assertTrue(any(piece.low == float('-inf') for piece in reciprocal.pieces))

    def test_division_by_zero_containing_interval_is_whole_line(self):
        numerator = ip.KahanInterval.point(1)
        denominator = ip.KahanInterval((ip.KahanPiece(-1, 1),))
        self.assertTrue((numerator / denominator).contains(1e6))

    def test_division_certificate_encloses_sampled_quotients(self):
        numerator = ip.KahanInterval((ip.KahanPiece(1, 2),))
        denominator = ip.KahanInterval((ip.KahanPiece(3, 4),))
        certificate = ip.kahan_division_certificate(
            numerator, denominator, (1.0, 1.5, 2.0, 3.0, 4.0)
        )
        self.assertTrue(certificate.is_certified)
        self.assertFalse(certificate.is_whole_line)

    def test_division_certificate_rejects_empty_samples(self):
        with self.assertRaisesRegex(ValueError, 'at least one'):
            ip.kahan_division_certificate(
                ip.KahanInterval.point(1), ip.KahanInterval.point(1), ()
            )

    def test_kahan_and_classical_division_agree_when_zero_is_excluded(self):
        self.assertTrue(
            ip.kahan_classical_agreement_certificate(ip.Interval(1, 2), ip.Interval(3, 4))
        )
        self.assertFalse(
            ip.kahan_classical_agreement_certificate(ip.Interval(1, 2), ip.Interval(-1, 1))
        )


class MultiIntervalTests(unittest.TestCase):
    @staticmethod
    def make_multiinterval(*bounds):
        return ip.MultiInterval.from_values(tuple(ip.Interval(*bound) for bound in bounds))

    def test_overlapping_components_are_merged(self):
        multiinterval = self.make_multiinterval((1, 3), (2, 5))
        self.assertEqual(len(multiinterval.components), 1)
        self.assertEqual((multiinterval.hull().a, multiinterval.hull().b), (1, 5))

    def test_disjoint_components_are_preserved(self):
        multiinterval = self.make_multiinterval((1, 2), (3, 4))
        self.assertEqual(len(multiinterval.components), 2)

    def test_membership_and_hull(self):
        multiinterval = self.make_multiinterval((1, 2), (3, 4))
        self.assertTrue(multiinterval.contains(1.5))
        self.assertTrue(multiinterval.contains(3.5))
        self.assertFalse(multiinterval.contains(2.5))
        self.assertEqual((multiinterval.hull().a, multiinterval.hull().b), (1, 4))

    def test_inclusion_requires_every_component_to_be_covered(self):
        small = self.make_multiinterval((1, 2), (3, 4))
        covering = self.make_multiinterval((0, 5))
        self.assertTrue(small.is_included(covering))
        self.assertFalse(covering.is_included(small))

    def test_addition_forms_all_component_pairs(self):
        left = self.make_multiinterval((1, 2), (3, 4))
        right = self.make_multiinterval((0, 1))
        self.assertEqual(len((left + right).components), 2)

    def test_division_rejects_zero_containing_component(self):
        left = self.make_multiinterval((1, 2))
        right = self.make_multiinterval((-1, 1))
        with self.assertRaisesRegex(ValueError, 'zero-free'):
            left / right

    def test_cancellation_counterexample_is_reproduced(self):
        result = ip.multiinterval_cancellation_counterexample()
        self.assertTrue(result.cancellation_fails)
        self.assertEqual(len(result.disconnected_sum.components), 1)
        self.assertEqual(len(result.hull_sum.components), 1)

    def test_component_growth_is_reported(self):
        left = self.make_multiinterval((1, 2), (3, 4))
        right = self.make_multiinterval((0, 1), (2, 3))
        result = ip.multiinterval_growth_certificate(left, right, '+')
        self.assertEqual(result.maximum_expected_components, 4)
        self.assertGreaterEqual(result.result_components, 2)


class SegmentArithmeticTests(unittest.TestCase):
    def test_open_segment_excludes_its_endpoints(self):
        segment = ip.Segment(1, 2, False, True)
        self.assertFalse(segment.contains(1))
        self.assertTrue(segment.contains(2))

    def test_closure_has_the_same_endpoints(self):
        segment = ip.Segment(1, 2, False, False)
        self.assertEqual((segment.closure().a, segment.closure().b), (1, 2))

    def test_reciprocal_of_open_left_endpoint_is_unbounded(self):
        segment = ip.Segment(0, 1, False, True)
        reciprocal = segment.reciprocal()
        self.assertEqual(reciprocal.high, float('inf'))

    def test_reciprocal_rejects_zero_inside(self):
        with self.assertRaisesRegex(ValueError, 'zero outside'):
            ip.Segment(-1, 1).reciprocal()

    def test_segment_operations_keep_open_endpoints_open(self):
        left = ip.Segment(1, 2, False, False)
        right = ip.Segment(3, 4, False, False)
        summed = left + right
        self.assertFalse(summed.left_closed)
        self.assertFalse(summed.right_closed)
        self.assertEqual(summed.low, 4)
        self.assertEqual(summed.high, 6)

    def test_segment_closure_certificate_compares_endpoints(self):
        result = ip.segment_closure_certificate(
            ip.Segment(1, 2), ip.Segment(3, 4), '+'
        )
        self.assertTrue(result.endpoints_coincide)
        self.assertEqual(result.low_difference, 0.0)

    def test_nested_open_segments_can_have_empty_intersection(self):
        result = ip.nested_segment_emptiness_certificate(
            (ip.Segment(0, 1), ip.Segment(0, 0, False, False))
        )
        self.assertTrue(result.is_certified)
        self.assertTrue(result.intersection_is_empty)
        self.assertTrue(result.metric_collision)

    def test_segment_certificate_rejects_empty_sequence(self):
        with self.assertRaisesRegex(ValueError, 'at least one'):
            ip.nested_segment_emptiness_certificate(())


class DistributivityCheckerTests(unittest.TestCase):
    def test_classical_intervals_pass_subdistributivity_check(self):
        result = ip.distributivity_certificate(
            ip.Interval(2, 3),
            ip.Interval(1, 2),
            ip.Interval(3, 4),
            lambda left, right: left + right,
            lambda left, right: left * right,
        )
        self.assertTrue(result.is_distributive)
        self.assertTrue(result.inclusion_monotone)

    def test_checker_rejects_negative_tolerance(self):
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            ip.distributivity_certificate(
                ip.Interval(2, 3),
                ip.Interval(1, 2),
                ip.Interval(3, 4),
                lambda left, right: left + right,
                lambda left, right: left * right,
                -1.0,
            )

    def test_checker_works_for_an_arbitrary_supplied_algebra(self):
        result = ip.distributivity_certificate(
            2.0,
            3.0,
            4.0,
            lambda left, right: left + right,
            lambda left, right: left * right,
        )
        self.assertTrue(result.is_distributive)
        self.assertEqual(result.lhs, 14.0)


if __name__ == '__main__':
    unittest.main()
