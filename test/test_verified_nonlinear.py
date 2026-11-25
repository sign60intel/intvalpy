"""Tests for verified nonlinear solves and Miranda existence tests."""

import unittest

import numpy as np

import intvalpy as ip


def scalar_residual(variables):
    return variables[0] ** 2 - 2.0


def scalar_jacobian(variables):
    return 2.0 * variables[0]


def two_dimensional_residual(variables):
    return [
        variables[0] ** 2 + variables[1] ** 2 - 5.0,
        variables[0] - variables[1] - 1.0,
    ]


def two_dimensional_jacobian(variables):
    return [
        [2.0 * variables[0], 2.0 * variables[1]],
        [1.0, -1.0],
    ]


class VerifiedNonlinearSolveTests(unittest.TestCase):
    METHODS = ('krawczyk', 'newton', 'hansen_sengupta')

    def test_scalar_root_is_verified_by_all_methods(self):
        box = ip.asinterval([ip.Interval(1.0, 2.0)])

        for method in self.METHODS:
            with self.subTest(method=method):
                result = ip.verified_nonlinear_solve(
                    scalar_residual, scalar_jacobian, box, method=method
                )
                self.assertIsInstance(result, ip.VerifiedNonlinearResult)
                self.assertTrue(result.is_verified)
                self.assertTrue(result.certificate.has_solution)
                self.assertTrue(result.certificate.is_unique)
                self.assertEqual(result.method, method)
                if method != 'newton':
                    self.assertLess(result.residual_bound, 1e-6)

    def test_two_dimensional_root_is_verified_by_all_methods(self):
        box = ip.asinterval([
            ip.Interval(1.8, 2.2),
            ip.Interval(0.8, 1.2),
        ])

        for method in self.METHODS:
            with self.subTest(method=method):
                result = ip.verified_nonlinear_solve(
                    two_dimensional_residual,
                    two_dimensional_jacobian,
                    box,
                    method=method,
                )
                self.assertTrue(result.is_verified)
                self.assertEqual(result.enclosure.shape, (2,))
                for component, expected in zip(result.enclosure, (2.0, 1.0)):
                    self.assertLessEqual(abs(component.mid - expected), 1e-6)

    def test_far_box_is_not_certified(self):
        box = ip.asinterval([ip.Interval(5.0, 6.0)])

        for method in ('krawczyk', 'hansen_sengupta'):
            with self.subTest(method=method):
                result = ip.verified_nonlinear_solve(
                    scalar_residual, scalar_jacobian, box, method=method
                )
                self.assertFalse(result.is_verified)
                self.assertFalse(result.certificate.has_solution)
                self.assertFalse(result.certificate.is_unique)

    def test_unknown_method_is_rejected(self):
        box = ip.asinterval([ip.Interval(1.0, 2.0)])
        with self.assertRaisesRegex(ValueError, 'unknown verification method'):
            ip.verified_nonlinear_solve(
                scalar_residual, scalar_jacobian, box, method='bisection'
            )

    def test_hansen_sengupta_certificate_is_directly_available(self):
        box = ip.asinterval([ip.Interval(1.0, 2.0)])
        certificate = ip.hansen_sengupta_certificate(
            scalar_residual, scalar_jacobian, box
        )
        self.assertIsInstance(certificate, ip.ExistenceCertificate)
        self.assertTrue(certificate.has_solution)
        self.assertTrue(certificate.is_unique)
        self.assertAlmostEqual(certificate.center[0].mid, 1.5)

    def test_certificate_result_exposes_iterations_and_residual(self):
        box = ip.asinterval([ip.Interval(1.0, 2.0)])
        result = ip.verified_nonlinear_solve(
            scalar_residual, scalar_jacobian, box, method='krawczyk'
        )
        self.assertGreater(result.iterations, 0)
        self.assertGreaterEqual(result.residual_bound, 0.0)
        self.assertLessEqual(result.residual_bound, 1e-6)


class MirandaTestTests(unittest.TestCase):
    def test_miranda_certifies_scalar_box(self):
        box = ip.asinterval([ip.Interval(1.0, 2.0)])
        result = ip.miranda(scalar_residual, box)

        self.assertIsInstance(result, ip.MirandaResult)
        self.assertTrue(result.has_zero)
        self.assertEqual(result.evidence, (True,))

    def test_miranda_records_failed_face_in_two_dimensions(self):
        box = ip.asinterval([
            ip.Interval(1.8, 2.2),
            ip.Interval(0.8, 1.2),
        ])
        result = ip.miranda(two_dimensional_residual, box)

        self.assertFalse(result.has_zero)
        self.assertEqual(len(result.evidence), 2)
        self.assertIsInstance(result.evidence[0], bool)

    def test_miranda_accepts_scalar_box_input(self):
        result = ip.miranda(scalar_residual, ip.Interval(1.0, 2.0))
        self.assertTrue(result.has_zero)
        self.assertEqual(result.box.shape, (1,))


if __name__ == '__main__':
    unittest.main()
