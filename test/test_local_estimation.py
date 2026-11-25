"""Characterization tests for Shary §7.8 local estimating procedures."""

import unittest

import numpy as np

import intvalpy as ip


def component_bounds(box):
    return [
        (float(box[index].a), float(box[index].b))
        for index in range(len(box))
    ]


class LocalEstimationModeTests(unittest.TestCase):
    def test_modes_are_enumerated(self):
        self.assertEqual(
            ip.LOCAL_ESTIMATION_MODES,
            (ip.SIMPLE_LOCAL_ESTIMATION, ip.PROPAGATED_LOCAL_ESTIMATION),
        )

    def test_result_rejects_unknown_mode(self):
        with self.assertRaises(ValueError):
            ip.LocEstResult(ip.asinterval([ip.Interval(0, 1)]), False, 'global')

    def test_nonempty_result_requires_an_enclosure(self):
        with self.assertRaises(ValueError):
            ip.LocEstResult(None, False, ip.PROPAGATED_LOCAL_ESTIMATION)

    def test_empty_result_rejects_an_enclosure(self):
        with self.assertRaises(ValueError):
            ip.LocEstResult(
                ip.asinterval([ip.Interval(0, 1)]),
                True,
                ip.SIMPLE_LOCAL_ESTIMATION,
            )

    def test_empty_component_requires_an_empty_result(self):
        with self.assertRaises(ValueError):
            ip.LocEstResult(
                ip.asinterval([ip.Interval(0, 1)]),
                False,
                ip.PROPAGATED_LOCAL_ESTIMATION,
                0,
            )


class LocalEnclosureTests(unittest.TestCase):
    def setUp(self):
        self.matrix = ip.asinterval(
            [
                [ip.Interval(2, 3), ip.Interval(-1, 0)],
                [ip.Interval(0, 1), ip.Interval(3, 4)],
            ]
        )
        self.rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)])
        self.box = ip.asinterval(
            [ip.Interval(0.1, 2), ip.Interval(0.3, 0.5)]
        )

    def test_simple_result_intersects_the_global_enclosure(self):
        result = ip.local_estimation_simple(self.matrix, self.rhs, self.box)
        global_enclosure = ip.Gauss(self.matrix, self.rhs)
        expected = ip.intersection(global_enclosure, self.box)
        self.assertEqual(component_bounds(result.enclosure), component_bounds(expected))

    def test_simple_result_is_inside_the_restricting_box(self):
        result = ip.local_estimation_simple(self.matrix, self.rhs, self.box)
        self.assertTrue(
            ip.estimation_holds(
                self.box, result.enclosure, ip.INTERNAL_ESTIMATION
            )
        )

    def test_propagated_result_has_expected_endpoints(self):
        result = ip.local_estimation_propagated(self.matrix, self.rhs, self.box)
        bounds = component_bounds(result.enclosure)
        self.assertAlmostEqual(bounds[0][0], 1.0 / 3.0)
        self.assertAlmostEqual(bounds[0][1], 1.25)
        self.assertAlmostEqual(bounds[1][0], 0.3)
        self.assertAlmostEqual(bounds[1][1], 0.5)

    def test_propagated_result_is_tighter_than_simple_result(self):
        simple = ip.local_estimation_simple(self.matrix, self.rhs, self.box)
        propagated = ip.local_estimation_propagated(self.matrix, self.rhs, self.box)
        self.assertTrue(
            ip.estimation_holds(
                propagated.enclosure, simple.enclosure, ip.EXTERNAL_ESTIMATION
            )
        )
        self.assertLess(
            float(sum(propagated.enclosure.wid)), float(sum(simple.enclosure.wid))
        )

    def test_dispatch_selects_the_requested_mode(self):
        simple = ip.local_estimation(
            self.matrix, self.rhs, self.box, ip.SIMPLE_LOCAL_ESTIMATION
        )
        propagated = ip.local_estimation(
            self.matrix, self.rhs, self.box, ip.PROPAGATED_LOCAL_ESTIMATION
        )
        self.assertEqual(simple.mode, ip.SIMPLE_LOCAL_ESTIMATION)
        self.assertEqual(propagated.mode, ip.PROPAGATED_LOCAL_ESTIMATION)

    def test_dispatch_rejects_unknown_mode(self):
        with self.assertRaises(ValueError):
            ip.local_estimation(self.matrix, self.rhs, self.box, 'global')

    def test_empty_intersection_is_detected_by_both_modes(self):
        distant_box = ip.asinterval(
            [ip.Interval(5, 6), ip.Interval(5, 6)]
        )
        for mode in ip.LOCAL_ESTIMATION_MODES:
            with self.subTest(mode=mode):
                result = ip.local_estimation(
                    self.matrix, self.rhs, distant_box, mode
                )
                self.assertTrue(result.is_empty)
                self.assertIsNone(result.enclosure)

    def test_propagated_reports_the_empty_component(self):
        distant_box = ip.asinterval(
            [ip.Interval(5, 6), ip.Interval(5, 6)]
        )
        result = ip.local_estimation_propagated(
            self.matrix, self.rhs, distant_box
        )
        self.assertEqual(result.empty_component, 1)

    def test_one_dimensional_system_matches_the_interval_solution(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(4, 6)])
        box = ip.asinterval([ip.Interval(1.5, 2.5)])
        result = ip.local_estimation_propagated(matrix, rhs, box)
        self.assertEqual(component_bounds(result.enclosure), [(1.5, 2.5)])

    def test_custom_enclosure_is_used_by_the_simple_procedure(self):
        wide = ip.asinterval([ip.Interval(-10, 10), ip.Interval(-10, 10)])
        result = ip.local_estimation_simple(
            self.matrix, self.rhs, self.box, lambda matrix, rhs: wide
        )
        self.assertEqual(component_bounds(result.enclosure), component_bounds(self.box))


