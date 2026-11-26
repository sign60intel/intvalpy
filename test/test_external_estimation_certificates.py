"""Characterization tests for Shary chapter 9 certificates."""

import unittest

import numpy as np

import intvalpy as ip


def regular_system():
    """A regular two-dimensional system with sign-definite eigenvalue columns."""
    matrix = ip.asinterval([
        [ip.Interval(2.0, 3.0), ip.Interval(-2.0, -1.0)],
        [ip.Interval(1.0, 2.0), ip.Interval(3.0, 4.0)],
    ])
    rhs = ip.asinterval([ip.Interval(1.0, 2.0), ip.Interval(3.0, 4.0)])
    return matrix, rhs


def diagonal_system():
    """A positive diagonal system with strictly positive inverse entries."""
    matrix = ip.asinterval([
        [ip.Interval(2.0, 3.0), ip.Interval(0.0, 0.0)],
        [ip.Interval(0.0, 0.0), ip.Interval(2.0, 3.0)],
    ])
    rhs = ip.asinterval([ip.Interval(1.0, 2.0), ip.Interval(3.0, 4.0)])
    return matrix, rhs


def symmetric_system():
    """A regular symmetric interval system with a linked off-diagonal pair."""
    off_diagonal = ip.Interval(-0.5, -0.2)
    diagonal = ip.Interval(2.0, 3.0)
    matrix = ip.asinterval([
        [diagonal, off_diagonal],
        [off_diagonal, diagonal],
    ])
    rhs = ip.asinterval([ip.Interval(1.0, 2.0), ip.Interval(1.0, 2.0)])
    return matrix, rhs


class ExternalEstimationApiTests(unittest.TestCase):
    def test_new_symbols_are_exported(self):
        for exported in (
            ip.MATRIX_ENDPOINT_SPLIT,
            ip.RIGHT_HAND_SIDE_ENDPOINT_SPLIT,
            ip.ENDPOINT_SPLIT_KINDS,
            ip.PassiveEnumerationCertificate,
            ip.JanssonGraphCertificate,
            ip.RohnExtremalCertificate,
            ip.PssBranchCertificate,
            ip.OmegaLowerBoundCertificate,
            ip.SignDefiniteBoxCertificate,
            ip.LocalEstimatorMonotonicityCertificate,
            ip.BaseEstimatorCertificate,
            ip.ParameterEndpointSplitCertificate,
            ip.DerivativeSignCertificate,
            ip.DerivativeWeightedSplitCertificate,
            ip.RohnControlCertificate,
            ip.DiscardRecordCertificate,
            ip.LinkedSymmetricSplitCertificate,
            ip.passive_enumeration_certificate,
            ip.jansson_graph_certificate,
            ip.rohn_extremal_solution_certificate,
            ip.pss_branch_certificate,
            ip.omega_lower_bound_certificate,
            ip.sign_definite_box_certificate,
            ip.local_estimator_monotonicity_certificate,
            ip.base_estimator_certificate,
            ip.parameter_endpoint_split_certificate,
            ip.derivative_sign_certificate,
            ip.derivative_weighted_split_certificate,
            ip.rohn_control_certificate,
            ip.discard_record_certificate,
            ip.symmetric_link_split_certificate,
        ):
            self.assertIsNotNone(exported)

    def test_endpoint_split_kinds_are_descriptive(self):
        self.assertEqual(ip.MATRIX_ENDPOINT_SPLIT, 'matrix')
        self.assertEqual(ip.RIGHT_HAND_SIDE_ENDPOINT_SPLIT, 'right_hand_side')
        self.assertEqual(ip.ENDPOINT_SPLIT_KINDS, (
            ip.MATRIX_ENDPOINT_SPLIT,
            ip.RIGHT_HAND_SIDE_ENDPOINT_SPLIT,
        ))


