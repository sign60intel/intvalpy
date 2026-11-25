"""Tests for bicentric and Taylor interval forms (Shary §3.5 and §1.2)."""

import unittest

import intvalpy as ip


class BaumannCenterTests(unittest.TestCase):
    def test_monotone_example_yields_corner_centers(self):
        x_coordinate, y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        expression = x_coordinate * y_coordinate - x_coordinate + 3
        box = (ip.Interval(0, 1), ip.Interval(1, 2))

        lower_center, upper_center = ip.baumann_centers(expression, box)

        self.assertEqual(lower_center, (0.0, 1.0))
        self.assertEqual(upper_center, (1.0, 2.0))

    def test_derivative_free_coordinate_uses_midpoint(self):
        x_coordinate, y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        expression = x_coordinate + 2 * y_coordinate
        box = (ip.Interval(0, 2), ip.Interval(1, 3))

        lower_center, upper_center = ip.baumann_centers(expression, box)

        self.assertEqual(lower_center, (0.0, 1.0))
        self.assertEqual(upper_center, (2.0, 3.0))

    def test_slope_centers_are_valid(self):
        x_coordinate, y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        expression = x_coordinate * y_coordinate
        box = (ip.Interval(1, 2), ip.Interval(1, 2))

        lower_center, upper_center = ip.baumann_centers(expression, box, use_slopes=True)

        for point, bound in zip(lower_center + upper_center, box + box):
            self.assertGreaterEqual(point, bound.a)
            self.assertLessEqual(point, bound.b)

    def test_centers_require_interval_expression(self):
        with self.assertRaises(TypeError):
            ip.baumann_centers(lambda x: x, (ip.Interval(1, 2),))


class BicentricFormTests(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )

    def test_shary_monotone_example_is_exact(self):
        expression = self.x_coordinate * self.y_coordinate - self.x_coordinate + 3
        box = (ip.Interval(0, 1), ip.Interval(1, 2))

        result = ip.bicentric_form(expression, box)

        self.assertEqual(result, ip.Interval(3, 4))

    def test_bicentric_refines_natural_and_centered_forms(self):
        expression = self.x_coordinate * self.y_coordinate - self.x_coordinate + 3
        box = (ip.Interval(0, 1), ip.Interval(1, 2))
        natural = ip.natural_form(expression, box)
        centered = ip.centered_form(expression, box)

        result = ip.bicentric_form(expression, box)

        self.assertTrue(ip.subset(result, natural))
        self.assertTrue(ip.subset(result, centered))

    def test_slope_bicentric_form_is_no_worse_than_mean_value(self):
        expression = self.x_coordinate * self.y_coordinate - self.x_coordinate + 3
        box = (ip.Interval(0, 1), ip.Interval(1, 2))

        mean_value_result = ip.bicentric_form(expression, box)
        slope_result = ip.bicentric_form(expression, box, use_slopes=True)

        self.assertTrue(ip.subset(slope_result, mean_value_result))

    def test_bicentric_form_encloses_natural_form(self):
        expression = self.x_coordinate * self.y_coordinate + self.x_coordinate
        box = (ip.Interval(1, 3), ip.Interval(2, 4))
        natural = ip.natural_form(expression, box)

        result = ip.bicentric_form(expression, box)

        self.assertTrue(ip.subset(natural, result))

    def test_bicentric_form_is_inclusion_monotone(self):
        x_coordinate, = ip.interval_variables('x_coordinate')
        expression = x_coordinate.exp() + x_coordinate
        pairs = (
            (ip.Interval(1, 2), ip.Interval(0, 3)),
            (ip.Interval(0.5, 1.5), ip.Interval(0, 2)),
        )
        extension = lambda box: ip.bicentric_form(expression, (box,))

        self.assertTrue(ip.check_inclusion_monotonicity(extension, pairs))


class JetIntervalTests(unittest.TestCase):
    def test_constant_and_variable_jets(self):
        constant = ip.JetInterval.constant(3, 3)
        variable = ip.JetInterval.variable(2, 3)

        self.assertEqual([float(entry.a) for entry in constant.coefficients], [3, 0, 0, 0])
        self.assertEqual([float(entry.a) for entry in variable.coefficients], [2, 1, 0, 0])

    def test_polynomial_jet_matches_derivatives(self):
        x_coordinate, = ip.interval_variables('x_coordinate')
        expression = x_coordinate ** 3 - 2 * x_coordinate + 1

        from intvalpy.kernel.bicentric_taylor import _jet_at

        jet = _jet_at(expression, ip.Interval(2, 2), 3)

        self.assertEqual(float(jet.coefficients[0].a), 5.0)
        self.assertEqual(float(jet.coefficients[1].a), 10.0)
        self.assertEqual(float(jet.coefficients[2].a), 6.0)
        self.assertEqual(float(jet.coefficients[3].a), 1.0)

    def test_jet_rejects_mismatched_orders(self):
        first = ip.JetInterval.constant(1, 2)
        second = ip.JetInterval.constant(1, 3)

        with self.assertRaises(ValueError):
            first + second


