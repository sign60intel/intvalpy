"""Tests for rectangular and circular complex interval arithmetic (§1.8)."""

import unittest

import intvalpy as ip


class RectangularComplexIntervalTests(unittest.TestCase):
    def test_rectangle_from_point_contains_its_center(self):
        rectangle = ip.RectangularComplexInterval.from_point(complex(1, -2))
        self.assertTrue(rectangle.contains(complex(1, -2)))
        self.assertFalse(rectangle.contains(complex(1, 0)))

    def test_rectangle_rejects_improper_real_part(self):
        with self.assertRaisesRegex(ValueError, 'proper'):
            ip.RectangularComplexInterval(ip.Interval(2, 1, sortQ=False), ip.Interval(0, 1))

    def test_rectangle_modulus_uses_largest_endpoint_moduli(self):
        rectangle = ip.RectangularComplexInterval(ip.Interval(-2, 1), ip.Interval(1, 3))
        self.assertAlmostEqual(rectangle.modulus(), (4.0 + 9.0) ** 0.5)

    def test_rectangle_addition_and_subtraction_are_componentwise(self):
        first = ip.RectangularComplexInterval(ip.Interval(1, 2), ip.Interval(1, 2))
        second = ip.RectangularComplexInterval(ip.Interval(3, 4), ip.Interval(0, 1))
        summed = first + second
        difference = first - second
        self.assertEqual((summed.real.a, summed.real.b), (4, 6))
        self.assertEqual((summed.imag.a, summed.imag.b), (1, 3))
        self.assertEqual((difference.real.a, difference.real.b), (-3, -1))
        self.assertEqual((difference.imag.a, difference.imag.b), (0, 2))

    def test_rectangle_multiplication_follows_complex_formula(self):
        first = ip.RectangularComplexInterval.from_point(complex(1, 2))
        second = ip.RectangularComplexInterval.from_point(complex(3, 4))
        product = first * second
        self.assertEqual((product.real.a, product.real.b), (-5, -5))
        self.assertEqual((product.imag.a, product.imag.b), (10, 10))

    def test_rectangle_division_requires_zero_free_denominator(self):
        numerator = ip.RectangularComplexInterval.from_point(complex(1, 1))
        denominator = ip.RectangularComplexInterval(ip.Interval(-1, 1), ip.Interval(1, 2))
        with self.assertRaisesRegex(ValueError, 'zero-free'):
            numerator / denominator

    def test_rectangle_division_of_point_operands_is_exact(self):
        numerator = ip.RectangularComplexInterval.from_point(complex(1, 0))
        denominator = ip.RectangularComplexInterval.from_point(complex(2, 0))
        quotient = numerator / denominator
        self.assertEqual((quotient.real.a, quotient.real.b), (0.5, 0.5))
        self.assertEqual((quotient.imag.a, quotient.imag.b), (0, 0))

    def test_rectangle_inclusion_monotonicity_for_addition(self):
        inner_left = ip.RectangularComplexInterval(ip.Interval(1, 2), ip.Interval(1, 2))
        outer_left = ip.RectangularComplexInterval(ip.Interval(0, 3), ip.Interval(0, 3))
        inner_right = ip.RectangularComplexInterval(ip.Interval(3, 4), ip.Interval(0, 1))
        outer_right = ip.RectangularComplexInterval(ip.Interval(2, 5), ip.Interval(-1, 2))
        self.assertTrue(
            ip.rectangular_inclusion_monotonicity_certificate(
                inner_left, outer_left, inner_right, outer_right, '+'
            )
        )


