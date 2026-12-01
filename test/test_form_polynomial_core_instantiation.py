"""Live binding proof for WP-L4-1 slice 27: every form family bridges.

Centered, slope, bicentric and bicentric-with-slopes witnesses over the
polynomial fragment promote to the machine-checked rational polynomial DAG
core claim through the single ``*_from_form`` bridge. Power/division forms
stay per-instance only: the bridge rejects them instead of approximating.
"""

import unittest
from dataclasses import replace

import intvalpy as ip

_POLYNOMIAL_CLAIM = 'expression.rational_polynomial_dag_inclusion.v1'


def polynomial_expression():
    x, y = ip.interval_variables('x', 'y')
    return x * y - x + ip.Interval(1, 1)


def polynomial_box():
    return [ip.Interval(0, 1), ip.Interval(0, 1)]


def form_families():
    expression = polynomial_expression()
    box = polynomial_box()
    return {
        'centered': ip.centered_form_certificate(
            expression, box, center=[0.5, 0.5]
        ),
        'slope': ip.slope_form_certificate(expression, box, center=[0.5, 0.5]),
        'bicentric': ip.bicentric_form_certificate(expression, box),
        'bicentric-slopes': ip.bicentric_form_certificate(
            expression, box, use_slopes=True
        ),
    }


class FormPolynomialCoreInstantiationTest(unittest.TestCase):
    def test_public_bridge_symbols_are_exported(self):
        for name in (
            'expression_polynomial_core_inputs_from_form',
            'proof_carrying_expression_polynomial_core_from_form',
            'check_expression_polynomial_core_from_form',
        ):
            self.assertTrue(hasattr(ip, name), name)

    def test_every_form_family_bridges_to_the_registry_claim(self):
        for name, source in form_families().items():
            with self.subTest(family=name):
                self.assertTrue(source.check().is_valid)
                report = ip.check_expression_polynomial_core_from_form(source)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                bridged = ip.proof_carrying_expression_polynomial_core_from_form(
                    source
                )
                self.assertEqual(bridged.claim, _POLYNOMIAL_CLAIM)
                self.assertEqual(
                    bridged.claim, ip.EXPRESSION_POLYNOMIAL_CORE_CLAIM
                )
                self.assertTrue(
                    bridged.proof['inputs']['inclusion_preserved']
                )

    def test_power_forms_stay_per_instance_only(self):
        # Measured boundary: on x**2 the slope library evaluation itself is
        # non-finite ([nan, nan]) and bicentric enclosures do not overlap, so
        # the builder fail-closes before any bridge is reachable. Only the
        # centered power witness exists — and the bridge rejects it.
        (x,) = ip.interval_variables('x')
        expression = x**2
        box = [ip.Interval(0, 1)]
        with self.assertRaises(ValueError):
            ip.slope_form_certificate(expression, box, center=[0.5])
        with self.assertRaises(ValueError):
            ip.bicentric_form_certificate(expression, box)
        source = ip.centered_form_certificate(
            expression, box, center=[0.5]
        )
        self.assertTrue(source.check().is_valid)
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_form(source)

    def test_division_forms_are_rejected(self):
        (x,) = ip.interval_variables('x')
        expression = x / ip.Interval(2, 3)
        source = ip.centered_form_certificate(
            expression, [ip.Interval(0, 1)], center=[0.5]
        )
        self.assertTrue(source.check().is_valid)
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_form(source)

    def test_broken_envelope_is_rejected(self):
        source = form_families()['centered']
        broken = replace(source, checker_version='tampered')
        with self.assertRaises(ValueError):
            ip.expression_polynomial_core_inputs_from_form(broken)

    def test_bridge_follows_tampered_but_valid_center(self):
        # Separation of concerns, pinned: the source checker rejects the
        # tampered center, but the bridge honestly builds the core of the
        # tampered-but-valid source instead of second-guessing it. The bridge
        # is not a tamper detector; the source checker is.
        import copy

        source = form_families()['centered']
        proof = copy.deepcopy(source.proof)
        proof['inputs']['center'] = ['1/4', '3/4']
        tampered = replace(
            source,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        source_report = tampered.check()
        self.assertFalse(source_report.is_valid)
        self.assertIn('exact value does not match', ' '.join(source_report.errors))
        bridge_report = ip.check_expression_polynomial_core_from_form(tampered)
        self.assertTrue(bridge_report.is_valid, bridge_report.errors)
        self.assertTrue(bridge_report.claim_holds)


if __name__ == '__main__':
    unittest.main()
