"""Tests for WP-L4-1 slice 26: inclusion -> polynomial-core bridge.

A polynomial-only inclusion witness can be promoted to the machine-checked
rational polynomial DAG core claim. Division/power witnesses stay per-instance
only: the bridge rejects them instead of approximating.
"""

import unittest

import intvalpy as ip


def inclusion_certificate(expression, inner, outer):
    certificate = ip.expression_inclusion_certificate(expression, inner, outer)
    report = certificate.check()
    assert report.is_valid, report.errors
    return certificate


class InclusionToPolynomialCoreBridgeTest(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for name in (
            'expression_polynomial_core_inputs_from_inclusion',
            'proof_carrying_expression_polynomial_core_from_inclusion',
            'check_expression_polynomial_core_from_inclusion',
        ):
            self.assertTrue(hasattr(ip, name), name)

    def test_polynomial_inclusion_bridges_to_checked_core(self):
        (x,) = ip.interval_variables('x')
        expression = x + ip.Interval(1, 1)
        source = inclusion_certificate(
            expression, [ip.Interval(0, 1)], [ip.Interval(-1, 2)]
        )
        report = ip.check_expression_polynomial_core_from_inclusion(source)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        bridged = ip.proof_carrying_expression_polynomial_core_from_inclusion(
            source
        )
        self.assertEqual(
            bridged.claim, ip.EXPRESSION_POLYNOMIAL_CORE_CLAIM
        )
        # The bridged flag is recomputed, not copied from the source.
        self.assertEqual(
            bridged.proof['inputs']['inclusion_preserved'],
            bool(source.inclusion_preserved),
        )

    def test_product_inclusion_bridges(self):
        x, y = ip.interval_variables('x', 'y')
        expression = x * y - x
        source = inclusion_certificate(
            expression,
            [ip.Interval(0, 1), ip.Interval(0, 1)],
            [ip.Interval(-1, 2), ip.Interval(-1, 2)],
        )
        report = ip.check_expression_polynomial_core_from_inclusion(source)
        self.assertTrue(report.is_valid, report.errors)

    def test_division_inclusion_is_rejected_by_the_bridge(self):
        (x,) = ip.interval_variables('x')
        expression = x / ip.Interval(2, 3)
        source = inclusion_certificate(
            expression, [ip.Interval(0, 1)], [ip.Interval(-1, 2)]
        )
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_inclusion(source)

    def test_power_inclusion_is_rejected_by_the_bridge(self):
        (x,) = ip.interval_variables('x')
        expression = x**2
        source = inclusion_certificate(
            expression, [ip.Interval(0, 1)], [ip.Interval(-1, 2)]
        )
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_inclusion(source)

    def test_non_inclusion_source_is_rejected(self):
        (x,) = ip.interval_variables('x')
        expression = x + ip.Interval(1, 1)
        source = inclusion_certificate(
            expression, [ip.Interval(0, 1)], [ip.Interval(-1, 2)]
        )
        self.assertTrue(source.check().is_valid)
        # Corrupt the envelope: bridge must refuse an invalid source.
        from dataclasses import replace

        broken = replace(source, checker_version='tampered')
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_inclusion(broken)

    def test_form_certificate_is_not_an_inclusion_source(self):
        (x,) = ip.interval_variables('x')
        expression = x + ip.Interval(1, 1)
        form = ip.centered_form_certificate(
            expression, [ip.Interval(0, 1)], center=[0.5]
        )
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_inclusion(form)

    def test_bridge_follows_tampered_but_valid_dag(self):
        # Same separation of concerns as the form bridge: the source checker
        # rejects stale fields, the bridge follows the tampered-but-valid
        # source. A tamper toward division is rejected by the bridge itself.
        import copy
        from dataclasses import replace

        (x,) = ip.interval_variables('x')
        expression = x + ip.Interval(1, 1)
        source = inclusion_certificate(
            expression, [ip.Interval(0, 1)], [ip.Interval(-1, 2)]
        )
        proof = copy.deepcopy(source.proof)
        proof['inputs']['dag']['right']['endpoints'] = ['2', '2']
        tampered = replace(
            source,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        source_report = tampered.check()
        self.assertFalse(source_report.is_valid)
        bridge_report = ip.check_expression_polynomial_core_from_inclusion(
            tampered
        )
        self.assertTrue(bridge_report.is_valid, bridge_report.errors)
        division_proof = copy.deepcopy(source.proof)
        division_proof['inputs']['dag'] = {
            'kind': 'binary',
            'operation': 'division',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': ['2', '3']},
        }
        division_source = replace(
            source,
            proof=division_proof,
            inputs_hash=ip.canonical_digest(division_proof['inputs']),
        )
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_inclusion(
                division_source
            )


if __name__ == '__main__':
    unittest.main()