class CircularComplexIntervalTests(unittest.TestCase):
    def test_circle_from_point_contains_its_center(self):
        circle = ip.CircularComplexInterval.from_point(complex(1, 2))
        self.assertTrue(circle.contains(complex(1, 2)))
        self.assertFalse(circle.contains(complex(2, 2)))

    def test_circle_modulus_is_center_modulus_plus_radius(self):
        circle = ip.CircularComplexInterval(complex(3, 4), 2.0)
        self.assertEqual(circle.modulus(), 7.0)

    def test_circle_addition_and_subtraction(self):
        first = ip.CircularComplexInterval(complex(1, 1), 1.0)
        second = ip.CircularComplexInterval(complex(2, -1), 2.0)
        self.assertEqual((first + second).center, complex(3, 0))
        self.assertEqual((first + second).radius, 3.0)
        self.assertEqual((first - second).center, complex(-1, 2))
        self.assertEqual((first - second).radius, 3.0)

    def test_circle_multiplication_radius_follows_formula(self):
        first = ip.CircularComplexInterval(complex(1, 1), 1.0)
        second = ip.CircularComplexInterval(complex(2, -1), 2.0)
        product = first * second
        expected_radius = abs(complex(1, 1)) * 2.0 + abs(complex(2, -1)) * 1.0 + 2.0
        self.assertAlmostEqual(product.radius, expected_radius)

    def test_circle_inverse_requires_zero_outside(self):
        circle = ip.CircularComplexInterval(complex(1, 0), 2.0)
        with self.assertRaisesRegex(ValueError, 'zero outside'):
            circle.inverse()

    def test_circle_inverse_of_unit_disc_center_is_exact(self):
        circle = ip.CircularComplexInterval(complex(2, 0), 1.0)
        inverse = circle.inverse()
        self.assertAlmostEqual(inverse.center.real, 2.0 / 3.0)
        self.assertAlmostEqual(inverse.radius, 1.0 / 3.0)

    def test_circle_inclusion_monotonicity_for_multiplication(self):
        inner_left = ip.CircularComplexInterval(complex(1, 1), 0.5)
        outer_left = ip.CircularComplexInterval(complex(1, 1), 1.0)
        inner_right = ip.CircularComplexInterval(complex(2, -1), 0.25)
        outer_right = ip.CircularComplexInterval(complex(2, -1), 0.5)
        self.assertTrue(
            ip.circular_inclusion_monotonicity_certificate(
                inner_left, outer_left, inner_right, outer_right, '*'
            )
        )


class ComplexFundamentalTheoremTests(unittest.TestCase):
    def test_rectangular_enclosure_of_square(self):
        samples = (([1.0, 1.5, 2.0], [1.0, 1.5, 2.0]),)
        result = ip.complex_enclosure_certificate(
            lambda value: value * value,
            lambda point: point ** 2,
            samples,
            model='rectangular',
        )
        self.assertTrue(result.is_enclosure_certified)
        self.assertEqual(result.sample_count, 3)

    def test_circular_enclosure_of_square(self):
        samples = (([1.0, 1.5, 2.0], [1.0, 1.5, 2.0]),)
        result = ip.complex_enclosure_certificate(
            lambda value: value * value,
            lambda point: point ** 2,
            samples,
            model='circular',
        )
        self.assertTrue(result.is_enclosure_certified)

    def test_enclosure_certificate_rejects_empty_samples(self):
        with self.assertRaisesRegex(ValueError, 'at least one'):
            ip.complex_enclosure_certificate(
                lambda value: value, lambda point: point, ()
            )

    def test_rectangular_multiplication_is_not_associative(self):
        result = ip.complex_associativity_certificate()
        self.assertFalse(result.rectangular_associative)

    def test_circular_multiplication_is_associative(self):
        result = ip.complex_associativity_certificate()
        self.assertTrue(result.circular_associative)

    def test_subdistributivity_holds_for_rectangular_model(self):
        first = ip.RectangularComplexInterval(ip.Interval(1, 2), ip.Interval(1, 2))
        second = ip.RectangularComplexInterval(ip.Interval(3, 4), ip.Interval(0, 1))
        third = ip.RectangularComplexInterval(ip.Interval(-1, 0), ip.Interval(1, 2))
        result = ip.complex_subdistributivity_certificate(first, second, third)
        self.assertTrue(result.subdistributive)

    def test_subdistributivity_holds_for_circular_model(self):
        first = ip.CircularComplexInterval(complex(1, 1), 0.5)
        second = ip.CircularComplexInterval(complex(2, -1), 0.25)
        third = ip.CircularComplexInterval(complex(-1, 1), 0.5)
        result = ip.complex_subdistributivity_certificate(
            first, second, third, model='circular'
        )
        self.assertTrue(result.subdistributive)


if __name__ == '__main__':
    unittest.main()
