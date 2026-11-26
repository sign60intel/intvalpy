"""Generative property tests for interval inclusion monotonicity.

The generator is deterministic: every property sees a large, seeded sample of
nested boxes instead of a handful of hand-written pairs.  Edge cases (degenerate
and touching boxes) are prepended explicitly so the sample covers both the
generic and the boundary behaviour.
"""

import random
import unittest

import intvalpy as ip


SAMPLE_COUNT = 400
ARRAY_SAMPLE_COUNT = 200
SEED = 20261126

SCALAR_EDGE_PAIRS = (
    (ip.Interval(1.0, 1.0), ip.Interval(1.0, 1.0)),
    (ip.Interval(1.0, 2.0), ip.Interval(1.0, 2.0)),
    (ip.Interval(2.0, 3.0), ip.Interval(1.0, 3.0)),
    (ip.Interval(-1.0, 1.0), ip.Interval(-2.0, 2.0)),
)

POSITIVE_EDGE_PAIRS = (
    (ip.Interval(1.0, 1.0), ip.Interval(1.0, 2.0)),
    (ip.Interval(1.0, 2.0), ip.Interval(0.5, 3.0)),
    (ip.Interval(2.0, 4.0), ip.Interval(1.0, 5.0)),
)


def nested_scalar_pair(rng, domain='any'):
    """Return a randomly generated ``(inner, outer)`` pair of proper intervals."""
    if domain == 'positive':
        outer_low = rng.uniform(0.05, 5.0)
        outer_high = outer_low + rng.uniform(0.0, 5.0)
    elif domain == 'negative':
        outer_high = -rng.uniform(0.05, 5.0)
        outer_low = outer_high - rng.uniform(0.0, 5.0)
    else:
        outer_low = rng.uniform(-5.0, 5.0)
        outer_high = outer_low + rng.uniform(0.0, 6.0)

    width = outer_high - outer_low
    inner_low = outer_low + rng.uniform(0.0, width / 2)
    inner_high = outer_high - rng.uniform(0.0, width / 2)
    if inner_low > inner_high:
        inner_low = inner_high = (outer_low + outer_high) / 2
    return ip.Interval(inner_low, inner_high), ip.Interval(outer_low, outer_high)


def nested_array_pair(rng, dimension=3):
    """Return a nested pair of interval vectors of the requested dimension."""
    outer_lows = [rng.uniform(-3.0, 3.0) for _ in range(dimension)]
    outer_highs = [low + rng.uniform(0.0, 4.0) for low in outer_lows]
    inner_lows = [
        low + rng.uniform(0.0, (high - low) / 2)
        for low, high in zip(outer_lows, outer_highs)
    ]
    inner_highs = [
        high - rng.uniform(0.0, (high - low) / 2)
        for low, high in zip(outer_lows, outer_highs)
    ]
    return ip.Interval(inner_lows, inner_highs), ip.Interval(outer_lows, outer_highs)


def assert_extension_monotone(test_case, extension, pairs):
    """Check the property and report the generated witness on failure."""
    try:
        test_case.assertTrue(ip.check_inclusion_monotonicity(extension, pairs))
    except ip.InclusionMonotonicityError as error:
        test_case.fail(f'inclusion monotonicity violated: {error}')


def assert_binary_monotone(test_case, operation, left_pairs, right_pairs):
    """Check ``op`` preserves inclusion in both arguments simultaneously."""
    for (inner_left, outer_left), (inner_right, outer_right) in zip(
        left_pairs, right_pairs
    ):
        inner_result = operation(inner_left, inner_right)
        outer_result = operation(outer_left, outer_right)
        if not ip.subset(inner_result, outer_result):
            test_case.fail(
                'binary inclusion violated for '
                f'({inner_left!r}, {inner_right!r}) ⊆ '
                f'({outer_left!r}, {outer_right!r}): '
                f'{inner_result!r} ⊄ {outer_result!r}'
            )


