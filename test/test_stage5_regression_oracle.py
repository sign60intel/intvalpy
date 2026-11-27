"""Contracts for the Stage 5 Cython regression oracle."""

import json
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
        stage5_claims = [
            claim for claim in ip.trusted_base_claims()
            if 'stage5' in claim.lower()
        ]
        self.assertEqual(stage5_claims, [ip.KERNEL_STAGE5_REFERENCE_CLAIM])
        registry = json.loads(
            (Path(__file__).resolve().parents[1] / 'proofs'
             / 'theorem_registry.json').read_text(encoding='utf-8')
        )
        for theorem in registry['theorems']:
            theorem_id = theorem['theorem_id'].lower()
            if 'stage5' in theorem_id:
                self.assertNotIn('conformance', theorem_id)
                self.assertNotIn('cython', theorem_id)


if __name__ == '__main__':
    unittest.main()
