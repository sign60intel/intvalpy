"""Tests for explicit interval kinds and the inclusion monotonicity contract."""

import unittest

import intvalpy as ip


class IntervalKinds(unittest.TestCase):
    def test_proper_interval(self):
        interval = ip.Interval(1, 2)
        self.assertTrue(interval.is_proper)
        self.assertTrue(ip.is_proper(interval))
        self.assertFalse(interval.is_improper)
        self.assertFalse(ip.is_improper(interval))

    def test_improper_interval(self):
        interval = ip.Interval(2, 1, sortQ=False)
        self.assertIsInstance(interval, ip.KaucherArithmetic)
        self.assertTrue(interval.is_improper)
        self.assertTrue(ip.is_improper(interval))
        self.assertFalse(interval.is_proper)
        self.assertFalse(ip.is_proper(interval))

    def test_nai_and_empty_are_distinct(self):
        nai = ip.log(ip.Interval(-1, 0))
        empty = ip.Interval(float('inf'), float('-inf'), sortQ=False)

        self.assertTrue(ip.is_nai(nai))
        self.assertFalse(ip.is_empty(nai))
        self.assertTrue(ip.is_empty(empty))
        self.assertFalse(ip.is_nai(empty))

        for interval in (nai, empty):
            self.assertFalse(ip.is_proper(interval))
            self.assertFalse(ip.is_improper(interval))

    def test_array_predicates_reduce_all_components(self):
        proper = ip.Interval([1, 2], [2, 3])
        mixed = ip.asinterval([
            ip.Interval(1, 2),
            ip.Interval(2, 1, sortQ=False),
        ])
        improper = ip.asinterval([
            ip.Interval(2, 1, sortQ=False),
            ip.Interval(3, 2, sortQ=False),
        ])

        self.assertTrue(proper.is_proper)
        self.assertFalse(proper.is_improper)
        self.assertFalse(mixed.is_proper)
        self.assertFalse(mixed.is_improper)
        self.assertTrue(improper.is_improper)
        self.assertFalse(improper.is_proper)

    def test_predicates_reject_plain_numbers(self):
        for predicate in (ip.is_proper, ip.is_improper, ip.is_nai, ip.is_empty):
            with self.subTest(predicate=predicate.__name__):
                with self.assertRaises(TypeError):
                    predicate(1)


class InclusionMonotonicityContract(unittest.TestCase):
    POSITIVE_PAIRS = (
        (ip.Interval(1, 2), ip.Interval(0, 3)),
        (ip.Interval(2, 4), ip.Interval(1, 5)),
    )

    def test_exponential_preserves_inclusion(self):
        self.assertTrue(ip.check_inclusion_monotonicity(ip.exp, self.POSITIVE_PAIRS))

    def test_logarithm_preserves_inclusion(self):
        self.assertTrue(ip.check_inclusion_monotonicity(ip.log, self.POSITIVE_PAIRS))

    def test_translation_preserves_inclusion(self):
        shifted = lambda x: x + 1
        self.assertTrue(ip.check_inclusion_monotonicity(shifted, self.POSITIVE_PAIRS))

    def test_violation_raises_typed_error(self):
        collapse = lambda x: ip.Interval(x.a, x.a)
        with self.assertRaises(ip.InclusionMonotonicityError):
            ip.check_inclusion_monotonicity(collapse, self.POSITIVE_PAIRS)

    def test_non_nested_pair_is_rejected(self):
        pairs = ((ip.Interval(2, 3), ip.Interval(0, 1)),)
        with self.assertRaises(ValueError):
            ip.check_inclusion_monotonicity(ip.exp, pairs)

    def test_non_interval_result_is_rejected(self):
        with self.assertRaises(TypeError):
            ip.check_inclusion_monotonicity(lambda x: 1.0, self.POSITIVE_PAIRS)

    def test_empty_pair_sequence_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.check_inclusion_monotonicity(ip.exp, [])


if __name__ == "__main__":
    unittest.main()
