"""Tests for the Stage 2 zero-free improper-denominator division core."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


PAYLOADS = {
    'narrow_improper': (
        ['1', '2'], ['0', '3'], ['4', '2'], ['3', '5/2'],
        ['1/2', '1/2'], ['0', '1'],
    ),
    'fractional_improper': (
        ['1', '3'], ['1/2', '4'], ['5', '3'], ['4', '7/2'],
        ['1/3', '3/5'], ['1/7', '1'],
    ),
    'point_numerator': (
        ['1', '1'], ['0', '2'], ['3', '2'], ['5/2', '11/5'],
        ['1/2', '1/3'], ['0', '4/5'],
    ),
}


CHECKED_FACTS = (
    'inner_left_nonnegative_proper_holds',
    'outer_left_nonnegative_proper_holds',
    'inner_right_positive_improper_holds',
    'outer_right_positive_improper_holds',
    'left_inclusion_holds',
    'right_inclusion_holds',
    'inner_reciprocal_recomputed',
    'outer_reciprocal_recomputed',
    'reciprocal_inclusion_holds',
    'inner_division_recomputed',
    'outer_division_recomputed',
    'division_inclusion_recomputed',
)


FIELDS = (
    'inner_left', 'outer_left', 'inner_right', 'outer_right',
    'inner_division', 'outer_division',
)


def witness_payload(kind='narrow_improper'):
    """Return a zero-free improper-denominator inclusion case."""
    values = PAYLOADS[kind]
    payload = {field: list(value) for field, value in zip(FIELDS, values)}
    for side in ('inner', 'outer'):
        denominator = payload[f'{side}_right']
        payload[f'{side}_reciprocal'] = [
            str(Fraction(1) / Fraction(denominator[1])),
            str(Fraction(1) / Fraction(denominator[0])),
        ]
    return payload


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.zero_free_improper_division_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else witness_payload()
    )
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    for field in CHECKED_FACTS:
        inputs[field] = True
    return ip.Certificate(
        claim=ip.ZERO_FREE_IMPROPER_DIVISION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ZeroFreeImproperDivisionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.ZERO_FREE_IMPROPER_DIVISION_CLAIM,
            ip.zero_free_improper_division_spec_facts,
            ip.zero_free_improper_division_facts,
            ip.check_zero_free_improper_division_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        self.assertNotIn('verified', ip.ZERO_FREE_IMPROPER_DIVISION_CLAIM)
        specification = ip.zero_free_improper_division_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'included_krDiv_zero_free_improper',
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'full_division_support',
            'division_by_zero_enclosure',
            'zero_containing_denominator_division',
            'negative_improper_denominator_division',
            'improper_numerator_division',
            'integer_power_support',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            self.assertIn(non_claim, excluded)
        self.assertNotIn('division_support', excluded)


class ZeroFreeImproperDivisionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_all_improper_denominator_cases_are_accepted(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_zero_free_improper_division_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_reciprocals_products_and_inclusions(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.zero_free_improper_division_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertTrue(facts[field], field)
                self.assertEqual(
                    facts['inner_division'],
                    tuple(
                        map(
                            Fraction,
                            certificate.proof['inputs']['inner_division'],
                        )
                    ),
                )

    def test_wrong_reciprocal_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inner_reciprocal', ['1', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inner_reciprocal_recomputed', ' '.join(report.errors))

    def test_wrong_inner_division_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inner_division', ['0', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inner_division_recomputed', ' '.join(report.errors))

    def test_zero_containing_denominator_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inner_right', ['2', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('not zero-free', ' '.join(report.errors))

    def test_proper_denominator_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inner_right', ['2', '4']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'inner_right_positive_improper_holds', ' '.join(report.errors)
        )

    def test_negative_improper_denominator_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inner_right', ['-2', '-4']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'inner_right_positive_improper_holds', ' '.join(report.errors)
        )

    def test_improper_numerator_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inner_left', ['2', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'inner_left_nonnegative_proper_holds', ' '.join(report.errors)
        )

    def test_negative_numerator_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inner_left', ['-2', '-1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'inner_left_nonnegative_proper_holds', ' '.join(report.errors)
        )

    def test_broken_right_inclusion_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('outer_right', ['5', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('right_inclusion_holds', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in CHECKED_FACTS:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(
                        field, False
                    ),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    f'{field} does not match the improper-division contract',
                    ' '.join(report.errors),
                )

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('division_inclusion_recomputed'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'division_inclusion_recomputed does not match the '
            'improper-division contract',
            ' '.join(report.errors),
        )

    def test_malformed_endpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'outer_right', ['not-rational', '1']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.ZERO_FREE_IMPROPER_DIVISION_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'zero-free improper division inputs must be a dictionary',
            ' '.join(report.errors),
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.zero_free_improper_division_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
