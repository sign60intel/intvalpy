"""Integration contracts for the Stage 5 reference and Cython slices.

This test ties the two Stage 5 mechanisms together without adding any claim:
the extracted rational library, the pure reference and the real Cython oracle
are checked on the same finite rational cases, and the extracted endpoints are
fed through the existing Stage 5 certificate checker.
"""

import os
from fractions import Fraction
import unittest

import intvalpy as ip
from intvalpy.kernel import stage5_reference
from intvalpy.kernel import stage5_regression_oracle as oracle


class Stage5IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.cases = (
            oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 3, 4),
            oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 3, 16),
            oracle.Stage5RegressionCase(ip.ReferenceFormat(8, 8), -5, 8),
        )
        self.library = stage5_reference.load_default_library()
        self.library_is_configured = bool(
            os.environ.get('INTVALPY_STAGE5_REFERENCE_LIBRARY')
        )

    def reference_endpoints(self, case):
        down_scaled, up_scaled = stage5_reference.reference_rounding(
            case.reference_format, case.numerator, case.denominator
        )
        unit_den = case.reference_format.unit_den
        return (
            down_scaled,
            up_scaled,
            Fraction(down_scaled, unit_den),
            Fraction(up_scaled, unit_den),
        )

    def test_reference_extracted_and_cython_agree(self):
        for case in self.cases:
            with self.subTest(case=(case.numerator, case.denominator)):
                down_scaled, up_scaled, reference_down, reference_up = (
                    self.reference_endpoints(case)
                )
                report = oracle.compare_cython_point_endpoints(case)
                self.assertTrue(report.matches, report.discrepancies)
                self.assertEqual(report.reference_down, reference_down)
                self.assertEqual(report.reference_up, reference_up)
                if self.library is not None:
                    self.assertEqual(
                        self.library.round_scaled(
                            case.reference_format, case.numerator,
                            case.denominator
                        ),
                        (down_scaled, up_scaled),
                    )
                elif self.library_is_configured:
                    self.fail('configured Stage 5 reference library failed to load')

    def test_addition_agrees_across_reference_extracted_and_cython(self):
        reference_format = ip.ReferenceFormat(4, 4)
        additions = (
            ((1, 4), (1, 2)),
            ((1, 16), (1, 16)),
        )
        for left, right in additions:
            with self.subTest(left=left, right=right):
                left_case = oracle.Stage5RegressionCase(reference_format, *left)
                right_case = oracle.Stage5RegressionCase(reference_format, *right)
                report = oracle.compare_cython_point_addition(left_case, right_case)
                self.assertEqual(report.operation, 'addition')
                self.assertTrue(report.matches, report.discrepancies)
                if self.library is None:
                    if self.library_is_configured:
                        self.fail('configured Stage 5 reference library failed to load')
                    continue
                exact_sum = left_case.exact_value + right_case.exact_value
                native = self.library.round_scaled(
                    reference_format, exact_sum.numerator, exact_sum.denominator
                )
                pure = stage5_reference.reference_rounding(
                    reference_format, exact_sum.numerator, exact_sum.denominator
                )
                self.assertEqual(native, pure)
                self.assertEqual(
                    report.reference_down,
                    Fraction(pure[0], reference_format.unit_den),
                )
                self.assertEqual(
                    report.reference_up,
                    Fraction(pure[1], reference_format.unit_den),
                )

    def test_extracted_endpoints_pass_the_stage5_certificate_checker(self):
        if self.library is None:
            self.skipTest('Stage 5 reference library has not been built')
        case = self.cases[0]
        down_scaled, up_scaled = self.library.round_scaled(
            case.reference_format, case.numerator, case.denominator
        )
        inputs = {
            'unit_den': case.reference_format.unit_den,
            'steps': case.reference_format.steps,
            'numerator': case.numerator,
            'denominator': case.denominator,
            'down_scaled': down_scaled,
            'up_scaled': up_scaled,
        }
        certificate = ip.Certificate(
            claim=ip.KERNEL_STAGE5_REFERENCE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertTrue(report.is_valid, report.errors)

    def test_integration_does_not_add_a_conformance_claim(self):
        boundary = ip.trusted_base_boundary_facts()
        for excluded in (
            'stage5_extracted_kernel_implementation',
            'extracted_c_binary_conformance',
            'verified_compiled_kernel',
        ):
            self.assertIn(excluded, boundary['excluded_claims'])
        self.assertNotIn(
            'cython_conformance_is_a_regression_bridge_not_a_kernel_proof',
            boundary['external_hypotheses'],
        )
        self.assertEqual(
            boundary['external_hypotheses'],
            (
                'legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path',
                'other_transcendental_paths_are_outside_machine_checked_kernel_scope',
            ),
        )
        self.assertNotIn(
            'rational_enclosures_for_exp_log_sin_and_cos_are_sound',
            boundary['external_hypotheses'],
        )
        self.assertNotIn(
            'proof_inputs_faithfully_serialize_the_mathematical_objects',
            boundary['external_hypotheses'],
        )
        stage5_claims = [
            claim for claim in ip.trusted_base_claims()
            if 'stage5' in claim.lower()
        ]
        self.assertEqual(
            stage5_claims,
            [
                ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
                ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
                ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
                ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM,
                ip.KERNEL_STAGE5_REFERENCE_CLAIM,
                ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM,
            ],
        )


if __name__ == '__main__':
    unittest.main()
