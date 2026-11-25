"""Tests for IEEE 1788 decorations, exception flags and non-interval states."""

import threading
import unittest

import intvalpy as ip


class DecorationBasics(unittest.TestCase):
    def test_decoration_order_matches_ieee_1788(self):
        self.assertLess(ip.Decoration.ILL, ip.Decoration.TRV)
        self.assertLess(ip.Decoration.TRV, ip.Decoration.DEF)
        self.assertLess(ip.Decoration.DEF, ip.Decoration.DAC)
        self.assertLess(ip.Decoration.DAC, ip.Decoration.COM)

    def test_bare_decoration_from_bounds(self):
        self.assertEqual(ip.bare_decoration(ip.Interval(1, 2)), ip.Decoration.COM)
        self.assertEqual(ip.bare_decoration(ip.Interval(1, float('inf'))), ip.Decoration.DAC)
        self.assertEqual(
            ip.bare_decoration(ip.Interval(float('inf'), float('-inf'), sortQ=False)),
            ip.Decoration.TRV,
        )
        self.assertEqual(ip.bare_decoration(ip.log(ip.Interval(-1, 0))), ip.Decoration.ILL)
        self.assertEqual(ip.bare_decoration(ip.Interval(3, 2, sortQ=False)), ip.Decoration.TRV)

    def test_array_decoration_is_weakest_component(self):
        values = ip.asinterval([
            ip.Interval(1, 2),
            ip.Interval(1, float('inf')),
        ])

        self.assertEqual(values.decoration, ip.Decoration.DAC)

    def test_decorated_interval_delegates_interval_state(self):
        value = ip.decorate(ip.Interval(1, 2), ip.Decoration.DAC)

        self.assertEqual(value.a, 1)
        self.assertEqual(value.b, 2)
        self.assertEqual(value.inf, 1)
        self.assertEqual(value.sup, 2)
        self.assertTrue(value.is_proper)
        self.assertFalse(value.is_improper)
        self.assertFalse(value.is_empty)
        self.assertFalse(value.is_nai)
        self.assertEqual(value.decoration, ip.Decoration.DAC)
        self.assertIn('DAC', repr(value))

    def test_decorated_intervals_compare_interval_and_decoration(self):
        first = ip.decorate(ip.Interval(1, 2))
        second = ip.decorate(ip.Interval(1, 2), ip.Decoration.DAC)

        self.assertEqual(first, ip.decorate(ip.Interval(1, 2)))
        self.assertNotEqual(first, second)
        self.assertNotEqual(first, 1)


class DecorationPropagation(unittest.TestCase):
    def test_min_rule_applies_to_addition(self):
        weaker = ip.decorate(ip.Interval(1, 2), ip.Decoration.DAC)
        stronger = ip.decorate(ip.Interval(3, 4))

        self.assertEqual((weaker + stronger).decoration, ip.Decoration.DAC)

    def test_min_rule_applies_to_reverse_operations(self):
        weaker = ip.decorate(ip.Interval(1, 2), ip.Decoration.DAC)

        self.assertEqual((3 * weaker).decoration, ip.Decoration.DAC)
        self.assertEqual((3 - weaker).decoration, ip.Decoration.DAC)

    def test_unbounded_result_is_demoted_to_dac(self):
        result = ip.decorate(ip.Interval(1, 2)) + ip.decorate(ip.Interval(3, float('inf')))

        self.assertEqual(result.decoration, ip.Decoration.DAC)

    def test_even_integer_power_keeps_common_decoration(self):
        result = ip.decorate(ip.Interval(2, 3)) ** 2

        self.assertEqual(result.interval, ip.Interval(4, 9))
        self.assertEqual(result.decoration, ip.Decoration.COM)

    def test_sin_and_cos_preserve_common_decoration(self):
        value = ip.decorate(ip.Interval(0.1, 0.2))

        self.assertEqual(value.sin().decoration, ip.Decoration.COM)
        self.assertEqual(value.cos().decoration, ip.Decoration.COM)

    def test_sqrt_on_partially_negative_domain_is_trivial(self):
        result = ip.decorate(ip.Interval(-1, 2)).sqrt()

        self.assertEqual(result.decoration, ip.Decoration.TRV)
        self.assertGreaterEqual(result.a, 0.0)