class PassiveEnumerationTests(unittest.TestCase):
    def test_exhaustive_enumeration_has_a_finite_hull(self):
        matrix, rhs = regular_system()
        certificate = ip.passive_enumeration_certificate(matrix, rhs)
        self.assertEqual(certificate.enumerated_cells, 4)
        self.assertEqual(certificate.decided_cells, 4)
        self.assertGreater(certificate.feasible_cells, 0)
        self.assertTrue(certificate.is_exhaustive)
        self.assertTrue(certificate.is_finally_guaranteed)
        self.assertIsNotNone(certificate.hull)
        self.assertTrue(certificate.is_certified)

    def test_partial_enumeration_is_not_final(self):
        matrix, rhs = regular_system()
        certificate = ip.passive_enumeration_certificate(matrix, rhs, max_cells=2)
        self.assertEqual(certificate.enumerated_cells, 2)
        self.assertFalse(certificate.is_exhaustive)
        self.assertFalse(certificate.is_finally_guaranteed)

    def test_invalid_sample_count_is_rejected(self):
        matrix, rhs = regular_system()
        with self.assertRaisesRegex(ValueError, 'sample_count must be positive'):
            ip.passive_enumeration_certificate(matrix, rhs, sample_count=0)


class JanssonGraphTests(unittest.TestCase):
    def test_feasible_orthants_form_a_connected_graph(self):
        matrix, rhs = regular_system()
        certificate = ip.jansson_graph_certificate(matrix, rhs)
        self.assertGreater(len(certificate.feasible_patterns), 0)
        self.assertEqual(certificate.components, 1)
        self.assertGreaterEqual(certificate.edge_count, 0)
        self.assertTrue(certificate.is_connected)
        self.assertTrue(certificate.is_certified)
        self.assertTrue(certificate.is_finally_guaranteed)

    def test_partial_graph_is_not_finally_guaranteed(self):
        matrix, rhs = regular_system()
        certificate = ip.jansson_graph_certificate(matrix, rhs, max_cells=2)
        self.assertFalse(certificate.is_finally_guaranteed)
        self.assertLessEqual(certificate.components, 1)


class RohnExtremalTests(unittest.TestCase):
    def test_all_sign_pairs_are_solved_and_extremal(self):
        matrix, rhs = regular_system()
        certificate = ip.rohn_extremal_solution_certificate(matrix, rhs)
        self.assertEqual(certificate.sign_pairs, 16)
        self.assertEqual(certificate.solved_systems, 16)
        self.assertLess(certificate.maximum_extremality_residual, 1e-8)
        self.assertTrue(certificate.is_exhaustive)
        self.assertTrue(certificate.is_finally_guaranteed)
        self.assertTrue(certificate.is_certified)

    def test_dimension_limit_is_enforced(self):
        matrix, rhs = regular_system()
        with self.assertRaisesRegex(ValueError, 'dimension limit'):
            ip.rohn_extremal_solution_certificate(matrix, rhs, dimension_limit=1)


class PssBranchTests(unittest.TestCase):
    def test_widest_component_is_bisected(self):
        parameter_box = ip.asinterval([ip.Interval(0.0, 4.0), ip.Interval(-2.0, 2.0)])
        certificate = ip.pss_branch_certificate(parameter_box)
        self.assertEqual(certificate.split_component, 0)
        self.assertAlmostEqual(certificate.split_point, 2.0)
        self.assertAlmostEqual(certificate.maximum_width_ratio, 0.5)
        self.assertTrue(certificate.children_inside_parent)
        self.assertTrue(certificate.children_cover_parent)
        self.assertEqual(certificate.leaf_count, 2)
        self.assertTrue(certificate.is_certified)

    def test_zero_split_is_used_for_an_interval_crossing_zero(self):
        parameter_box = ip.Interval(-2.0, 2.0)
        certificate = ip.pss_branch_certificate(parameter_box, use_zero_split=True)
        self.assertAlmostEqual(certificate.split_point, 0.0)
        self.assertTrue(certificate.is_certified)

    def test_invalid_depth_is_rejected(self):
        parameter_box = ip.Interval(0.0, 2.0)
        with self.assertRaisesRegex(ValueError, 'depth must be positive'):
            ip.pss_branch_certificate(parameter_box, depth=0)


class OmegaLowerBoundTests(unittest.TestCase):
    def test_lower_bound_is_not_above_point_witnesses(self):
        matrix, rhs = regular_system()
        initial_box = ip.Gauss(matrix, rhs)
        certificate = ip.omega_lower_bound_certificate(
            matrix, rhs, ip.Interval(0.2, 1.0), 0, initial_box=initial_box
        )
        self.assertTrue(certificate.is_finite)
        self.assertGreater(certificate.sampled_solutions, 0)
        self.assertEqual(certificate.violations, 0)
        self.assertTrue(certificate.is_certified)
        self.assertGreaterEqual(
            certificate.lower_bound, float(_component(initial_box, 0).a) - 1e-9
        )

    def test_wrong_component_is_rejected(self):
        matrix, rhs = regular_system()
        with self.assertRaisesRegex(ValueError, 'component index'):
            ip.omega_lower_bound_certificate(matrix, rhs, ip.Interval(1.0, 2.0), 2)


