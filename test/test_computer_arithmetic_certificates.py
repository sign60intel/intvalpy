"""Tests for the computer-arithmetic certificates of §1.13."""

import unittest
from fractions import Fraction

import intvalpy as ip


class DirectedRoundingCertificateTests(unittest.TestCase):
    def test_point_addition_encloses_exact_rational_sum(self):
        result = ip.directed_rounding_certificate(1.1, 2.2, '+')
        self.assertEqual(result.exact_value, Fraction(1.1) + Fraction(2.2))
        self.assertTrue(result.is_enclosing)

    def test_point_multiplication_encloses_exact_rational_product(self):
        result = ip.directed_rounding_certificate(1.1, 2.2, '*')
        self.assertTrue(result.is_enclosing)
        self.assertLessEqual(result.lower_bound, float(result.exact_value))
        self.assertGreaterEqual(result.upper_bound, float(result.exact_value))

    def test_point_division_encloses_exact_rational_quotient(self):
        result = ip.directed_rounding_certificate(1.0, 3.0, '/')
        self.assertTrue(result.is_enclosing)
        self.assertEqual(result.exact_value, Fraction(1, 3))

    def test_exact_division_by_zero_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'division by zero'):
            ip.directed_rounding_certificate(1.0, 0.0, '/')

    def test_outward_certificate_checks_all_pairs(self):
        self.assertTrue(
            ip.outward_rounding_certificate(((1.1, 2.2), (3.3, 4.4)), '*')
        )
        with self.assertRaisesRegex(ValueError, 'at least one'):
            ip.outward_rounding_certificate((), '*')


class DecorationAndStateExceptionTests(unittest.TestCase):
    def test_decoration_min_rule_holds_for_addition(self):
        left = ip.decorate(ip.Interval(1, 2), ip.Decoration.DAC)
        right = ip.decorate(ip.Interval(3, 4), ip.Decoration.DEF)
        result = ip.decoration_min_rule_certificate(left, right, '+')
        self.assertTrue(result.min_rule_holds)
        self.assertEqual(result.result_decoration, ip.Decoration.DEF)

    def test_decoration_min_rule_holds_for_division(self):
        left = ip.decorate(ip.Interval(1, 2), ip.Decoration.TRV)
        right = ip.decorate(ip.Interval(3, 4), ip.Decoration.COM)
        result = ip.decoration_min_rule_certificate(left, right, '/')
        self.assertTrue(result.min_rule_holds)

    def test_decoration_certificate_rejects_unknown_operation(self):
        with self.assertRaisesRegex(ValueError, 'unsupported decoration'):
            ip.decoration_min_rule_certificate(
                ip.Interval(1, 2), ip.Interval(3, 4), '**'
            )

    def test_empty_and_nai_are_distinct_states(self):
        result = ip.non_interval_state_certificate()
        self.assertTrue(result.empty_is_empty)
        self.assertTrue(result.nai_is_nai)
        self.assertTrue(result.states_are_distinct)
        self.assertTrue(result.is_certified)


class RoundingContextTests(unittest.TestCase):
    def test_nested_rounding_contexts_are_restored(self):
        result = ip.rounding_context_restoration_certificate()
        self.assertTrue(result.is_restored)
        self.assertEqual(result.inner_mode, ip.ROUND_DOWNWARD)
        self.assertEqual(result.final_mode, result.initial_mode)


if __name__ == '__main__':
    unittest.main()