class NonIntervalStates(unittest.TestCase):
    def test_nai_propagates_as_ill_and_raises_invalid(self):
        nai = ip.decorate(ip.log(ip.Interval(-1, 0)))
        finite = ip.decorate(ip.Interval(1, 2))

        with ip.exception_flags() as scope:
            result = nai + finite

        self.assertTrue(result.is_nai)
        self.assertEqual(result.decoration, ip.Decoration.ILL)
        self.assertTrue(scope.flags.invalid)

    def test_empty_is_absorbing_without_invalid_flag(self):
        empty = ip.decorate(ip.Interval(float('inf'), float('-inf'), sortQ=False))
        finite = ip.decorate(ip.Interval(1, 2))

        with ip.exception_flags() as scope:
            result = empty * finite

        self.assertTrue(result.is_empty)
        self.assertEqual(result.decoration, ip.Decoration.TRV)
        self.assertFalse(scope.flags.invalid)

    def test_log_outside_domain_is_ill(self):
        with ip.exception_flags() as scope:
            result = ip.decorate(ip.Interval(-2, -1)).log()

        self.assertTrue(result.is_nai)
        self.assertEqual(result.decoration, ip.Decoration.ILL)
        self.assertTrue(scope.flags.invalid)

    def test_negative_exponent_with_zero_base_is_ill(self):
        with ip.exception_flags() as scope:
            result = ip.decorate(ip.Interval(-1, 2)) ** -1

        self.assertTrue(result.is_nai)
        self.assertEqual(result.decoration, ip.Decoration.ILL)
        self.assertTrue(scope.flags.invalid)


class ExceptionFlags(unittest.TestCase):
    def test_division_by_zero_raises_flag(self):
        numerator = ip.decorate(ip.Interval(1, 2))
        zero = ip.decorate(ip.Interval(0, 0))

        with ip.exception_flags() as scope:
            numerator / zero

        self.assertTrue(scope.flags.division_by_zero)

    def test_exp_overflow_raises_flag_and_dac(self):
        with ip.exception_flags() as scope:
            result = ip.decorate(ip.Interval(1000, 1000)).exp()

        self.assertTrue(scope.flags.overflow)
        self.assertEqual(result.decoration, ip.Decoration.DAC)

    def test_exp_underflow_raises_flag(self):
        with ip.exception_flags() as scope:
            result = ip.decorate(ip.Interval(-1000, -1000)).exp()

        self.assertTrue(scope.flags.underflow)
        self.assertFalse(scope.flags.overflow)
        self.assertEqual(result.a, 0.0)

    def test_flags_are_scoped_and_clearable(self):
        with ip.exception_flags() as scope:
            ip.decorate(ip.Interval(1, 2)) / ip.decorate(ip.Interval(0, 0))
            self.assertTrue(scope.flags.division_by_zero)

        self.assertFalse(any(ip.current_exception_flags()))

        ip.raise_interval_exception('invalid')
        self.assertTrue(ip.current_exception_flags().invalid)
        ip.clear_exception_flags()
        self.assertFalse(any(ip.current_exception_flags()))

    def test_unknown_exception_flag_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown interval exception flag'):
            ip.raise_interval_exception('inexact')

    def test_flags_are_thread_local(self):
        seen = {}

        def worker():
            with ip.exception_flags() as scope:
                ip.raise_interval_exception('overflow')
                seen['worker'] = scope.flags
            seen['after'] = ip.current_exception_flags()

        thread = threading.Thread(target=worker)
        thread.start()
        thread.join()

        self.assertTrue(seen['worker'].overflow)
        self.assertFalse(any(seen['after']))
        self.assertFalse(any(ip.current_exception_flags()))


if __name__ == '__main__':
    unittest.main()
