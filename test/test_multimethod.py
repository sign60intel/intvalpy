"""Characterization tests for the certified multi-method scheme (end of §7.7)."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip
from intvalpy.linear.preconditioning import vertex_solutions


def example_7_5_1():
    matrix = ip.asinterval(
        [
            [ip.Interval(2, 4), ip.Interval(-2, 1)],
            [ip.Interval(-1, 2), ip.Interval(2, 4)],
        ]
    )
    right_hand_side = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
    return matrix, right_hand_side


def nondiagonal_system():
    matrix = ip.asinterval(
        [
            [ip.Interval(3.8, 4.2), ip.Interval(0.8, 1.2)],
            [ip.Interval(0.8, 1.2), ip.Interval(3.8, 4.2)],
        ]
    )
    right_hand_side = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
    return matrix, right_hand_side


def endpoint_pairs(box):
    return [
        (float(box[index].a), float(box[index].b))
        for index in range(len(box))
    ]


def point_inside(box, point, tolerance=1e-12):
    return all(
        float(box[index].a) - tolerance <= point[index] <= float(box[index].b) + tolerance
        for index in range(len(box))
    )


class NotWorseRelationTests(unittest.TestCase):
    def setUp(self):
        self.box = ip.asinterval([ip.Interval(0, 2), ip.Interval(1, 3)])
        self.points = np.array([[0.25, 1.5], [1.75, 2.5]])

    def test_subset_with_covered_witnesses_is_not_worse(self):
        candidate = ip.asinterval([ip.Interval(0.25, 1.75), ip.Interval(1.5, 2.5)])
        certificate = ip.not_worse_certificate(self.box, candidate, self.points)
        self.assertTrue(certificate.is_subset)
        self.assertEqual(certificate.witness_failures, 0)
        self.assertTrue(certificate.is_not_worse)

    def test_superset_is_not_certified(self):
        candidate = ip.asinterval([ip.Interval(-1, 3), ip.Interval(1, 3)])
        certificate = ip.not_worse_certificate(self.box, candidate, self.points)
        self.assertFalse(certificate.is_subset)
        self.assertFalse(certificate.is_not_worse)

    def test_witness_outside_candidate_blocks_certification(self):
        candidate = ip.asinterval([ip.Interval(0.5, 2), ip.Interval(1, 3)])
        certificate = ip.not_worse_certificate(self.box, candidate, self.points)
        self.assertTrue(certificate.is_subset)
        self.assertEqual(certificate.witness_failures, 1)
        self.assertFalse(certificate.is_not_worse)

    def test_boolean_wrapper_matches_certificate(self):
        candidate = ip.asinterval([ip.Interval(0.25, 1.75), ip.Interval(1.5, 2.5)])
        self.assertEqual(
            ip.enclosure_is_not_worse(self.box, candidate, self.points),
            ip.not_worse_certificate(self.box, candidate, self.points).is_not_worse,
        )

    def test_tolerance_allows_endpoint_roundoff(self):
        candidate = ip.asinterval([ip.Interval(0.0 + 1e-13, 2.0 - 1e-13), ip.Interval(1, 3)])
        certificate = ip.not_worse_certificate(self.box, candidate, tolerance=1e-9)
        self.assertTrue(certificate.is_not_worse)

    def test_certificate_rejects_not_worse_without_subset(self):
        with self.assertRaisesRegex(ValueError, 'requires subset'):
            ip.NotWorseCertificate(False, 2, 0, True, 1e-12)

    def test_certificate_rejects_not_worse_with_witness_failure(self):
        with self.assertRaisesRegex(ValueError, 'requires witness coverage'):
            ip.NotWorseCertificate(True, 2, 1, True, 1e-12)

    def test_certificate_rejects_negative_counts(self):
        with self.assertRaisesRegex(ValueError, 'cannot be negative'):
            ip.NotWorseCertificate(True, -1, 0, False, 1e-12)

    def test_certificate_rejects_failures_exceeding_witnesses(self):
        with self.assertRaisesRegex(ValueError, 'cannot exceed'):
            ip.NotWorseCertificate(True, 1, 2, False, 1e-12)

    def test_certificate_rejects_negative_tolerance(self):
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            ip.NotWorseCertificate(True, 0, 0, True, -1.0)


class EnclosureHelperTests(unittest.TestCase):
    def test_box_endpoints_are_numeric_pairs(self):
        box = ip.asinterval([ip.Interval(0, 2), ip.Interval(1, 3)])
        np.testing.assert_allclose(ip.box_endpoints(box), [[0.0, 2.0], [1.0, 3.0]])

    def test_total_width_matches_endpoint_differences(self):
        box = ip.asinterval([ip.Interval(0, 2), ip.Interval(1, 3)])
        self.assertEqual(ip.total_width(box), 4.0)

    def test_points_in_box_counts_outliers(self):
        box = ip.asinterval([ip.Interval(0, 2)])
        points = np.array([[-0.1], [1.0], [2.1]])
        self.assertEqual(ip.points_in_box(points, box, 1e-12), 2)

    def test_points_in_box_without_witnesses_returns_zero(self):
        box = ip.asinterval([ip.Interval(0, 2)])
        self.assertEqual(ip.points_in_box(None, box, 1e-12), 0)

    def test_intersect_boxes_is_componentwise(self):
        first = ip.asinterval([ip.Interval(0, 2), ip.Interval(1, 5)])
        second = ip.asinterval([ip.Interval(1, 4), ip.Interval(0, 3)])
        np.testing.assert_allclose(
            ip.box_endpoints(ip.intersect_boxes(first, second)), [[1, 2], [1, 3]]
        )

    def test_intersect_boxes_returns_none_for_disjoint_coordinate(self):
        first = ip.asinterval([ip.Interval(0, 1)])
        second = ip.asinterval([ip.Interval(2, 3)])
        self.assertIsNone(ip.intersect_boxes(first, second))

    def test_gauss_enclosure_matches_library_procedure(self):
        matrix, rhs = example_7_5_1()
        preconditioned = ip.certified_hbr(matrix, rhs)
        actual = ip.gauss_enclosure(
            preconditioned.preconditioned_matrix, preconditioned.preconditioned_rhs
        )
        expected = ip.Gauss(
            preconditioned.preconditioned_matrix, preconditioned.preconditioned_rhs
        )
        for index in range(len(expected)):
            self.assertAlmostEqual(float(actual[index].a), float(expected[index].a))
            self.assertAlmostEqual(float(actual[index].b), float(expected[index].b))


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        self.previous = ip.asinterval([ip.Interval(0, 2)])
        self.points = np.array([[0.5], [1.5]])

    def test_subset_is_accepted_without_clipping(self):
        candidate = ip.asinterval([ip.Interval(0.25, 1.75)])
        box, certificate, clipped = ip.project_not_worse(
            self.previous, candidate, self.points
        )
        self.assertFalse(clipped)
        self.assertTrue(certificate.is_not_worse)
        self.assertEqual(float(box[0].a), 0.25)

    def test_wider_candidate_is_clipped_to_previous(self):
        candidate = ip.asinterval([ip.Interval(-1, 3)])
        box, certificate, clipped = ip.project_not_worse(
            self.previous, candidate, self.points
        )
        self.assertTrue(clipped)
        self.assertTrue(certificate.is_not_worse)
        self.assertEqual(endpoint_pairs(box), endpoint_pairs(self.previous))

    def test_intersection_can_tighten_both_boxes(self):
        previous = ip.asinterval([ip.Interval(0, 2)])
        candidate = ip.asinterval([ip.Interval(1, 3)])
        box, certificate, clipped = ip.project_not_worse(
            previous, candidate, np.array([[1.5]])
        )
        self.assertTrue(clipped)
        self.assertTrue(certificate.is_not_worse)
        self.assertEqual(endpoint_pairs(box), [(1.0, 2.0)])

    def test_witness_losing_candidate_is_rejected(self):
        candidate = ip.asinterval([ip.Interval(0.75, 2)])
        box, certificate, clipped = ip.project_not_worse(
            self.previous, candidate, self.points
        )
        self.assertFalse(clipped)
        self.assertFalse(certificate.is_not_worse)
        self.assertEqual(endpoint_pairs(box), endpoint_pairs(self.previous))

    def test_disjoint_candidate_is_rejected(self):
        candidate = ip.asinterval([ip.Interval(3, 4)])
        box, certificate, clipped = ip.project_not_worse(
            self.previous, candidate, None
        )
        self.assertFalse(clipped)
        self.assertFalse(certificate.is_not_worse)
        self.assertEqual(endpoint_pairs(box), endpoint_pairs(self.previous))


class CertifiedMultiMethodTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()

    def test_scheme_runs_hbr_then_gauss_seidel_then_gauss(self):
        result = ip.certified_multimethod(self.matrix, self.rhs)
        self.assertEqual(
            tuple(step.method for step in result.steps),
            (ip.HBR_METHOD, ip.GAUSS_SEIDEL_METHOD, ip.GAUSS_METHOD),
        )

    def test_every_step_is_certified_not_worse(self):
        result = ip.certified_multimethod(self.matrix, self.rhs)
        self.assertTrue(all(step.certificate.is_not_worse for step in result.steps))
        self.assertTrue(result.is_monotone)
        self.assertTrue(result.is_certified)

    def test_diagonal_midpoint_keeps_the_optimal_hbr_enclosure(self):
        result = ip.certified_multimethod(self.matrix, self.rhs)
        hbr = ip.certified_hbr(self.matrix, self.rhs)
        self.assertTrue(all(
            round(float(a[0]), 9) == round(float(b[0]), 9)
            and round(float(a[1]), 9) == round(float(b[1]), 9)
            for a, b in zip(endpoint_pairs(result.enclosure), endpoint_pairs(hbr.enclosure))
        ))

    def test_final_box_covers_all_vertex_witnesses(self):
        result = ip.certified_multimethod(self.matrix, self.rhs)
        points = vertex_solutions(
            result.hbr.preconditioned_matrix, result.hbr.preconditioned_rhs
        )
        self.assertEqual(result.witness_count, len(points))
        self.assertEqual(result.witness_failures, 0)
        self.assertTrue(all(point_inside(result.enclosure, point) for point in points))

    def test_widths_never_increase(self):
        result = ip.certified_multimethod(self.matrix, self.rhs)
        widths = [step.width_after for step in result.steps if step.width_before is not None]
        self.assertTrue(all(width <= result.steps[0].width_after + 1e-12 for width in widths))
        self.assertGreaterEqual(result.total_width_reduction, 0.0)

    def test_wider_raw_methods_are_clipped(self):
        result = ip.certified_multimethod(self.matrix, self.rhs)
        self.assertTrue(result.steps[1].used_intersection)
        self.assertTrue(result.steps[2].used_intersection)

    def test_nondiagonal_midpoint_is_tightened(self):
        matrix, rhs = nondiagonal_system()
        result = ip.certified_multimethod(matrix, rhs, preconditioner=np.eye(2))
        self.assertLess(result.steps[1].width_after, result.steps[0].width_after)
        self.assertLess(result.steps[2].width_after, result.steps[0].width_after)
        self.assertGreater(result.total_width_reduction, 0.0)

    def test_nondiagonal_midpoint_is_fully_certified(self):
        matrix, rhs = nondiagonal_system()
        result = ip.certified_multimethod(matrix, rhs, preconditioner=np.eye(2))
        self.assertTrue(result.is_certified)
        self.assertTrue(all(step.certificate.is_not_worse for step in result.steps))

    def test_gauss_seidel_steps_can_be_disabled(self):
        result = ip.certified_multimethod(
            self.matrix, self.rhs, gauss_seidel_steps=0
        )
        self.assertEqual(
            tuple(step.method for step in result.steps),
            (ip.HBR_METHOD, ip.GAUSS_METHOD),
        )

    def test_gauss_can_be_disabled(self):
        result = ip.certified_multimethod(self.matrix, self.rhs, use_gauss=False)
        self.assertEqual(
            tuple(step.method for step in result.steps),
            (ip.HBR_METHOD, ip.GAUSS_SEIDEL_METHOD),
        )

    def test_only_hbr_remains_when_both_refinements_are_disabled(self):
        result = ip.certified_multimethod(
            self.matrix, self.rhs, gauss_seidel_steps=0, use_gauss=False
        )
        self.assertEqual(len(result.steps), 1)
        self.assertEqual(result.total_width_reduction, 0.0)

    def test_witness_checks_can_be_disabled(self):
        result = ip.certified_multimethod(self.matrix, self.rhs, check_witnesses=False)
        self.assertEqual(result.witness_count, 0)
        self.assertEqual(result.witness_failures, 0)
        self.assertTrue(result.is_certified)

    def test_non_h_matrix_is_rejected(self):
        radius = np.array([
            [0.0, 3.58180218, 1.95040740],
            [3.02233133, 0.0, 1.51256943],
            [0.16779173, 0.33654951, 0.0],
        ])
        matrix = ip.Interval(np.eye(3) - radius, np.eye(3) + radius, sortQ=False)
        rhs = ip.Interval(np.ones(3), 2 * np.ones(3))
        with self.assertRaisesRegex(ValueError, 'inapplicable'):
            ip.certified_multimethod(matrix, rhs, preconditioner=np.eye(3))

    def test_negative_gauss_seidel_step_count_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'cannot be negative'):
            ip.certified_multimethod(self.matrix, self.rhs, gauss_seidel_steps=-1)

    def test_negative_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            ip.certified_multimethod(self.matrix, self.rhs, tolerance=-1.0)

    def test_result_dataclass_rejects_empty_steps(self):
        result = ip.certified_multimethod(self.matrix, self.rhs)
        with self.assertRaisesRegex(ValueError, 'at least one step'):
            replace(result, steps=())

    def test_result_dataclass_rejects_non_hbr_first_step(self):
        result = ip.certified_multimethod(self.matrix, self.rhs)
        with self.assertRaisesRegex(ValueError, 'start with HBR'):
            replace(result, steps=result.steps[1:])


class MultiMethodOptimalityTests(unittest.TestCase):
    def test_optimal_scheme_certificate_for_diagonal_midpoint(self):
        matrix, rhs = example_7_5_1()
        result = ip.certified_multimethod(matrix, rhs)
        certificate = ip.multimethod_optimality_certificate(matrix, rhs, result)
        self.assertTrue(certificate.is_optimal)
        self.assertLess(certificate.error, 1e-12)

    def test_explicit_hull_is_used_when_supplied(self):
        matrix, rhs = example_7_5_1()
        result = ip.certified_multimethod(matrix, rhs)
        exact = ip.asinterval([
            ip.Interval(-1.5714285714285736, 12.571428571428584),
            ip.Interval(-4.571428571428578, 12.428571428571441),
        ])
        certificate = ip.multimethod_optimality_certificate(
            matrix, rhs, result, exact_hull=exact
        )
        self.assertTrue(certificate.is_optimal)
        self.assertEqual(certificate.error, 0.0)

    def test_nonoptimal_scheme_certificate_for_nondiagonal_midpoint(self):
        matrix, rhs = nondiagonal_system()
        result = ip.certified_multimethod(matrix, rhs, preconditioner=np.eye(2))
        certificate = ip.multimethod_optimality_certificate(matrix, rhs, result)
        self.assertFalse(certificate.is_optimal)
        self.assertGreater(certificate.error, 0.0)


class PublicApiTests(unittest.TestCase):
    def test_new_api_is_exported(self):
        for exported in (
            ip.HBR_METHOD,
            ip.GAUSS_SEIDEL_METHOD,
            ip.GAUSS_METHOD,
            ip.MULTIMETHOD_STEPS,
            ip.NotWorseCertificate,
            ip.MultiMethodStep,
            ip.MultiMethodResult,
            ip.box_endpoints,
            ip.total_width,
            ip.points_in_box,
            ip.not_worse_certificate,
            ip.enclosure_is_not_worse,
            ip.intersect_boxes,
            ip.project_not_worse,
            ip.gauss_enclosure,
            ip.certified_multimethod,
            ip.multimethod_optimality_certificate,
        ):
            self.assertIsNotNone(exported)

    def test_step_dataclass_rejects_unknown_method(self):
        result = ip.certified_multimethod(*example_7_5_1())
        with self.assertRaisesRegex(ValueError, 'unknown multi-method step'):
            replace(result.steps[0], method='kravchik')

    def test_step_dataclass_rejects_widening_not_worse_step(self):
        result = ip.certified_multimethod(*example_7_5_1())
        step = result.steps[-1]
        with self.assertRaisesRegex(ValueError, 'cannot widen'):
            replace(step, width_before=step.width_after - 1.0)


if __name__ == '__main__':
    unittest.main()
