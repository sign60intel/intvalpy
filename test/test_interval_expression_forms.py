"""Tests for interval expressions, derivative enclosures and evaluation forms."""

import unittest

import intvalpy as ip


class IntervalVariableConstruction(unittest.TestCase):
    def test_variable_names_and_indices_are_explicit(self):
        x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
        self.assertEqual(x_coordinate.name, 'x_coordinate')
        self.assertEqual(x_coordinate.index, 0)
        self.assertEqual(y_coordinate.name, 'y_coordinate')
        self.assertEqual(y_coordinate.index, 1)

    def test_variable_names_must_be_unique_and_descriptive(self):
        with self.assertRaises(ValueError):
            ip.interval_variables('coordinate', 'coordinate')
        with self.assertRaises(TypeError):
            ip.interval_variables('')
        with self.assertRaises(ValueError):
            ip.interval_variables()

    def test_expression_rejects_unsupported_operand(self):
        x_coordinate, = ip.interval_variables('x_coordinate')
        with self.assertRaises(TypeError):
            x_coordinate + object()

    def test_variable_exponent_is_rejected_explicitly(self):
        x_coordinate, exponent = ip.interval_variables('x_coordinate', 'exponent')
        with self.assertRaises(TypeError):
            x_coordinate ** exponent


class NaturalAndDerivativeEvaluation(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )

    def test_natural_form_matches_manual_interval_arithmetic(self):
        expression = self.x_coordinate * self.y_coordinate - self.x_coordinate + 3
        result = ip.natural_form(expression, (ip.Interval(1, 2), ip.Interval(1, 2)))
        self.assertAlmostEqual(result.a, 2.0)
        self.assertAlmostEqual(result.b, 6.0)

    def test_jacobian_enclosure_of_polynomial(self):
        expression = self.x_coordinate ** 2 * self.y_coordinate + 3 * self.x_coordinate
        result = ip.jacobian_enclosure(
            expression, (ip.Interval(1, 2), ip.Interval(2, 3))
        )
        self.assertTrue(ip.subset(ip.Interval(7, 15), result[0]))
        self.assertTrue(ip.subset(ip.Interval(1, 4), result[1]))

    def test_jacobian_enclosure_of_trigonometric_expression(self):
        expression = self.x_coordinate.sin() + self.y_coordinate.exp()
        result = ip.jacobian_enclosure(
            expression, (ip.Interval(0, 1), ip.Interval(0, 1))
        )
        self.assertTrue(ip.subset(ip.cos(ip.Interval(0, 1)), result[0]))
        self.assertTrue(ip.subset(ip.exp(ip.Interval(0, 1)), result[1]))

    def test_natural_form_rejects_unbounded_bounds(self):
        expression = self.x_coordinate + self.y_coordinate
        with self.assertRaises(ValueError):
            ip.natural_form(expression, (ip.Interval(1, 2), ip.Interval(0, ip.infinity)))


class CenteredFormEvaluation(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )
        self.box = (ip.Interval(1, 2), ip.Interval(1, 2))

    def test_centered_form_refines_dependency_example(self):
        expression = self.x_coordinate * self.y_coordinate - self.x_coordinate + 3
        natural_result = ip.natural_form(expression, self.box)
        centered_result = ip.centered_form(expression, self.box)
        self.assertTrue(ip.subset(centered_result, natural_result))
        self.assertTrue(ip.subset(ip.Interval(3, 5), centered_result))
        self.assertLess(centered_result.wid, natural_result.wid)

    def test_centered_form_uses_explicit_center(self):
        expression = self.x_coordinate * self.y_coordinate
        midpoint_result = ip.centered_form(expression, self.box)
        lower_corner_result = ip.centered_form(expression, self.box, center=(1, 1))
        self.assertNotEqual(midpoint_result, lower_corner_result)
        self.assertTrue(ip.subset(ip.Interval(1, 4), lower_corner_result))

    def test_centered_form_rejects_center_outside_box(self):
        expression = self.x_coordinate
        with self.assertRaises(ValueError):
            ip.centered_form(expression, (ip.Interval(1, 2),), center=3)

    def test_centered_form_is_inclusion_monotone(self):
        x_coordinate, = ip.interval_variables('x_coordinate')
        expression = x_coordinate ** 2
        pairs = (
            (ip.Interval(1, 2), ip.Interval(0, 3)),
            (ip.Interval(2, 4), ip.Interval(1, 5)),
        )
        centered_extension = lambda box: ip.centered_form(expression, (box,))
        self.assertTrue(ip.check_inclusion_monotonicity(centered_extension, pairs))


class SlopeFormEvaluation(unittest.TestCase):
    def setUp(self):
        self.x_coordinate, self.y_coordinate = ip.interval_variables(
            'x_coordinate', 'y_coordinate'
        )

    def test_slope_form_encloses_bilinear_expression(self):
        expression = self.x_coordinate * self.y_coordinate
        result = ip.slope_form(expression, (ip.Interval(1, 2), ip.Interval(1, 2)))
        self.assertTrue(ip.subset(ip.Interval(1, 4), result))

    def test_slope_form_refines_dependency_example(self):
        expression = self.x_coordinate * self.y_coordinate - self.x_coordinate + 3
        box = (ip.Interval(1, 2), ip.Interval(1, 2))
        natural_result = ip.natural_form(expression, box)
        slope_result = ip.slope_form(expression, box)
        self.assertTrue(ip.subset(ip.Interval(3, 5), slope_result))
        self.assertTrue(ip.subset(slope_result, natural_result))

    def test_slope_form_handles_degenerate_coordinate(self):
        expression = self.x_coordinate * self.y_coordinate
        box = (ip.Interval(2, 2), ip.Interval(1, 3))
        result = ip.slope_form(expression, box)
        self.assertTrue(ip.subset(ip.Interval(2, 6), result))

    def test_slope_form_rejects_infinite_bounds(self):
        expression = self.x_coordinate * self.y_coordinate
        box = (ip.Interval(1, 2), ip.Interval(1, ip.infinity))
        with self.assertRaises(ValueError):
            ip.slope_form(expression, box)


if __name__ == '__main__':
    unittest.main()
