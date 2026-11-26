"""Contracts for the chapter-5 solution-set certificates of Shary.

Every claim below is a finite-sample or explicit-witness certificate; the
suite deliberately avoids asserting general theorems from sampled evidence.
"""

import unittest

import numpy as np

import intvalpy as ip
from intvalpy.linear.chapter5_utils import rachek_chi


def book_symmetric_system():
    """Interval system (5.32) from Shary, chapter 5."""
    return (
        ip.Interval([[[-2, 1], [-1, 1]], [[-1, 1], [-1, 2]]]),
        ip.Interval([[[-2, 1]], [[-1, 2]]]),
    )


def regular_two_dimensional_system():
    """A regular interval system with a nonempty united solution set."""
    return (
        ip.Interval([[[2, 4], [-2, 1]], [[-1, 2], [2, 4]]]),
        ip.Interval([[[0, 2]], [[0, 2]]]),
    )


class RachekNarrownessContracts(unittest.TestCase):
    def test_narrowness_endpoints_of_the_scale(self):
        self.assertAlmostEqual(rachek_chi(2.0, 2.0), 1.0)
        self.assertAlmostEqual(rachek_chi(-1.0, 1.0), -1.0)
        self.assertAlmostEqual(rachek_chi(-2.0, 1.0), -0.5)
        self.assertAlmostEqual(rachek_chi(-1.0, 2.0), -0.5)

    def test_zero_interval_has_no_narrowness(self):
        self.assertEqual(rachek_chi(0.0, 0.0), -np.inf)


class Chapter5AECertificates(unittest.TestCase):
    def test_quantifier_and_extremal_certificates_on_united_distribution(self):
        matrix, rhs = regular_two_dimensional_system()
        distribution = ip.ae_distribution_from_kind('united', 2, 2)
        membership = ip.quantifier_membership_certificate(
            matrix, rhs, distribution, [0.0, 0.0], sample_count=8
        )
        extremal = ip.extremal_inequality_certificate(
            matrix, rhs, distribution, [0.0, 0.0], sample_count=8
        )
        self.assertTrue(membership.is_certified)
        self.assertTrue(membership.distribution_decomposes_system)
        self.assertTrue(extremal.is_certified)
        self.assertTrue(extremal.inequalities_satisfied)
        self.assertEqual(extremal.candidate.shape, (2,))

    def test_extremal_certificate_flags_missing_point(self):
        matrix, rhs = ip.asinterval([[ip.Interval(2, 3)]]), ip.asinterval([ip.Interval(1, 2)])
        distribution = ip.ae_distribution_from_kind('united', 1, 1)
        result = ip.extremal_inequality_certificate(
            matrix, rhs, distribution, [10.0], sample_count=4
        )
        self.assertFalse(result.inequalities_satisfied)
        self.assertFalse(result.is_certified)


class Chapter5PropertyCertificates(unittest.TestCase):
    def test_vertex_and_jansson_certificates(self):
        matrix, rhs = regular_two_dimensional_system()
        vertex = ip.beck_nickel_vertex_certificate(matrix, rhs, sample_count=4)
        self.assertTrue(vertex.exhaustive)
        self.assertTrue(vertex.is_certified)
        alternative = ip.jansson_alternative_certificate(matrix, rhs, sample_count=8)
        self.assertTrue(alternative.is_certified)
        self.assertTrue(alternative.compact_branch_witness)

    def test_unbounded_direction_witness(self):
        matrix = ip.Interval([[[1, 2], [1, 2]], [[1, 2], [1, 2]]])
        rhs = ip.Interval([[[1, 2]], [[1, 2]]])
        singular = np.array([[1.0, 1.0], [1.0, 1.0]])
        witness = ip.unbounded_direction_certificate(
            matrix, rhs, singular, np.array([1.0, 1.0])
        )
        self.assertTrue(witness.is_certified)
        self.assertEqual(witness.sampled_solutions_verified, len(witness.sampled_scales))

    def test_connected_samples_and_rectangular_bound(self):
        matrix, rhs = regular_two_dimensional_system()
        path = ip.connected_solution_samples_certificate(
            matrix, rhs, [[0.0, 0.0], [0.5, 0.0]], samples_per_segment=4
        )
        self.assertTrue(path.is_connected_on_samples)
        self.assertTrue(path.is_certified)
        tall_matrix = ip.Interval([[[2, 4]], [[2, 4]], [[2, 4]]])
        tall_rhs = ip.Interval([[[1, 2]], [[1, 2]], [[1, 2]]])
        bound = ip.full_rank_rectangular_bound_certificate(
            tall_matrix, tall_rhs, sample_count=8
        )
        self.assertTrue(bound.is_certified)
        self.assertLessEqual(bound.maximum_sampled_norm, bound.solution_bound + 1e-10)


