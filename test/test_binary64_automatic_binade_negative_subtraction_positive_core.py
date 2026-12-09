"""Tests for the C4-strict slice 53 automatic-binade neg/neg positive-difference core."""

import copy
from dataclasses import replace
from fractions import Fraction
import math
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'left_exponent_normal_holds',
    'right_exponent_normal_holds',
    'output_exponent_normal_holds',
    'output_exponent_consistent',
    'left_sign_negative',
    'right_sign_negative',
    'left_pattern_valid',
    'right_pattern_valid',
    'left_decode_matches',
    'right_decode_matches',
    'difference_matches_recomputed',
    'difference_positive_holds',
    'scaled_nonneg',
    'scaled_le',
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


def bits(exponent, mantissa, sign=False):
    """Return a binary64 bit-container wire dictionary."""
    return {'sign': sign, 'exponent': exponent, 'mantissa': mantissa}


def parts_diff(payload):
    """Return the signed difference encoded in a wire payload."""
    left = Fraction(payload['left_value']['numerator'],
                    payload['left_value']['denominator'])
    right = Fraction(payload['right_value']['numerator'],
                     payload['right_value']['denominator'])
    return left - right


def magnitude(exponent, mantissa):
    """Return the exact positive-normal magnitude decode."""
    return Fraction(2 ** 52 + mantissa) * Fraction(2) ** (exponent - 1075)


def components(left_exponent, right_exponent, left_mantissa, right_mantissa):
    """Return exact signed decodes, positive difference and canonical enclosure."""
    left_mag = magnitude(left_exponent, left_mantissa)
    right_mag = magnitude(right_exponent, right_mantissa)
    left_signed = -left_mag
    right_signed = -right_mag
    total = left_signed - right_signed
    # Derived output binade: smallest F with scaled in [0, 2^52-1].
    # All CASES have total >= 2^-555, so the first F with
    # scaled <= 2^52 - 1 also satisfies scaled >= 0.
    F = 1
    while True:
        assert F <= 2045, 'no output binade covers the difference'
        step = Fraction(2) ** (F - 1075)
        scaled = total / step - Fraction(2 ** 52)
        if scaled <= 2 ** 52 - 1:
            break
        F += 1
    assert Fraction(0) <= scaled, 'difference too small for any binade'
    out_step = Fraction(2) ** (F - 1075)
    scaled = total / out_step - Fraction(2 ** 52)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down = magnitude(F, down_mantissa)
    up = magnitude(F, up_mantissa)
    return {
        'left_mag': left_mag,
        'right_mag': right_mag,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'difference': total,
        'F': F,
        'scaled': scaled,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down': down,
        'up': up,
    }


CASES = (
    (520, 521, 0, 0),
    (600, 601, 7, 3),
    (999, 1000, 9, 5),
    (520, 520, 0, 5),
)


