"""Characterization tests for interval objects and inclusion predicates."""

import unittest

import numpy as np

import intvalpy as ip
from intvalpy.kernel.real_intervals import ArrayInterval


class IntervalObjectBehavior(unittest.TestCase):
    def test_contains_rejects_unsupported_type(self):
        interval = ip.Interval(1, 2)
        with self.assertRaises(TypeError):
            "not a number" in interval

    def test_contains_accepts_number(self):
        interval = ip.Interval(1, 2)
        self.assertIn(1.5, interval)
        self.assertNotIn(3, interval)

    def test_contains_accepts_interval(self):
        interval = ip.Interval(1, 3)
        self.assertIn(ip.Interval(1.5, 2), interval)
        self.assertNotIn(ip.Interval(0, 4), interval)

    def test_array_interval_uses_lt_not_typo(self):
        array = ip.Interval([1, 2], [2, 3])
        self.assertFalse(hasattr(array, "__it__"))
        self.assertTrue((array < 5).all())

    def test_reversed_array_interval(self):
        array = ip.Interval([1, 2, 3], [2, 3, 4])
        self.assertIsInstance(array, ArrayInterval)
        reversed_items = list(reversed(array))
        self.assertEqual(len(reversed_items), 3)
        self.assertEqual(reversed_items[0], array[2])
        self.assertEqual(reversed_items[1], array[1])
        self.assertEqual(reversed_items[2], array[0])

    def test_to_float_single_interval(self):
        interval = ip.Interval(1, 2)
        converted = interval.to_float()
        self.assertIs(type(converted), type(interval))
        self.assertEqual(converted.a, 1.0)
        self.assertEqual(converted.b, 2.0)
        self.assertIsInstance(converted.a, float)
        self.assertIsInstance(converted.b, float)

    def test_to_float_array_interval(self):
        array = ip.Interval([1, 2], [2, 3])
        converted = array.to_float()
        self.assertIsInstance(converted, ArrayInterval)
        self.assertEqual(converted.shape, array.shape)
        self.assertEqual(converted.a.tolist(), [1.0, 2.0])
        self.assertEqual(converted.b.tolist(), [2.0, 3.0])


class SetRelationPredicates(unittest.TestCase):
    def test_subset_predicates_use_supported_numpy_bool(self):
        inner = ip.Interval([1, 2], [2, 3])
        outer = ip.Interval([0, 1], [3, 4])

        self.assertTrue(ip.subset(inner, outer))
        self.assertTrue(ip.superset(outer, inner))
        self.assertFalse(ip.proper_subset(outer, inner))
        self.assertTrue(ip.proper_subset(inner, outer))

    def test_contain_predicates_return_elementwise_boolean_array(self):
        outer = ip.Interval([0, 0], [4, 4])
        inner = ip.Interval([1, 2], [2, 3])

        contained = ip.contain(inner, outer)
        self.assertIsInstance(contained, np.ndarray)
        self.assertEqual(contained.dtype, np.bool_)
        self.assertTrue(contained.all())

        supercontained = ip.supercontain(outer, inner)
        self.assertIsInstance(supercontained, np.ndarray)
        self.assertEqual(supercontained.dtype, np.bool_)
        self.assertTrue(supercontained.all())


if __name__ == "__main__":
    unittest.main()
