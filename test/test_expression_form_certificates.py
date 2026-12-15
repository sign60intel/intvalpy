"""Tests for proof-carrying centered, slope and bicentric form evaluations."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


def affine_expression_and_box():
    """Return an expression whose form evaluations are exactly dyadic."""
    x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
    expression = x_coordinate * y_coordinate - x_coordinate + 3
    box = (ip.Interval(1, 2), ip.Interval(1, 2))
    return expression, box


def quadratic_expression_and_box():
    """Return a univariate expression with a nontrivial derivative enclosure."""
    x_coordinate, = ip.interval_variables('x_coordinate')
    return x_coordinate ** 2 + x_coordinate, (ip.Interval(1, 2),)


class ExpressionFormExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.EXPRESSION_CENTERED_FORM_CLAIM,
            ip.EXPRESSION_WIDENED_CENTERED_FORM_CLAIM,
            ip.EXPRESSION_SLOPE_FORM_CLAIM,
            ip.EXPRESSION_BICENTRIC_FORM_CLAIM,
            ip.EXPRESSION_FORM_CLAIMS,
            ip.ExpressionFormCertificate,
            ip.expression_form_spec_facts,
            ip.expression_form_proof_facts,
            ip.check_expression_form_proof,
            ip.centered_form_certificate,
            ip.slope_form_certificate,
            ip.bicentric_form_certificate,
        ):
            self.assertIsNotNone(exported)

    def test_claims_are_distinct_and_not_labelled_verified(self):
        claims = ip.EXPRESSION_FORM_CLAIMS
        self.assertEqual(len(claims), len(set(claims)))
        for claim in claims:
            self.assertIn('expression', claim)
            self.assertNotIn('verified', claim)
        self.assertIs(
            ip.EXPRESSION_SLOPE_FORM_CLAIM,
            ip.EXPRESSION_WIDENED_CENTERED_FORM_CLAIM,
        )
        self.assertNotIn('slope_form', ip.EXPRESSION_SLOPE_FORM_CLAIM)

    def test_slope_evidence_does_not_claim_the_book_slope_form(self):
        specification = ip.expression_form_spec_facts(ip.EXPRESSION_SLOPE_FORM_CLAIM)
        self.assertEqual(
            specification['conclusion'],
            'widened_centered_form_value_recomputed_from_the_dag',
        )
        self.assertIn(
            'book_slope_form_definition_3_3_4', specification['excluded_claims']
        )
        self.assertIn(
            'vertex_divided_difference_hull_encloses_coordinate_slopes',
            specification['external_hypotheses'],
        )
        self.assertIn(
            'vertex_divided_differences_recomputed', specification['checked_facts']
        )

    def test_fixed_specifications_separate_hypotheses_from_facts(self):
        for claim in ip.EXPRESSION_FORM_CLAIMS:
            with self.subTest(claim=claim):
                spec = ip.expression_form_spec_facts(claim)
                self.assertIsNotNone(spec)
                self.assertTrue(spec['external_hypotheses'])
                self.assertTrue(spec['checked_facts'])
                self.assertTrue(spec['excluded_claims'])
                mean_value_hypotheses = [
                    item
                    for item in spec['external_hypotheses']
                    if 'mean_value_identity' in item
                ]
                if claim == ip.EXPRESSION_CENTERED_FORM_CLAIM:
                    self.assertEqual(mean_value_hypotheses, [])
                    self.assertIn(
                        'divided_differences_enclosed_by_the_jacobian',
                        spec['checked_facts'],
                    )
                else:
                    self.assertTrue(mean_value_hypotheses)
                self.assertTrue(
                    any(
                        item.startswith('machine_checked_')
                        for item in spec['excluded_claims']
                    )
                )
                self.assertNotIn('verified', ' '.join(spec['checked_facts']))

    def test_centered_form_discharges_the_mean_value_identity(self):
        specification = ip.expression_form_spec_facts(
            ip.EXPRESSION_CENTERED_FORM_CLAIM
        )
        self.assertEqual(
            specification['external_hypotheses'],
            ('serialized_dag_represents_the_supplied_expression',),
        )
        self.assertNotIn(
            'centered_form_mean_value_identity_for_the_supplied_expression',
            specification['external_hypotheses'],
        )


class AcceptedFormCertificates(unittest.TestCase):
    def setUp(self):
        self.expression, self.box = affine_expression_and_box()

    def test_centered_form_is_accepted(self):
        certificate = ip.centered_form_certificate(self.expression, self.box)
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)
        self.assertEqual(certificate.exact_value, ('9/4', '21/4'))
        self.assertEqual(certificate.observed_value, (2.25, 5.25))

    def test_centered_form_uses_the_library_center(self):
        certificate = ip.centered_form_certificate(self.expression, self.box)
        self.assertEqual(certificate.proof['inputs']['center'], ['3/2', '3/2'])
        library_value = ip.centered_form(self.expression, self.box)
        self.assertEqual(
            certificate.observed_value, (float(library_value.a), float(library_value.b))
        )

    def test_explicit_center_is_recorded_and_accepted(self):
        certificate = ip.centered_form_certificate(
            self.expression, self.box, center=(Fraction(5, 4), Fraction(3, 2))
        )
        self.assertEqual(certificate.proof['inputs']['center'], ['5/4', '3/2'])
        self.assertTrue(certificate.is_certified)

    def test_slope_form_is_accepted(self):
        certificate = ip.slope_form_certificate(self.expression, self.box)
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(certificate.is_certified)
        self.assertEqual(certificate.proof['inputs']['form'], 'slope')
        library_value = ip.slope_form(self.expression, self.box)
        self.assertEqual(
            certificate.observed_value, (float(library_value.a), float(library_value.b))
        )

    def test_power_expression_is_accepted_by_all_forms(self):
        expression, box = quadratic_expression_and_box()
        certificates = (
            ip.centered_form_certificate(expression, box),
            ip.slope_form_certificate(expression, box),
            ip.bicentric_form_certificate(expression, box),
        )
        for certificate in certificates:
            with self.subTest(claim=certificate.claim):
                self.assertTrue(certificate.check().is_valid, certificate.check().errors)
                self.assertTrue(certificate.is_certified)

    def test_bicentric_form_with_centered_evaluations_is_accepted(self):
        certificate = ip.bicentric_form_certificate(self.expression, self.box)
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(certificate.is_certified)
        self.assertEqual(certificate.proof['inputs']['use_slopes'], False)
        library_value = ip.bicentric_form(self.expression, self.box)
        self.assertEqual(
            certificate.observed_value, (float(library_value.a), float(library_value.b))
        )

    def test_bicentric_form_with_slope_evaluations_is_accepted(self):
        certificate = ip.bicentric_form_certificate(
            self.expression, self.box, use_slopes=True
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(certificate.is_certified)
        self.assertEqual(certificate.proof['inputs']['use_slopes'], True)

    def test_certificate_envelope_and_fixed_spec_are_recorded(self):
        certificate = ip.centered_form_certificate(self.expression, self.box)
        self.assertIsInstance(certificate, ip.Certificate)
        self.assertEqual(
            certificate.checker_version, ip.CERTIFICATE_CHECKER_VERSION
        )
        self.assertEqual(
            certificate.inputs_hash,
            ip.canonical_digest(certificate.proof['inputs']),
        )
        spec = ip.expression_form_spec_facts(certificate.claim)
        self.assertEqual(certificate.external_hypotheses, tuple(spec['external_hypotheses']))
        self.assertEqual(certificate.checked_facts, tuple(spec['checked_facts']))
        self.assertEqual(certificate.excluded_claims, tuple(spec['excluded_claims']))
        self.assertEqual(certificate.conclusion, spec['conclusion'])

    def test_exact_value_encloses_the_recomputed_form_facts(self):
        certificate = ip.slope_form_certificate(self.expression, self.box)
        facts = ip.expression_form_proof_facts(
            certificate.proof['inputs'], certificate.claim
        )
        self.assertFalse(facts['errors'])
        self.assertEqual(facts['exact'], (Fraction(9, 4), Fraction(21, 4)))
        self.assertEqual(
            (
                Fraction(certificate.exact_value[0]),
                Fraction(certificate.exact_value[1]),
            ),
            facts['exact'],
        )
        self.assertTrue(facts['conforms'])


class RejectedFormCertificates(unittest.TestCase):
    def setUp(self):
        self.expression, self.box = affine_expression_and_box()
        self.certificate = ip.centered_form_certificate(self.expression, self.box)

    def test_center_outside_the_box_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'outside box'):
            ip.centered_form_certificate(
                self.expression, self.box, center=(Fraction(3, 2), Fraction(5, 2))
            )

    def test_non_dyadic_box_is_rejected_by_the_checker(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['box'][0] = ['0', '1/3']
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('not dyadic', ' '.join(report.errors))

    def test_transcendental_expression_is_rejected(self):
        x_coordinate, _ = ip.interval_variables('x_coordinate', 'y_coordinate')
        with self.assertRaisesRegex(ValueError, 'exact rational DAG'):
            ip.centered_form_certificate(x_coordinate.exp(), (ip.Interval(1, 2),))

    def test_division_by_an_interval_containing_zero_is_rejected(self):
        x_coordinate, _ = ip.interval_variables('x_coordinate', 'y_coordinate')
        with self.assertRaisesRegex(ValueError, 'containing zero'):
            ip.slope_form_certificate(
                x_coordinate / ip.Interval(-1, 1), (ip.Interval(1, 2),)
            )

    def test_tampered_exact_value_is_rejected(self):
        certificate = replace(self.certificate, exact_value=('0', '1'))
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn('exact value does not match', ' '.join(report.errors))

    def test_tampered_jacobian_is_rejected(self):
        certificate = replace(self.certificate, jacobian_value=(('0', '1'), ('0', '1')))
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn('jacobian does not match', ' '.join(report.errors))

    def test_tampered_observed_value_is_rejected(self):
        certificate = replace(self.certificate, observed_value=(2.0, 5.0))
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn('observed value does not match', ' '.join(report.errors))

    def test_tampered_dag_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['dag']['right']['endpoints'] = ['4', '4']
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn('exact value does not match', ' '.join(report.errors))

    def test_tampered_box_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['box'][0] = ['1', '3']
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)

    def test_tampered_center_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['center'][0] = '3'
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)

    def test_tampered_second_center_with_recomputed_hash_is_rejected(self):
        certificate = ip.bicentric_form_certificate(
            self.expression, self.box
        )
        self.assertTrue(certificate.check().is_valid)
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['second_center'][0] = '7'
        tampered = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = tampered.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(tampered.is_certified)
        self.assertIn('second center', ' '.join(report.errors))

    def test_non_boolean_use_slopes_is_rejected(self):
        certificate = ip.bicentric_form_certificate(
            self.expression, self.box
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['use_slopes'] = 'yes'
        tampered = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = tampered.check()
        self.assertFalse(report.is_valid)
        self.assertIn('use_slopes must be a boolean', ' '.join(report.errors))

    def test_tampered_form_with_recomputed_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['form'] = 'slope'
        certificate = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('form does not match the claim', ' '.join(report.errors))

    def test_tampered_specification_fields_are_rejected(self):
        certificate = replace(
            self.certificate, external_hypotheses=('invented_hypothesis',)
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('external_hypotheses does not match', ' '.join(report.errors))

    def test_tampered_checked_facts_are_rejected(self):
        certificate = replace(self.certificate, checked_facts=())
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checked_facts does not match', ' '.join(report.errors))

    def test_tampered_excluded_claims_are_rejected(self):
        certificate = replace(self.certificate, excluded_claims=())
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('excluded_claims does not match', ' '.join(report.errors))

    def test_tampered_conclusion_is_rejected(self):
        certificate = replace(self.certificate, conclusion='everything_is_proven')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('conclusion does not match', ' '.join(report.errors))

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='0' * 64)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_incompatible_checker_version_is_rejected(self):
        certificate = replace(self.certificate, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_wrong_claim_is_rejected(self):
        certificate = replace(self.certificate, claim='expression.other_form.v1')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('claim has no trusted-base checker', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_expression_form_proof(
            self.certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))

    def test_unknown_claim_facts_are_rejected(self):
        facts = ip.expression_form_proof_facts({}, 'expression.unknown.v1')
        self.assertEqual(facts['errors'], ['unknown expression form claim'])


if __name__ == '__main__':
    unittest.main()
