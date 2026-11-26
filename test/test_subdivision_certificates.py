"""Characterization tests for certified PSS/PPS interruption (Shary §9.8)."""

import copy
import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip
from intvalpy.linear.subdivision_certificates import enclosure_bounds


def shary_two_dimensional_system():
    """A row-homogeneous benchmark system with an exactly known hull."""
    return ip.Shary_system(2)


def refining_three_dimensional_system():
    """A regular system where PSS refines the vertex hull over many steps."""
    midpoint = [
        [1.690525703800356, -0.4659373705408328, 0.0328201636785844],
        [0.40751628299650783, -0.7889230286257386, 0.00206557290594813],
        [-0.0008903858579313628, -1.7547243063454208, 1.0176580056634932],
    ]
    radius = [
        [0.0900747773879324, 0.09381434609501395, 0.025732239179358175],
        [0.07579490612951274, 0.03920346227874705, 0.03641236180088199],
        [0.21798621187361858, 0.08318704678378318, 0.018582135793055763],
    ]
    rhs_midpoint = [0.2744599237599636, -1.5265245318698402, 1.6506996911864755]
    rhs_radius = [0.030867107091271606, 0.07742798865727762, 0.4058144441522224]
    matrix = ip.asinterval([
        [
            ip.Interval(midpoint[i][j] - radius[i][j], midpoint[i][j] + radius[i][j])
            for j in range(3)
        ]
        for i in range(3)
    ])
    rhs = ip.asinterval([
        ip.Interval(rhs_midpoint[i] - rhs_radius[i], rhs_midpoint[i] + rhs_radius[i])
        for i in range(3)
    ])
    return matrix, rhs


def interval_pairs(box):
    """Return endpoint pairs of an interval vector in their stored order."""
    return enclosure_bounds(box).reshape(-1, 2)


class SubdivisionMethodTests(unittest.TestCase):
    def test_pss_selector_is_descriptive(self):
        self.assertEqual(ip.PSS_SUBDIVISION, 'PSS: solution subdivision')

    def test_pps_selector_is_descriptive(self):
        self.assertEqual(ip.PPS_SUBDIVISION, 'PPS: parameter subdivision')

    def test_method_catalogue_has_both_selectors(self):
        self.assertEqual(
            ip.SUBDIVISION_METHODS,
            (ip.PSS_SUBDIVISION, ip.PPS_SUBDIVISION),
        )

    def test_unknown_method_is_rejected_by_certificate_builder(self):
        matrix, rhs = shary_two_dimensional_system()
        with self.assertRaisesRegex(ValueError, 'unknown subdivision method'):
            ip.certified_subdivision_enclosure(matrix, rhs, method='unknown')

    def test_unknown_method_is_rejected_by_dataclass(self):
        matrix, rhs = shary_two_dimensional_system()
        result = ip.certified_pss(matrix, rhs, maxiter=2)
        with self.assertRaisesRegex(ValueError, 'unknown subdivision method'):
            replace(result, method='unknown')


class SubdivisionValidationTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = shary_two_dimensional_system()

    def test_nonpositive_iteration_budget_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'maxiter must be positive'):
            ip.certified_pss(self.matrix, self.rhs, maxiter=0)

    def test_negative_solver_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            ip.certified_pss(self.matrix, self.rhs, tolerance=-1.0)

    def test_negative_optimality_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'optimality tolerance'):
            ip.certified_pps(self.matrix, self.rhs, optimality_tolerance=-1.0)

    def test_nonpositive_trace_limit_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'trace_limit must be positive'):
            ip.certified_pss(self.matrix, self.rhs, trace_limit=0)

    def test_nonpositive_dimension_limit_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'final_dimension_limit'):
            ip.certified_pss(self.matrix, self.rhs, final_dimension_limit=0)

    def test_component_out_of_range_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'component index'):
            ip.certified_pss(self.matrix, self.rhs, nu=2)

    def test_step_rejects_nonpositive_budget(self):
        with self.assertRaisesRegex(ValueError, 'iteration budget must be positive'):
            ip.SubdivisionStep(0, self.rhs, 1.0, False)

    def test_step_rejects_negative_width(self):
        with self.assertRaisesRegex(ValueError, 'width cannot be negative'):
            ip.SubdivisionStep(1, self.rhs, -1.0, False)

    def test_certificate_rejects_nonpositive_budget(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2)
        with self.assertRaisesRegex(ValueError, 'iteration budget must be positive'):
            replace(result, iteration_budget=0)

    def test_certificate_rejects_negative_component(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2)
        with self.assertRaisesRegex(ValueError, 'component index cannot be negative'):
            replace(result, component=-1)

    def test_final_claim_requires_enumeration_support(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2)
        with self.assertRaisesRegex(ValueError, 'final guarantee requires'):
            replace(result, is_sequentially_guaranteed=False)

    def test_subset_check_rejects_negative_tolerance(self):
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            ip.is_enclosure_subset(self.rhs, self.rhs, tolerance=-1.0)


