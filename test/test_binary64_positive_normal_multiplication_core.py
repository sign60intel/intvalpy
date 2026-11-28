"""Tests for the WP-3 positive-normal binary64 multiplication enclosure core."""

import copy
from dataclasses import replace
from fractions import Fraction
import math
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'exponent_normal_holds',
    'output_exponent_normal_holds',
    'shift_nonnegative_holds',
    'exponent_relation_holds',
    'left_pattern_valid',
    'right_pattern_valid',
    'left_decode_matches',
    'right_decode_matches',
    'product_matches_recomputed',
    'shifted_product_in_range',
    'scaled_matches_shifted_product',
    'scaled_in_range',
    'down_bits_encoded',
    'up_bits_encoded',
    'down_mantissa_valid',
    'up_mantissa_valid',
    'down_decodes',
    'up_decodes',
    'down_le_product',
    'product_le_up',
    'outward_multiplication_holds',
)


def wire(value):
    """Encode a Fraction in the strict integer wire format."""
    return {'numerator': value.numerator, 'denominator': value.denominator}


def bits(exponent, mantissa, sign=False):
    """Return a binary64 bit-container wire dictionary."""
    return {'sign': sign, 'exponent': exponent, 'mantissa': mantissa}


def decode(exponent, mantissa):
    """Return the exact positive-normal rational decode."""
    return Fraction(2 ** 52 + mantissa) * Fraction(2) ** (exponent - 1075)


def components(exponent, output_exponent, shift, left_mantissa, right_mantissa):
    """Return exact decodes, product and canonical output enclosure."""
    left = decode(exponent, left_mantissa)
    right = decode(exponent, right_mantissa)
    product = left * right
    significand_product = (2 ** 52 + left_mantissa) * (
        2 ** 52 + right_mantissa
    )
    shifted_product = Fraction(significand_product, 2 ** shift)
    scaled = product / Fraction(2) ** (output_exponent - 1075) - Fraction(
        2 ** 52
    )
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down = decode(output_exponent, down_mantissa)
    up = decode(output_exponent, up_mantissa)
    return {
        'left': left,
        'right': right,
        'product': product,
        'significand_product': significand_product,
        'shifted_product': shifted_product,
        'scaled': scaled,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down': down,
        'up': up,
    }


CASES = (
    (512, 1, 52, 0, 0),
    (512, 1, 52, 1, 2),
    (512, 2, 53, 2 ** 51, 2 ** 51 + 1),
    (1000, 977, 52, 5, 7),
    (1534, 2045, 52, 3, 11),
    (1000, 978, 53, 2 ** 51 + 3, 2 ** 51 + 9),
    (1533, 2044, 53, 2 ** 52 - 1, 2 ** 52 - 2),
)


