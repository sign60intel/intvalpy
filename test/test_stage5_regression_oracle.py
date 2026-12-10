"""Contracts for the Stage 5 Cython regression oracle."""

import json
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from fractions import Fraction

import intvalpy as ip
from intvalpy.kernel import stage5_regression_oracle as oracle


class BiasedArithmetic:
    """Deliberately wrong observer used to prove the oracle detects regressions."""

    def __init__(self, lower, upper):
        self.lower = lower
        self.upper = upper

    def __truediv__(self, other):
        return SimpleNamespace(a=self.lower + 1.0, b=self.upper + 1.0)


class NonFiniteArithmetic:
    """Observer that returns a non-finite endpoint instead of a real interval."""

    endpoint = float('nan')

    def __init__(self, lower, upper):
        self.lower = lower
        self.upper = upper

    def __truediv__(self, other):
        return SimpleNamespace(a=self.endpoint, b=self.endpoint)


class InfiniteArithmetic(NonFiniteArithmetic):
    """Non-finite observer variant using positive infinity."""

    endpoint = float('inf')


class BiasedAdditionArithmetic:
    """Observer whose addition shifts endpoints to simulate a regression."""

    def __init__(self, lower, upper):
        self.lower = lower
        self.upper = upper

    def __add__(self, other):
        return SimpleNamespace(a=self.lower + 0.25, b=self.upper + 0.25)


class NonFiniteAdditionArithmetic:
    """Addition observer that returns a non-finite endpoint."""

    endpoint = float('nan')

    def __init__(self, lower, upper):
        self.lower = lower
        self.upper = upper

    def __add__(self, other):
        return SimpleNamespace(a=self.endpoint, b=self.endpoint)


class InfiniteAdditionArithmetic(NonFiniteAdditionArithmetic):
    """Non-finite addition observer variant using positive infinity."""

    endpoint = float('inf')


class OracleScopeTests(unittest.TestCase):
    def test_aligned_values_match_the_quantum_grid(self):
        cases = (
            (4, 4, 3, 4),
            (4, 4, 1, 2),
            (8, 8, -5, 8),
            (16, 32, 1, 1),
        )
        for unit_den, steps, numerator, denominator in cases:
            with self.subTest(case=(unit_den, steps, numerator, denominator)):
                case = oracle.Stage5RegressionCase(
                    ip.ReferenceFormat(unit_den, steps), numerator, denominator
                )
                report = oracle.compare_cython_point_endpoints(case)
                exact = Fraction(numerator, denominator)
                self.assertTrue(report.is_on_quantum_grid)
                self.assertTrue(report.matches, report.discrepancies)
                self.assertEqual(report.reference_down, exact)
                self.assertEqual(report.reference_up, exact)
                self.assertEqual(report.kernel_down, float(exact))
                self.assertEqual(report.kernel_up, float(exact))

    def test_off_grid_values_are_enclosed_by_the_reference(self):
        cases = (
            (4, 4, 3, 16, Fraction(0), Fraction(1, 4)),
            (8, 8, -7, 32, Fraction(-1, 4), Fraction(-1, 8)),
        )
        for unit_den, steps, numerator, denominator, expected_down, expected_up in cases:
            with self.subTest(case=(unit_den, steps, numerator, denominator)):
                case = oracle.Stage5RegressionCase(
                    ip.ReferenceFormat(unit_den, steps), numerator, denominator
                )
                report = oracle.compare_cython_point_endpoints(case)
                self.assertFalse(report.is_on_quantum_grid)
                self.assertTrue(report.is_enclosed)
                self.assertTrue(report.matches, report.discrepancies)
                self.assertEqual(report.reference_down, expected_down)
                self.assertEqual(report.reference_up, expected_up)
                self.assertLessEqual(report.reference_down, Fraction(report.kernel_down))
                self.assertGreaterEqual(report.reference_up, Fraction(report.kernel_up))

    def test_out_of_range_value_is_rejected(self):
        case = oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 100, 1)
        with self.assertRaises(ValueError):
            oracle.compare_cython_point_endpoints(case)

    def test_non_exact_quotient_is_rejected(self):
        case = oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 1, 3)
        with self.assertRaises(ValueError):
            oracle.compare_cython_point_endpoints(case)

    def test_zero_and_negative_denominators_are_rejected(self):
        for denominator in (0, -4):
            with self.subTest(denominator=denominator):
                case = oracle.Stage5RegressionCase(
                    ip.ReferenceFormat(4, 4), 3, denominator
                )
                with self.assertRaises(ValueError):
                    oracle.compare_cython_point_endpoints(case)

    def test_huge_integer_operands_are_rejected(self):
        case = oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 10 ** 400, 1)
        with self.assertRaises(ValueError):
            oracle.compare_cython_point_endpoints(case)


