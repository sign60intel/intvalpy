"""Tests for Shary §2.3 interval vector and matrix norm certificates."""

import unittest

import numpy as np

import intvalpy as ip


class TestIntervalVectorNorms(unittest.TestCase):

    def setUp(self):
        self.vector = ip.Interval([[[-2, 3]], [[1, 4]], [[0, 2]]])

    def test_one_norm_sums_interval_moduli(self):
        self.assertAlmostEqual(ip.interval_vector_norm(self.vector, order=1), 9.0)

    def test_euclidean_norm_uses_moduli(self):
        expected = np.sqrt(3.0 ** 2 + 4.0 ** 2 + 2.0 ** 2)
        self.assertAlmostEqual(ip.interval_vector_norm(self.vector, order=2), expected)

    def test_chebyshev_norm_is_maximum_modulus(self):
        self.assertAlmostEqual(ip.interval_vector_norm(self.vector), 4.0)

    def test_weighted_chebyshev_norm_divides_by_positive_weights(self):
        weights = [1.0, 2.0, 4.0]
        self.assertAlmostEqual(
            ip.interval_vector_norm(self.vector, weights=weights), 3.0
        )

    def test_improper_interval_norm_uses_projection_modulus(self):
        improper = ip.Interval(3, 2, sortQ=False)
        self.assertAlmostEqual(ip.interval_vector_norm(improper), 3.0)

    def test_general_p_norm_order_is_supported(self):
        self.assertAlmostEqual(
            ip.interval_vector_norm(self.vector, order=3),
            float(np.linalg.norm([3.0, 4.0, 2.0], ord=3)),
        )

    def test_zero_order_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.interval_vector_norm(self.vector, order=0)

    def test_weights_require_infinity_norm(self):
        with self.assertRaises(ValueError):
            ip.interval_vector_norm(self.vector, order=1, weights=[1.0, 1.0, 1.0])

    def test_nonpositive_weights_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.interval_vector_norm(self.vector, weights=[1.0, 0.0, 1.0])


class TestIntervalMatrixNorms(unittest.TestCase):

    def setUp(self):
        self.matrix = ip.Interval([[[2, 4], [-2, 1]], [[-1, 2], [2, 4]]])

    def test_one_norm_is_maximum_column_sum(self):
        self.assertAlmostEqual(ip.interval_matrix_norm(self.matrix, order=1), 6.0)

    def test_infinity_norm_is_maximum_row_sum(self):
        self.assertAlmostEqual(ip.interval_matrix_norm(self.matrix), 6.0)

    def test_two_norm_is_largest_singular_value(self):
        moduli = np.array([[4.0, 2.0], [2.0, 4.0]])
        expected = float(np.linalg.svd(moduli, compute_uv=False)[0])
        self.assertAlmostEqual(ip.interval_matrix_norm(self.matrix, order=2), expected)

    def test_scalar_input_is_not_a_matrix(self):
        with self.assertRaises(ValueError):
            ip.interval_matrix_norm(ip.Interval(1, 2))


class TestIntervalNormAxiomCertificates(unittest.TestCase):

    def setUp(self):
        self.small = ip.Interval([[[-2, 3]], [[1, 4]], [[0, 2]]])
        self.large = ip.Interval([[[-4, 5]], [[-3, 6]], [[-2, 4]]])
        self.other = ip.Interval([[[0, 1]], [[1, 2]], [[2, 3]]])

    def test_vector_norm_axioms_certified_on_grid(self):
        result = ip.interval_vector_norm_certificate(
            [self.small, self.other], [[self.small, self.large]]
        )
        self.assertTrue(result.is_certified)
        self.assertTrue(result.inclusion_monotone)
        self.assertEqual(result.sampled_pairs, 3)

    def test_weighted_norm_axioms_certified_on_grid(self):
        result = ip.interval_vector_norm_certificate(
            [self.small, self.other],
            [[self.small, self.large]],
            weights=[1.0, 2.0, 4.0],
        )
        self.assertTrue(result.is_certified)

    def test_book_counterexample_norm_fails_inclusion_monotonicity(self):
        def endpoint_sum_norm(value):
            entries = np.asarray(getattr(value, 'data', value), dtype=object).reshape(-1)
            return float(sum(
                abs(float(entry.a)) + abs(float(entry.b)) for entry in entries
            ))

        narrow = ip.Interval([[[2, 3]]])
        wide = ip.Interval([[[0, 4]]])
        result = ip.interval_vector_norm_certificate(
            [narrow, wide], [[narrow, wide]], norm_function=endpoint_sum_norm
        )
        self.assertFalse(result.inclusion_monotone)
        self.assertFalse(result.is_certified)
        self.assertGreater(endpoint_sum_norm(narrow), endpoint_sum_norm(wide))

    def test_empty_norm_grid_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.interval_vector_norm_certificate([], [])

    def test_matrix_norm_axioms_certified_on_grid(self):
        identity_like = ip.Interval([[[1, 2], [0, 1]], [[0, 1], [1, 2]]])
        enlarged = ip.Interval([[[1, 5], [-2, 2]], [[-2, 2], [1, 5]]])
        matrix = ip.Interval([[[2, 4], [-2, 1]], [[-1, 2], [2, 4]]])
        result = ip.interval_matrix_norm_certificate(
            [matrix, identity_like], [self.small], [[matrix, enlarged]]
        )
        self.assertTrue(result.is_certified)
        self.assertTrue(result.submultiplicative)
        self.assertTrue(result.consistent)

    def test_matrix_norm_certificate_requires_both_sample_kinds(self):
        with self.assertRaises(ValueError):
            ip.interval_matrix_norm_certificate([], [self.small], [])


if __name__ == '__main__':
    unittest.main()