class GeneratedUnaryProperties(unittest.TestCase):
    def setUp(self):
        rng = random.Random(SEED)
        self.any_pairs = list(SCALAR_EDGE_PAIRS) + [
            nested_scalar_pair(rng) for _ in range(SAMPLE_COUNT)
        ]
        self.positive_pairs = list(POSITIVE_EDGE_PAIRS) + [
            nested_scalar_pair(rng, 'positive') for _ in range(SAMPLE_COUNT)
        ]

    def test_generator_produces_only_nested_pairs(self):
        for inner, outer in self.any_pairs + self.positive_pairs:
            self.assertTrue(ip.subset(inner, outer), (inner, outer))

    def test_exp_preserves_generated_inclusion(self):
        assert_extension_monotone(self, ip.exp, self.any_pairs)

    def test_log_preserves_generated_positive_inclusion(self):
        assert_extension_monotone(self, ip.log, self.positive_pairs)

    def test_sqrt_preserves_generated_positive_inclusion(self):
        assert_extension_monotone(self, ip.sqrt, self.positive_pairs)

    def test_sin_preserves_generated_inclusion(self):
        assert_extension_monotone(self, ip.sin, self.any_pairs)

    def test_cos_preserves_generated_inclusion(self):
        assert_extension_monotone(self, ip.cos, self.any_pairs)

    def test_positive_affine_map_preserves_generated_inclusion(self):
        assert_extension_monotone(self, lambda x: 2 * x + 1, self.any_pairs)

    def test_negative_affine_map_preserves_generated_inclusion(self):
        assert_extension_monotone(self, lambda x: -3 * x + 1, self.any_pairs)

    def test_collapsing_extension_is_rejected_on_generated_pairs(self):
        moved = next(
            pair for pair in self.any_pairs if pair[0].a > pair[1].a
        )
        with self.assertRaises(ip.InclusionMonotonicityError):
            ip.check_inclusion_monotonicity(
                lambda x: ip.Interval(x.a, x.a), (moved,)
            )


class GeneratedArrayProperties(unittest.TestCase):
    def setUp(self):
        rng = random.Random(SEED + 1)
        self.pairs = [
            nested_array_pair(rng) for _ in range(ARRAY_SAMPLE_COUNT)
        ]

    def test_generator_produces_only_nested_vectors(self):
        for inner, outer in self.pairs:
            self.assertTrue(ip.subset(inner, outer), (inner, outer))

    def test_elementwise_exp_preserves_generated_inclusion(self):
        assert_extension_monotone(self, ip.exp, self.pairs)

    def test_translation_preserves_generated_inclusion(self):
        assert_extension_monotone(self, lambda x: x + 2, self.pairs)

    def test_reflection_preserves_generated_inclusion(self):
        assert_extension_monotone(self, lambda x: -x, self.pairs)


class GeneratedBinaryProperties(unittest.TestCase):
    def setUp(self):
        rng = random.Random(SEED + 2)
        self.left_pairs = [
            nested_scalar_pair(rng) for _ in range(SAMPLE_COUNT)
        ]
        self.right_pairs = [
            nested_scalar_pair(rng) for _ in range(SAMPLE_COUNT)
        ]
        self.positive_divisors = [
            nested_scalar_pair(rng, 'positive') for _ in range(SAMPLE_COUNT)
        ]
        self.negative_divisors = [
            nested_scalar_pair(rng, 'negative') for _ in range(SAMPLE_COUNT)
        ]

    def test_addition_preserves_generated_inclusion(self):
        assert_binary_monotone(
            self, lambda left, right: left + right, self.left_pairs, self.right_pairs
        )

    def test_subtraction_preserves_generated_inclusion(self):
        assert_binary_monotone(
            self, lambda left, right: left - right, self.left_pairs, self.right_pairs
        )

    def test_multiplication_preserves_generated_inclusion(self):
        assert_binary_monotone(
            self, lambda left, right: left * right, self.left_pairs, self.right_pairs
        )

    def test_division_by_positive_interval_preserves_generated_inclusion(self):
        assert_binary_monotone(
            self, lambda left, right: left / right,
            self.left_pairs, self.positive_divisors,
        )

    def test_division_by_negative_interval_preserves_generated_inclusion(self):
        assert_binary_monotone(
            self, lambda left, right: left / right,
            self.left_pairs, self.negative_divisors,
        )


class GeneratedExpressionProperties(unittest.TestCase):
    def setUp(self):
        rng = random.Random(SEED + 3)
        variable, = ip.interval_variables('variable')
        self.expression = variable.exp() + variable
        self.pairs = [
            nested_scalar_pair(rng, 'positive') for _ in range(ARRAY_SAMPLE_COUNT)
        ]

    def test_baumann_centers_stay_inside_generated_boxes(self):
        for _, outer in self.pairs:
            lower, upper = ip.baumann_centers(self.expression, (outer,))
            for point in lower + upper:
                self.assertGreaterEqual(point, outer.a)
                self.assertLessEqual(point, outer.b)

    def test_natural_form_preserves_generated_inclusion(self):
        assert_extension_monotone(
            self,
            lambda box: ip.natural_form(self.expression, (box,)),
            self.pairs,
        )

    def test_bicentric_form_preserves_generated_inclusion(self):
        assert_extension_monotone(
            self,
            lambda box: ip.bicentric_form(self.expression, (box,)),
            self.pairs,
        )

    def test_slope_bicentric_form_preserves_generated_inclusion(self):
        assert_extension_monotone(
            self,
            lambda box: ip.bicentric_form(self.expression, (box,), use_slopes=True),
            self.pairs,
        )


if __name__ == '__main__':
    unittest.main()