class LocalEstimationCertificateTests(unittest.TestCase):
    def setUp(self):
        self.matrix = ip.asinterval(
            [
                [ip.Interval(2, 3), ip.Interval(-1, 0)],
                [ip.Interval(0, 1), ip.Interval(3, 4)],
            ]
        )
        self.rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)])
        self.box = ip.asinterval(
            [ip.Interval(0.1, 2), ip.Interval(0.3, 0.5)]
        )

    def test_propagated_enclosure_covers_sampled_solutions(self):
        result = ip.local_estimation_propagated(self.matrix, self.rhs, self.box)
        certificate = ip.verify_local_estimation(
            self.matrix, self.rhs, self.box, result
        )
        self.assertTrue(certificate.is_inclusion_certified)
        self.assertGreater(certificate.sampled_solutions, 0)
        self.assertFalse(certificate.is_vacuous)

    def test_simple_enclosure_covers_sampled_solutions(self):
        result = ip.local_estimation_simple(self.matrix, self.rhs, self.box)
        certificate = ip.verify_local_estimation(
            self.matrix, self.rhs, self.box, result
        )
        self.assertTrue(certificate.is_inclusion_certified)

    def test_propagated_procedure_is_monotone_in_the_restricting_box(self):
        result = ip.local_estimation_propagated(self.matrix, self.rhs, self.box)
        certificate = ip.verify_local_estimation(
            self.matrix, self.rhs, self.box, result
        )
        self.assertTrue(certificate.is_monotone)
        self.assertEqual(certificate.mode, ip.PROPAGATED_LOCAL_ESTIMATION)

    def test_simple_procedure_is_monotone_in_the_restricting_box(self):
        result = ip.local_estimation_simple(self.matrix, self.rhs, self.box)
        certificate = ip.verify_local_estimation(
            self.matrix, self.rhs, self.box, result
        )
        self.assertTrue(certificate.is_monotone)
        self.assertEqual(certificate.mode, ip.SIMPLE_LOCAL_ESTIMATION)

    def test_empty_result_is_trivially_inclusion_certified(self):
        distant_box = ip.asinterval(
            [ip.Interval(5, 6), ip.Interval(5, 6)]
        )
        result = ip.local_estimation_propagated(
            self.matrix, self.rhs, distant_box
        )
        certificate = ip.verify_local_estimation(
            self.matrix, self.rhs, distant_box, result
        )
        self.assertTrue(certificate.is_inclusion_certified)
        self.assertTrue(certificate.is_monotone)

    def test_no_sampled_solution_in_an_overestimated_part_is_flagged(self):
        overestimated_box = ip.asinterval(
            [ip.Interval(1.3, 1.5), ip.Interval(0.3, 0.5)]
        )
        result = ip.local_estimation_simple(
            self.matrix, self.rhs, overestimated_box
        )
        certificate = ip.verify_local_estimation(
            self.matrix, self.rhs, overestimated_box, result
        )
        self.assertTrue(certificate.is_vacuous)
        self.assertEqual(certificate.sampled_solutions, 0)


