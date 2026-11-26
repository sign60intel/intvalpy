"""Tests for the full interval arithmetic contracts of Shary §1.7."""

import unittest

import intvalpy as ip


class KaucherEndpointAndLatticeLaws(unittest.TestCase):
    def test_endpoint_distance_matches_maximum_endpoint_difference(self):
        distance = ip.kaucher_endpoint_distance(ip.Interval(1, 2), ip.Interval(2, 4))
        self.assertEqual(distance, 2.0)

    def test_endpoint_distance_is_symmetric(self):
        first = ip.Interval(1, 3)
        second = ip.Interval(2, 5)
        self.assertEqual(
            ip.kaucher_endpoint_distance(first, second),
            ip.kaucher_endpoint_distance(second, first),
        )

    def test_known_zero_divisor_is_detected(self):
        self.assertTrue(
            ip.kaucher_zero_divisor_certificate(
                ip.Interval(0, 1), ip.KaucherArithmetic(1, 0)
            )
        )

    def test_nonzero_product_is_not_a_zero_divisor(self):
        self.assertFalse(
            ip.kaucher_zero_divisor_certificate(ip.Interval(1, 2), ip.Interval(2, 3))
        )

    def test_lattice_laws_hold_for_proper_triple(self):
        result = ip.kaucher_lattice_laws(
            ip.Interval(1, 2), ip.Interval(2, 3), ip.Interval(4, 5)
        )
        self.assertTrue(result.is_certified)
        self.assertTrue(result.addition_meet_holds)
        self.assertTrue(result.multiplication_join_holds)

    def test_multiplication_lattice_law_reverses_for_improper_left(self):
        result = ip.kaucher_lattice_laws(
            ip.Interval(3, 2, sortQ=False),
            ip.Interval(1, 2),
            ip.Interval(3, 4),
        )
        self.assertTrue(result.multiplication_meet_holds)
        self.assertTrue(result.multiplication_join_holds)

    def test_lattice_laws_reject_negative_tolerance(self):
        with self.assertRaisesRegex(ValueError, 'tolerance'):
            ip.kaucher_lattice_laws(
                ip.Interval(1, 2), ip.Interval(2, 3), ip.Interval(4, 5), -1.0
            )


class KaucherDistributivityAndModulus(unittest.TestCase):
    def test_proper_left_multiplication_is_subdistributive(self):
        result = ip.kaucher_distributivity_certificate(
            ip.Interval(2, 3), ip.Interval(1, 2), ip.Interval(3, 4)
        )
        self.assertTrue(result.left_is_proper)
        self.assertTrue(result.subdistributivity_holds)
        self.assertFalse(result.superdistributivity_holds)
        self.assertTrue(result.is_certified)

    def test_improper_left_multiplication_is_superdistributive(self):
        result = ip.kaucher_distributivity_certificate(
            ip.Interval(3, 2, sortQ=False),
            ip.Interval(1, 2),
            ip.Interval(3, 4),
        )
        self.assertFalse(result.left_is_proper)
        self.assertTrue(result.superdistributivity_holds)
        self.assertFalse(result.subdistributivity_holds)

    def test_point_multiplier_distributes_exactly(self):
        result = ip.kaucher_distributivity_certificate(
            ip.Interval(2, 2), ip.Interval(1, 2), ip.Interval(-2, -1)
        )
        self.assertTrue(result.point_distributivity_holds)

    def test_same_sign_operands_distribute_exactly(self):
        result = ip.kaucher_distributivity_certificate(
            ip.Interval(2, 3), ip.Interval(1, 2), ip.Interval(3, 4)
        )
        self.assertTrue(result.same_sign_distributivity_holds)

    def test_generalized_distributive_law_uses_dual_of_left_operand(self):
        result = ip.kaucher_distributivity_certificate(
            ip.Interval(2, 2),
            ip.Interval(3, 4),
            ip.Interval(1, 2),
        )
        self.assertTrue(result.generalized_distributivity_holds)

    def test_modulus_inequalities_hold(self):
        result = ip.kaucher_absolute_value_certificate(
            ip.Interval(1, 2), ip.Interval(-3, -2)
        )
        self.assertTrue(result.is_certified)
        self.assertLessEqual(result.product_absolute, result.left_absolute * result.right_absolute)

    def test_point_multiplier_modulus_is_multiplicative(self):
        result = ip.kaucher_absolute_value_certificate(
            ip.Interval(2, 2), ip.Interval(1, 3)
        )
        self.assertTrue(result.scalar_multiplication_equality)


class KaucherMinimaxContracts(unittest.TestCase):
    def test_grid_certificate_for_multiplication(self):
        result = ip.kaucher_minimax_grid_certificate(
            ip.Interval(-3, 5), ip.Interval(2, 1, sortQ=False), '*'
        )
        self.assertTrue(result.is_grid_certified)
        self.assertEqual(result.operation, '*')
        self.assertEqual(result.grid_size, 9)

    def test_grid_certificate_for_addition(self):
        result = ip.kaucher_minimax_grid_certificate(
            ip.Interval(1, 2), ip.Interval(4, 3, sortQ=False), '+'
        )
        self.assertTrue(result.contains_minimax)

    def test_grid_certificate_for_division(self):
        result = ip.kaucher_minimax_grid_certificate(
            ip.Interval(1, 2), ip.Interval(2, 4), '/'
        )
        self.assertTrue(result.contains_minimax)

    def test_grid_certificate_rejects_zero_divisor(self):
        with self.assertRaisesRegex(ValueError, 'minimax division'):
            ip.kaucher_minimax_grid_certificate(
                ip.Interval(1, 2), ip.Interval(-1, 1), '/'
            )

    def test_grid_certificate_rejects_tiny_grid(self):
        with self.assertRaisesRegex(ValueError, 'grid_size'):
            ip.kaucher_minimax_grid_certificate(
                ip.Interval(1, 2), ip.Interval(2, 3), '+', grid_size=1
            )

    def test_minimax_structure_detects_single_first_power(self):
        x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
        expression = x_coordinate + y_coordinate
        result = ip.kaucher_minimax_structure_certificate(expression, (0,), (1,))
        self.assertEqual(result.group_counts, (1, 1))
        self.assertTrue(result.all_single_first_power)

    def test_minimax_structure_rejects_higher_power(self):
        x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
        expression = x_coordinate ** 2 + y_coordinate
        with self.assertRaisesRegex(ValueError, 'first power'):
            ip.kaucher_minimax_structure_certificate(expression, (0,), (1,))


if __name__ == '__main__':
    unittest.main()