class Chapter5ControlledCertificates(unittest.TestCase):
    def test_controlled_membrane_excludes_point_outside_right_hand_side(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        self.assertFalse(ip.is_controlled_solution(matrix, rhs, [1.0]))
        contained = ip.asinterval([[ip.Interval(1, 3)]])
        broader_rhs = ip.asinterval([ip.Interval(1.5, 2.5)])
        self.assertTrue(ip.is_controlled_solution(contained, broader_rhs, [1.0]))

    def test_lakeev_noskov_decomposition(self):
        matrix, rhs = book_symmetric_system()
        first = np.array([1.0, 1.0])
        second = np.array([0.0, 0.0])
        result = ip.lakeev_noskov_decomposition_certificate(matrix, rhs, first, second)
        self.assertTrue(result.is_certified)
        self.assertAlmostEqual(result.complementarity_residual, 0.0)

    def test_rachek_midpoint_criterion_matches_book_example(self):
        matrix, rhs = book_symmetric_system()
        result = ip.controlled_midpoint_certificate(matrix, rhs, [1.0, 1.0])
        self.assertTrue(result.midpoint_controlled)
        self.assertTrue(result.is_certified)
        self.assertGreaterEqual(result.narrowness_margin, 0.0)

    def test_rachek_midpoint_criterion_is_only_sufficient(self):
        matrix = ip.Interval([[[2, 4], [-2, 2]], [[-2, 2], [2, 4]]])
        rhs = ip.Interval([[[1, 5]], [[1, 5]]])
        result = ip.controlled_midpoint_certificate(matrix, rhs, [1.0, 1.0])
        self.assertTrue(result.midpoint_controlled)
        self.assertFalse(result.is_certified)

    def test_orthant_emptiness_and_formal_intersection(self):
        matrix = ip.Interval([[[2, 3], [4, 6]], [[1, 2], [1, 2]]])
        rhs = ip.Interval([[[1, 3]], [[1, 2]]])
        excluded = ip.controlled_orthant_emptiness_certificate(matrix, rhs, sample_count=4)
        self.assertTrue(excluded.is_certified)
        self.assertIn((1, 1), excluded.excluded_orthants)
        self.assertIn((-1, -1), excluded.excluded_orthants)

        point_matrix = ip.Interval([[[2, 2], [0, 0]], [[0, 0], [2, 2]]])
        point_rhs = ip.Interval([[[2, 2]], [[4, 4]]])
        formal = ip.formal_intersection_certificate(point_matrix, point_rhs)
        self.assertTrue(formal.is_certified)
        np.testing.assert_allclose(formal.formal_solutions[0], [1.0, 2.0])


class Chapter5RecognitionFunctionalCertificates(unittest.TestCase):
    def test_functional_signs_agree_with_membership(self):
        matrix, rhs = regular_two_dimensional_system()
        points = [[0.0, 0.0], [0.5, 0.0], [8.0, 8.0]]
        united = ip.recognition_functional_certificate(matrix, rhs, points)
        self.assertTrue(united.is_certified)
        self.assertEqual(united.agreements, len(points))
        tolerance = ip.recognition_functional_certificate(
            matrix, rhs, points, kind=ip.TOLERANCE_SOLUTION_SET
        )
        self.assertTrue(tolerance.is_certified)
        distribution = ip.ae_distribution_from_kind('united', 2, 2)
        ae_functional = ip.recognition_functional_certificate(
            matrix, rhs, points, kind='ae', distribution=distribution
        )
        self.assertTrue(ae_functional.is_certified)

    def test_controlled_functional_sign_matches_controlled_predicate(self):
        matrix, rhs = book_symmetric_system()
        result = ip.recognition_functional_certificate(
            matrix, rhs, [[1.0, 1.0], [0.0, 0.0]], kind=ip.CONTROLLED_SOLUTION_SET
        )
        self.assertTrue(result.is_certified)
        self.assertGreater(ip.controlled_recognition_functional(matrix, rhs, [1, 1]), 0.0)

    def test_interior_and_inflation_certificates(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 3)])
        interior = ip.recognizing_functional_interior_certificate(
            matrix, rhs, [1.0], radius=1e-4, samples=4
        )
        self.assertTrue(interior.is_certified)
        inflation = ip.grid_inflation_certificate(matrix, rhs, [[-1.0], [3.0]])
        self.assertTrue(inflation.is_certified)
        self.assertGreater(inflation.inflation, 0.0)


