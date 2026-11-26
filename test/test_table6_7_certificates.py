"""Tests for the table 6.7 modified refinement certificates."""

import unittest

import numpy as np

import intvalpy as ip


def valid_box():
    """Box with Psi >= 0, matching the tolerance-set setting of §6.7."""
    return [-1.0, -2.0], [2.0, 3.0], [0.5, -0.25], 1.0, 4.0


def monotone_box():
    """Box whose derivative sign is detected on both coordinates."""
    return [1.0, 2.0], [2.0, 3.0], [0.5, -0.25], 1.0, 4.0


class DerivativeExtensionTests(unittest.TestCase):
    def test_interval_extension_reports_increasing_derivative(self):
        bounds = ip.derivative_extension_bounds([1.0], [2.0], [1.0], 10.0, 0.0, 0)
        self.assertGreater(bounds[0], 0.0)
        self.assertGreater(bounds[1], bounds[0])

    def test_interval_extension_reports_decreasing_derivative(self):
        bounds = ip.derivative_extension_bounds(
            [1.0, 2.0], [2.0, 3.0], [0.5, -0.25], 1.0, 4.0, 0
        )
        self.assertLess(bounds[1], 0.0)

    def test_interval_extension_is_unknown_at_crossing(self):
        bounds = ip.derivative_extension_bounds(
            [-1.0], [1.0], [1.0], 0.0, 1.0, 0
        )
        self.assertLess(bounds[0], 0.0)
        self.assertGreater(bounds[1], 0.0)

    def test_out_of_range_coordinate_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.derivative_extension_bounds([1.0], [2.0], [1.0], 10.0, 0.0, 2)

    def test_negative_tolerance_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.derivative_extension_bounds(
                [1.0], [2.0], [1.0], 10.0, 0.0, 0, -1.0
            )


class MonotonicityContractionTests(unittest.TestCase):
    def test_increasing_derivative_contracts_to_left_endpoint(self):
        result = ip.monotonicity_contraction_certificate(
            [1.0], [2.0], [1.0], 10.0, 0.0, 0
        )
        self.assertEqual(result.monotonicity, ip.INCREASING)
        self.assertEqual(result.contracted_endpoint, 1.0)
        self.assertTrue(result.is_contraction_certified)

    def test_decreasing_derivative_contracts_to_right_endpoint(self):
        lower, upper, center, mid, radius = monotone_box()
        result = ip.monotonicity_contraction_certificate(
            lower, upper, center, mid, radius, 0
        )
        self.assertEqual(result.monotonicity, ip.DECREASING)
        self.assertEqual(result.contracted_endpoint, upper[0])
        self.assertTrue(result.is_contraction_certified)

    def test_unknown_sign_leaves_coordinate_unchanged(self):
        result = ip.monotonicity_contraction_certificate(
            [-1.0], [1.0], [1.0], 0.0, 1.0, 0
        )
        self.assertEqual(result.monotonicity, ip.UNKNOWN_MONOTONICITY)
        self.assertIsNone(result.contracted_endpoint)
        self.assertFalse(result.is_contraction_certified)

    def test_zero_width_coordinate_is_not_contracted(self):
        result = ip.monotonicity_contraction_certificate(
            [2.0, 1.0], [2.0, 2.0], [1.0, 1.0], 10.0, 4.0, 0
        )
        self.assertEqual(result.original_interval, (2.0, 2.0))

    def test_sample_free_certification_uses_interval_sign_only(self):
        result = ip.monotonicity_contraction_certificate(
            [1.0], [2.0], [1.0], 10.0, 0.0, 0, sample_count=0
        )
        self.assertTrue(result.is_contraction_certified)
        self.assertEqual(result.samples_checked, 0)