def _component(box, index):
    return box[index]


class SignDefiniteBoxTests(unittest.TestCase):
    def test_positive_box_has_two_decided_orthant_bounds(self):
        matrix, rhs = regular_system()
        certificate = ip.sign_definite_box_certificate(
            matrix, rhs, ip.Interval(0.5, 1.5), 0
        )
        self.assertTrue(certificate.is_sign_definite)
        self.assertTrue(
            np.isfinite(certificate.negative_orthant_bound)
            or np.isfinite(certificate.positive_orthant_bound)
        )
        self.assertTrue(np.isfinite(certificate.lower_bound))
        self.assertGreaterEqual(
            certificate.lower_bound, certificate.reference_lower_bound - 1e-9
        )
        self.assertTrue(certificate.is_certified)

    def test_zero_interior_disables_certification(self):
        matrix, rhs = regular_system()
        certificate = ip.sign_definite_box_certificate(
            matrix, rhs, ip.Interval(-1.0, 1.0), 0
        )
        self.assertFalse(certificate.is_sign_definite)
        self.assertFalse(certificate.is_certified)


class LocalEstimatorTests(unittest.TestCase):
    def test_nested_box_does_not_lower_the_local_bound(self):
        matrix, rhs = regular_system()
        parent_box = ip.asinterval([ip.Interval(-3.0, 3.0), ip.Interval(-3.0, 3.0)])
        child_box = ip.asinterval([ip.Interval(0.0, 2.0), ip.Interval(0.0, 2.0)])
        certificate = ip.local_estimator_monotonicity_certificate(
            matrix, rhs, parent_box, child_box, 0
        )
        self.assertTrue(certificate.child_inside_parent)
        self.assertTrue(certificate.is_monotone)
        self.assertTrue(certificate.is_certified)

    def test_non_nested_box_is_not_certified(self):
        matrix, rhs = regular_system()
        parent_box = ip.asinterval([ip.Interval(0.0, 2.0), ip.Interval(0.0, 2.0)])
        child_box = ip.asinterval([ip.Interval(-3.0, 3.0), ip.Interval(-3.0, 3.0)])
        certificate = ip.local_estimator_monotonicity_certificate(
            matrix, rhs, parent_box, child_box, 0
        )
        self.assertFalse(certificate.child_inside_parent)
        self.assertFalse(certificate.is_certified)


class BaseEstimatorTests(unittest.TestCase):
    def test_gauss_satisfies_sampled_conditions(self):
        matrix, rhs = regular_system()
        certificate = ip.base_estimator_certificate(matrix, rhs, 0)
        self.assertGreater(certificate.sampled_nested_pairs, 0)
        self.assertEqual(certificate.monotonicity_violations, 0)
        self.assertGreater(certificate.sampled_point_systems, 0)
        self.assertLess(certificate.maximum_exactness_error, 1e-7)
        self.assertTrue(certificate.is_monotone)
        self.assertTrue(certificate.is_exact_on_samples)
        self.assertTrue(certificate.is_certified)

    def test_invalid_component_is_rejected(self):
        matrix, rhs = regular_system()
        with self.assertRaisesRegex(ValueError, 'component index'):
            ip.base_estimator_certificate(matrix, rhs, 3)


class ParameterEndpointSplitTests(unittest.TestCase):
    def test_matrix_element_splits_to_both_endpoints(self):
        matrix, rhs = regular_system()
        certificate = ip.parameter_endpoint_split_certificate(
            matrix, rhs, ip.MATRIX_ENDPOINT_SPLIT, (0, 0)
        )
        self.assertEqual(certificate.parent_endpoints, (2.0, 3.0))
        self.assertEqual(certificate.child_endpoints, ((2.0, 2.0), (3.0, 3.0)))
        self.assertTrue(certificate.is_certified)

    def test_right_hand_side_element_splits_to_both_endpoints(self):
        matrix, rhs = regular_system()
        certificate = ip.parameter_endpoint_split_certificate(
            matrix, rhs, ip.RIGHT_HAND_SIDE_ENDPOINT_SPLIT, (1,)
        )
        self.assertEqual(certificate.parent_endpoints, (3.0, 4.0))
        self.assertTrue(certificate.is_certified)

    def test_unknown_split_kind_is_rejected(self):
        matrix, rhs = regular_system()
        with self.assertRaisesRegex(ValueError, 'unknown endpoint split kind'):
            ip.parameter_endpoint_split_certificate(matrix, rhs, 'unknown', (0,))


