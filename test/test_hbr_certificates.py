"""Characterization tests for certified Hansen–Bliek–Rohn estimates (§7.7)."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip


def example_7_5_1():
    matrix = ip.asinterval(
        [
            [ip.Interval(2, 4), ip.Interval(-2, 1)],
            [ip.Interval(-1, 2), ip.Interval(2, 4)],
        ]
    )
    right_hand_side = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
    return matrix, right_hand_side


def endpoint_pairs(box):
    return [
        (float(box[index].a), float(box[index].b))
        for index in range(len(box))
    ]


def nearly_equal_pairs(first, second, places=6):
    return all(
        round(float(a), places) == round(float(b), places)
        for pair_a, pair_b in zip(endpoint_pairs(first), endpoint_pairs(second))
        for a, b in zip(pair_a, pair_b)
    )


class HMatrixWitnessTests(unittest.TestCase):
    def test_comparison_matrix_uses_minimum_magnitude_diagonal(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(3, 4), ip.Interval(-1, 1)],
                [ip.Interval(-0.5, 0.5), ip.Interval(2, 5)],
            ]
        )
        comparison, _, _, _ = ip.h_matrix_witness(matrix)
        np.testing.assert_allclose(comparison, np.array([[3.0, -1.0], [-0.5, 2.0]]))

    def test_witness_vector_is_positive_with_positive_margins(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(3, 4), ip.Interval(-1, 1)],
                [ip.Interval(-0.5, 0.5), ip.Interval(2, 5)],
            ]
        )
        _, _, vector, margins = ip.h_matrix_witness(matrix)
        self.assertTrue(np.all(vector > 0.0))
        self.assertTrue(np.all(margins > 0.0))

    def test_non_h_matrix_has_nonpositive_margins(self):
        radius = np.array([
            [0.0, 3.58180218, 1.95040740],
            [3.02233133, 0.0, 1.51256943],
            [0.16779173, 0.33654951, 0.0],
        ])
        matrix = ip.Interval(
            np.eye(3) - radius, np.eye(3) + radius, sortQ=False
        )
        _, _, _, margins = ip.h_matrix_witness(matrix)
        self.assertFalse(np.all(margins > 0.0))

    def test_singular_comparison_matrix_is_rejected(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(1, 1), ip.Interval(1, 1)],
                [ip.Interval(-1, -1), ip.Interval(-1, -1)],
            ]
        )
        with self.assertRaisesRegex(ValueError, 'singular'):
            ip.h_matrix_witness(matrix)

    def test_parameters_match_formulas_7_50_and_7_51(self):
        matrix, rhs = example_7_5_1()
        result = ip.certified_hbr(matrix, rhs)
        parameters = result.parameters
        comparison = parameters.comparison_matrix
        conditioning_rhs = result.preconditioned_rhs
        magnitudes = np.array(
            [float(conditioning_rhs[index].mag) for index in range(2)]
        )
        np.testing.assert_allclose(parameters.u, np.linalg.inv(comparison) @ magnitudes)
        np.testing.assert_allclose(
            parameters.alpha,
            np.array([float(result.preconditioned_matrix[i, i].mig) for i in range(2)])
            - 1.0 / parameters.d,
        )
        np.testing.assert_allclose(parameters.beta, parameters.u / parameters.d - magnitudes)

    def test_denominator_margins_are_positive_for_an_h_matrix(self):
        matrix, rhs = example_7_5_1()
        parameters = ip.certified_hbr(matrix, rhs).parameters
        self.assertTrue(parameters.is_well_defined)
        self.assertTrue(np.all(parameters.denominator_margins > 0.0))

    def test_negative_tolerance_is_rejected(self):
        matrix, rhs = example_7_5_1()
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            ip.hbr_parameters(ip.precondition_system(matrix, rhs).matrix, rhs, -1.0)


class CertifiedHBRTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()

    def test_enclosure_matches_the_existing_hbr_procedure(self):
        result = ip.certified_hbr(self.matrix, self.rhs)
        self.assertTrue(nearly_equal_pairs(result.enclosure, ip.HBR(self.matrix, self.rhs)))

    def test_h_matrix_and_well_defined_flags_are_set(self):
        parameters = ip.certified_hbr(self.matrix, self.rhs).parameters
        self.assertTrue(parameters.is_h_matrix_certified)
        self.assertTrue(parameters.is_well_defined)

    def test_inverse_midpoint_preconditioning_gives_diagonal_midpoint(self):
        result = ip.certified_hbr(self.matrix, self.rhs)
        self.assertTrue(result.is_midpoint_diagonal)
        self.assertEqual(result.preconditioning.strategy, ip.INVERSE_MIDPOINT_PRECONDITIONING)

    def test_original_condition_7_38_is_certified(self):
        result = ip.certified_hbr(self.matrix, self.rhs)
        self.assertLess(result.preconditioning.spectral_radius_bound, 1.0)
        self.assertTrue(result.preconditioning.is_applicable)

    def test_inclusion_is_certified_on_vertex_witnesses(self):
        result = ip.certified_hbr(self.matrix, self.rhs)
        self.assertTrue(result.is_inclusion_certified)
        self.assertEqual(result.inclusion_witnesses, 64)
        self.assertEqual(result.inclusion_failures, 0)

    def test_witnesses_can_be_disabled_without_losing_the_theorem(self):
        result = ip.certified_hbr(self.matrix, self.rhs, check_witnesses=False)
        self.assertFalse(result.witness_checks_enabled)
        self.assertEqual(result.inclusion_witnesses, 0)
        self.assertTrue(result.is_inclusion_certified)

    def test_custom_identity_preconditioner_exposes_a_nondiagonal_midpoint(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(3.8, 4.2), ip.Interval(0.8, 1.2)],
                [ip.Interval(0.8, 1.2), ip.Interval(3.8, 4.2)],
            ]
        )
        result = ip.certified_hbr(matrix, self.rhs, preconditioner=np.eye(2))
        self.assertFalse(result.is_midpoint_diagonal)
        self.assertEqual(result.preconditioning.strategy, ip.CUSTOM_PRECONDITIONING)

    def test_non_h_matrix_returns_flags_instead_of_an_exception(self):
        radius = np.array([
            [0.0, 3.58180218, 1.95040740],
            [3.02233133, 0.0, 1.51256943],
            [0.16779173, 0.33654951, 0.0],
        ])
        matrix = ip.Interval(np.eye(3) - radius, np.eye(3) + radius, sortQ=False)
        rhs = ip.Interval(np.ones(3), 2 * np.ones(3))
        result = ip.certified_hbr(matrix, rhs, preconditioner=np.eye(3))
        self.assertIsNone(result.enclosure)
        self.assertFalse(result.parameters.is_h_matrix_certified)
        self.assertFalse(result.is_inclusion_certified)

    def test_scalar_system_matches_the_exact_solution_interval(self):
        result = ip.certified_hbr(
            ip.asinterval([[ip.Interval(2, 3)]]),
            ip.asinterval([ip.Interval(1, 2)]),
        )
        self.assertTrue(nearly_equal_pairs(result.enclosure, ip.asinterval([ip.Interval(1 / 3, 1)])))
        self.assertEqual(result.inclusion_witnesses, 4)

    def test_result_dataclass_rejects_inconsistent_inclusion(self):
        result = ip.certified_hbr(self.matrix, self.rhs)
        with self.assertRaisesRegex(ValueError, 'certified estimate'):
            replace(result, enclosure=None, is_inclusion_certified=True, inclusion_witnesses=0)

    def test_result_dataclass_rejects_too_many_failures(self):
        result = ip.certified_hbr(self.matrix, self.rhs)
        with self.assertRaisesRegex(ValueError, 'cannot exceed'):
            replace(result, inclusion_witnesses=2, inclusion_failures=3)


class HBROptimalityTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = example_7_5_1()

    def test_diagonal_midpoint_is_certified_optimal(self):
        result = ip.certified_hbr(self.matrix, self.rhs)
        certificate = ip.hbr_optimality_certificate(self.matrix, self.rhs, result)
        self.assertTrue(certificate.is_midpoint_diagonal)
        self.assertTrue(certificate.is_optimal)
        self.assertLess(certificate.excess_width, 1e-12)

    def test_nondiagonal_midpoint_is_not_certified_optimal(self):
        matrix = ip.asinterval(
            [
                [ip.Interval(3.8, 4.2), ip.Interval(0.8, 1.2)],
                [ip.Interval(0.8, 1.2), ip.Interval(3.8, 4.2)],
            ]
        )
        rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
        result = ip.certified_hbr(matrix, rhs, preconditioner=np.eye(2))
        certificate = ip.hbr_optimality_certificate(matrix, rhs, result)
        self.assertFalse(certificate.is_midpoint_diagonal)
        self.assertFalse(certificate.is_optimal)
        self.assertGreater(certificate.excess_width, 0.0)

    def test_explicit_hull_is_used_when_supplied(self):
        result = ip.certified_hbr(self.matrix, self.rhs)
        exact = ip.asinterval([ip.Interval(-2, 13), ip.Interval(-5, 13)])
        certificate = ip.hbr_optimality_certificate(
            self.matrix, self.rhs, result, exact_hull=exact
        )
        self.assertEqual(certificate.excess_width, 0.0)

    def test_vertex_hull_matches_the_known_optimal_enclosure(self):
        result = ip.certified_hbr(self.matrix, self.rhs)
        hull = ip.vertex_solution_hull(
            result.preconditioned_matrix, result.preconditioned_rhs
        )
        self.assertTrue(nearly_equal_pairs(hull, result.enclosure))

    def test_certificate_dataclass_rejects_optimality_without_diagonal_midpoint(self):
        with self.assertRaisesRegex(ValueError, 'diagonal midpoint'):
            ip.HBROptimalityCertificate(False, True, 0.0, 0.0, 1e-12)

    def test_certificate_dataclass_rejects_negative_tolerance(self):
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            ip.HBROptimalityCertificate(True, True, 0.0, 0.0, -1.0)

    def test_inapplicable_estimate_has_no_optimality_certificate(self):
        radius = np.array([
            [0.0, 3.58180218, 1.95040740],
            [3.02233133, 0.0, 1.51256943],
            [0.16779173, 0.33654951, 0.0],
        ])
        matrix = ip.Interval(np.eye(3) - radius, np.eye(3) + radius, sortQ=False)
        rhs = ip.Interval(np.ones(3), 2 * np.ones(3))
        result = ip.certified_hbr(matrix, rhs, preconditioner=np.eye(3))
        with self.assertRaisesRegex(ValueError, 'inapplicable'):
            ip.hbr_optimality_certificate(matrix, rhs, result)


class HBRRefinementTests(unittest.TestCase):
    @staticmethod
    def nondiagonal_result():
        matrix = ip.asinterval(
            [
                [ip.Interval(3.8, 4.2), ip.Interval(0.8, 1.2)],
                [ip.Interval(0.8, 1.2), ip.Interval(3.8, 4.2)],
            ]
        )
        rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
        return ip.certified_hbr(matrix, rhs, preconditioner=np.eye(2))

    def test_refinement_is_a_certified_subset_for_nondiagonal_midpoint(self):
        result = self.nondiagonal_result()
        refined = ip.refine_hbr_enclosure(result, steps=2)
        self.assertTrue(refined.is_subset)
        self.assertEqual(refined.witness_failures, 0)
        self.assertTrue(refined.is_refinement_certified)
        self.assertEqual(refined.steps, 2)

    def test_refinement_tightens_every_component(self):
        result = self.nondiagonal_result()
        refined = ip.refine_hbr_enclosure(result, steps=2)
        original_widths = np.asarray(result.enclosure.wid, dtype=float)
        refined_widths = np.asarray(refined.enclosure.wid, dtype=float)
        self.assertTrue(np.all(refined_widths < original_widths))

    def test_single_gauss_seidel_step_is_allowed(self):
        result = self.nondiagonal_result()
        refined = ip.refine_hbr_enclosure(result, steps=1)
        self.assertEqual(refined.steps, 1)
        self.assertEqual(refined.witness_failures, 0)
        self.assertLess(
            float(sum(refined.enclosure.wid)), float(sum(result.enclosure.wid))
        )
        self.assertFalse(refined.is_refinement_certified)

    def test_optimal_enclosure_is_not_refined(self):
        matrix, rhs = example_7_5_1()
        result = ip.certified_hbr(matrix, rhs)
        refined = ip.refine_hbr_enclosure(result, steps=2)
        self.assertFalse(refined.is_subset)
        self.assertFalse(refined.is_refinement_certified)
        self.assertEqual(refined.witness_failures, 0)

    def test_refinement_rejects_nonpositive_step_count(self):
        result = self.nondiagonal_result()
        with self.assertRaisesRegex(ValueError, 'at least one step'):
            ip.refine_hbr_enclosure(result, steps=0)

    def test_inapplicable_estimate_cannot_be_refined(self):
        radius = np.array([
            [0.0, 3.58180218, 1.95040740],
            [3.02233133, 0.0, 1.51256943],
            [0.16779173, 0.33654951, 0.0],
        ])
        matrix = ip.Interval(np.eye(3) - radius, np.eye(3) + radius, sortQ=False)
        rhs = ip.Interval(np.ones(3), 2 * np.ones(3))
        result = ip.certified_hbr(matrix, rhs, preconditioner=np.eye(3))
        with self.assertRaisesRegex(ValueError, 'inapplicable'):
            ip.refine_hbr_enclosure(result)

    def test_refinement_dataclass_requires_subset_for_certification(self):
        with self.assertRaisesRegex(ValueError, 'subset and witness checks'):
            ip.HBRRefinementResult(
                ip.asinterval([ip.Interval(0, 1)]), 1, False, 0, True
            )

    def test_refinement_dataclass_rejects_negative_failures(self):
        with self.assertRaisesRegex(ValueError, 'cannot be negative'):
            ip.HBRRefinementResult(
                ip.asinterval([ip.Interval(0, 1)]), 1, True, -1, False
            )


class PublicApiTests(unittest.TestCase):
    def test_new_api_is_exported(self):
        for exported in (
            ip.HBRParameters,
            ip.HBRResult,
            ip.HBROptimalityCertificate,
            ip.HBRRefinementResult,
            ip.h_matrix_witness,
            ip.hbr_parameters,
            ip.certified_hbr,
            ip.hbr_optimality_certificate,
            ip.refine_hbr_enclosure,
            ip.vertex_solution_hull,
        ):
            self.assertIsNotNone(exported)


if __name__ == '__main__':
    unittest.main()
