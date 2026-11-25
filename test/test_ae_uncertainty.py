"""Characterization tests for Shary §4.2в AE uncertainty distributions."""

import unittest

import intvalpy as ip


class QuantifierContractTests(unittest.TestCase):
    def test_symbols_follow_sharys_notation(self):
        self.assertEqual(ip.quantifier_symbol(ip.FOR_ALL), '∀')
        self.assertEqual(ip.quantifier_symbol(ip.EXISTS), '∃')

    def test_quantifier_domain_is_enumerated(self):
        self.assertEqual(ip.QUANTIFIERS, (ip.FOR_ALL, ip.EXISTS))
        self.assertEqual(
            set(ip.QUANTIFIER_SYMBOLS), set(ip.QUANTIFIERS)
        )

    def test_unknown_quantifier_symbol_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.quantifier_symbol('maybe')

    def test_distribution_rejects_unknown_quantifiers(self):
        with self.assertRaises(ValueError):
            ip.AEUncertaintyDistribution(('forall', 'maybe'), ('exists',))

    def test_empty_parameter_vectors_are_allowed(self):
        distribution = ip.AEUncertaintyDistribution((), ())
        self.assertEqual(str(distribution), '(no parameters)')
        self.assertTrue(distribution.is_ae_form)

    def test_quantifier_order_follows_equation_4_5(self):
        distribution = ip.AEUncertaintyDistribution(
            (ip.FOR_ALL, ip.EXISTS), (ip.EXISTS, ip.FOR_ALL)
        )
        self.assertEqual(
            distribution.quantifier_order,
            (ip.FOR_ALL, ip.EXISTS, ip.EXISTS, ip.FOR_ALL),
        )
        self.assertEqual(str(distribution), '∀ ∃ ∃ ∀')


class IndexPartitionTests(unittest.TestCase):
    def test_forall_indices_become_universal_quantifiers(self):
        distribution = ip.ae_distribution_from_index_sets([0], [1], 2, 2)
        self.assertEqual(
            distribution.a_quantifiers, (ip.FOR_ALL, ip.EXISTS)
        )
        self.assertEqual(
            distribution.b_quantifiers, (ip.EXISTS, ip.FOR_ALL)
        )

    def test_complement_indices_become_existential(self):
        distribution = ip.ae_distribution_from_index_sets([], [], 2, 1)
        self.assertEqual(distribution.a_exists_indices, (0, 1))
        self.assertEqual(distribution.b_exists_indices, (0,))

    def test_full_partition_becomes_universal(self):
        distribution = ip.ae_distribution_from_index_sets([0, 1], [0], 2, 1)
        self.assertEqual(distribution.a_forall_indices, (0, 1))
        self.assertEqual(distribution.b_forall_indices, (0,))
        self.assertEqual(distribution.a_exists_indices, ())

    def test_out_of_range_index_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.ae_distribution_from_index_sets([2], [], 2, 1)
        with self.assertRaises(ValueError):
            ip.ae_distribution_from_index_sets([], [-1], 2, 1)

    def test_duplicate_index_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.ae_distribution_from_index_sets([0, 0], [], 2, 1)


class AFFormTests(unittest.TestCase):
    def test_united_distribution_is_ae_form(self):
        distribution = ip.ae_distribution_from_kind(ip.UNITED_SOLUTION_SET, 2, 2)
        self.assertTrue(distribution.is_ae_form)

    def test_tolerance_distribution_is_ae_form(self):
        distribution = ip.ae_distribution_from_kind(ip.TOLERANCE_SOLUTION_SET, 2, 2)
        self.assertTrue(distribution.is_ae_form)

    def test_controlled_distribution_is_not_ae_form(self):
        distribution = ip.ae_distribution_from_kind(ip.CONTROLLED_SOLUTION_SET, 2, 2)
        self.assertFalse(distribution.is_ae_form)

    def test_existential_before_universal_breaks_ae_form(self):
        distribution = ip.AEUncertaintyDistribution(
            (ip.EXISTS,), (ip.FOR_ALL,)
        )
        self.assertFalse(distribution.is_ae_form)

    def test_universal_before_existential_preserves_ae_form(self):
        distribution = ip.AEUncertaintyDistribution(
            (ip.FOR_ALL,), (ip.EXISTS,)
        )
        self.assertTrue(distribution.is_ae_form)


class CanonicalKindTests(unittest.TestCase):
    def test_united_kind_round_trip(self):
        distribution = ip.ae_distribution_from_kind(ip.UNITED_SOLUTION_SET, 2, 3)
        self.assertEqual(distribution.canonical_kind, ip.UNITED_SOLUTION_SET)

    def test_tolerance_kind_round_trip(self):
        distribution = ip.ae_distribution_from_kind(ip.TOLERANCE_SOLUTION_SET, 2, 3)
        self.assertEqual(distribution.canonical_kind, ip.TOLERANCE_SOLUTION_SET)

    def test_controlled_kind_round_trip(self):
        distribution = ip.ae_distribution_from_kind(ip.CONTROLLED_SOLUTION_SET, 2, 3)
        self.assertEqual(distribution.canonical_kind, ip.CONTROLLED_SOLUTION_SET)

    def test_mixed_distribution_has_no_canonical_kind(self):
        distribution = ip.ae_distribution_from_index_sets([0], [1], 2, 2)
        self.assertIsNone(distribution.canonical_kind)

    def test_generic_ae_kind_is_not_accepted_by_the_constructor(self):
        with self.assertRaises(ValueError):
            ip.ae_distribution_from_kind(ip.AE_SOLUTION_SET, 2, 2)

    def test_unknown_kind_is_rejected(self):
        with self.assertRaises(ValueError):
            ip.ae_distribution_from_kind('unknown', 2, 2)

    def test_kind_matches_existing_oettli_predicate(self):
        matrix = [[ip.Interval(1, 2)]]
        rhs = ip.Interval(1, 2)
        distribution = ip.ae_distribution_from_kind(ip.UNITED_SOLUTION_SET, 1, 1)
        self.assertEqual(distribution.canonical_kind, ip.UNITED_SOLUTION_SET)
        self.assertTrue(ip.is_united_solution(matrix, rhs, [0.75]))


