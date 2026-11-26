"""Tests for Shary §2.7 inverse interval matrices and Schultz iteration."""

import unittest

import numpy as np

import intvalpy as ip


class TestExactTwoByTwoInverse(unittest.TestCase):

    def setUp(self):
        self.matrix = ip.Interval([[[2, 4], [-2, 1]], [[-1, 2], [2, 4]]])

    def test_inverse_matches_book_example_2_7_1(self):
        inverse = ip.inverse_interval_matrix_2x2(self.matrix)
        lower = np.array([[1.0 / 6.0, -0.5], [-1.0, 1.0 / 6.0]])
        upper = np.array([[1.0, 1.0], [0.5, 1.0]])
        np.testing.assert_allclose(
            np.vectorize(lambda entry: float(entry.a))(
                np.asarray(getattr(inverse, 'data', inverse), dtype=object)
            ),
            lower,
            atol=1e-9,
        )
        np.testing.assert_allclose(
            np.vectorize(lambda entry: float(entry.b))(
                np.asarray(getattr(inverse, 'data', inverse), dtype=object)
            ),
            upper,
            atol=1e-9,
        )

    def test_all_sixteen_vertices_lie_inside_exact_hull(self):
        inverse = ip.inverse_interval_matrix_2x2(self.matrix)
        inverse_data = np.asarray(getattr(inverse, 'data', inverse), dtype=object)
        lower = np.vectorize(lambda entry: float(entry.a))(inverse_data)
        upper = np.vectorize(lambda entry: float(entry.b))(inverse_data)
        for first_a in (2.0, 4.0):
            for first_b in (-2.0, 1.0):
                for first_c in (-1.0, 2.0):
                    for first_d in (2.0, 4.0):
                        point_inverse = np.linalg.inv(
                            np.array([[first_a, first_b], [first_c, first_d]])
                        )
                        self.assertTrue(np.all(point_inverse >= lower - 1e-12))
                        self.assertTrue(np.all(point_inverse <= upper + 1e-12))

    def test_diagonal_interval_matrix_inverse_is_endpoint_wise(self):
        matrix = ip.Interval([[[2, 4], [0, 0]], [[0, 0], [5, 10]]])
        inverse = ip.inverse_interval_matrix_2x2(matrix)
        inverse_data = np.asarray(getattr(inverse, 'data', inverse), dtype=object)
        self.assertAlmostEqual(float(inverse_data[0, 0].a), 0.25)
        self.assertAlmostEqual(float(inverse_data[0, 0].b), 0.5)

    def test_singular_interval_matrix_is_rejected(self):
        matrix = ip.Interval([[[0, 1], [1, 1]], [[1, 1], [0, 1]]])
        with self.assertRaises(ValueError):
            ip.inverse_interval_matrix_2x2(matrix)

    def test_non_square_matrix_is_rejected(self):
        matrix = ip.Interval([[[1, 2], [0, 1], [1, 2]]])
        with self.assertRaises(ValueError):
            ip.inverse_interval_matrix_2x2(matrix)

    def test_certificate_encloses_sampled_point_inverses(self):
        result = ip.inverse_interval_matrix_certificate(self.matrix, sample_count=48)
        self.assertTrue(result.is_certified)
        self.assertGreater(result.sampled_matrices, 0)
        self.assertLessEqual(result.maximum_lower_violation, 1e-10)


class TestNeumannInverseEnclosure(unittest.TestCase):

    def setUp(self):
        self.matrix = ip.Interval([[[4, 5], [-1, 0], [0, 1]],
                                   [[-1, 0], [4, 5], [-1, 0]],
                                   [[0, 1], [-1, 0], [4, 5]]])

    def test_enclosure_is_certified_for_diagonally_dominant_matrix(self):
        result = ip.inverse_matrix_enclosure(self.matrix)
        self.assertTrue(result.is_certified)
        self.assertLess(result.residual_bound, 1.0)
        self.assertGreater(result.radius_bound, 0.0)

    def test_certificate_checks_sampled_matrices(self):
        result = ip.inverse_interval_matrix_certificate(self.matrix, sample_count=16)
        self.assertTrue(result.is_certified)

    def test_explicit_preconditioner_is_accepted(self):
        preconditioner = np.linalg.inv(np.array([[4.5, -0.5, 0.5],
                                                 [-0.5, 4.5, -0.5],
                                                 [0.5, -0.5, 4.5]]))
        result = ip.inverse_matrix_enclosure(self.matrix, preconditioner=preconditioner)
        self.assertTrue(result.is_certified)

    def test_bad_preconditioner_shape_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.inverse_matrix_enclosure(self.matrix, preconditioner=np.eye(2))


class TestSchultzIteration(unittest.TestCase):

    def setUp(self):
        self.matrix = ip.Interval([[[3, 4], [-2, -1]], [[-1, 1], [4, 5]]])
        self.initial_inverse = np.array([[0.25, 0.0], [0.0, 0.25]])

    def test_schultz_iteration_returns_interval_matrix(self):
        enclosure = ip.inverse_matrix_enclosure(self.matrix).enclosure
        result = ip.schultz_interval_iteration(self.matrix, enclosure, iterations=2)
        self.assertEqual(np.asarray(getattr(result, 'data', result)).shape, (2, 2))

    def test_schultz_contraction_certificate_is_certified(self):
        result = ip.schultz_contraction_certificate(self.matrix, self.initial_inverse)
        self.assertTrue(result.is_certified)
        self.assertTrue(result.samples_enclosed)
        self.assertLess(result.residual_bounds[-1], 1.0)

    def test_residual_bounds_decrease(self):
        result = ip.schultz_contraction_certificate(self.matrix, self.initial_inverse)
        self.assertLess(result.residual_bounds[1], result.residual_bounds[0])

    def test_zero_iterations_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.schultz_interval_iteration(self.matrix, self.matrix, iterations=0)


if __name__ == '__main__':
    unittest.main()