class LocalOptimalityTests(unittest.TestCase):
    def setUp(self):
        self.rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)])
        self.box = ip.asinterval(
            [ip.Interval(0.1, 2), ip.Interval(0.3, 0.5)]
        )
        self.diagonal_matrix = ip.asinterval(
            [
                [ip.Interval(2, 3), ip.Interval(0, 0)],
                [ip.Interval(0, 0), ip.Interval(3, 4)],
            ]
        )

    def test_diagonal_hull_matches_the_exact_component_quotient(self):
        hull = ip.diagonal_local_hull(self.diagonal_matrix, self.rhs, self.box)
        bounds = component_bounds(hull)
        self.assertAlmostEqual(bounds[0][0], 1.0 / 3.0)
        self.assertAlmostEqual(bounds[0][1], 1.0)
        self.assertAlmostEqual(bounds[1][0], 0.5)
        self.assertAlmostEqual(bounds[1][1], 0.5)

    def test_diagonal_hull_is_contained_in_the_restricting_box(self):
        hull = ip.diagonal_local_hull(self.diagonal_matrix, self.rhs, self.box)
        self.assertTrue(ip.estimation_holds(self.box, hull, ip.INTERNAL_ESTIMATION))

    def test_diagonal_hull_rejects_an_off_diagonal_matrix(self):
        nondiagonal = ip.asinterval(
            [
                [ip.Interval(2, 3), ip.Interval(-1, 0)],
                [ip.Interval(0, 1), ip.Interval(3, 4)],
            ]
        )
        with self.assertRaises(ValueError):
            ip.diagonal_local_hull(nondiagonal, self.rhs, self.box)

    def test_diagonal_hull_rejects_a_zero_diagonal(self):
        singular = ip.asinterval(
            [
                [ip.Interval(-1, 1), ip.Interval(0, 0)],
                [ip.Interval(0, 0), ip.Interval(3, 4)],
            ]
        )
        with self.assertRaises(ValueError):
            ip.diagonal_local_hull(singular, self.rhs, self.box)

    def test_propagated_enclosure_is_optimal_for_a_diagonal_system(self):
        result = ip.local_estimation_propagated(
            self.diagonal_matrix, self.rhs, self.box
        )
        certificate = ip.local_optimality_certificate(
            self.diagonal_matrix, self.rhs, self.box, result
        )
        self.assertTrue(certificate.is_optimal)
        self.assertEqual(certificate.excess_width, 0.0)
        self.assertEqual(certificate.hausdorff_error, 0.0)

    def test_explicit_hull_quantifies_overestimation(self):
        nondiagonal = ip.asinterval(
            [
                [ip.Interval(2, 3), ip.Interval(-1, 0)],
                [ip.Interval(0, 1), ip.Interval(3, 4)],
            ]
        )
        exact_hull = ip.asinterval(
            [
                ip.Interval(1.0 / 3.0, 1.25),
                ip.Interval(0.3076923077, 0.5),
            ]
        )
        simple = ip.local_estimation_simple(nondiagonal, self.rhs, self.box)
        propagated = ip.local_estimation_propagated(
            nondiagonal, self.rhs, self.box
        )
        simple_certificate = ip.local_optimality_certificate(
            nondiagonal, self.rhs, self.box, simple, exact_hull
        )
        propagated_certificate = ip.local_optimality_certificate(
            nondiagonal, self.rhs, self.box, propagated, exact_hull
        )
        self.assertFalse(simple_certificate.is_optimal)
        self.assertFalse(propagated_certificate.is_optimal)
        self.assertGreater(simple_certificate.excess_width, 0.0)
        self.assertLess(
            propagated_certificate.excess_width, simple_certificate.excess_width
        )

    def test_empty_enclosure_has_no_optimality_certificate(self):
        distant_box = ip.asinterval(
            [ip.Interval(5, 6), ip.Interval(5, 6)]
        )
        result = ip.local_estimation_propagated(
            self.diagonal_matrix, self.rhs, distant_box
        )
        with self.assertRaises(ValueError):
            ip.local_optimality_certificate(
                self.diagonal_matrix, self.rhs, distant_box, result
            )


