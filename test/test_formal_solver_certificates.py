import unittest

import numpy as np

import intvalpy as ip


def point_matrix(values):
    data = np.asarray(values, dtype=np.float64)
    return ip.Interval(data.copy(), data.copy())


def book_point_matrix():
    return point_matrix([[1.0, 2.0], [-3.0, 4.0]])


def book_rhs():
    return ip.Interval(np.array([[0.0, 10.0], [10.0, 20.0]]))


def endpoint_bounds(value):
    data = np.asarray(value.data, dtype=object)
    return np.array(
        [[float(component.a), float(component.b)] for component in data.reshape(-1)]
    ).reshape(data.shape + (2,))


def diagonally_dominant_system():
    matrix = ip.asinterval([
        [ip.Interval(3, 4, sortQ=False), ip.Interval(0.1, 0.2, sortQ=False)],
        [ip.Interval(-0.2, 0.1, sortQ=False), ip.Interval(3, 4, sortQ=False)],
    ])
    rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(-1, 1)])
    return matrix, rhs


def wide_system():
    return ip.asinterval([
        [ip.Interval(2, 4, sortQ=False), ip.Interval(-2, 1, sortQ=False)],
        [ip.Interval(-1, 2, sortQ=False), ip.Interval(2, 4, sortQ=False)],
    ]), ip.Interval([-2, -2], [2, 2])


class ScalarFormalEquationTests(unittest.TestCase):
    def test_divisor_excluding_zero_gives_unique_formal_solution(self):
        result = ip.scalar_formal_solution(ip.Interval(2, 3), ip.Interval(4, 5))
        self.assertTrue(result.is_solved)
        self.assertTrue(result.is_unique_certified)
        self.assertEqual(result.reason, ip.SCALAR_DIVISOR_EXCLUDES_ZERO)
        self.assertAlmostEqual(result.residual, 0.0, places=10)

    def test_inner_division_preserves_improper_solution(self):
        result = ip.scalar_formal_solution(ip.Interval(2, 3), ip.Interval(4, 5))
        self.assertGreater(result.candidate.a, result.candidate.b)
        self.assertFalse(result.candidate.is_proper)

    def test_zero_rhs_is_a_nonunique_witness_for_zero_divisor(self):
        result = ip.scalar_formal_solution(ip.Interval(-1, 1), ip.Interval(0, 0))
        self.assertTrue(result.is_solved)
        self.assertFalse(result.is_unique_certified)
        self.assertEqual(result.reason, ip.SCALAR_ZERO_RHS_WITNESS)

    def test_book_counterexample_is_inconclusive_not_solved(self):
        result = ip.scalar_formal_solution(ip.Interval(-1, 1), ip.Interval(-1, 2))
        self.assertFalse(result.is_solved)
        self.assertEqual(result.reason, ip.SCALAR_INCONCLUSIVE)
        self.assertIsNone(result.candidate)

    def test_necessary_condition_failure_is_reported(self):
        result = ip.scalar_formal_solution(ip.Interval(-1, 1), ip.Interval(1, 2))
        self.assertEqual(result.reason, ip.SCALAR_NECESSARY_CONDITION_FAILED)