class Chapter5LinkedParameterCertificates(unittest.TestCase):
    def test_linked_systems_are_contained_in_unrestricted_set(self):
        matrix = ip.Interval([[[-1, 1], [-1, 1]], [[-1, 1], [-1, 1]]])
        rhs = ip.Interval([[[0, 2]], [[0, 2]]])
        for kind in (ip.SYMMETRIC_LINK, ip.SKEW_SYMMETRIC_LINK, ip.PERSYMMETRIC_LINK):
            result = ip.linked_system_certificate(matrix, rhs, kind, sample_count=4)
            self.assertTrue(result.is_certified)
        toeplitz_matrix = ip.Interval([[[1, 3], [0, 2]], [[0, 2], [1, 3]]])
        toeplitz = ip.linked_system_certificate(
            toeplitz_matrix, rhs, ip.TOEPLITZ_LINK, sample_count=4
        )
        self.assertTrue(toeplitz.is_certified)
        self.assertEqual(toeplitz.link_kind, ip.TOEPLITZ_LINK)

    def test_endpoint_right_hand_sides_enclose_interior_samples(self):
        matrix = ip.Interval([[[1, 1], [0, 1]], [[0, 1], [-4, -1]]])
        rhs = ip.Interval([[[0, 2]], [[0, 2]]])
        result = ip.symmetric_endpoint_rhs_certificate(matrix, rhs, sample_count=4)
        self.assertTrue(result.is_certified)
        self.assertEqual(result.sampled_endpoint_rhs, 4)

    def test_affine_link_certificate(self):
        matrix = ip.Interval([[[2, 4], [-1, 1]], [[-1, 1], [2, 4]]])
        rhs = ip.Interval([[[1, 3]], [[1, 3]]])
        center = np.array([[3.0, 0.0], [0.0, 3.0]])
        coefficient = np.array([[1.0, 0.0], [0.0, 1.0]])
        result = ip.affine_link_certificate(
            matrix,
            rhs,
            center,
            [coefficient],
            np.array([2.0, 2.0]),
            np.array([[1.0], [1.0]]),
            [[-1.0, 1.0]],
            sample_count=4,
        )
        self.assertTrue(result.is_certified)
        self.assertLessEqual(result.maximum_system_violation, 1e-10)


