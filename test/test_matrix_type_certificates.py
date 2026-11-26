"""Tests for Shary §§2.8--2.9 interval M-matrix and H-matrix certificates."""

import unittest

import numpy as np

import intvalpy as ip


class TestPointMMatrixWitness(unittest.TestCase):

    def test_z_matrix_certificate_accepts_z_structure(self):
        matrix = np.array([[2.0, -1.0], [-1.0, 3.0]])
        self.assertTrue(ip.z_matrix_certificate(matrix))

    def test_z_matrix_certificate_rejects_positive_off_diagonal(self):
        matrix = np.array([[2.0, 1.0], [-1.0, 3.0]])
        self.assertFalse(ip.z_matrix_certificate(matrix))

    def test_fan_witness_certifies_diagonal_dominance(self):
        matrix = np.array([[2.0, -1.0], [-1.0, 3.0]])
        result = ip.m_matrix_witness(matrix)
        self.assertTrue(result.is_certified)
        self.assertTrue(np.all(result.witness > 0.0))
        self.assertGreater(result.minimum_margin, 0.0)

    def test_supplied_witness_is_used(self):
        matrix = np.array([[3.0, -2.0], [-1.0, 4.0]])
        result = ip.m_matrix_witness(matrix, witness=[1.0, 1.0])
        np.testing.assert_allclose(result.witness, np.array([1.0, 1.0]))
        self.assertTrue(result.is_certified)

    def test_negative_diagonal_fails_fan_criterion(self):
        matrix = np.array([[-2.0, 0.0], [0.0, 3.0]])
        result = ip.m_matrix_witness(matrix)
        self.assertFalse(result.is_certified)

    def test_witness_shape_is_validated(self):
        matrix = np.array([[2.0, -1.0], [-1.0, 3.0]])
        with self.assertRaises(ValueError):
            ip.m_matrix_witness(matrix, witness=[1.0])


class TestIntervalMMatrixCertificates(unittest.TestCase):

    def test_interval_m_matrix_certified_for_point_matrix(self):
        matrix = ip.Interval([[[2, 2], [-1, -1]], [[-1, -1], [3, 3]]])
        result = ip.interval_m_matrix_certificate(matrix)
        self.assertTrue(result.is_certified)
        self.assertEqual(result.sampled_matrices, 48)

    def test_interval_m_matrix_rejects_non_m_endpoint(self):
        matrix = ip.Interval([[[-1, -1], [-1, -1]], [[-1, -1], [2, 2]]])
        result = ip.interval_m_matrix_certificate(matrix)
        self.assertFalse(result.is_certified)
        self.assertFalse(result.lower_certificate.is_certified)

    def test_inverse_hull_matches_endpoint_inverses(self):
        matrix = ip.Interval([[[2, 2], [-1, -1]], [[-1, -1], [3, 3]]])
        result = ip.interval_m_matrix_certificate(matrix)
        np.testing.assert_allclose(result.inverse_lower, np.linalg.inv(np.array([[2.0, -1.0], [-1.0, 3.0]])))
        np.testing.assert_allclose(result.inverse_upper, result.inverse_lower)


class TestComparisonMatrixCertificates(unittest.TestCase):

    def setUp(self):
        self.matrix = ip.Interval([[[3, 4], [-2, -1]], [[-1, 1], [4, 5]]])
        self.small = ip.Interval([[[0, 1], [-1, 0]], [[0, 1], [-1, 0]]])
        self.right = ip.Interval([[[1, 2], [0, 1]], [[0, 1], [1, 2]]])

    def test_comparison_matrix_matches_book_definition(self):
        expected = np.array([[3.0, -2.0], [-1.0, 4.0]])
        np.testing.assert_allclose(ip.compmat(self.matrix), expected)

    def test_comparison_matrix_inequalities_certified(self):
        contained = ip.Interval([[[3, 3], [-2, -1]], [[-1, 0], [4, 4]]])
        result = ip.comparison_matrix_property_certificate(
            self.matrix, self.small, self.right, contained
        )
        self.assertTrue(result.is_certified)

    def test_inclusion_bound_fails_for_non_contained_matrix(self):
        not_contained = ip.Interval([[[5, 6], [-2, -1]], [[-1, 0], [1, 2]]])
        result = ip.comparison_matrix_property_certificate(
            self.matrix, self.small, self.right, not_contained
        )
        self.assertFalse(result.inclusion_bound)


class TestHMatrixCertificates(unittest.TestCase):

    def test_h_matrix_certificate_for_strict_diagonal_dominance(self):
        matrix = ip.Interval([[[3, 4], [-2, -1]], [[-1, 1], [4, 5]]])
        result = ip.h_matrix_certificate(matrix)
        self.assertTrue(result.is_certified)
        self.assertTrue(result.samples_enclosed)
        self.assertLess(result.spectral_bound, 1.0)

    def test_singular_comparison_matrix_is_not_certified(self):
        matrix = ip.Interval([[[2, 4], [-2, 1]], [[-1, 2], [2, 4]]])
        result = ip.h_matrix_certificate(matrix)
        self.assertFalse(result.comparison_witness.is_certified)
        self.assertFalse(result.is_certified)

    def test_radius_criterion_certified_for_narrow_matrix(self):
        matrix = ip.Interval([[[3, 4], [-2, -1]], [[-1, 1], [4, 5]]])
        is_h_matrix, bound = ip.h_matrix_radius_certificate(matrix)
        self.assertTrue(is_h_matrix)
        self.assertLess(bound, 1.0)

    def test_radius_criterion_rejects_wide_matrix(self):
        matrix = ip.Interval([[[1, 2], [-2, -1]], [[-1, 1], [1, 2]]])
        is_h_matrix, bound = ip.h_matrix_radius_certificate(matrix)
        self.assertFalse(is_h_matrix)
        self.assertGreaterEqual(bound, 1.0)

    def test_comparison_inverse_bounds_sampled_point_inverses(self):
        matrix = ip.Interval([[[3, 4], [-2, -1]], [[-1, 1], [4, 5]]])
        result = ip.h_matrix_certificate(matrix)
        self.assertTrue(np.all(result.comparison_inverse_bound >= 0.0))
        self.assertTrue(result.samples_enclosed)


if __name__ == '__main__':
    unittest.main()