class TriangularSubstitutionTests(unittest.TestCase):
    def test_upper_triangular_substitution_is_solved(self):
        matrix = point_matrix([[2.0, 0.5], [0.0, 3.0]])
        rhs = ip.Interval([1.0, 3.0], [2.0, 4.0])
        result = ip.triangular_formal_solution(matrix, rhs, 'upper')
        self.assertTrue(result.is_triangular)
        self.assertTrue(result.is_solved)
        self.assertTrue(result.is_unique_certified)
        self.assertEqual(result.substitutions, 2)

    def test_lower_triangular_substitution_is_solved(self):
        matrix = point_matrix([[2.0, 0.0], [0.5, 3.0]])
        rhs = ip.Interval([1.0, 3.0], [2.0, 4.0])
        result = ip.triangular_formal_solution(matrix, rhs, 'lower')
        self.assertTrue(result.is_solved)
        self.assertAlmostEqual(float(result.candidate[0].a), 0.5)
        self.assertAlmostEqual(float(result.candidate[1].a), 11.0 / 12.0)

    def test_nontriangular_matrix_is_rejected(self):
        result = ip.triangular_formal_solution(book_point_matrix(), ip.Interval([1, 1], [2, 2]), 'upper')
        self.assertFalse(result.is_triangular)
        self.assertFalse(result.is_solved)
        self.assertIsNone(result.candidate)

    def test_zero_diagonal_projection_stops_substitution(self):
        matrix = point_matrix([[0.0, 0.5], [0.0, 3.0]])
        result = ip.triangular_formal_solution(matrix, ip.Interval([1, 1], [2, 2]), 'upper')
        self.assertFalse(result.diagonal_admissible)
        self.assertEqual(result.substitutions, 1)

    def test_substitution_reports_zero_kaucher_residual(self):
        matrix = point_matrix([[2.0, 0.5], [0.0, 3.0]])
        rhs = ip.Interval([1.0, 3.0], [2.0, 4.0])
        result = ip.triangular_formal_solution(matrix, rhs, 'upper')
        self.assertAlmostEqual(result.residual, 0.0, places=10)


class EmbeddingAndRegularityTests(unittest.TestCase):
    def test_standard_embedding_matches_definition_12_16(self):
        vector = ip.Interval([1.0, -2.0], [3.0, 4.0])
        np.testing.assert_allclose(ip.standard_embedding(vector), [-1.0, 2.0, 3.0, 4.0])

    def test_inverse_embedding_preserves_improper_intervals(self):
        embedded = np.array([-4.0, 2.0, -6.0, 8.0])
        restored = ip.inverse_standard_embedding(embedded)
        np.testing.assert_allclose(restored.a, [4.0, -2.0])
        np.testing.assert_allclose(restored.b, [-6.0, 8.0])
        self.assertFalse(restored[0].is_proper)

    def test_sign_block_matrix_matches_book_example(self):
        expected = np.array([
            [1.0, 2.0, 0.0, 0.0],
            [0.0, 4.0, 3.0, 0.0],
            [0.0, 0.0, 1.0, 2.0],
            [3.0, 0.0, 0.0, 4.0],
        ])
        np.testing.assert_allclose(ip.sign_block_matrix(book_point_matrix()), expected)

    def test_sign_block_determinant_identity_holds(self):
        certificate = ip.absolute_regularity_certificate(book_point_matrix())
        self.assertAlmostEqual(certificate.determinant_identity_gap, 0.0, places=10)
        self.assertTrue(certificate.is_absolutely_regular)

    def test_matrix_with_singular_modulus_is_not_absolutely_regular(self):
        certificate = ip.absolute_regularity_certificate(point_matrix([[1.0, 1.0], [-1.0, 1.0]]))
        self.assertTrue(certificate.is_regular)
        self.assertFalse(certificate.is_absolutely_regular)

    def test_identity_matrix_is_absolutely_regular(self):
        certificate = ip.absolute_regularity_certificate(np.eye(3))
        self.assertTrue(certificate.is_absolutely_regular)


class PointMatrixFormalSolutionTests(unittest.TestCase):
    def test_book_example_12_2_2_is_solved(self):
        result = ip.point_matrix_formal_solution(book_point_matrix(), book_rhs())
        self.assertTrue(result.is_solved)
        np.testing.assert_allclose(result.candidate.a, [4.0, -2.0])
        np.testing.assert_allclose(result.candidate.b, [-6.0, 8.0])

    def test_markov_midpoint_and_radius_equations_are_verified(self):
        result = ip.point_matrix_formal_solution(book_point_matrix(), book_rhs())
        self.assertTrue(result.markov_verified)
        self.assertAlmostEqual(result.markov_gap, 0.0, places=10)

    def test_interval_matrix_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.point_matrix_formal_solution(wide_system()[0], book_rhs())

    def test_singular_modulus_matrix_is_not_solved(self):
        matrix = point_matrix([[1.0, 1.0], [-1.0, 1.0]])
        result = ip.point_matrix_formal_solution(matrix, book_rhs())
        self.assertFalse(result.is_solved)
        self.assertIsNone(result.candidate)

    def test_residual_is_a_kaucher_zero(self):
        result = ip.point_matrix_formal_solution(book_point_matrix(), book_rhs())
        bounds = np.asarray([[component.a, component.b] for component in result.residual])
        np.testing.assert_allclose(bounds, 0.0, atol=1e-12)