class DerivativeCertificateTests(unittest.TestCase):
    def test_positive_diagonal_freezes_rhs_endpoints(self):
        matrix, rhs = diagonal_system()
        certificate = ip.derivative_sign_certificate(matrix, rhs, 0)
        self.assertEqual(certificate.frozen_rhs_entries, 2)
        self.assertTrue(certificate.is_frozen)
        self.assertGreater(certificate.sampled_solutions, 0)
        self.assertEqual(certificate.containment_failures, 0)
        self.assertTrue(certificate.is_certified)

    def test_derivative_enclosures_have_system_shape(self):
        matrix, rhs = regular_system()
        certificate = ip.derivative_sign_certificate(matrix, rhs, 1)
        self.assertEqual(certificate.matrix_derivatives.shape, (2, 2))
        self.assertEqual(len(certificate.rhs_derivatives), 2)

    def test_weighted_split_uses_finite_products(self):
        matrix, rhs = regular_system()
        certificate = ip.derivative_weighted_split_certificate(matrix, rhs, 0)
        self.assertEqual(certificate.matrix_weights.shape, (2, 2))
        self.assertEqual(certificate.rhs_weights.shape, (2,))
        self.assertTrue(certificate.is_certified)


class RohnControlTests(unittest.TestCase):
    def test_point_endpoint_sign_pair_has_consistent_control_record(self):
        matrix, rhs = regular_system()
        certificate = ip.rohn_control_certificate(matrix, rhs, (1, 1), (1, -1))
        np.testing.assert_array_equal(
            certificate.control_matrix, np.array([[1, -1], [1, -1]])
        )
        self.assertTrue(certificate.is_consistent)
        self.assertEqual(certificate.endpoint_violations, 0)
        self.assertTrue(certificate.is_certified)

    def test_invalid_sign_vector_is_rejected(self):
        matrix, rhs = regular_system()
        with self.assertRaisesRegex(ValueError, 'plus and minus one'):
            ip.rohn_control_certificate(matrix, rhs, (0, 1), (1, 1))


class DiscardRecordTests(unittest.TestCase):
    def test_records_above_reference_are_discarded(self):
        certificate = ip.discard_record_certificate(
            [('best', -1.0), ('middle', 2.0), ('worst', 5.0)], -1.0
        )
        self.assertEqual(certificate.discarded_count, 2)
        self.assertTrue(certificate.reference_attained)
        self.assertTrue(certificate.is_certified)

    def test_missing_reference_record_is_not_certified(self):
        certificate = ip.discard_record_certificate(
            [('middle', 2.0), ('worst', 5.0)], -1.0
        )
        self.assertFalse(certificate.reference_attained)
        self.assertFalse(certificate.is_certified)


class LinkedSymmetricSplitTests(unittest.TestCase):
    def test_symmetric_pair_split_covers_all_sampled_witnesses(self):
        matrix, rhs = symmetric_system()
        certificate = ip.symmetric_link_split_certificate(matrix, rhs, (0, 1))
        self.assertTrue(certificate.children_symmetric)
        self.assertTrue(certificate.children_cover_parent)
        self.assertTrue(certificate.endpoint_rhs_certified)
        self.assertGreater(certificate.witnesses_checked, 0)
        self.assertEqual(certificate.witnesses_covered, certificate.witnesses_checked)
        self.assertTrue(certificate.is_certified)

    def test_asymmetric_pair_is_rejected(self):
        matrix = ip.asinterval([
            [ip.Interval(2.0, 3.0), ip.Interval(-0.5, -0.2)],
            [ip.Interval(-0.6, -0.3), ip.Interval(2.0, 3.0)],
        ])
        rhs = ip.asinterval([ip.Interval(1.0, 2.0), ip.Interval(1.0, 2.0)])
        with self.assertRaisesRegex(ValueError, 'not symmetric'):
            ip.symmetric_link_split_certificate(matrix, rhs, (0, 1))


if __name__ == '__main__':
    unittest.main()
