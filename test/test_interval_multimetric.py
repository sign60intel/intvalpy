"""Tests for Shary §2.4 interval multimetrics and contraction contracts."""

import unittest

import numpy as np

import intvalpy as ip


class TestIntervalMultimetric(unittest.TestCase):

    def test_endpoint_distance_is_componentwise(self):
        first = ip.Interval([[[1, 2]], [[3, 4]]])
        second = ip.Interval([[[1, 5]], [[0, 4]]])
        distances = ip.interval_multimetric(first, second)
        np.testing.assert_allclose(distances, np.array([[3.0], [3.0]]))

    def test_matrix_multimetric_has_matrix_shape(self):
        first = ip.Interval([[[1, 2], [3, 4]], [[5, 6], [7, 8]]])
        second = ip.Interval([[[1, 3], [3, 5]], [[5, 7], [7, 9]]])
        self.assertEqual(ip.interval_multimetric(first, second).shape, (2, 2))

    def test_mismatched_shapes_are_rejected(self):
        first = ip.Interval([[[1, 2]], [[3, 4]]])
        second = ip.Interval([[[1, 2]]])
        with self.assertRaises(ValueError):
            ip.interval_multimetric(first, second)

    def test_algebraic_metric_matches_endpoint_distance_for_proper_intervals(self):
        first = ip.Interval([[[1, 3]]])
        second = ip.Interval([[[-2, 1]]])
        algebraic = ip.interval_algebraic_metric(first, second)
        algebraic_modulus = float(np.ravel(ip.mag(algebraic))[0])
        self.assertAlmostEqual(algebraic_modulus, float(ip.dist(first, second)))

    def test_algebraic_difference_of_identical_intervals_is_zero(self):
        interval_value = ip.Interval([[[1, 3]]])
        difference = ip.interval_algebraic_metric(interval_value, interval_value)
        self.assertEqual(float(np.ravel(difference.a)[0]), 0.0)
        self.assertEqual(float(np.ravel(difference.b)[0]), 0.0)

    def test_norm_metric_agrees_with_endpoint_distance_for_proper_vectors(self):
        first = ip.Interval([[[1, 3]], [[2, 4]]])
        second = ip.Interval([[[-1, 2]], [[0, 1]]])
        endpoint_max = float(np.max(ip.interval_multimetric(first, second)))
        self.assertAlmostEqual(ip.interval_multimetric_from_norm(first, second), endpoint_max)


class TestIntervalContractionCertificates(unittest.TestCase):

    def setUp(self):
        self.sequence = [
            ip.Interval([[[0, 1]], [[0, 1]]]),
            ip.Interval([[[0, 0.5]], [[0, 0.5]]]),
            ip.Interval([[[0, 0.25]], [[0, 0.25]]]),
        ]

    def test_nested_vector_sequence_converges_to_endpoint_limits(self):
        limit, lower_error, upper_error, is_nested, converged = (
            ip.interval_multimetric_convergence_certificate(self.sequence, tolerance=1.0)
        )
        self.assertTrue(is_nested)
        self.assertEqual(lower_error, 0.0)
        self.assertAlmostEqual(upper_error, 0.75)
        self.assertTrue(converged)
        self.assertEqual(limit.shape, (1, 2))

    def test_nonnested_sequence_is_detected(self):
        sequence = [
            ip.Interval([[[0, 1]]]),
            ip.Interval([[[2, 3]]]),
        ]
        result = ip.interval_multimetric_convergence_certificate(sequence)
        self.assertFalse(result[3])

    def test_empty_sequence_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.interval_multimetric_convergence_certificate([])

    def test_left_lipschitz_inequality_certified(self):
        matrix = ip.Interval([[[2, 4], [-2, 1]], [[-1, 2], [2, 4]]])
        first = ip.Interval([[[1, 2], [0, 1]], [[0, 1], [1, 2]]])
        second = ip.Interval([[[1, 3], [0, 2]], [[0, 1], [2, 3]]])
        result = ip.multimetric_lipschitz_certificate(matrix, first, second)
        self.assertTrue(result.is_certified)
        self.assertGreater(result.maximum_left_distance, 0.0)

    def test_right_lipschitz_inequality_certified(self):
        first = ip.Interval([[[2, 4], [-2, 1]], [[-1, 2], [2, 4]]])
        second = ip.Interval([[[1, 3], [-1, 1]], [[0, 1], [2, 3]]])
        right = ip.Interval([[[1, 2], [0, 1]], [[0, 1], [1, 2]]])
        result = ip.multimetric_right_lipschitz_certificate(first, second, right)
        self.assertTrue(result.is_certified)

    def test_p_contraction_checks_sampled_pairs(self):
        first = ip.Interval([[[0, 1]], [[0, 1]]])
        second = ip.Interval([[[0, 0.5]], [[0, 0.5]]])
        contraction = 0.5 * np.eye(2)
        result = ip.p_contraction_certificate(
            lambda value: 0.5 * value,
            [[first, second]],
            contraction,
            spectral_radius_bound=0.5,
        )
        self.assertTrue(result.is_certified)
        self.assertEqual(result.sampled_pairs, 1)

    def test_p_contraction_rejects_noncontractive_bound(self):
        first = ip.Interval([[[0, 1]]])
        second = ip.Interval([[[0, 0.5]]])
        with self.assertRaises(ValueError):
            ip.p_contraction_certificate(
                lambda value: value,
                [[first, second]],
                np.array([[1.0]]),
                spectral_radius_bound=1.0,
            )


if __name__ == '__main__':
    unittest.main()
