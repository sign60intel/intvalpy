"""Contracts for the Stage 5 extracted reference-kernel slice."""

import ctypes
import ctypes.util
from dataclasses import replace
import unittest
from fractions import Fraction

import intvalpy as ip
from intvalpy.kernel import proof_carrying
from intvalpy.kernel import stage5_reference


class ReferenceFormatTests(unittest.TestCase):
    def test_rejects_nonpositive_parameters(self):
        with self.assertRaises(ValueError):
            stage5_reference.ReferenceFormat(0, 4)
        with self.assertRaises(ValueError):
            stage5_reference.ReferenceFormat(4, 0)

    def test_unit_and_limit_are_exact(self):
        reference_format = stage5_reference.ReferenceFormat(4, 4)
        self.assertEqual(reference_format.unit, Fraction(1, 4))
        self.assertEqual(reference_format.limit, Fraction(1))
        self.assertTrue(reference_format.contains(Fraction(3, 4)))
        self.assertFalse(reference_format.contains(Fraction(5, 4)))


class PureReferenceTests(unittest.TestCase):
    def test_agrees_with_stage3_checker_for_in_range_values(self):
        cases = (
            (4, 4, 3, 16),
            (4, 4, -3, 16),
            (4, 4, 9, 16),
            (8, 8, 1, 2),
        )
        for unit_den, steps, numerator, denominator in cases:
            with self.subTest(case=(unit_den, steps, numerator, denominator)):
                reference_format = stage5_reference.ReferenceFormat(unit_den, steps)
                value = Fraction(numerator, denominator)
                downward, upward = stage5_reference.reference_rounding(
                    reference_format, numerator, denominator
                )
                expected_down = ip.directed_rounding_value(
                    reference_format.unit, steps, value, 'down'
                )
                expected_up = ip.directed_rounding_value(
                    reference_format.unit, steps, value, 'up'
                )
                self.assertIsNotNone(expected_down)
                self.assertIsNotNone(expected_up)
                self.assertEqual(downward * reference_format.unit, expected_down)
                self.assertEqual(upward * reference_format.unit, expected_up)

    def test_out_of_range_values_are_saturated(self):
        reference_format = stage5_reference.ReferenceFormat(4, 4)
        self.assertEqual(stage5_reference.reference_rounding(reference_format, 100, 1), (4, 4))
        self.assertEqual(stage5_reference.reference_rounding(reference_format, -100, 1), (-4, -4))

    def test_negative_denominator_is_rejected(self):
        reference_format = stage5_reference.ReferenceFormat(4, 4)
        with self.assertRaises(ValueError):
            stage5_reference.reference_rounding(reference_format, 1, -2)


class Stage5CertificateTests(unittest.TestCase):
    def build_certificate(self, **overrides):
        reference_format = stage5_reference.ReferenceFormat(4, 4)
        inputs = stage5_reference.stage5_certificate_inputs(reference_format, 3, 16)
        inputs.update(overrides)
        return ip.Certificate(
            claim=ip.KERNEL_STAGE5_REFERENCE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )

    def test_valid_certificate_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.build_certificate())
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report)

    def test_tampered_endpoint_with_stale_hash_is_rejected(self):
        certificate = self.build_certificate()
        certificate.proof['inputs']['down_scaled'] += 1
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_rehashed_tampered_endpoints_are_rejected(self):
        for field in ('down_scaled', 'up_scaled'):
            with self.subTest(field=field):
                reference_format = stage5_reference.ReferenceFormat(4, 4)
                inputs = stage5_reference.stage5_certificate_inputs(
                    reference_format, 3, 16
                )
                inputs[field] += 1
                certificate = ip.Certificate(
                    claim=ip.KERNEL_STAGE5_REFERENCE_CLAIM,
                    proof={'inputs': inputs},
                    checker_version=ip.CERTIFICATE_CHECKER_VERSION,
                    inputs_hash=ip.canonical_digest(inputs),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertTrue(
                    any('endpoint' in error for error in report.errors),
                    report.errors,
                )

    def test_unordered_rehashed_endpoints_are_rejected(self):
        certificate = self.build_certificate(down_scaled=1, up_scaled=0)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertTrue(
            any('mirror' in error for error in report.errors), report.errors
        )

    def test_conformance_claim_is_rejected_by_the_trusted_base(self):
        certificate = replace(
            self.build_certificate(), claim='kernel.stage5_conformance.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('claim has no trusted-base checker', report.errors)

    def test_incompatible_checker_version_is_rejected(self):
        certificate = replace(
            self.build_certificate(), checker_version='0.0.0'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('checker version is incompatible', report.errors)

    def test_missing_inputs_are_rejected(self):
        certificate = ip.Certificate(
            claim=ip.KERNEL_STAGE5_REFERENCE_CLAIM,
            proof={},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest({}),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('proof has no inputs', report.errors)

    def test_facts_report_in_range_status(self):
        facts = proof_carrying.stage5_reference_proof_facts(
            stage5_reference.stage5_certificate_inputs(
                stage5_reference.ReferenceFormat(4, 4), 3, 16
            )
        )
        self.assertTrue(facts['is_valid'])
        self.assertTrue(facts['in_range'])
        facts = proof_carrying.stage5_reference_proof_facts(
            stage5_reference.stage5_certificate_inputs(
                stage5_reference.ReferenceFormat(4, 4), 100, 1
            )
        )
        self.assertTrue(facts['is_valid'])
        self.assertFalse(facts['in_range'])


class BindingContractTests(unittest.TestCase):
    def test_bind_library_rejects_missing_exports(self):
        math_library = ctypes.util.find_library('m')
        if math_library is None:
            self.skipTest('libm is not available')
        with self.assertRaises(ValueError):
            stage5_reference.bind_library(math_library)


class ExtractedBindingTests(unittest.TestCase):
    def setUp(self):
        self.library = stage5_reference.load_default_library()
        if self.library is None:
            self.skipTest('Stage 5 reference library has not been built')

    def test_extracted_endpoints_match_pure_reference(self):
        cases = (
            (4, 4, 3, 16),
            (4, 4, -3, 16),
            (4, 4, 9, 16),
            (4, 2, 100, 1),
            (1, 3, -7, 2),
        )
        for unit_den, steps, numerator, denominator in cases:
            with self.subTest(case=(unit_den, steps, numerator, denominator)):
                reference_format = stage5_reference.ReferenceFormat(unit_den, steps)
                native = self.library.round_scaled(
                    reference_format, numerator, denominator
                )
                pure = stage5_reference.reference_rounding(
                    reference_format, numerator, denominator
                )
                self.assertEqual(native, pure)

    def test_binding_is_not_presented_as_a_verified_artifact(self):
        boundary = ip.trusted_base_boundary_facts()
        self.assertIn(
            'stage5_extracted_kernel_implementation',
            boundary['excluded_claims'],
        )
        self.assertIn(
            'extracted_c_binary_conformance',
            boundary['excluded_claims'],
        )


if __name__ == '__main__':
    unittest.main()
