"""Characterization tests for the Kaucher kernel contracts.

The tests pin down the algebraic semantics of ``KR`` at the Cython level:
proper endpoints for classical intervals, multiplicative/additive inverses,
point membership through the proper projection, and duality of powers.
"""

import unittest

import intvalpy as ip


class ClassicalIntervalConstruction(unittest.TestCase):
    def test_classical_arithmetic_rejects_reversed_endpoints(self):
        with self.assertRaisesRegex(ValueError, 'ordered endpoints'):
            ip.ClassicalArithmetic(3, 2)

    def test_improper_interval_still_constructible(self):
        interval = ip.Interval(3, 2, sortQ=False)

        self.assertIsInstance(interval, ip.KaucherArithmetic)
        self.assertTrue(interval.is_improper)

    def test_nai_and_empty_remain_constructible_as_classical(self):
        nai = ip.ClassicalArithmetic(float('nan'), float('nan'))
        empty = ip.ClassicalArithmetic(float('inf'), float('-inf'))

        self.assertTrue(nai.is_nai)
        self.assertTrue(empty.is_empty)


class InverseAndOpposite(unittest.TestCase):
    BASES = (
        (2, 3),
        (3, 2),
        (-3, -2),
        (-2, -3),
    )

    def test_inverse_is_multiplicative_inverse_in_kaucher_arithmetic(self):
        for lower, upper in self.BASES:
            with self.subTest(lower=lower, upper=upper):
                interval = ip.Interval(lower, upper, sortQ=False)
                inverse = interval.inv

                self.assertAlmostEqual((interval * inverse).a, 1.0, places=12)
                self.assertAlmostEqual((interval * inverse).b, 1.0, places=12)
                self.assertIsInstance(inverse, type(interval.dual))

    def test_inverse_rejects_zero_in_projection(self):
        for lower, upper in ((-1, 2), (2, -1)):
            with self.subTest(lower=lower, upper=upper):
                interval = ip.Interval(lower, upper, sortQ=False)
                with self.assertRaisesRegex(ValueError, 'zero belongs to pro'):
                    _ = interval.inv

    def test_inverse_rounds_proper_base_outwards(self):
        inverse = ip.Interval(1, 3).inv

        # The exact reciprocal lower bound is 1/3; rounding it upwards would
        # make the improper inverse narrower instead of enclosing it.
        self.assertLessEqual(inverse.b, 1 / 3)

    def test_opposite_flips_kind_and_is_involutive(self):
        for lower, upper in self.BASES:
            with self.subTest(lower=lower, upper=upper):
                interval = ip.Interval(lower, upper, sortQ=False)
                opposite = interval.opp

                self.assertIsInstance(opposite, type(interval.dual))
                self.assertEqual(opposite.opp, interval)
                self.assertAlmostEqual((interval + opposite).a, 0.0, places=12)
                self.assertAlmostEqual((interval + opposite).b, 0.0, places=12)

    def test_inverse_and_opposite_preserve_special_states(self):
        for interval in (
            ip.ClassicalArithmetic(float('nan'), float('nan')),
            ip.ClassicalArithmetic(float('inf'), float('-inf')),
        ):
            with self.subTest(interval=interval):
                self.assertEqual(interval.inv, interval)
                self.assertEqual(interval.opp, interval)


class KaucherMembership(unittest.TestCase):
    def test_point_membership_of_improper_uses_projection(self):
        improper = ip.Interval(3, 1, sortQ=False)

        self.assertIn(2, improper)
        self.assertIn(3, improper)
        self.assertNotIn(0, improper)
        self.assertIn(0, ip.Interval(2, -1, sortQ=False))

    def test_empty_and_nai_contain_no_points(self):
        empty = ip.ClassicalArithmetic(float('inf'), float('-inf'))
        nai = ip.ClassicalArithmetic(float('nan'), float('nan'))

        self.assertNotIn(0, empty)
        self.assertNotIn(0, nai)

    def test_interval_inclusion_follows_kaucher_order(self):
        container = ip.Interval(0, 3)
        improper_container = ip.Interval(3, 1, sortQ=False)

        self.assertIn(ip.Interval(1, 2), container)
        self.assertNotIn(ip.Interval(1, 2), improper_container)
        self.assertIn(ip.Interval(4, 0, sortQ=False), improper_container)
        self.assertIn(ip.ClassicalArithmetic(float('inf'), float('-inf')), container)
        self.assertNotIn(container, ip.ClassicalArithmetic(float('inf'), float('-inf')))


class KaucherPowers(unittest.TestCase):
    BASES = (
        (2, 3),
        (3, 2),
        (-3, -2),
        (-2, -3),
        (2, -2),
    )

    def assert_powers_equal(self, first, second):
        self.assertAlmostEqual(first.a, second.a, places=12)
        self.assertAlmostEqual(first.b, second.b, places=12)

    def test_even_integer_powers_obey_dual_symmetry(self):
        for lower, upper in self.BASES:
            for exponent in (2, 4):
                with self.subTest(lower=lower, upper=upper, exponent=exponent):
                    interval = ip.Interval(lower, upper, sortQ=False)
                    powered = interval ** exponent

                    self.assert_powers_equal(interval.dual ** exponent, powered.dual)

    def test_odd_integer_powers_obey_dual_symmetry(self):
        for lower, upper in self.BASES:
            with self.subTest(lower=lower, upper=upper):
                interval = ip.Interval(lower, upper, sortQ=False)
                powered = interval ** 3

                self.assert_powers_equal(interval.dual ** 3, powered.dual)

    def test_even_power_of_projection_containing_zero_starts_at_zero(self):
        interval = ip.Interval(2, -2, sortQ=False)
        powered = interval ** 2

        self.assertIsInstance(powered, ip.KaucherArithmetic)
        self.assert_powers_equal(powered, ip.KaucherArithmetic(4, 0))

    def test_non_integer_power_of_negative_base_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'natural number|integer'):
            _ = ip.Interval(-2, -1, sortQ=False) ** 0.5

    def test_powers_preserve_special_states(self):
        for interval in (
            ip.ClassicalArithmetic(float('nan'), float('nan')),
            ip.KaucherArithmetic(float('inf'), float('-inf')),
        ):
            with self.subTest(interval=interval):
                powered = interval ** 2
                self.assertEqual(powered.is_nai, interval.is_nai)
                self.assertEqual(powered.is_empty, interval.is_empty)


if __name__ == '__main__':
    unittest.main()
