"""Tests for spectral-radius regularity and formal inner estimates."""

import unittest

import numpy as np

import intvalpy as ip


class SpectralRadiusBounds(unittest.TestCase):
    def test_upper_bound_encloses_known_spectral_radius(self):
        matrix = np.array([[0.5, 0.25], [0.25, 0.5]])
        upper_bound = ip.spectral_radius_upper_bound(matrix)
        self.assertGreaterEqual(upper_bound, 0.75)
        self.assertLess(upper_bound, 0.76)

    def test_upper_bound_handles_nilpotent_matrix(self):
        matrix = np.array([[0.0, 5.0], [0.0, 0.0]])
        upper_bound = ip.spectral_radius_upper_bound(matrix)
        self.assertGreaterEqual(upper_bound, 0.0)
        self.assertLess(upper_bound, 1e-9)

    def test_upper_bound_rejects_negative_and_rectangular_matrices(self):
        with self.assertRaisesRegex(ValueError, 'nonnegative'):
            ip.spectral_radius_upper_bound(np.array([[-1.0]]))
        with self.assertRaisesRegex(ValueError, 'square'):
            ip.spectral_radius_upper_bound(np.array([[1.0, 2.0]]))


class MatrixRegularityCertificates(unittest.TestCase):
    def test_narrow_matrix_is_regular(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        certificate = ip.regularity_certificate(matrix)
        self.assertIsInstance(certificate, ip.RegularityCertificate)
        self.assertTrue(certificate.is_regular)
        self.assertTrue(certificate.is_convergence_certified)
        self.assertLess(certificate.residual_radius_bound, 1.0)

    def test_wide_two_dimensional_matrix_is_not_regular(self):
        matrix = ip.asinterval([
            [ip.Interval(0, 2), ip.Interval(1, 3)],
            [ip.Interval(1, 3), ip.Interval(2, 4)],
        ])
        certificate = ip.regularity_certificate(matrix)
        self.assertFalse(certificate.is_regular)
        self.assertFalse(certificate.is_convergence_certified)
        self.assertGreaterEqual(certificate.residual_radius_bound, 1.0)

    def test_singular_midpoint_is_rejected(self):
        matrix = ip.asinterval([[ip.Interval(0, 0)]])
        with self.assertRaisesRegex(ValueError, 'singular'):
            ip.regularity_certificate(matrix)


class FormalInnerEstimates(unittest.TestCase):
    @staticmethod
    def two_dimensional_system():
        matrix = ip.asinterval([
            [ip.Interval(2, 3), ip.Interval(-1, 0)],
            [ip.Interval(0, 0.5), ip.Interval(3, 4)],
        ])
        right_hand_side = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)])
        return matrix, right_hand_side

    def test_scalar_inner_estimate_lies_inside_united_solution(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        right_hand_side = ip.asinterval([ip.Interval(1, 2)])
        result = ip.inner_estimation(matrix, right_hand_side)

        self.assertIsInstance(result, ip.InnerEstimationResult)
        self.assertTrue(result.is_proven_inner)
        self.assertGreaterEqual(result.inner_box[0].a, 1 / 3 - 1e-9)
        self.assertLessEqual(result.inner_box[0].b, 1.0 + 1e-9)
        self.assertTrue(ip.is_strict_subset(result.inner_box, ip.asinterval([ip.Interval(0, 2)])))

    def test_two_dimensional_inner_estimate_is_subset_of_outer_enclosure(self):
        matrix, right_hand_side = self.two_dimensional_system()
        outer_enclosure = ip.Gauss_Seidel(matrix, right_hand_side)
        result = ip.inner_estimation(matrix, right_hand_side)

        self.assertTrue(result.is_proven_inner)
        self.assertTrue(ip.subset(result.inner_box, outer_enclosure))
        self.assertTrue(result.inner_box.is_proper)
        self.assertGreater(result.iterations, 0)

    def test_nonregular_system_does_not_claim_inner_proof(self):
        matrix = ip.asinterval([
            [ip.Interval(0, 2), ip.Interval(1, 3)],
            [ip.Interval(1, 3), ip.Interval(2, 4)],
        ])
        right_hand_side = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)])
        result = ip.inner_estimation(matrix, right_hand_side)

        self.assertFalse(result.is_proven_inner)
        self.assertFalse(result.regularity_certificate.is_convergence_certified)

    def test_dimension_mismatch_is_rejected(self):
        matrix, _ = self.two_dimensional_system()
        mismatched_rhs = ip.asinterval([ip.Interval(1, 2)])
        with self.assertRaisesRegex(ValueError, 'dimension'):
            ip.inner_estimation(matrix, mismatched_rhs)


if __name__ == '__main__':
    unittest.main()