class Table6_7RefinementTests(unittest.TestCase):
    def test_exact_vertex_termination_is_certified(self):
        result = ip.table6_7_refinement(*valid_box())
        self.assertTrue(result.is_sequentially_guaranteed)
        self.assertTrue(result.is_certified)
        self.assertTrue(result.stopped_by_exact_vertex)
        self.assertFalse(result.stopped_by_resources)
        self.assertAlmostEqual(result.lower_bound, result.enumerated_minimum, places=8)

    def test_lower_bound_never_exceeds_enumerated_minimum(self):
        result = ip.table6_7_refinement(*valid_box(), max_steps=1)
        self.assertLessEqual(result.lower_bound, result.enumerated_minimum + 1e-10)
        self.assertTrue(result.is_sequentially_guaranteed)

    def test_accuracy_stopping_reports_sequential_guarantee(self):
        result = ip.table6_7_refinement(*valid_box(), epsilon=10.0)
        self.assertTrue(result.stopped_by_accuracy)
        self.assertTrue(result.is_sequentially_guaranteed)
        self.assertLessEqual(result.lower_bound, result.enumerated_minimum + 1e-10)
        self.assertGreaterEqual(result.upper_bound, result.enumerated_minimum - 1e-10)

    def test_resource_stopping_is_sequentially_guaranteed_but_not_final(self):
        result = ip.table6_7_refinement(*valid_box(), max_steps=0)
        self.assertTrue(result.stopped_by_resources)
        self.assertFalse(result.is_certified)
        self.assertTrue(result.is_sequentially_guaranteed)
        self.assertLessEqual(result.lower_bound, result.enumerated_minimum + 1e-10)

    def test_monotonicity_contraction_is_applied(self):
        result = ip.table6_7_refinement(*monotone_box())
        self.assertGreater(result.monotone_contractions, 0)
        self.assertTrue(result.contraction_verified)
        self.assertTrue(result.is_certified)

    def test_reuse_identity_is_verified_on_every_split(self):
        result = ip.table6_7_refinement(*valid_box())
        self.assertTrue(result.reuse_verified)
        self.assertTrue(all(step.reuse_verified for step in result.steps))

    def test_incident_selection_is_verified(self):
        result = ip.table6_7_refinement(*valid_box())
        self.assertTrue(result.incident_selection_verified)
        self.assertGreater(result.incident_splits, 0)
        self.assertGreaterEqual(result.boxes_processed, result.incident_splits)

    def test_pruning_verification_holds(self):
        result = ip.table6_7_refinement(*monotone_box())
        self.assertTrue(result.pruning_verified)
        self.assertGreaterEqual(result.pruned_records, 0)

    def test_steps_are_auditable(self):
        result = ip.table6_7_refinement(*valid_box())
        self.assertEqual(len(result.steps), result.boxes_processed)
        for step in result.steps:
            self.assertGreaterEqual(step.leading_lower_bound, -np.inf)
            self.assertLessEqual(
                step.leading_after_step, step.incumbent + 1e-10
            )

    def test_minimizer_is_a_box_vertex(self):
        result = ip.table6_7_refinement(*valid_box())
        lower, upper, center, mid, radius = valid_box()
        for value, left, right in zip(result.minimizer, lower, upper):
            self.assertTrue(
                abs(value - left) <= 1e-10 or abs(value - right) <= 1e-10
            )

    def test_exhaustive_check_can_be_disabled(self):
        result = ip.table6_7_refinement(*valid_box(), verify_enumeration=False)
        self.assertIsNone(result.enumerated_minimum)
        self.assertTrue(result.is_certified)

    def test_negative_epsilon_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.table6_7_refinement(*valid_box(), epsilon=-1.0)

    def test_negative_step_budget_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.table6_7_refinement(*valid_box(), max_steps=-1)

    def test_mismatched_dimensions_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.table6_7_refinement([1.0], [2.0, 3.0], [1.0], 1.0, 4.0)

    def test_unordered_box_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.table6_7_refinement([3.0], [2.0], [1.0], 1.0, 4.0)


class Table6_7ContractTests(unittest.TestCase):
    def test_public_exports_are_available(self):
        for name in (
            'INCREASING', 'DECREASING', 'UNKNOWN_MONOTONICITY',
            'derivative_extension_bounds',
            'monotonicity_contraction_certificate',
            'table6_7_refinement',
        ):
            self.assertTrue(hasattr(ip, name), name)
            self.assertTrue(hasattr(ip.linear, name), name)

    def test_table6_7_refines_table6_6_lower_bound(self):
        lower, upper, center, mid, radius = valid_box()
        basic = ip.branch_and_bound_phi(
            lower, upper, center, mid, radius
        )
        modified = ip.table6_7_refinement(lower, upper, center, mid, radius)
        self.assertGreaterEqual(
            modified.lower_bound + 1e-10, basic.lower_bound
        )


if __name__ == '__main__':
    unittest.main()