class EndpointSelectorTests(unittest.TestCase):
    def test_floor_uses_nearest_endpoint_for_proper_intervals(self):
        self.assertEqual(ip.nearest_zero_endpoint(ip.Interval(2, 4)), 2.0)
        self.assertEqual(ip.nearest_zero_endpoint(ip.Interval(-4, -2)), -2.0)

    def test_floor_uses_nearest_endpoint_for_improper_intervals(self):
        self.assertEqual(ip.nearest_zero_endpoint(ip.Interval(4, 2, sortQ=False)), 2.0)
        self.assertEqual(ip.nearest_zero_endpoint(ip.Interval(-2, -4, sortQ=False)), -2.0)

    def test_ceil_uses_farthest_endpoint(self):
        self.assertEqual(ip.farthest_zero_endpoint(ip.Interval(2, 4)), 4.0)
        self.assertEqual(ip.farthest_zero_endpoint(ip.Interval(-4, -2)), -4.0)

    def test_zero_containing_interval_has_zero_endpoints(self):
        self.assertEqual(ip.nearest_zero_endpoint(ip.Interval(-1, 1)), 0.0)
        self.assertEqual(ip.farthest_zero_endpoint(ip.Interval(-1, 1)), 0.0)


class PointSplittingTests(unittest.TestCase):
    def test_point_and_remainder_sum_to_original_matrix(self):
        matrix, _ = diagonally_dominant_system()
        for strategy in ip.POINT_SPLITTING_STRATEGIES:
            point_part, remainder = ip.point_splitting_matrices(matrix, strategy)
            bounds = endpoint_bounds(remainder)
            matrix_bounds = endpoint_bounds(matrix)
            np.testing.assert_allclose(bounds[..., 0] + point_part, matrix_bounds[..., 0])
            np.testing.assert_allclose(bounds[..., 1] + point_part, matrix_bounds[..., 1])

    def test_floor_split_distributes_on_kaucher_witnesses(self):
        matrix, _ = diagonally_dominant_system()
        certificate = ip.point_splitting_certificate(matrix, ip.FLOOR_SPLITTING)
        self.assertEqual(certificate.distribution_failures, 0)
        self.assertTrue(certificate.is_distribution_certified)

    def test_ceil_split_distributes_on_kaucher_witnesses(self):
        matrix, _ = diagonally_dominant_system()
        certificate = ip.point_splitting_certificate(matrix, ip.CEIL_SPLITTING)
        self.assertEqual(certificate.distribution_failures, 0)
        self.assertTrue(certificate.is_distribution_certified)

    def test_floor_contraction_bound_is_certified(self):
        matrix, _ = diagonally_dominant_system()
        certificate = ip.point_splitting_certificate(matrix, ip.FLOOR_SPLITTING)
        self.assertLess(certificate.iteration_matrix_bound, 1.0)
        self.assertTrue(certificate.is_convergence_certified)

    def test_ceil_contraction_bound_is_certified(self):
        matrix, _ = diagonally_dominant_system()
        certificate = ip.point_splitting_certificate(matrix, ip.CEIL_SPLITTING)
        self.assertLess(certificate.iteration_matrix_bound, 1.0)
        self.assertTrue(certificate.is_convergence_certified)

    def test_wide_matrix_has_no_convergence_certificate(self):
        matrix, _ = wide_system()
        certificate = ip.point_splitting_certificate(matrix, ip.CEIL_SPLITTING)
        self.assertFalse(certificate.is_convergence_certified)
        self.assertGreaterEqual(certificate.iteration_matrix_bound, 1.0)

    def test_point_splitting_iteration_solves_certified_system(self):
        matrix, rhs = diagonally_dominant_system()
        result = ip.point_splitting_iteration(matrix, rhs, ip.CEIL_SPLITTING, maxiter=100)
        self.assertTrue(result.converged)
        self.assertTrue(result.is_certified)
        self.assertEqual(result.residual.shape, rhs.shape)

    def test_zero_iteration_budget_reports_no_convergence(self):
        matrix, rhs = diagonally_dominant_system()
        result = ip.point_splitting_iteration(matrix, rhs, ip.FLOOR_SPLITTING, maxiter=0)
        self.assertEqual(result.iterations, 0)
        self.assertFalse(result.converged)
        self.assertFalse(result.is_certified)

    def test_unknown_strategy_is_rejected(self):
        matrix, _ = diagonally_dominant_system()
        with self.assertRaises(ValueError):
            ip.point_splitting_certificate(matrix, 'unknown')


