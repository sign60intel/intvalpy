"""Tests for the C4-strict slice 9 mixed-sign subtraction (positive result) core."""

import copy
from dataclasses import replace
from fractions import Fraction
import math
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'exponent_normal_holds',
    'left_sign_positive',
    'right_sign_negative',
    'left_pattern_valid',
    'right_pattern_valid',
    'left_decode_matches',
    'right_decode_matches',
    'difference_matches_recomputed',
    'scaled_matches_average',
    'scaled_in_range',
    'down_bits_encoded',
    'up_bits_encoded',
    'down_mantissa_valid',
    'up_mantissa_valid',
    'down_decodes',
    'up_decodes',
    'down_le_difference',
    'difference_le_up',
    'outward_subtraction_holds',
)


def wire(value):
    """Encode a Fraction in the strict integer wire format."""
    return {'numerator': value.numerator, 'denominator': value.denominator}


def bits(exponent, mantissa, sign=True):
    """Return a binary64 bit-container wire dictionary."""
    return {'sign': sign, 'exponent': exponent, 'mantissa': mantissa}


def magnitude(exponent, mantissa):
    """Return the exact positive-normal magnitude decode."""
    return Fraction(2 ** 52 + mantissa) * Fraction(2) ** (exponent - 1075)


def components(exponent, left_mantissa, right_mantissa):
    """Return exact signed decodes, difference and canonical output enclosure."""
    left = magnitude(exponent, left_mantissa)
    right = -magnitude(exponent, right_mantissa)
    difference = left - right  # = left + right_magnitude
    out_exponent = exponent + 1
    scaled = difference / Fraction(2) ** (out_exponent - 1075) - Fraction(
        2 ** 52
    )
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down = magnitude(out_exponent, down_mantissa)
    up = magnitude(out_exponent, up_mantissa)
    return {
        'left': left,
        'right': right,
        'difference': difference,
        'scaled': scaled,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down': down,
        'up': up,
    }