class UnivariateTaylorFormTests(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, = ip.interval_variables('x_coordinate')

    def test_polynomial_taylor_form_encloses_exact_range(self):
        expression = self.x_coordinate ** 3 - 2 * self.x_coordinate + 1
        bound = ip.Interval(1, 2)

        for order in (1, 2, 3, 4):
            with self.subTest(order=order):
                result = ip.univariate_taylor_form(expression, bound, order=order)
                self.assertTrue(ip.subset(ip.Interval(0, 5), result))

    def test_higher_order_improves_enclosure(self):
        expression = self.x_coordinate.exp()
        bound = ip.Interval(0, 1)

        second_order = ip.univariate_taylor_form(expression, bound, order=2)
        fourth_order = ip.univariate_taylor_form(expression, bound, order=4)

        self.assertTrue(ip.subset(ip.exp(ip.Interval(0, 1)), fourth_order))
        self.assertLess(fourth_order.wid, second_order.wid)

    def test_sine_taylor_form_encloses_natural_extension(self):
        expression = self.x_coordinate.sin()
        bound = ip.Interval(0, 1)

        result = ip.univariate_taylor_form(expression, bound, order=4)

        self.assertTrue(ip.subset(ip.sin(ip.Interval(0, 1)), result))

    def test_explicit_center_is_respected(self):
        expression = self.x_coordinate.exp()
        bound = ip.Interval(0, 1)

        midpoint = ip.univariate_taylor_form(expression, bound)
        left_endpoint = ip.univariate_taylor_form(expression, bound, center=0)

        self.assertNotEqual(midpoint, left_endpoint)

    def test_rejects_invalid_order_and_center(self):
        expression = self.x_coordinate.exp()
        bound = ip.Interval(0, 1)

        with self.assertRaises(ValueError):
            ip.univariate_taylor_form(expression, bound, order=0)
        with self.assertRaises(ValueError):
            ip.univariate_taylor_form(expression, bound, center=3)
        with self.assertRaises(TypeError):
            ip.univariate_taylor_form(expression, bound, center='bad')


class HessianAndMultivariateTaylorTests(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )

    def test_hessian_enclosure_of_bilinear_expression(self):
        expression = self.x_coordinate * self.y_coordinate

        hessian = ip.hessian_enclosure(
            expression, (ip.Interval(1, 2), ip.Interval(1, 2))
        )

        self.assertEqual(hessian[0][0], ip.Interval(0, 0))
        self.assertEqual(hessian[0][1], ip.Interval(1, 1))
        self.assertEqual(hessian[1][0], ip.Interval(1, 1))
        self.assertEqual(hessian[1][1], ip.Interval(0, 0))

    def test_hessian_enclosure_of_exponential(self):
        expression = self.x_coordinate.exp()

        hessian = ip.hessian_enclosure(
            expression, (ip.Interval(0, 1), ip.Interval(0, 1))
        )

        self.assertTrue(ip.subset(ip.exp(ip.Interval(0, 1)), hessian[0][0]))

    def test_multivariate_taylor_form_encloses_natural_form(self):
        expression = self.x_coordinate * self.y_coordinate - self.x_coordinate + 3
        box = (ip.Interval(0, 1), ip.Interval(1, 2))

        natural = ip.natural_form(expression, box)
        taylor = ip.taylor_form(expression, box)

        self.assertTrue(ip.subset(ip.Interval(3, 4), taylor))
        self.assertTrue(ip.subset(taylor, natural))

    def test_multivariate_taylor_form_uses_explicit_center(self):
        expression = self.x_coordinate * self.y_coordinate
        box = (ip.Interval(1, 2), ip.Interval(1, 2))

        midpoint = ip.taylor_form(expression, box)
        corner = ip.taylor_form(expression, box, center=(1, 1))

        self.assertNotEqual(midpoint, corner)

    def test_second_order_jet_rejects_negative_powers(self):
        with self.assertRaises(ValueError):
            ip.SecondOrderInterval.constant(1, 2) ** -1


if __name__ == '__main__':
    unittest.main()
