"""Tests for the C4-strict slice 63 mixed-sign zero-sum core (G7b)."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'exponent_normal_holds',
    'mixed_sign_holds',
    'left_pattern_valid',
    'right_pattern_valid',
    'left_decode_matches',
    'right_decode_matches',
    'equal_mantissas_hold',
    'sum_matches_recomputed',
    'sum_zero_holds',
    'down_exponent_zero_holds',
    'up_exponent_zero_holds',
    'down_bits_encoded',
    'up_bits_encoded',
    'down_kind_matches',
    'up_kind_matches',
    'down_decodes',
    'up_decodes',
    'down_le_sum',
    'sum_le_up',
    'zero_sum_enclosure_holds',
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


CASES = (1, 2, 3, 512, 1076, 2044)


def witness_payload(exponent=512, mantissa=5, left_sign=True):
    """Return a rational wire payload for one exact mixed-sign zero sum."""
    magnitude_value = magnitude(exponent, mantissa)
    left_value = -magnitude_value if left_sign else magnitude_value
    right_value = magnitude_value if left_sign else -magnitude_value
    return {
        'exponent': exponent,
        'left_bits': bits(exponent, mantissa, sign=left_sign),
        'right_bits': bits(exponent, mantissa, sign=not left_sign),
        'left_value': wire(left_value),
        'right_value': wire(right_value),
        'sum_value': wire(Fraction(0)),
        'down_bits': bits(0, 0, sign=False),
        'up_bits': bits(0, 0, sign=False),
        'down_value': wire(Fraction(0)),
        'up_value': wire(Fraction(0)),
        'down_kind': 'zero',
        'up_kind': 'zero',
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_mixed_sign_zero_sum_spec_facts()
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
    facts = ip.binary64_mixed_sign_zero_sum_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_MIXED_SIGN_ZERO_SUM_CLAIM,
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


class Binary64MixedSignZeroSumExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_MIXED_SIGN_ZERO_SUM_CLAIM,
            ip.binary64_mixed_sign_zero_sum_spec_facts,
            ip.binary64_mixed_sign_zero_sum_facts,
            ip.check_binary64_mixed_sign_zero_sum_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_zero_sum_boundary(self):
        claim = ip.BINARY64_MIXED_SIGN_ZERO_SUM_CLAIM
        self.assertEqual(claim, 'kernel.binary64_mixed_sign_zero_sum.v1')
        self.assertNotIn('verified', claim)
        specification = ip.binary64_mixed_sign_zero_sum_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_mixed_sign_zero_sum_outward',
        )
        self.assertEqual(len(specification['checked_facts']), 20)
        self.assertEqual(
            specification['conclusion'],
            'exact_zero_sum_enclosed_by_binary64_zero_container',
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'IEEE_754_rounding',
            'full_binary64_conformance',
            'binary64_arithmetic',
            'full_binary64_addition',
            'full_binary64_subtraction',
            'binary64_negative_addition',
            'binary64_negative_subtraction',
            'binary64_negative_multiplication',
            'binary64_negative_division',
            'mixed_sign_binary64_arithmetic',
            'binary64_subtraction',
            'binary64_multiplication',
            'binary64_division',
            'cross_binade_renormalization',
            'full_binary64_outward_rounding',
            'rounding_mode_conformance',
            'fraction_to_binary64_conversion',
            'overflow_underflow_subnormal',
            'binary64_exact_subnormal',
            'normal_subnormal_transition',
            'NaN_infinity_enclosure',
            'fenv_state',
            'observed_endpoints_produced_by_the_declared_binary',
            'compiler_flags_conformance',
            'observed_float_inputs',
            'binary64_positive_result_sum',
            'binary64_negative_result_sum',
            'binary64_zero_difference',
            'signed_zero_semantics',
        ):
            self.assertIn(non_claim, excluded)
        self.assertNotIn('binary64_zero_sum', excluded)


class Binary64MixedSignZeroSumContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_valid_zero_sums_are_accepted(self):
        for exponent in CASES:
            for left_sign in (True, False):
                with self.subTest(exponent=exponent, left_sign=left_sign):
                    certificate = witness_certificate(
                        witness_payload(exponent, 7, left_sign)
                    )
                    report = ip.check_certificate_by_trusted_base(certificate)
                    self.assertTrue(report.is_valid, report.errors)
                    self.assertTrue(report.claim_holds, report.errors)
                    self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_mixed_sign_zero_sum_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_exact_zero_and_container(self):
        certificate = witness_certificate(
            witness_payload(1076, 41, left_sign=False)
        )
        facts = ip.binary64_mixed_sign_zero_sum_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['left_bits'][0], False)
        self.assertEqual(facts['right_bits'][0], True)
        self.assertEqual(facts['left_signed'], magnitude(1076, 41))
        self.assertEqual(facts['right_signed'], -magnitude(1076, 41))
        self.assertEqual(facts['sum_recomputed'], Fraction(0))
        self.assertEqual(facts['down_bits'], (0, 0))
        self.assertEqual(facts['up_bits'], (0, 0))
        self.assertEqual(facts['down_decoded'], Fraction(0))
        self.assertEqual(facts['up_decoded'], Fraction(0))
        self.assertEqual(facts['down_kind'], 'zero')
        self.assertEqual(facts['up_kind'], 'zero')
        self.assertTrue(facts['mixed_sign_holds'])
        self.assertTrue(facts['down_le_sum'])
        self.assertTrue(facts['sum_le_up'])
        for field in CHECKED_FACTS:
            self.assertIs(facts[field], True)
            self.assertIs(certificate.proof['inputs'][field], True)

    def test_unequal_mantissas_are_rejected(self):
        payload = witness_payload(512, 5)
        payload['right_bits'] = bits(512, 6, sign=False)
        payload['right_value'] = wire(magnitude(512, 6))
        certificate = witness_certificate(payload)
        facts = ip.binary64_mixed_sign_zero_sum_facts(
            certificate.proof['inputs']
        )
        self.assertIs(facts['equal_mantissas_hold'], False)
        self.assertIs(facts['sum_zero_holds'], False)
        self.assertFalse(
            ip.check_certificate_by_trusted_base(certificate).is_valid
        )

    def test_same_sign_patterns_are_rejected(self):
        for sign in (True, False):
            with self.subTest(sign=sign):
                payload = witness_payload(512, 5)
                payload['right_bits'] = bits(512, 5, sign=sign)
                payload['left_bits'] = bits(512, 5, sign=sign)
                value = -magnitude(512, 5) if sign else magnitude(512, 5)
                payload['left_value'] = wire(value)
                payload['right_value'] = wire(value)
                payload['sum_value'] = wire(2 * value)
                certificate = witness_certificate(payload)
                facts = ip.binary64_mixed_sign_zero_sum_facts(
                    certificate.proof['inputs']
                )
                self.assertIs(facts['mixed_sign_holds'], False)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(
                        certificate
                    ).is_valid
                )

    def test_nonzero_sum_value_is_rejected(self):
        payload = witness_payload()
        payload['sum_value'] = wire(Fraction(1, 2))
        certificate = witness_certificate(payload)
        facts = ip.binary64_mixed_sign_zero_sum_facts(
            certificate.proof['inputs']
        )
        self.assertIs(facts['sum_matches_recomputed'], False)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sum_matches_recomputed must be true',
            ' '.join(report.errors),
        )

    def test_nonzero_endpoint_is_rejected(self):
        for field in ('down_value', 'up_value'):
            with self.subTest(field=field):
                payload = witness_payload()
                payload[field] = wire(Fraction(1, 2))
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('must be true', ' '.join(report.errors))

    def test_invalid_exponents_are_rejected(self):
        for exponent in (0, 2045, -1):
            with self.subTest(exponent=exponent):
                payload = witness_payload(512, 5)
                payload['exponent'] = exponent
                payload['left_bits'] = bits(exponent, 5, sign=True)
                payload['right_bits'] = bits(exponent, 5, sign=False)
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'exponent_normal_holds must be true',
                    ' '.join(report.errors),
                )

    def test_invalid_input_patterns_are_rejected(self):
        mutations = (
            ('left_bits', bits(512, 2 ** 52, sign=True)),
            ('left_bits', bits(512, -1, sign=True)),
            ('left_bits', bits(513, 5, sign=True)),
            ('left_bits', bits(512, 5, sign=1)),
            ('right_bits', bits(513, 5, sign=False)),
            ('right_bits', bits(512, 2 ** 52, sign=False)),
            ('right_bits', bits(512, 5, sign=0)),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload()
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)

    def test_wrong_output_bits_are_rejected(self):
        # The zero container must be the canonical (0, 0) positive pattern.
        for field in ('down_bits', 'up_bits'):
            for value in (
                bits(0, 1, sign=False),
                bits(1, 0, sign=False),
                bits(0, 0, sign=True),
                bits(0, 2 ** 52, sign=False),
            ):
                with self.subTest(field=field, value=value):
                    payload = witness_payload()
                    payload[field] = value
                    certificate = witness_certificate(payload)
                    self.assertFalse(
                        ip.check_certificate_by_trusted_base(
                            certificate
                        ).is_valid
                    )

    def test_wrong_kind_is_rejected(self):
        for field in ('down_kind', 'up_kind'):
            with self.subTest(field=field):
                payload = witness_payload()
                payload[field] = 'subnormal'
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(certificate).is_valid
                )

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('exponent', 512.0),
            ('exponent', '512'),
            ('left_bits', bits(512, 5.0, sign=True)),
            ('right_bits', bits('512', 5, sign=False)),
            ('left_value', 1.0),
            ('sum_value', '0'),
            ('down_value', {'numerator': 0.0, 'denominator': 1}),
            ('up_value', {'numerator': 0, 'denominator': 0}),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload()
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
                inputs.__setitem__('zero_sum_enclosure_holds', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'zero_sum_enclosure_holds must be true',
            ' '.join(report.errors),
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_MIXED_SIGN_ZERO_SUM_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 zero-sum inputs must be a dictionary',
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
            claim='kernel.binary64_mixed_sign_zero_sum_other.v1',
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