class AdditionOracleTests(unittest.TestCase):
    def test_aligned_sums_match_the_quantum_grid(self):
        additions = (
            (ip.ReferenceFormat(4, 4), (1, 4), (1, 2)),
            (ip.ReferenceFormat(8, 8), (-5, 8), (1, 8)),
            (ip.ReferenceFormat(16, 32), (1, 2), (1, 4)),
        )
        for reference_format, left, right in additions:
            with self.subTest(left=left, right=right):
                left_case = oracle.Stage5RegressionCase(reference_format, *left)
                right_case = oracle.Stage5RegressionCase(reference_format, *right)
                report = oracle.compare_cython_point_addition(left_case, right_case)
                exact_sum = left_case.exact_value + right_case.exact_value
                self.assertEqual(report.operation, 'addition')
                self.assertTrue(report.is_on_quantum_grid)
                self.assertTrue(report.matches, report.discrepancies)
                self.assertEqual(report.reference_down, exact_sum)
                self.assertEqual(report.reference_up, exact_sum)
                self.assertEqual(report.kernel_down, float(exact_sum))
                self.assertEqual(report.kernel_up, float(exact_sum))

    def test_off_grid_sums_are_enclosed_by_the_reference(self):
        additions = (
            (ip.ReferenceFormat(4, 4), (1, 16), (1, 16), Fraction(0), Fraction(1, 4)),
            (ip.ReferenceFormat(8, 8), (-1, 32), (1, 16), Fraction(0), Fraction(1, 8)),
        )
        for reference_format, left, right, expected_down, expected_up in additions:
            with self.subTest(left=left, right=right):
                left_case = oracle.Stage5RegressionCase(reference_format, *left)
                right_case = oracle.Stage5RegressionCase(reference_format, *right)
                report = oracle.compare_cython_point_addition(left_case, right_case)
                self.assertFalse(report.is_on_quantum_grid)
                self.assertTrue(report.is_enclosed)
                self.assertTrue(report.matches, report.discrepancies)
                self.assertEqual(report.reference_down, expected_down)
                self.assertEqual(report.reference_up, expected_up)
                self.assertLessEqual(report.reference_down, Fraction(report.kernel_down))
                self.assertGreaterEqual(report.reference_up, Fraction(report.kernel_up))

    def test_non_representable_sum_is_rejected(self):
        reference_format = ip.ReferenceFormat(1, 2 ** 62)
        left_case = oracle.Stage5RegressionCase(reference_format, 2 ** 61, 1)
        right_case = oracle.Stage5RegressionCase(reference_format, 1, 1)
        with self.assertRaises(ValueError):
            oracle.compare_cython_point_addition(left_case, right_case)

    def test_out_of_range_sum_is_rejected(self):
        reference_format = ip.ReferenceFormat(4, 4)
        left_case = oracle.Stage5RegressionCase(reference_format, 3, 4)
        right_case = oracle.Stage5RegressionCase(reference_format, 3, 4)
        with self.assertRaises(ValueError):
            oracle.compare_cython_point_addition(left_case, right_case)

    def test_mismatched_reference_formats_are_rejected(self):
        left_case = oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 1, 4)
        right_case = oracle.Stage5RegressionCase(ip.ReferenceFormat(8, 8), 1, 8)
        with self.assertRaises(ValueError):
            oracle.compare_cython_point_addition(left_case, right_case)

    def test_bool_operands_are_rejected_in_addition(self):
        reference_format = ip.ReferenceFormat(4, 4)
        normal = oracle.Stage5RegressionCase(reference_format, 1, 4)
        for left, right in (
            (oracle.Stage5RegressionCase(reference_format, True, 4), normal),
            (normal, oracle.Stage5RegressionCase(reference_format, 1, True)),
        ):
            with self.subTest(left=(left.numerator, left.denominator),
                              right=(right.numerator, right.denominator)):
                with self.assertRaises(TypeError):
                    oracle.compare_cython_point_addition(left, right)

    def test_huge_integer_operands_are_rejected_in_addition(self):
        reference_format = ip.ReferenceFormat(4, 4)
        huge = oracle.Stage5RegressionCase(reference_format, 10 ** 400, 1)
        normal = oracle.Stage5RegressionCase(reference_format, 1, 4)
        for left, right in ((huge, normal), (normal, huge)):
            with self.subTest(left=left.numerator, right=right.numerator):
                with self.assertRaises(ValueError):
                    oracle.compare_cython_point_addition(left, right)

    def test_biased_addition_observer_is_detected(self):
        reference_format = ip.ReferenceFormat(4, 4)
        left_case = oracle.Stage5RegressionCase(reference_format, 1, 4)
        right_case = oracle.Stage5RegressionCase(reference_format, 1, 2)
        report = oracle.compare_cython_point_addition(
            left_case, right_case, BiasedAdditionArithmetic
        )
        self.assertFalse(report.matches)
        self.assertFalse(report.is_enclosed)
        self.assertTrue(
            any('enclosure' in reason for reason in report.discrepancies),
            report.discrepancies,
        )

    def test_non_finite_addition_observers_yield_structured_reports(self):
        reference_format = ip.ReferenceFormat(4, 4)
        left_case = oracle.Stage5RegressionCase(reference_format, 1, 4)
        right_case = oracle.Stage5RegressionCase(reference_format, 1, 2)
        for arithmetic_class in (
            NonFiniteAdditionArithmetic, InfiniteAdditionArithmetic
        ):
            with self.subTest(observer=arithmetic_class.__name__):
                report = oracle.compare_cython_point_addition(
                    left_case, right_case, arithmetic_class
                )
                self.assertFalse(report.matches)
                self.assertIn('kernel endpoints are not finite', report.discrepancies)

    def test_addition_restores_rounding_mode(self):
        before = ip.current_rounding_mode()
        reference_format = ip.ReferenceFormat(4, 4)
        left_case = oracle.Stage5RegressionCase(reference_format, 1, 4)
        right_case = oracle.Stage5RegressionCase(reference_format, 1, 2)
        oracle.compare_cython_point_addition(left_case, right_case)
        self.assertEqual(ip.current_rounding_mode(), before)

    def test_default_addition_observer_is_the_compiled_class(self):
        self.assertIs(
            oracle.observe_point_addition.__defaults__[-1], ip.ClassicalArithmetic
        )
        self.assertIs(
            oracle.compare_cython_point_addition.__defaults__[-1],
            ip.ClassicalArithmetic,
        )

    def test_reports_label_their_observed_operation(self):
        reference_format = ip.ReferenceFormat(4, 4)
        case = oracle.Stage5RegressionCase(reference_format, 1, 4)
        division_report = oracle.compare_cython_point_endpoints(case)
        addition_report = oracle.compare_cython_point_addition(case, case)
        self.assertEqual(division_report.operation, 'point_division')
        self.assertEqual(addition_report.operation, 'addition')