class EnclosureUtilityTests(unittest.TestCase):
    def test_scalar_interval_bounds_are_a_single_pair(self):
        scalar = ip.Interval(0.5, 1.5)
        np.testing.assert_allclose(enclosure_bounds(scalar), [[0.5, 1.5]])

    def test_vector_interval_bounds_preserve_order(self):
        vector = ip.Interval([1.0, 3.0], [2.0, 4.0])
        np.testing.assert_allclose(enclosure_bounds(vector), [[1.0, 2.0], [3.0, 4.0]])

    def test_subset_of_itself_is_true(self):
        box = ip.Interval([1.0, 3.0], [2.0, 4.0])
        self.assertTrue(ip.is_enclosure_subset(box, box))

    def test_shifted_inner_box_is_not_a_subset(self):
        inner = ip.Interval([0.5, 3.0], [2.0, 4.0])
        outer = ip.Interval([1.0, 3.0], [2.0, 4.0])
        self.assertFalse(ip.is_enclosure_subset(inner, outer))

    def test_shape_mismatch_is_not_a_subset(self):
        scalar = ip.Interval(1.0, 2.0)
        vector = ip.Interval([1.0, 3.0], [2.0, 4.0])
        self.assertFalse(ip.is_enclosure_subset(scalar, vector))

    def test_precomputed_endpoint_array_is_accepted(self):
        inner = np.array([[1.0, 2.0], [3.0, 4.0]])
        outer = np.array([[0.0, 2.5], [2.5, 4.5]])
        self.assertTrue(ip.is_enclosure_subset(inner, outer))


class SharySubdivisionTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = shary_two_dimensional_system()

    def test_pss_certificate_claims_sequential_and_final_guarantee(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2)
        self.assertEqual(result.method, ip.PSS_SUBDIVISION)
        self.assertTrue(result.is_sequentially_guaranteed)
        self.assertTrue(result.contains_reference_hull)
        self.assertTrue(result.is_finally_guaranteed)

    def test_pps_certificate_claims_sequential_and_final_guarantee(self):
        result = ip.certified_pps(self.matrix, self.rhs, maxiter=2)
        self.assertEqual(result.method, ip.PPS_SUBDIVISION)
        self.assertTrue(result.is_sequentially_guaranteed)
        self.assertTrue(result.is_finally_guaranteed)

    def test_enumeration_guarantee_is_recorded(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2)
        self.assertIsNotNone(result.enumeration_guarantee)
        self.assertTrue(result.enumeration_guarantee.is_finally_guaranteed)
        self.assertEqual(result.enumeration_guarantee.processed_cells, 4)

    def test_history_records_each_requested_budget(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=3, trace_limit=2)
        self.assertEqual([step.iteration_budget for step in result.history], [1, 2, 3])

    def test_first_step_is_not_a_subset_second_one_is(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2)
        self.assertFalse(result.history[0].is_subset_of_previous)
        self.assertTrue(result.history[1].is_subset_of_previous)

    def test_monotonicity_flag_ignores_first_step(self):
        result = ip.certified_pps(self.matrix, self.rhs, maxiter=2)
        self.assertTrue(result.is_monotone)
        np.testing.assert_allclose(result.max_width, 8.695652173913045, rtol=1e-9)

    def test_final_enclosure_is_inside_the_initial_estimator(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2)
        self.assertTrue(result.is_subset_of_initial)

    def test_witness_hull_is_contained_in_the_interrupt(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2)
        self.assertTrue(result.contains_witness_hull)
        self.assertIsNotNone(result.initial_enclosure)

    def test_optimal_hull_is_matched_within_optimality_tolerance(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2)
        self.assertAlmostEqual(result.optimality_tolerance, 1e-6)
        self.assertTrue(ip.is_enclosure_subset(
            result.reference_hull, result.enclosure, result.optimality_tolerance
        ))

    def test_single_component_interrupt_uses_a_scalar_interval(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2, nu=0)
        self.assertEqual(result.component, 0)
        self.assertEqual(interval_pairs(result.enclosure).shape, (1, 2))
        self.assertTrue(result.is_finally_guaranteed)

    def test_disabling_final_verification_drops_final_guarantee(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2, verify_final=False)
        self.assertIsNone(result.reference_hull)
        self.assertIsNone(result.enumeration_guarantee)
        self.assertTrue(result.is_sequentially_guaranteed)
        self.assertFalse(result.is_finally_guaranteed)

    def test_dimension_limit_disables_final_verification(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=2,
                                  final_dimension_limit=1)
        self.assertIsNone(result.reference_hull)
        self.assertFalse(result.is_finally_guaranteed)


class RefinementSubdivisionTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = refining_three_dimensional_system()

    def test_early_pss_interrupt_guarantees_only_sequential_estimate(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=1)
        self.assertTrue(result.is_sequentially_guaranteed)
        self.assertFalse(result.is_finally_guaranteed)

    def test_longer_pss_interrupt_remains_sequential_but_not_optimal(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=10, trace_limit=3)
        self.assertTrue(result.is_sequentially_guaranteed)
        self.assertFalse(result.contains_reference_hull)
        self.assertFalse(result.is_finally_guaranteed)

    def test_pss_width_decreases_with_a_larger_budget(self):
        early = ip.certified_pss(self.matrix, self.rhs, maxiter=1)
        late = ip.certified_pss(self.matrix, self.rhs, maxiter=10, trace_limit=3)
        self.assertLess(late.max_width, early.max_width)

    def test_pps_reaches_the_final_hull(self):
        result = ip.certified_pps(self.matrix, self.rhs, maxiter=2, trace_limit=2)
        self.assertTrue(result.is_sequentially_guaranteed)
        self.assertTrue(result.contains_reference_hull)
        self.assertTrue(result.is_finally_guaranteed)

    def test_trace_limit_caps_the_number_of_replayed_budgets(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=10, trace_limit=2)
        self.assertEqual([step.iteration_budget for step in result.history], [1, 2, 10])

    def test_every_interrupt_contains_the_vertex_hull(self):
        result = ip.certified_pss(self.matrix, self.rhs, maxiter=10, trace_limit=3)
        self.assertTrue(all(
            ip.is_enclosure_subset(
                result.reference_hull, step.enclosure, result.optimality_tolerance
            )
            for step in result.history
        ))


class SubdivisionPublicApiTests(unittest.TestCase):
    def test_new_symbols_are_exported(self):
        for exported in (
            ip.PSS_SUBDIVISION,
            ip.PPS_SUBDIVISION,
            ip.SUBDIVISION_METHODS,
            ip.SubdivisionStep,
            ip.SubdivisionGuarantee,
            ip.enclosure_bounds,
            ip.is_enclosure_subset,
            ip.certified_subdivision_enclosure,
            ip.certified_pss,
            ip.certified_pps,
        ):
            self.assertIsNotNone(exported)


class ProofCarryingSubdivisionGuaranteeTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.rhs = shary_two_dimensional_system()
        self.certificate = ip.proof_carrying_pss(self.matrix, self.rhs, maxiter=2)

    def test_pss_guarantee_is_a_generic_certificate(self):
        self.assertIsInstance(self.certificate, ip.Certificate)
        self.assertEqual(
            self.certificate.claim, ip.SUBDIVISION_GUARANTEE_CLAIM
        )
        self.assertEqual(
            self.certificate.checker_version, ip.CERTIFICATE_CHECKER_VERSION
        )

    def test_exact_checker_accepts_sequential_and_final_flags(self):
        report = self.certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.certificate.is_sequentially_guaranteed)
        self.assertTrue(self.certificate.is_finally_guaranteed)
        self.assertTrue(self.certificate.is_certified)

    def test_pps_guarantee_is_proof_carrying_too(self):
        certificate = ip.proof_carrying_pps(self.matrix, self.rhs, maxiter=2)
        self.assertTrue(certificate.is_certified, certificate.check().errors)

    def test_single_component_guarantee_is_certified(self):
        certificate = ip.proof_carrying_pss(
            self.matrix, self.rhs, maxiter=2, nu=0
        )
        self.assertTrue(certificate.is_certified, certificate.check().errors)

    def test_early_three_dimensional_interrupt_is_sequentially_certified(self):
        matrix, rhs = refining_three_dimensional_system()
        certificate = ip.proof_carrying_pss(
            matrix, rhs, maxiter=1, trace_limit=1
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(certificate.is_sequentially_guaranteed)
        self.assertFalse(certificate.is_finally_guaranteed)
        self.assertTrue(certificate.is_certified)

    def test_tampered_history_bound_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['history_bounds'][-1][0][0] = '100'
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('does not match', ' '.join(report.errors))
        self.assertFalse(certificate.is_certified)

    def test_tampered_enumeration_witness_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        cells = proof['inputs']['enumeration_certificate']['proof']['inputs'][
            'cell_certificates'
        ]
        cells[3]['proof']['witness']['point'][0] = '10'
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('solution hull', ' '.join(report.errors))

    def test_changed_initial_bounds_with_stale_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['initial_bounds'][0][0] = '0'
        certificate = replace(self.certificate, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_incompatible_checker_version_is_rejected(self):
        certificate = replace(self.certificate, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_subdivision_proof(
            self.certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))

    def test_disabled_final_verification_is_not_certified(self):
        certificate = ip.proof_carrying_pss(
            self.matrix, self.rhs, maxiter=2, verify_final=False
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('solution hull', ' '.join(report.errors))
        self.assertFalse(certificate.is_certified)

    def test_noncanonical_budget_trace_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['iteration_budgets'] = [2, 1]
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('canonical increasing trace', ' '.join(report.errors))

    def test_method_mismatch_is_rejected(self):
        certificate = replace(
            self.certificate, method=ip.PPS_SUBDIVISION
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('method', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