class DiagonalPermutationTests(unittest.TestCase):
    def test_maximin_permutation_swaps_rows(self):
        matrix = point_matrix([[0.5, 4.0], [3.0, 0.2]])
        certificate = ip.diagonal_permutation_certificate(matrix)
        self.assertEqual(certificate.permutation, (1, 0))
        np.testing.assert_allclose(certificate.diagonal_mignitudes, [3.0, 4.0])

    def test_preprocessing_accepts_nonzero_mignitudes(self):
        matrix, rhs = diagonally_dominant_system()
        certificate = ip.preprocess_diagonal_system(matrix, rhs)
        self.assertTrue(certificate.admissible)
        self.assertTrue(certificate.is_preprocessing_certified)
        self.assertEqual(certificate.permuted_matrix.shape, matrix.shape)
        self.assertEqual(certificate.permuted_rhs.shape, rhs.shape)

    def test_zero_mignitude_is_not_admissible(self):
        matrix = point_matrix([[0.0, 0.0], [1.0, 0.0]])
        certificate = ip.diagonal_permutation_certificate(matrix)
        self.assertFalse(certificate.admissible)
        self.assertEqual(certificate.min_diagonal_mignitude, 0.0)


class FormalSolverContractTests(unittest.TestCase):
    def test_public_exports_are_available(self):
        for name in (
            'standard_embedding', 'inverse_standard_embedding', 'sign_block_matrix',
            'absolute_regularity_certificate', 'scalar_formal_solution',
            'triangular_formal_solution', 'point_matrix_formal_solution',
            'point_splitting_certificate', 'point_splitting_iteration',
            'diagonal_permutation_certificate',
        ):
            self.assertTrue(hasattr(ip, name), name)
            self.assertTrue(hasattr(ip.linear, name), name)

    def test_negative_tolerance_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.scalar_formal_solution(ip.Interval(1, 2), ip.Interval(1, 2), -1.0)
        with self.assertRaises(ValueError):
            ip.point_splitting_certificate(wide_system()[0], ip.CEIL_SPLITTING, -1.0)

    def test_diagonal_dominance_uses_off_diagonal_sum(self):
        matrix = point_matrix([[3.0, 1.0, 1.0], [1.0, 3.0, 1.0], [1.0, 1.0, 3.0]])
        certificate = ip.formal_existence_certificate(matrix)
        np.testing.assert_allclose(certificate.off_diagonal_sums, [2.0, 2.0, 2.0])
        self.assertTrue(certificate.is_existence_certified)

    def test_wide_off_diagonal_sum_voids_existence_certificate(self):
        matrix = point_matrix([[3.0, 1.5, 1.5], [1.0, 3.0, 1.0], [1.0, 1.0, 3.0]])
        certificate = ip.formal_existence_certificate(matrix)
        self.assertFalse(certificate.is_existence_certified)


if __name__ == '__main__':
    unittest.main()