CASES = (
    (1, 0, 0),
    (1, 5, 2),
    (512, 0, 2 ** 52 - 1),
    (1000, 2 ** 52 // 3, 2 ** 52 // 5),
    (2044, 2 ** 52 - 1, 2 ** 52 - 2),
)


def witness_payload(
    exponent=1,
    left_mantissa=0,
    right_mantissa=0,
):
    """Return a rational wire payload for one valid mixed-sign subtraction."""
    parts = components(exponent, left_mantissa, right_mantissa)
    return {
        'exponent': exponent,
        'left_bits': bits(exponent, left_mantissa, sign=False),
        'right_bits': bits(exponent, right_mantissa, sign=True),
        'left_value': wire(parts['left']),
        'right_value': wire(parts['right']),
        'difference_value': wire(parts['difference']),
        'down_bits': bits(
            exponent + 1, parts['down_mantissa'], sign=False
        ),
        'up_bits': bits(exponent + 1, parts['up_mantissa'], sign=False),
        'down_value': wire(parts['down']),
        'up_value': wire(parts['up']),
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_mixed_sign_subtraction_positive_spec_facts()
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
    facts = ip.binary64_mixed_sign_subtraction_positive_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_CLAIM,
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


class Binary64MixedSignSubtractionPositiveExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_CLAIM,
            ip.binary64_mixed_sign_subtraction_positive_spec_facts,
            ip.binary64_mixed_sign_subtraction_positive_facts,
            ip.check_binary64_mixed_sign_subtraction_positive_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_subtraction_boundary(self):
        claim = ip.BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_CLAIM
        self.assertEqual(
            claim, 'kernel.binary64_mixed_sign_subtraction_positive.v1'
        )
        self.assertNotIn('verified', claim)
        specification = (
            ip.binary64_mixed_sign_subtraction_positive_spec_facts()
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_mixed_sign_subtraction_positive_outward',
        )
        self.assertEqual(len(specification['checked_facts']), 19)
        excluded = specification['excluded_claims']
        for non_claim in (
            'IEEE_754_rounding',
            'full_binary64_conformance',
            'binary64_arithmetic',
            'full_binary64_addition',
            'full_binary64_subtraction',
            'full_binary64_multiplication',
            'full_binary64_division',
            'binary64_negative_addition',
            'binary64_negative_subtraction',
            'binary64_negative_multiplication',
            'binary64_negative_division',
            'binary64_subtraction',
            'binary64_multiplication',
            'binary64_division',
            'mixed_sign_binary64_addition',
            'mixed_sign_binary64_multiplication',
            'mixed_sign_binary64_division',
            'cross_binade_renormalization',
            'binary64_negative_difference',
            'binary64_zero_difference',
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
        self.assertNotIn('mixed_sign_binary64_subtraction', excluded)


class Binary64MixedSignSubtractionPositiveContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_valid_differences_are_accepted(self):
        for case in CASES:
            with self.subTest(case=case):
                certificate = witness_certificate(witness_payload(*case))
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_mixed_sign_subtraction_positive_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_exact_difference_and_enclosure(self):
        for case in CASES:
            with self.subTest(case=case):
                certificate = witness_certificate(witness_payload(*case))
                facts = (
                    ip.binary64_mixed_sign_subtraction_positive_facts(
                        certificate.proof['inputs']
                    )
                )
                parts = components(*case)
                self.assertEqual(facts['errors'], ())
                self.assertEqual(facts['left_decoded'], parts['left'])
                self.assertEqual(facts['difference_recomputed'], parts['difference'])
                self.assertEqual(facts['scaled'], parts['scaled'])
                self.assertEqual(
                    facts['down_mantissa'], parts['down_mantissa']
                )
                self.assertEqual(facts['up_mantissa'], parts['up_mantissa'])
                self.assertEqual(facts['down_decoded'], parts['down'])
                self.assertEqual(facts['up_decoded'], parts['up'])
                self.assertTrue(facts['down_le_difference'])
                self.assertTrue(facts['difference_le_up'])
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True)
                    self.assertIs(certificate.proof['inputs'][field], True)

    def test_substituted_difference_with_recomputed_facts_is_rejected(self):
        payload = witness_payload(1, 5, 2)
        payload['difference_value'] = wire(Fraction(1, 2))
        certificate = witness_certificate(payload)
        self.assertFalse(
            ip.binary64_mixed_sign_subtraction_positive_facts(
                certificate.proof['inputs']
            )['difference_matches_recomputed']
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'difference_matches_recomputed must be true',
            ' '.join(report.errors),
        )

    def test_substituted_endpoint_with_recomputed_facts_is_rejected(self):
        for field in ('down_value', 'up_value'):
            with self.subTest(field=field):
                payload = witness_payload(1, 5, 2)
                payload[field] = wire(Fraction(1, 2))
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('must be true', ' '.join(report.errors))

    def test_invalid_exponents_are_rejected(self):
        for exponent in (0, 2045, -1):
            with self.subTest(exponent=exponent):
                payload = witness_payload(1, 0, 0)
                payload['exponent'] = exponent
                payload['left_bits'] = bits(exponent, 0, sign=False)
                payload['right_bits'] = bits(exponent, 0, sign=True)
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'exponent_normal_holds must be true',
                    ' '.join(report.errors),
                )

    def test_invalid_input_patterns_are_rejected(self):
        mutations = (
            ('left_bits', bits(1, 2 ** 52, sign=False)),
            ('left_bits', bits(1, -1, sign=False)),
            ('left_bits', bits(1, 0, sign=True)),
            ('right_bits', bits(1, 2 ** 52, sign=True)),
            ('right_bits', bits(1, -1, sign=True)),
            ('right_bits', bits(1, 0, sign=False)),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(1, 0, 0)
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)

    def test_wrong_output_bits_are_rejected(self):
        for field in ('down_bits', 'up_bits'):
            for sign in (True,):
                with self.subTest(field=field, sign=sign):
                    payload = witness_payload(1, 0, 0)
                    payload[field] = bits(1, 0, sign=sign)
                    certificate = witness_certificate(payload)
                    self.assertFalse(
                        ip.check_certificate_by_trusted_base(
                            certificate
                        ).is_valid
                    )
            for mantissa in (-1, 2 ** 52):
                with self.subTest(field=field, mantissa=mantissa):
                    payload = witness_payload(1, 0, 0)
                    payload[field] = bits(2, mantissa, sign=False)
                    certificate = witness_certificate(payload)
                    self.assertFalse(
                        ip.check_certificate_by_trusted_base(
                            certificate
                        ).is_valid
                    )

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('exponent', 1.0),
            ('exponent', '1'),
            ('left_bits', bits(1, 0.0, sign=False)),
            ('right_bits', bits('1', 0, sign=True)),
            ('left_value', 1.0),
            ('difference_value', '1'),
            ('down_value', {'numerator': 1.0, 'denominator': 1}),
            ('up_value', {'numerator': 1, 'denominator': 0}),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(1, 0, 0)
                payload[field] = value
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(certificate).is_valid
                )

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
                inputs.__setitem__('outward_subtraction_holds', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'outward_subtraction_holds must be true', ' '.join(report.errors)
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 mixed-sign subtraction inputs must be a dictionary',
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
            claim='kernel.binary64_mixed_sign_subtraction_positive_other.v1',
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