class LocalEstimationValidationTests(unittest.TestCase):
    def test_nonsquare_matrix_is_rejected(self):
        matrix = ip.asinterval(
            [[ip.Interval(1, 2), ip.Interval(0, 1)]]
        )
        with self.assertRaises(ValueError):
            ip.local_estimation_propagated(
                matrix, ip.asinterval([ip.Interval(1, 2)]),
                ip.asinterval([ip.Interval(0, 1)])
            )

    def test_right_hand_side_dimension_is_checked(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        with self.assertRaises(ValueError):
            ip.local_estimation_propagated(
                matrix,
                ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)]),
                ip.asinterval([ip.Interval(0, 2)]),
            )

    def test_restricting_box_dimension_is_checked(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        with self.assertRaises(ValueError):
            ip.local_estimation_simple(
                matrix,
                ip.asinterval([ip.Interval(1, 2)]),
                ip.asinterval([ip.Interval(0, 1), ip.Interval(0, 1)]),
            )

    def test_empty_restricting_box_is_rejected(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        empty = ip.intersection(
            ip.asinterval([ip.Interval(0, 1)]),
            ip.asinterval([ip.Interval(2, 3)]),
        )
        with self.assertRaises(ValueError):
            ip.local_estimation_propagated(
                matrix, ip.asinterval([ip.Interval(1, 2)]), empty
            )

    def test_zero_pivot_column_is_rejected(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(0, 0), ip.Interval(1, 2)],
                [ip.Interval(0, 0), ip.Interval(1, 2)],
            ]
        )
        with self.assertRaises(ValueError):
            ip.local_estimation_propagated(
                matrix,
                ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)]),
                ip.asinterval([ip.Interval(0, 2), ip.Interval(0, 3)]),
            )

    def test_fractional_endpoints_are_not_truncated(self):
        box = ip.asinterval([ip.Interval(1, 2), ip.Interval(0.3, 0.5)])
        self.assertTrue(
            ip.estimation_holds(box, box, ip.EXTERNAL_ESTIMATION)
        )
        self.assertAlmostEqual(float(box[1].b), 0.5)


class PublicApiTests(unittest.TestCase):
    def test_new_api_is_exported(self):
        for exported in (
            ip.SIMPLE_LOCAL_ESTIMATION,
            ip.PROPAGATED_LOCAL_ESTIMATION,
            ip.LocEstResult,
            ip.LocalEstimationCertificate,
            ip.LocalOptimalityCertificate,
            ip.local_estimation_simple,
            ip.local_estimation_propagated,
            ip.local_estimation,
            ip.verify_local_estimation,
            ip.diagonal_local_hull,
            ip.local_optimality_certificate,
        ):
            self.assertIsNotNone(exported)


if __name__ == '__main__':
    unittest.main()
