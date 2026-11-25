"""Characterization tests for P0 correctness defects from PACKAGE_ANALYSIS.md."""

import unittest

import numpy as np

import intvalpy as ip
from intvalpy.kernel.real_intervals import ArrayInterval


class IntervalObjectDefects(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
