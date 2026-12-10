"""Deterministic property-style checks and claim-guard mutations for Stage 6."""

import json
import os
from pathlib import Path
import random
from fractions import Fraction
import unittest
from unittest.mock import patch

import intvalpy as ip
from intvalpy.kernel import stage5_regression_oracle as oracle


PROPERTY_SEED = 20261127
PROPERTY_CASE_COUNT = 48
REGISTRY_PATH = (
    Path(
        os.environ.get(
            'INTVALPY_SOURCE_ROOT', str(Path(__file__).resolve().parents[1])
        )
    )
    / 'proofs'
    / 'theorem_registry.json'
)


def make_representable_case(random_source, reference_format=None):
    """Build one finite dyadic case inside a chosen reference format."""
    if reference_format is None:
        unit_den = random_source.choice((2, 4, 8))
        steps = random_source.choice((8, 16, 32))
        reference_format = ip.ReferenceFormat(unit_den, steps)
    denominator = random_source.choice((1, 2, 4, 8, 16))
    max_numerator = int(
        Fraction(reference_format.steps, reference_format.unit_den)
        * denominator / 2
    )
    numerator = random_source.randint(-max_numerator, max_numerator)
    return oracle.Stage5RegressionCase(reference_format, numerator, denominator)


class Stage5OraclePropertyTests(unittest.TestCase):
    def test_random_division_cases_stay_within_the_reference_enclosure(self):
        random_source = random.Random(PROPERTY_SEED)
        for _ in range(PROPERTY_CASE_COUNT):
            case = make_representable_case(random_source)
            with self.subTest(case=(case.reference_format, case.numerator, case.denominator)):
                report = oracle.compare_cython_point_endpoints(case)
                self.assertEqual(report.operation, 'point_division')
                self.assertTrue(report.matches, report.discrepancies)
                self.assertTrue(report.is_enclosed)
                self.assertTrue(
                    report.reference_down
                    <= Fraction(report.kernel_down)
                    <= Fraction(report.kernel_up)
                    <= report.reference_up
                )

    def test_random_addition_cases_stay_within_the_reference_enclosure(self):
        random_source = random.Random(PROPERTY_SEED + 1)
        for _ in range(PROPERTY_CASE_COUNT):
            unit_den = random_source.choice((2, 4, 8))
            steps = random_source.choice((8, 16, 32))
            reference_format = ip.ReferenceFormat(unit_den, steps)
            left_case = make_representable_case(random_source, reference_format)
            right_case = make_representable_case(random_source, reference_format)
            self.assertTrue(reference_format.contains(left_case.exact_value))
            self.assertTrue(reference_format.contains(right_case.exact_value))
            self.assertTrue(
                reference_format.contains(left_case.exact_value + right_case.exact_value)
            )
            with self.subTest(left=left_case.exact_value, right=right_case.exact_value):
                report = oracle.compare_cython_point_addition(left_case, right_case)
                self.assertEqual(report.operation, 'addition')
                self.assertTrue(report.matches, report.discrepancies)
                self.assertTrue(report.is_enclosed)
                self.assertTrue(
                    report.reference_down
                    <= Fraction(report.kernel_down)
                    <= Fraction(report.kernel_up)
                    <= report.reference_up
                )

    def test_fixed_seed_reproduces_identical_reports(self):
        first_source = random.Random(PROPERTY_SEED + 2)
        second_source = random.Random(PROPERTY_SEED + 2)
        first_reports = tuple(
            oracle.compare_cython_point_endpoints(make_representable_case(first_source))
            for _ in range(8)
        )
        second_reports = tuple(
            oracle.compare_cython_point_endpoints(make_representable_case(second_source))
            for _ in range(8)
        )
        self.assertEqual(first_reports, second_reports)
        self.assertTrue(all(report.matches for report in first_reports))


class Stage5ClaimGuardMutationTests(unittest.TestCase):
    def assert_no_new_stage5_claims(self, trusted_claims=None, registry=None):
        self.assertEqual(
            [name for name in vars(oracle) if name.endswith('_CLAIM')], []
        )
        if trusted_claims is None:
            trusted_claims = ip.trusted_base_claims()
        expected_claims = {
            value for name, value in vars(ip).items()
            if name.endswith('_CLAIM') and isinstance(value, str)
        }
        expected_claims.update(ip.SOLVER_THEOREM_CLAIMS)
        self.assertEqual(set(trusted_claims), expected_claims)
        stage5_claims = [
            claim for claim in trusted_claims if 'stage5' in claim.lower()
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
        if registry is None:
            registry = json.loads(REGISTRY_PATH.read_text(encoding='utf-8'))
        for theorem in registry['theorems']:
            for identifier in (theorem['theorem_id'], theorem['bound_claim']):
                lowered = identifier.lower()
                if (
                    lowered
                    == 'kernel.stage5_pinned_native_conformance.v1'
                ):
                    # Strict C5 ADR: the owner authorized exactly this one
                    # pinned-native conformance claim.
                    continue
                if 'stage5' in lowered:
                    self.assertNotIn('conformance', lowered)
                    self.assertNotIn('cython', lowered)

    def test_baseline_guard_accepts_the_current_registry(self):
        self.assert_no_new_stage5_claims()

    def test_guard_rejects_an_injected_claim_constant(self):
        with patch.dict(
            vars(oracle), {'STAGE5_CONFORMANCE_CLAIM': 'kernel.stage5_conformance.v1'}
        ):
            with self.assertRaises(AssertionError):
                self.assert_no_new_stage5_claims()

    def test_guard_rejects_an_extra_trusted_base_claim(self):
        original_claims = list(ip.trusted_base_claims())
        injected_claims = original_claims + ['kernel.stage5_conformance.v1']
        with self.assertRaises(AssertionError):
            self.assert_no_new_stage5_claims(trusted_claims=injected_claims)

    def test_guard_rejects_a_stage5_conformance_bound_claim(self):
        registry = json.loads(REGISTRY_PATH.read_text(encoding='utf-8'))
        registry['theorems'][0]['bound_claim'] = 'kernel.stage5_conformance.v1'
        with self.assertRaises(AssertionError):
            self.assert_no_new_stage5_claims(registry=registry)


if __name__ == '__main__':
    unittest.main()
