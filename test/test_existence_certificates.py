"""Tests for strict inclusion and verified existence certificates."""

import copy
from dataclasses import replace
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


class ProofCarryingExistenceTests(unittest.TestCase):
    @staticmethod
    def residual(bounds):
        return bounds[0] ** 2 - 2

    @staticmethod
    def jacobian(bounds):
        return 2 * bounds[0]

    def setUp(self):
        self.box = (ip.Interval(1, 2),)
        self.certificate = ip.krawczyk_certificate(
            self.residual, self.jacobian, self.box
        )

    def test_krawczyk_certificate_is_a_generic_certificate(self):
        self.assertIsInstance(self.certificate, ip.Certificate)
        self.assertEqual(self.certificate.claim, ip.EXISTENCE_UNIQUENESS_CLAIM)
        self.assertEqual(
            self.certificate.checker_version, ip.CERTIFICATE_CHECKER_VERSION
        )

    def test_exact_checker_accepts_the_krawczyk_proof(self):
        report = self.certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.certificate.is_certified)

    def test_newton_certificate_is_proof_carrying_too(self):
        certificate = ip.newton_certificate(
            self.residual, self.jacobian, self.box
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_valid_proof_for_a_far_box_does_not_claim_existence(self):
        certificate = ip.krawczyk_certificate(
            self.residual, self.jacobian, (ip.Interval(10, 11),)
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertFalse(certificate.has_solution)
        self.assertFalse(certificate.is_unique)
        self.assertFalse(certificate.is_certified)

    def test_tampered_operator_enclosure_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['operator_enclosure'][0][0] += 0.1
        certificate = replace(self.certificate, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('operator enclosure', ' '.join(report.errors))
        self.assertFalse(certificate.is_certified)

    def test_changed_jacobian_with_stale_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['jacobian_box'][0][0][0] += 1.0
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
        report = ip.check_existence_proof(
            self.certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))

    def test_hansen_sengupta_is_witness_only_not_proof_carrying(self):
        certificate = ip.hansen_sengupta_certificate(
            self.residual, self.jacobian, self.box
        )
        self.assertTrue(certificate.has_solution)
        self.assertFalse(certificate.is_certified)
        self.assertFalse(certificate.check().is_valid)


if __name__ == '__main__':
    unittest.main()