def witness_payload(
    exponent=512,
    output_exponent=1,
    shift=52,
    left_mantissa=1,
    right_mantissa=2,
):
    """Return a rational wire payload for one valid multiplication."""
    parts = components(
        exponent, output_exponent, shift, left_mantissa, right_mantissa
    )
    return {
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': bits(exponent, left_mantissa),
        'right_bits': bits(exponent, right_mantissa),
        'left_value': wire(parts['left']),
        'right_value': wire(parts['right']),
        'product_value': wire(parts['product']),
        'down_bits': bits(output_exponent, parts['down_mantissa']),
        'up_bits': bits(output_exponent, parts['up_mantissa']),
        'down_value': wire(parts['down']),
        'up_value': wire(parts['up']),
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_positive_normal_multiplication_spec_facts()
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
    facts = ip.binary64_positive_normal_multiplication_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM,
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


class Binary64PositiveNormalMultiplicationExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM,
            ip.binary64_positive_normal_multiplication_spec_facts,
            ip.binary64_positive_normal_multiplication_facts,
            ip.check_binary64_positive_normal_multiplication_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_multiplication_boundary(self):
        claim = ip.BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM
        self.assertEqual(
            claim, 'kernel.binary64_positive_normal_multiplication.v1'
        )
        self.assertNotIn('verified', claim)
        specification = (
            ip.binary64_positive_normal_multiplication_spec_facts()
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_positive_normal_multiplication_outward',
        )
        self.assertEqual(len(specification['checked_facts']), 21)
        excluded = specification['excluded_claims']
        for non_claim in (
            'IEEE_754_rounding',
            'full_binary64_conformance',
            'binary64_arithmetic',
            'full_binary64_addition',
            'full_binary64_subtraction',
            'full_binary64_multiplication',
            'binary64_division',
            'cross_binade_renormalization',
            'binary64_exact_product',
            'full_binary64_outward_rounding',
            'rounding_mode_conformance',
            'fraction_to_binary64_conversion',
            'overflow_underflow_subnormal',
            'NaN_infinity_enclosure',
            'fenv_state',
            'observed_endpoints_produced_by_the_declared_binary',
            'compiler_flags_conformance',
            'observed_float_inputs',
            'compiled_binary64_conformance',
            'compiled_fenv_conformance',
        ):
            self.assertIn(non_claim, excluded)
        self.assertNotIn('binary64_multiplication', excluded)


class Binary64PositiveNormalMultiplicationContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_valid_multiplications_are_accepted(self):
        for case in CASES:
            with self.subTest(case=case):
                certificate = witness_certificate(witness_payload(*case))
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_positive_normal_multiplication_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_exact_product_and_enclosure(self):
        for case in CASES:
            with self.subTest(case=case):
                certificate = witness_certificate(witness_payload(*case))
                facts = (
                    ip.binary64_positive_normal_multiplication_facts(
                        certificate.proof['inputs']
                    )
                )
                parts = components(*case)
                self.assertEqual(facts['errors'], ())
                self.assertEqual(facts['left_decoded'], parts['left'])
                self.assertEqual(facts['right_decoded'], parts['right'])
                self.assertEqual(
                    facts['product_recomputed'], parts['product']
                )
                self.assertEqual(
                    facts['significand_product'],
                    parts['significand_product'],
                )
                self.assertEqual(
                    facts['shifted_product'], parts['shifted_product']
                )
                self.assertEqual(facts['scaled'], parts['scaled'])
                self.assertEqual(
                    facts['down_mantissa'], parts['down_mantissa']
                )
                self.assertEqual(facts['up_mantissa'], parts['up_mantissa'])
                self.assertEqual(facts['down_decoded'], parts['down'])
                self.assertEqual(facts['up_decoded'], parts['up'])
                self.assertTrue(facts['down_le_product'])
                self.assertTrue(facts['product_le_up'])
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True)
                    self.assertIs(certificate.proof['inputs'][field], True)

    def test_inexact_product_uses_distinct_floor_and_ceil(self):
        certificate = witness_certificate(witness_payload())
        facts = ip.binary64_positive_normal_multiplication_facts(
            certificate.proof['inputs']
        )
        self.assertNotEqual(facts['scaled'].denominator, 1)
        self.assertEqual(facts['down_mantissa'], 3)
        self.assertEqual(facts['up_mantissa'], 4)
        self.assertTrue(
            ip.check_binary64_positive_normal_multiplication_proof(
                certificate
            ).is_valid
        )

    def test_exact_lower_bound_product_is_accepted(self):
        certificate = witness_certificate(
            witness_payload(512, 1, 52, 0, 0)
        )
        facts = ip.binary64_positive_normal_multiplication_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(facts['shifted_product'], Fraction(2 ** 52))
        self.assertEqual(facts['scaled'], Fraction(0))
        self.assertEqual(facts['down_mantissa'], facts['up_mantissa'])
        self.assertTrue(
            ip.check_certificate_by_trusted_base(certificate).is_valid
        )

    def test_scaled_product_is_shifted_significand_product(self):
        certificate = witness_certificate(
            witness_payload(512, 2, 53, 2 ** 51, 2 ** 51 + 1)
        )
        facts = ip.binary64_positive_normal_multiplication_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(
            facts['significand_product'],
            (2 ** 52 + 2 ** 51) * (2 ** 52 + 2 ** 51 + 1),
        )
        self.assertEqual(
            facts['shifted_product'],
            Fraction(facts['significand_product'], 2 ** 53),
        )
        self.assertEqual(
            facts['scaled'],
            facts['shifted_product'] - Fraction(2 ** 52),
        )

    def test_substituted_product_with_recomputed_facts_is_rejected(self):
        payload = witness_payload(512, 1, 52, 1, 2)
        payload['product_value'] = wire(Fraction(1, 2))
        certificate = witness_certificate(payload)
        self.assertFalse(
            ip.binary64_positive_normal_multiplication_facts(
                certificate.proof['inputs']
            )['product_matches_recomputed']
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'product_matches_recomputed must be true',
            ' '.join(report.errors),
        )

    def test_substituted_endpoint_with_recomputed_facts_is_rejected(self):
        for field in ('down_value', 'up_value'):
            with self.subTest(field=field):
                payload = witness_payload(512, 1, 52, 1, 2)
                payload[field] = wire(Fraction(1, 2))
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('must be true', ' '.join(report.errors))

    def test_invalid_input_and_output_exponents_are_rejected(self):
        for exponent in (0, 2045, -1):
            with self.subTest(exponent=exponent):
                certificate = witness_certificate(
                    witness_payload(exponent, exponent - 1, 52, 1, 2)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'exponent_normal_holds must be true',
                    ' '.join(report.errors),
                )
        for output_exponent in (0, 2046, -1):
            with self.subTest(output_exponent=output_exponent):
                certificate = witness_certificate(
                    witness_payload(
                        output_exponent + 1, output_exponent, 52, 1, 2
                    )
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'output_exponent_normal_holds must be true',
                    ' '.join(report.errors),
                )

    def test_wrong_binade_relation_is_rejected(self):
        for shift in (0, 51, 53):
            with self.subTest(shift=shift):
                certificate = witness_certificate(
                    witness_payload(512, 1, shift, 1, 2)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'exponent_relation_holds must be true',
                    ' '.join(report.errors),
                )

    def test_negative_shift_is_rejected(self):
        payload = witness_payload(512, 1, 52, 1, 2)
        payload['shift'] = -1
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'shift_nonnegative_holds must be true',
            ' '.join(report.errors),
        )

    def test_shifted_product_range_is_rejected(self):
        too_small = witness_certificate(
            witness_payload(512, 2, 53, 0, 0)
        )
        report = ip.check_certificate_by_trusted_base(too_small)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'shifted_product_in_range must be true',
            ' '.join(report.errors),
        )
        too_large = witness_certificate(
            witness_payload(512, 1, 52, 2 ** 52 - 1, 2 ** 52 - 1)
        )
        report = ip.check_certificate_by_trusted_base(too_large)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'shifted_product_in_range must be true',
            ' '.join(report.errors),
        )

    def test_invalid_input_patterns_are_rejected(self):
        mutations = (
            ('left_bits', bits(512, 2 ** 52)),
            ('left_bits', bits(512, -1)),
            ('left_bits', bits(513, 1)),
            ('left_bits', bits(512, 1, sign=True)),
            ('right_bits', bits(513, 2)),
            ('right_bits', bits(512, 2 ** 52)),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(512, 1, 52, 1, 2)
                payload[field] = value
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(certificate).is_valid
                )

    def test_wrong_output_bits_are_rejected(self):
        for field in ('down_bits', 'up_bits'):
            for mantissa in (-1, 2 ** 52):
                with self.subTest(field=field, mantissa=mantissa):
                    payload = witness_payload(512, 1, 52, 1, 2)
                    payload[field] = bits(1, mantissa)
                    certificate = witness_certificate(payload)
                    self.assertFalse(
                        ip.check_certificate_by_trusted_base(
                            certificate
                        ).is_valid
                    )
            with self.subTest(field=field):
                payload = witness_payload(512, 1, 52, 1, 2)
                payload[field] = bits(2, 3)
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(certificate).is_valid
                )

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('exponent', 512.0),
            ('output_exponent', '1'),
            ('shift', 52.0),
            ('left_bits', bits(512, 1 + 0.0)),
            ('right_bits', bits('512', 2)),
            ('left_value', 1.0),
            ('product_value', '1'),
            ('down_value', {'numerator': 1.0, 'denominator': 1}),
            ('up_value', {'numerator': 1, 'denominator': 0}),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(512, 1, 52, 1, 2)
                payload[field] = value
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(certificate).is_valid
                )

    def test_extreme_shift_is_rejected_before_exponentiation(self):
        for shift in (10 ** 6, -10 ** 6):
            with self.subTest(shift=shift):
                payload = witness_payload(512, 1, 52, 1, 2)
                payload['shift'] = shift
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('shift outside', ' '.join(report.errors))

    def test_false_or_missing_facts_are_rejected(self):
        for field in CHECKED_FACTS:
            with self.subTest(field=field):
                false_certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(
                        field, False
                    ),
                )
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(
                        false_certificate
                    ).is_valid
                )
                missing_certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.pop(field),
                )
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(
                        missing_certificate
                    ).is_valid
                )

    def test_declared_flags_cannot_change_classification(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__('declared_conformant', True),
                inputs.__setitem__('outward_multiplication_holds', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'outward_multiplication_holds must be true',
            ' '.join(report.errors),
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 multiplication inputs must be a dictionary',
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
            claim='kernel.binary64_positive_normal_multiplication_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_other_checker_version_is_rejected(self):
        certificate = replace(
            self.certificate,
            checker_version=ip.CERTIFICATE_CHECKER_VERSION + '-other',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
