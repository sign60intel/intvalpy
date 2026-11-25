"""Tests for strict inclusion and verified existence certificates."""

import unittest

import intvalpy as ip


class StrictInclusionPredicate(unittest.TestCase):
    def test_strict_subset_requires_margin_on_every_side(self):
        outer = ip.Interval(1, 2)
        self.assertTrue(ip.is_strict_subset(ip.Interval(1.1, 1.9), outer))
        self.assertFalse(ip.is_strict_subset(ip.Interval(1, 1.9), outer))
        self.assertFalse(ip.is_strict_subset(ip.Interval(1.1, 2), outer))

    def test_strict_subset_reduces_all_array_components(self):
        outer = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 4)])
        inner = ip.asinterval([ip.Interval(1.1, 1.9), ip.Interval(2.5, 3.5)])
        self.assertTrue(ip.is_strict_subset(inner, outer))

    def test_strict_subset_rejects_non_interval_operands(self):
        with self.assertRaises(TypeError):
            ip.is_strict_subset(1, ip.Interval(1, 2))


class VerifiedExistenceCertificates(unittest.TestCase):
    @staticmethod
    def scalar_residual(bounds):
        return bounds[0] ** 2 - 2

    @staticmethod
    def scalar_jacobian(bounds):
        return 2 * bounds[0]

    def test_krawczyk_certifies_scalar_root(self):
        box = (ip.Interval(1, 2),)
        certificate = ip.krawczyk_certificate(
            self.scalar_residual, self.scalar_jacobian, box
        )
        self.assertIsInstance(certificate, ip.ExistenceCertificate)
        self.assertTrue(certificate.has_solution)
        self.assertTrue(certificate.is_unique)
        self.assertTrue(ip.is_strict_subset(certificate.enclosure, ip.asinterval(box)))

    def test_newton_certifies_scalar_root(self):
        box = (ip.Interval(1, 2),)
        certificate = ip.newton_certificate(
            self.scalar_residual, self.scalar_jacobian, box
        )
        self.assertTrue(certificate.has_solution)
        self.assertTrue(certificate.is_unique)

    def test_krawczyk_certifies_two_dimensional_root(self):
        def residual(bounds):
            return ip.asinterval([bounds[0] ** 2 - 2, bounds[1] - 3])

        def jacobian(bounds):
            return ip.asinterval([[2 * bounds[0], 0], [0, ip.Interval(1, 1)]])

        box = (ip.Interval(1, 2), ip.Interval(2, 4))
        certificate = ip.krawczyk_certificate(residual, jacobian, box)
        self.assertTrue(certificate.has_solution)
        self.assertTrue(certificate.is_unique)

    def test_certificate_reports_failure_outside_root_box(self):
        box = (ip.Interval(10, 11),)
        certificate = ip.krawczyk_certificate(
            self.scalar_residual, self.scalar_jacobian, box
        )
        self.assertFalse(certificate.has_solution)
        self.assertFalse(certificate.is_unique)

    def test_expression_helpers_build_residual_and_jacobian(self):
        x_coordinate, = ip.interval_variables('x_coordinate')
        expression = x_coordinate ** 2 - 2
        certificate = ip.krawczyk_certificate(
            ip.expression_residual(expression),
            ip.expression_jacobian(expression),
            (ip.Interval(1, 2),),
        )
        self.assertTrue(certificate.has_solution)

    def test_singular_center_jacobian_is_rejected(self):
        def singular_jacobian(bounds):
            return ip.Interval(0, 0)

        with self.assertRaisesRegex(ValueError, 'singular'):
            ip.krawczyk_certificate(
                self.scalar_residual, singular_jacobian, (ip.Interval(1, 2),)
            )


if __name__ == '__main__':
    unittest.main()