def witness_payload(
    left_exponent=520,
    right_exponent=521,
    left_mantissa=0,
    right_mantissa=0,
):
    """Return a rational wire payload for one valid reversed mixed-sign difference."""
    parts = components(
        left_exponent, right_exponent, left_mantissa, right_mantissa
    )
    F = parts['F']
    return {
        'left_exponent': left_exponent,
        'right_exponent': right_exponent,
        'left_bits': bits(left_exponent, left_mantissa, sign=True),
        'right_bits': bits(right_exponent, right_mantissa, sign=True),
        'left_value': wire(parts['left_signed']),
        'right_value': wire(parts['right_signed']),
        'difference_value': wire(parts['difference']),
        'down_bits': bits(F, parts['down_mantissa']),
        'up_bits': bits(F, parts['up_mantissa']),
        'down_value': wire(parts['down']),
        'up_value': wire(parts['up']),
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = (
        ip.binary64_automatic_binade_negative_subtraction_positive_spec_facts()
    )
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
    facts = ip.binary64_automatic_binade_negative_subtraction_positive_facts(
        inputs
    )
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_POSITIVE_CLAIM,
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


class Binary64AutomaticBinadeNegativeSubtractionPositiveExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_POSITIVE_CLAIM,
            ip.binary64_automatic_binade_negative_subtraction_positive_spec_facts,
            ip.binary64_automatic_binade_negative_subtraction_positive_facts,
            ip.check_binary64_automatic_binade_negative_subtraction_positive_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_negative_boundary(self):
        claim = ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_POSITIVE_CLAIM
        self.assertEqual(
            claim,
            'kernel.binary64_automatic_binade_negative_subtraction_positive.v1',
        )
        self.assertNotIn('verified', claim)
        specification = (
            ip.binary64_automatic_binade_negative_subtraction_positive_spec_facts()
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_automatic_binade_negative_subtraction_positive_outward',
        )
        self.assertEqual(len(specification['checked_facts']), 23)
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
            'mixed_sign_binary64_subtraction',
            'mixed_sign_binary64_multiplication',
            'mixed_sign_binary64_division',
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
        self.assertNotIn('automatic_binade_selection', excluded)
        self.assertNotIn('cross_binade_renormalization', excluded)


class Binary64AutomaticBinadeNegativeSubtractionPositiveContracts(
    unittest.TestCase
):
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

    def test_nonpositive_difference_is_rejected(self):
        # Negative difference: left magnitude exceeds right magnitude.
        negative = witness_payload(521, 520, 0, 0)
        # Zero difference: magnitudes are equal (slice-6 domain).
        zero = witness_payload(520, 520, 0, 0)
        for payload in (negative, zero):
            with self.subTest(payload=payload['difference_value']):
                certificate = witness_certificate(payload)
                facts = (
                    ip.binary64_automatic_binade_negative_subtraction_positive_facts(
                        certificate.proof['inputs']
                    )
                )
                self.assertIs(facts['difference_positive_holds'], False)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'difference_positive_holds must be true',
                    ' '.join(report.errors),
                )

    def test_nonpositive_difference_is_rejected(self):
        # Negative difference: swap the operands of a valid positive case.
        # Magnitudes (hence F and the containers) are unchanged; only the
        # sign of the difference flips.
        negative = witness_payload(520, 521, 0, 0)
        negative['left_exponent'], negative['right_exponent'] = (
            negative['right_exponent'], negative['left_exponent'])
        negative['left_bits'], negative['right_bits'] = (
            negative['right_bits'], negative['left_bits'])
        negative['left_value'], negative['right_value'] = (
            negative['right_value'], negative['left_value'])
        negative['difference_value'] = wire(parts_diff(negative))
        # Zero difference: equal magnitudes (slice-6 domain).
        zero = witness_payload(520, 521, 0, 0)
        zero['left_exponent'] = zero['right_exponent']
        zero['left_bits'] = dict(zero['right_bits'])
        zero['left_value'] = dict(zero['right_value'])
        zero['difference_value'] = wire(Fraction(0))
        for payload in (negative, zero):
            with self.subTest(payload=payload['difference_value']):
                certificate = witness_certificate(payload)
                facts = (
                    ip.binary64_automatic_binade_negative_subtraction_positive_facts(
                        certificate.proof['inputs']
                    )
                )
                self.assertIs(facts['difference_positive_holds'], False)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'difference_positive_holds must be true',
                    ' '.join(report.errors),
                )

    def test_direct_checker_matches_the_trusted_base(self):
        direct = (
            ip.check_binary64_automatic_binade_negative_subtraction_positive_proof(
                self.certificate
            )
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_exact_difference_and_enclosure(self):
        for case in CASES:
            with self.subTest(case=case):
                certificate = witness_certificate(witness_payload(*case))
                facts = (
                    ip.binary64_automatic_binade_negative_subtraction_positive_facts(
                        certificate.proof['inputs']
                    )
                )
                parts = components(*case)
                self.assertEqual(facts['errors'], ())
                self.assertEqual(facts['left_decoded'], parts['left_mag'])
                self.assertEqual(facts['right_decoded'], parts['right_mag'])
                self.assertEqual(
                    facts['left_signed'], parts['left_signed']
                )
                self.assertEqual(
                    facts['right_signed'], parts['right_signed']
                )
                self.assertEqual(facts['difference_recomputed'], parts['difference'])
                self.assertEqual(facts['output_exponent'], parts['F'])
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

    def test_negative_container_sign_is_rejected(self):
        # Containers must stay positive (no sign flip); negative containers
        # cannot enclose a positive difference.
        payload = witness_payload(520, 521, 0, 0)
        payload['down_bits'] = bits(520, 0, sign=True)
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_substituted_difference_with_recomputed_facts_is_rejected(self):
        payload = witness_payload(520, 521, 0, 0)
        payload['difference_value'] = wire(Fraction(1, 2))
        certificate = witness_certificate(payload)
        self.assertFalse(
            ip.binary64_automatic_binade_negative_subtraction_positive_facts(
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
                payload = witness_payload(520, 521, 0, 0)
                payload[field] = wire(Fraction(1, 2))
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('must be true', ' '.join(report.errors))

    def test_invalid_exponents_are_rejected(self):
        for exponent in (0, 2045, -1):
            with self.subTest(exponent=exponent):
                payload = witness_payload(520, 521, 0, 0)
                payload['left_exponent'] = exponent
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'left_exponent_normal_holds must be true',
                    ' '.join(report.errors),
                )

    def test_invalid_output_exponent_is_rejected(self):
        # F is derived from the containers: an out-of-range container
        # binade fails output_exponent_normal_holds.
        for output_exponent in (0, 2046, -1):
            with self.subTest(output_exponent=output_exponent):
                payload = witness_payload(520, 521, 0, 0)
                payload['down_bits'] = bits(output_exponent, 0)
                payload['up_bits'] = bits(output_exponent, 0)
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'output_exponent_normal_holds must be true',
                    ' '.join(report.errors),
                )

    def test_output_exponent_must_be_consistent(self):
        # The two containers must agree on the derived binade.
        payload = witness_payload(520, 521, 0, 0)
        up_exponent = payload['up_bits']['exponent'] + 1
        payload['up_bits'] = bits(up_exponent, 0)
        certificate = witness_certificate(payload)
        facts = ip.binary64_automatic_binade_negative_subtraction_positive_facts(
            certificate.proof['inputs']
        )
        self.assertIs(facts['output_exponent_consistent'], False)
        self.assertFalse(
            ip.check_certificate_by_trusted_base(certificate).is_valid
        )

    def test_invalid_input_patterns_are_rejected(self):
        mutations = (
            ('left_bits', bits(520, 2 ** 52, sign=True)),
            ('left_bits', bits(520, -1, sign=True)),
            ('left_bits', bits(521, 0, sign=True)),
            ('left_bits', bits(520, 0)),
            ('right_bits', bits(521, 2 ** 52, sign=True)),
            ('right_bits', bits(521, -1, sign=True)),
            ('right_bits', bits(522, 0, sign=True)),
            ('right_bits', bits(521, 0)),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(520, 521, 0, 0)
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)

    def test_wrong_output_bits_are_rejected(self):
        for field in ('down_bits', 'up_bits'):
            for mantissa in (-1, 2 ** 52):
                with self.subTest(field=field, mantissa=mantissa):
                    payload = witness_payload(520, 521, 0, 0)
                    payload[field] = bits(520, mantissa)
                    certificate = witness_certificate(payload)
                    self.assertFalse(
                        ip.check_certificate_by_trusted_base(
                            certificate
                        ).is_valid
                    )
        for field in ('down_bits', 'up_bits'):
            with self.subTest(field=field, binade=521):
                payload = witness_payload(520, 521, 0, 0)
                payload[field] = bits(521, 0)
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(certificate).is_valid
                )

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('left_exponent', 1.0),
            ('left_exponent', '1'),
            ('down_bits', bits(520, 0.0)),
            ('left_bits', bits(520, 0.0, sign=True)),
            ('right_bits', bits('521', 0, sign=True)),
            ('left_value', 1.0),
            ('difference_value', '1'),
            ('down_value', {'numerator': 1.0, 'denominator': 1}),
            ('up_value', {'numerator': 1, 'denominator': 0}),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(520, 521, 0, 0)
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
            claim=ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_POSITIVE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 automatic-binade negative subtraction inputs must '
            'be a dictionary',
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
            claim='kernel.binary64_automatic_binade_negative_subtraction_positive_other.v1',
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
