"""Tests for the Kaucher lattice, inclusion order and zero divisors."""

import unittest

import numpy as np

import intvalpy as ip
from intvalpy.kernel.interval_arithmetics import KaucherArithmetic


class KaucherLatticeOperations(unittest.TestCase):
    @staticmethod
    def representative_intervals():
        return (
            ip.Interval(1, 2),
            ip.Interval(0, 3),
            KaucherArithmetic(2, 1),
            KaucherArithmetic(3, 0),
            ip.Interval(-1, 1),
        )

    def test_meet_of_proper_intervals_is_intersection(self):
        left = ip.Interval(1, 3)
        right = ip.Interval(2, 4)
        result = ip.kaucher_meet(left, right)

        self.assertAlmostEqual(result[0].a, 2.0)
        self.assertAlmostEqual(result[0].b, 3.0)
        self.assertTrue(result.is_proper)

    def test_join_of_proper_intervals_is_hull(self):
        left = ip.Interval(1, 3)
        right = ip.Interval(2, 4)
        result = ip.kaucher_join(left, right)

        self.assertAlmostEqual(result[0].a, 1.0)
        self.assertAlmostEqual(result[0].b, 4.0)
        self.assertTrue(result.is_proper)

    def test_meet_and_join_satisfy_lattice_axioms(self):
        intervals = self.representative_intervals()

        def bounds(value):
            data = value.data.reshape(-1) if hasattr(value, 'data') else [value]
            return [(element.a, element.b) for element in data]

        for left in intervals:
            for right in intervals:
                meet = ip.kaucher_meet(left, right)
                join = ip.kaucher_join(left, right)

                self.assertEqual(bounds(ip.kaucher_meet(left, left)), bounds(left))
                self.assertEqual(bounds(ip.kaucher_join(left, left)), bounds(left))
                self.assertEqual(bounds(meet), bounds(ip.kaucher_meet(right, left)))
                self.assertEqual(bounds(join), bounds(ip.kaucher_join(right, left)))
                self.assertEqual(
                    bounds(ip.kaucher_meet(left, join)), bounds(left)
                )
                self.assertEqual(
                    bounds(ip.kaucher_join(left, meet)), bounds(left)
                )

    def test_meet_is_below_both_operands_and_join_is_above_both(self):
        left = ip.Interval(1, 2)
        right = KaucherArithmetic(3, 0)
        meet = ip.kaucher_meet(left, right)
        join = ip.kaucher_join(left, right)

        self.assertTrue(ip.kaucher_inclusion(meet, left))
        self.assertTrue(ip.kaucher_inclusion(meet, right))
        self.assertTrue(ip.kaucher_inclusion(left, join))
        self.assertTrue(ip.kaucher_inclusion(right, join))

    def test_array_meet_and_join_are_componentwise(self):
        left = ip.asinterval([ip.Interval(1, 3), ip.Interval(2, 4)])
        right = ip.asinterval([ip.Interval(0, 2), ip.Interval(3, 5)])
        meet = ip.kaucher_meet(left, right)
        join = ip.kaucher_join(left, right)

        self.assertEqual(meet.shape, (2,))
        self.assertAlmostEqual(meet[0].a, 1.0)
        self.assertAlmostEqual(meet[0].b, 2.0)
        self.assertAlmostEqual(join[1].a, 2.0)
        self.assertAlmostEqual(join[1].b, 5.0)

    def test_shape_mismatch_is_rejected(self):
        left = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)])
        right = ip.asinterval([ip.Interval(1, 2)])
        with self.assertRaisesRegex(ValueError, 'matching shapes'):
            ip.kaucher_meet(left, right)
        with self.assertRaisesRegex(ValueError, 'matching shapes'):
            ip.kaucher_join(left, right)


class KaucherInclusionAndZeroDivisors(unittest.TestCase):
    def test_inclusion_respects_improper_order(self):
        proper = ip.Interval(0, 3)
        improper = KaucherArithmetic(2, 1)

        self.assertTrue(ip.kaucher_inclusion(improper, proper))
        self.assertFalse(ip.kaucher_inclusion(proper, improper))

    def test_zero_divisor_is_detected_for_known_pair(self):
        left = ip.Interval(0, 1)
        right = KaucherArithmetic(1, 0)

        self.assertTrue(ip.kaucher_inclusion(ip.Interval(0, 0), left))
        self.assertTrue(ip.is_kaucher_zero_divisor(left, right))
        self.assertFalse(ip.is_kaucher_zero_divisor(ip.Interval(1, 2), right))

    def test_lattice_result_exposes_all_facts(self):
        left = ip.Interval(1, 2)
        right = ip.Interval(0, 3)
        result = ip.kaucher_lattice(left, right)

        self.assertIsInstance(result, ip.KaucherLatticeResult)
        self.assertTrue(result.is_included)
        self.assertFalse(result.is_zero_divisor)
        self.assertAlmostEqual(result.meet[0].a, 1.0)
        self.assertAlmostEqual(result.join[0].b, 3.0)
        self.assertTrue(result.projection.is_proper)

    def test_inclusion_tolerance_can_relax_bound_checks(self):
        left = ip.Interval(1.0, 2.0)
        right = ip.Interval(1.0 + 1e-9, 2.0 - 1e-9)

        self.assertFalse(ip.kaucher_inclusion(left, right))
        self.assertTrue(ip.kaucher_inclusion(left, right, tolerance=1e-8))


if __name__ == '__main__':
    unittest.main()