class AEDecompositionTests(unittest.TestCase):
    def setUp(self):
        self.matrix = [
            [ip.Interval(1, 2), ip.Interval(-1, 0)],
            [ip.Interval(0, 1), ip.Interval(2, 3)],
        ]
        self.rhs = [ip.Interval(1, 2), ip.Interval(3, 4)]
        self.distribution = ip.ae_distribution_from_index_sets([0], [1], 2, 2)

    def test_coefficient_parts_have_the_original_shape(self):
        decomposition = ip.split_ae_parameters(
            self.matrix, self.rhs, self.distribution
        )
        self.assertEqual(decomposition.a_forall.shape, (2, 2))
        self.assertEqual(decomposition.a_exists.shape, (2, 2))

    def test_right_hand_side_parts_have_the_original_shape(self):
        decomposition = ip.split_ae_parameters(
            self.matrix, self.rhs, self.distribution
        )
        self.assertEqual(decomposition.b_forall.shape, (2,))
        self.assertEqual(decomposition.b_exists.shape, (2,))

    def test_universal_coefficients_have_zero_in_existential_columns(self):
        decomposition = ip.split_ae_parameters(
            self.matrix, self.rhs, self.distribution
        )
        self.assertEqual(
            float(decomposition.a_forall[0, 1].a), 0.0
        )
        self.assertEqual(
            float(decomposition.a_forall[1, 1].b), 0.0
        )

    def test_existential_coefficients_have_zero_in_universal_columns(self):
        decomposition = ip.split_ae_parameters(
            self.matrix, self.rhs, self.distribution
        )
        self.assertEqual(
            float(decomposition.a_exists[0, 0].a), 0.0
        )
        self.assertEqual(
            float(decomposition.a_exists[1, 0].b), 0.0
        )

    def test_universal_coefficients_keep_their_original_values(self):
        decomposition = ip.split_ae_parameters(
            self.matrix, self.rhs, self.distribution
        )
        self.assertEqual(
            decomposition.a_forall[0, 0], self.matrix[0][0]
        )
        self.assertEqual(
            decomposition.a_exists[1, 1], self.matrix[1][1]
        )

    def test_right_hand_side_is_split_by_its_quantifiers(self):
        decomposition = ip.split_ae_parameters(
            self.matrix, self.rhs, self.distribution
        )
        self.assertEqual(decomposition.b_forall[1], self.rhs[1])
        self.assertEqual(decomposition.b_exists[0], self.rhs[0])
        self.assertEqual(float(decomposition.b_forall[0].a), 0.0)

    def test_pieces_are_disjoint(self):
        decomposition = ip.split_ae_parameters(
            self.matrix, self.rhs, self.distribution
        )
        self.assertTrue(decomposition.is_disjoint)

    def test_decomposition_reconstructs_the_system(self):
        decomposition = ip.split_ae_parameters(
            self.matrix, self.rhs, self.distribution
        )
        self.assertTrue(decomposition.reconstructs(self.matrix, self.rhs))

    def test_scalar_right_hand_side_is_accepted(self):
        matrix = [[ip.Interval(1, 2)]]
        distribution = ip.ae_distribution_from_kind(ip.UNITED_SOLUTION_SET, 1, 1)
        decomposition = ip.split_ae_parameters(
            matrix, ip.Interval(1, 2), distribution
        )
        self.assertTrue(decomposition.reconstructs(matrix, ip.Interval(1, 2)))

    def test_wrong_coefficient_dimension_is_rejected(self):
        wrong = ip.AEUncertaintyDistribution(
            (ip.FOR_ALL, ip.EXISTS, ip.EXISTS), (ip.EXISTS, ip.FOR_ALL)
        )
        with self.assertRaises(ValueError):
            ip.split_ae_parameters(self.matrix, self.rhs, wrong)

    def test_wrong_right_hand_side_dimension_is_rejected(self):
        wrong = ip.AEUncertaintyDistribution(
            (ip.FOR_ALL, ip.EXISTS), (ip.EXISTS,)
        )
        with self.assertRaises(ValueError):
            ip.split_ae_parameters(self.matrix, self.rhs, wrong)

    def test_all_universal_distribution_reconstructs_exactly(self):
        distribution = ip.ae_distribution_from_kind(
            ip.TOLERANCE_SOLUTION_SET, 2, 2
        )
        decomposition = ip.split_ae_parameters(
            self.matrix, self.rhs, distribution
        )
        self.assertTrue(decomposition.reconstructs(self.matrix, self.rhs))
        self.assertEqual(
            decomposition.a_exists[0, 0], ip.Interval(0, 0)
        )


class PublicApiTests(unittest.TestCase):
    def test_new_api_is_exported(self):
        for exported in (
            ip.FOR_ALL,
            ip.EXISTS,
            ip.quantifier_symbol,
            ip.AEUncertaintyDistribution,
            ip.AEDecomposition,
            ip.ae_distribution_from_index_sets,
            ip.ae_distribution_from_kind,
            ip.split_ae_parameters,
        ):
            self.assertIsNotNone(exported)


if __name__ == '__main__':
    unittest.main()