class Chapter5AxialSectionCertificates(unittest.TestCase):
    def test_inverse_branch_solves_scalar_inclusion_exactly(self):
        result = ip.solve_scalar_interval_inclusion(
            ip.Interval(2, 3), ip.Interval(4, 6), sample_count=4
        )
        self.assertTrue(result.used_inverse)
        self.assertFalse(result.used_sign_split)
        self.assertTrue(result.is_certified)
        np.testing.assert_allclose(result.intervals[0], (2.0, 2.0))

    def test_sign_split_branch_covers_both_sides_of_zero(self):
        result = ip.solve_scalar_interval_inclusion(
            ip.Interval(-2, 3), ip.Interval(-1, 6), sample_count=4
        )
        self.assertTrue(result.used_sign_split)
        self.assertTrue(result.is_certified)
        self.assertEqual(len(result.intervals), 2)

    def test_coordinate_section_intersects_all_equations(self):
        matrix = ip.Interval([[[2.5, 3.5], [0, 0]], [[0, 0], [2.5, 3.5]]])
        rhs = ip.Interval([[[1, 2]], [[1, 2]]])
        result = ip.coordinate_section_certificate(
            matrix, rhs, 0, [0.5], sample_count=4
        )
        self.assertTrue(result.is_certified)
        self.assertAlmostEqual(result.section_bounds[0], 0.4)
        self.assertAlmostEqual(result.section_bounds[1], 2.0 / 3.5)
        self.assertTrue(all(item.is_certified for item in result.scalar_inclusions))

    def test_coordinate_section_detects_incompatible_fixed_coordinate(self):
        matrix = ip.Interval([[[2.5, 3.5], [0, 0]], [[0, 0], [2.5, 3.5]]])
        rhs = ip.Interval([[[1, 2]], [[1, 2]]])
        result = ip.coordinate_section_certificate(
            matrix, rhs, 0, [1.0], sample_count=4
        )
        self.assertFalse(result.is_certified)
        self.assertEqual(result.sampled_points_checked, 0)


class Chapter5PreliminaryEstimateCertificates(unittest.TestCase):
    def test_neumann_h_matrix_and_beck_boxes_enclose_samples(self):
        matrix, rhs = regular_two_dimensional_system()
        neumann = ip.neumann_solution_box_certificate(matrix, rhs, sample_count=4)
        self.assertTrue(neumann.is_certified)
        self.assertLess(neumann.residual_norm, 1.0)

        h_matrix = ip.Interval([[[3, 4], [-1, 0]], [[-1, 0], [3, 4]]])
        h_rhs = ip.Interval([[[0, 2]], [[0, 2]]])
        comparison = ip.h_matrix_solution_box_certificate(
            h_matrix, h_rhs, sample_count=4
        )
        self.assertTrue(comparison.comparison_is_m_matrix)
        self.assertTrue(comparison.is_certified)

        beck = ip.beck_solution_box_certificate(matrix, rhs, sample_count=4)
        self.assertTrue(beck.is_certified)
        self.assertTrue(np.all(beck.delta >= 0.0))


class Chapter5PublicExports(unittest.TestCase):
    def test_all_new_certificates_are_exported(self):
        exported = (
            'quantifier_membership_certificate',
            'extremal_inequality_certificate',
            'beck_nickel_vertex_certificate',
            'jansson_alternative_certificate',
            'unbounded_direction_certificate',
            'connected_solution_samples_certificate',
            'full_rank_rectangular_bound_certificate',
            'is_controlled_solution',
            'lakeev_noskov_decomposition_certificate',
            'controlled_midpoint_certificate',
            'controlled_orthant_emptiness_certificate',
            'formal_intersection_certificate',
            'united_recognition_functional',
            'tolerance_recognition_functional',
            'controlled_recognition_functional',
            'ae_recognition_functional',
            'recognition_functional_certificate',
            'recognizing_functional_interior_certificate',
            'grid_inflation_certificate',
            'sample_linked_system',
            'linked_system_certificate',
            'symmetric_endpoint_rhs_certificate',
            'affine_link_certificate',
            'solve_scalar_interval_inclusion',
            'coordinate_section_certificate',
            'neumann_solution_box_certificate',
            'h_matrix_solution_box_certificate',
            'beck_solution_box_certificate',
        )
        for name in exported:
            self.assertTrue(callable(getattr(ip, name)), name)
        self.assertEqual(ip.TOEPLITZ_LINK, 'toeplitz')


if __name__ == '__main__':
    unittest.main()