class RegressionDetectionTests(unittest.TestCase):
    def test_biased_observer_is_detected(self):
        case = oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 3, 4)
        report = oracle.compare_cython_point_endpoints(case, BiasedArithmetic)
        self.assertFalse(report.matches)
        self.assertFalse(report.is_enclosed)
        self.assertTrue(
            any('enclosure' in reason for reason in report.discrepancies),
            report.discrepancies,
        )

    def test_non_finite_observers_yield_structured_reports(self):
        case = oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 3, 4)
        for arithmetic_class in (NonFiniteArithmetic, InfiniteArithmetic):
            with self.subTest(observer=arithmetic_class.__name__):
                report = oracle.compare_cython_point_endpoints(
                    case, arithmetic_class
                )
                self.assertFalse(report.matches)
                self.assertIn('kernel endpoints are not finite', report.discrepancies)

    def test_default_observation_restores_rounding_mode(self):
        before = ip.current_rounding_mode()
        case = oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 3, 4)
        oracle.compare_cython_point_endpoints(case)
        self.assertEqual(ip.current_rounding_mode(), before)

    def test_default_observer_is_the_compiled_class(self):
        self.assertIs(
            oracle.observe_point_division.__defaults__[-1], ip.ClassicalArithmetic
        )
        self.assertIs(
            oracle.compare_cython_point_endpoints.__defaults__[-1],
            ip.ClassicalArithmetic,
        )

    def test_batch_returns_one_report_per_case(self):
        cases = (
            oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 3, 4),
            oracle.Stage5RegressionCase(ip.ReferenceFormat(4, 4), 3, 16),
        )
        reports = oracle.run_stage5_regression_cases(cases)
        self.assertEqual(len(reports), len(cases))
        self.assertTrue(all(report.matches for report in reports))


class NonClaimTests(unittest.TestCase):
    def test_non_claims_are_explicit(self):
        for non_claim in (
            'cython_conformance',
            'compiled_binary64_conformance',
            'verified_kernel_implementation',
            'full_binary64_coverage',
            'out_of_range_enclosure',
        ):
            self.assertIn(non_claim, oracle.ORACLE_NON_CLAIMS)

    def test_oracle_does_not_register_a_new_theorem_claim(self):
        self.assertFalse(
            any(name.endswith('_CLAIM') for name in vars(oracle))
        )
        expected_claims = {
            value for name, value in vars(ip).items()
            if name.endswith('_CLAIM') and isinstance(value, str)
        }
        expected_claims.update(ip.SOLVER_THEOREM_CLAIMS)
        self.assertEqual(set(ip.trusted_base_claims()), expected_claims)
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
        source_root = Path(
            os.environ.get(
                'INTVALPY_SOURCE_ROOT',
                str(Path(__file__).resolve().parents[1]),
            )
        )
        registry = json.loads(
            (source_root / 'proofs' / 'theorem_registry.json').read_text(
                encoding='utf-8'
            )
        )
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


if __name__ == '__main__':
    unittest.main()
