"""Property tests for the outward-rounded interval logarithm.

ITF1788 fixes many concrete cases; these tests check the two properties that
make those cases trustworthy: enclosure of the exact value and inclusion
monotonicity.
"""

import math
import random
import unittest

import mpmath

import intvalpy as ip


class LogOutwardRoundingTests(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(20261125)

    def _exact_log(self, value):
        with mpmath.workdps(350):
            return mpmath.log(mpmath.mpf(value))

    def test_point_log_encloses_exact_value(self):
        values = [
            5e-324, 1e-300, 0.1, 1.0, math.e, 10.0, 1e300,
            float.fromhex("0x1.FFFFFFFFFFFFFp1023"),
        ]
        values.extend(math.exp(self.rng.uniform(-700, 700)) for _ in range(200))

        for value in values:
            result = ip.log(ip.Interval(value, value))
            exact = self._exact_log(value)

            with self.subTest(value=value):
                self.assertLessEqual(mpmath.mpf(result.a), exact)
                self.assertGreaterEqual(mpmath.mpf(result.b), exact)

    def test_point_log_is_at_most_two_ulp_wide(self):
        values = [5e-324, 1e-300, 0.1, 1.0, math.e, 10.0, 1e300]

        for value in values:
            result = ip.log(ip.Interval(value, value))
            exact = self._exact_log(value)
            width = result.b - result.a

            with self.subTest(value=value):
                self.assertLessEqual(width, 2 * math.ulp(float(exact)))

    def test_log_is_inclusion_monotone(self):
        for _ in range(100):
            lower = math.exp(self.rng.uniform(-20, 20))
            upper = lower * (1.0 + self.rng.random())
            inner = ip.log(ip.Interval(lower, upper))
            outer = ip.log(ip.Interval(lower / 2.0, upper * 2.0))

            with self.subTest(lower=lower, upper=upper):
                self.assertLessEqual(mpmath.mpf(outer.a), mpmath.mpf(inner.a))
                self.assertLessEqual(mpmath.mpf(inner.b), mpmath.mpf(outer.b))


if __name__ == "__main__":
    unittest.main()
