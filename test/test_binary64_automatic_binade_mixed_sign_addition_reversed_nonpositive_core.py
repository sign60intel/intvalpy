"""Tests for the C4-strict slice 44 automatic-binade reversed nonpositive mixed-sign addition core."""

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
    'left_sign_positive',
    'right_sign_negative',
    'left_pattern_valid',
    'right_pattern_valid',
    'left_decode_matches',
    'right_decode_matches',
    'sum_matches_recomputed',
    'sum_nonpositive_holds',
    'scaled_nonneg',
    'scaled_le',
    'down_bits_encoded',
    'up_bits_encoded',
    'down_mantissa_valid',
    'up_mantissa_valid',
    'down_decodes',
    'up_decodes',
    'down_le_sum',
    'sum_le_up',
    'outward_addition_holds',
)


def wire(value):
    """Encode a Fraction in the strict integer wire format."""
    return {'numerator': value.numerator, 'denominator': value.denominator}


def bits(exponent, mantissa, sign=False):
    """Return a binary64 bit-container wire dictionary."""
    return {'sign': sign, 'exponent': exponent, 'mantissa': mantissa}


def magnitude(exponent, mantissa):
    """Return the exact positive-normal magnitude decode."""
    return Fraction(2 ** 52 + mantissa) * Fraction(2) ** (exponent - 1075)


def components(left_exponent, right_exponent, left_mantissa, right_mantissa):
    """Return exact signed decodes, nonpositive sum and enclosure."""
    left_mag = magnitude(left_exponent, left_mantissa)
    right_mag = magnitude(right_exponent, right_mantissa)
    left_signed = left_mag
    right_signed = -right_mag
    total = left_signed + right_signed
    magnitude_difference = right_mag - left_mag
    # Derived output binade: smallest F with scaled in [0, 2^52-1].
    # The magnitude difference is always >= 2^-503 here, so the first F with
    # scaled <= 2^52 - 1 also satisfies scaled >= 0.
    F = 1
    while True:
        assert F <= 2045, 'no output binade covers the magnitude difference'
        step = Fraction(2) ** (F - 1075)
        scaled = magnitude_difference / step - Fraction(2 ** 52)
        if scaled <= 2 ** 52 - 1:
            break
        F += 1
    assert Fraction(0) <= scaled, 'magnitude difference too small for any binade'
    out_step = Fraction(2) ** (F - 1075)
    scaled = magnitude_difference / out_step - Fraction(2 ** 52)
    down_mantissa = math.ceil(scaled)
    up_mantissa = math.floor(scaled)
    # Sign-flipped containers: down holds the negated ceil, up the negated floor.
    down = -magnitude(F, down_mantissa)
    up = -magnitude(F, up_mantissa)
    return {
        'left_mag': left_mag,
        'right_mag': right_mag,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'sum': total,
        'magnitude_difference': magnitude_difference,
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
    (521, 521, 0, 5),
)


def witness_payload(
    left_exponent=520,
    right_exponent=521,
    left_mantissa=0,
    right_mantissa=0,
):
    """Return a rational wire payload for one valid reversed nonpositive mixed-sign sum."""
    parts = components(
        left_exponent, right_exponent, left_mantissa, right_mantissa
    )
    F = parts['F']
    return {
        'left_exponent': left_exponent,
        'right_exponent': right_exponent,
        'left_bits': bits(left_exponent, left_mantissa, sign=False),
        'right_bits': bits(right_exponent, right_mantissa, sign=True),
        'left_value': wire(parts['left_signed']),
        'right_value': wire(parts['right_signed']),
        'sum_value': wire(parts['sum']),
        'down_bits': bits(F, parts['down_mantissa'], sign=True),
        'up_bits': bits(F, parts['up_mantissa'], sign=True),
        'down_value': wire(parts['down']),
        'up_value': wire(parts['up']),
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = (
        ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_spec_facts()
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
    facts = (
        ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_facts(inputs)
    )
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM,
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


class Binary64AutomaticBinadeMixedSignAdditionReversedNonpositiveExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM,
            ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_spec_facts,
            ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_facts,
            ip.check_binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_mixed_sign_boundary(self):
        claim = ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM
        self.assertEqual(
            claim,
            'kernel.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive.v1',
        )
        self.assertNotIn('verified', claim)
        specification = (
            ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_spec_facts()
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_outward',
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


class Binary64AutomaticBinadeMixedSignAdditionReversedNonpositiveContracts(
    unittest.TestCase
):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_valid_sums_are_accepted(self):
        for case in CASES:
            with self.subTest(case=case):
                certificate = witness_certificate(witness_payload(*case))
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = (
            ip.check_binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_proof(
                self.certificate
            )
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_exact_sum_and_enclosure(self):
        for case in CASES:
            with self.subTest(case=case):
                certificate = witness_certificate(witness_payload(*case))
                facts = (
                    ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_facts(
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
                self.assertEqual(
                    facts['sum_recomputed'], parts['sum']
                )
                self.assertEqual(facts['output_exponent'], parts['F'])
                self.assertEqual(facts['scaled'], parts['scaled'])
                self.assertEqual(
                    facts['down_mantissa'], parts['down_mantissa']
                )
                self.assertEqual(facts['up_mantissa'], parts['up_mantissa'])
                # Containers are sign-flipped: down holds the negated ceil.
                self.assertEqual(facts['down_signed'], parts['down'])
                self.assertEqual(facts['up_signed'], parts['up'])
                self.assertTrue(facts['down_le_sum'])
                self.assertTrue(facts['sum_le_up'])
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True)
                    self.assertIs(certificate.proof['inputs'][field], True)

    def test_substituted_sum_with_recomputed_facts_is_rejected(self):
        payload = witness_payload(520, 521, 0, 0)
        payload['sum_value'] = wire(Fraction(-1, 2))
        certificate = witness_certificate(payload)
        self.assertFalse(
            ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_facts(
                certificate.proof['inputs']
            )['sum_matches_recomputed']
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sum_matches_recomputed must be true',
            ' '.join(report.errors),
        )

    def test_substituted_endpoint_with_recomputed_facts_is_rejected(self):
        for field in ('down_value', 'up_value'):
            with self.subTest(field=field):
                payload = witness_payload(520, 521, 0, 0)
                payload[field] = wire(Fraction(-1, 2))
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
                payload['down_bits'] = bits(output_exponent, 0, sign=True)
                payload['up_bits'] = bits(output_exponent, 0, sign=True)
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
        payload['up_bits'] = bits(up_exponent, 0, sign=True)
        certificate = witness_certificate(payload)
        facts = ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_facts(
            certificate.proof['inputs']
        )
        self.assertIs(facts['output_exponent_consistent'], False)
        self.assertFalse(
            ip.check_certificate_by_trusted_base(certificate).is_valid
        )

    def test_invalid_input_patterns_are_rejected(self):
        mutations = (
            ('left_bits', bits(520, 2 ** 52)),
            ('left_bits', bits(520, -1)),
            ('left_bits', bits(521, 0)),
            ('left_bits', bits(520, 0, sign=True)),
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
                    payload[field] = bits(521, mantissa, sign=True)
                    certificate = witness_certificate(payload)
                    self.assertFalse(
                        ip.check_certificate_by_trusted_base(
                            certificate
                        ).is_valid
                    )
        for field in ('down_bits', 'up_bits'):
            with self.subTest(field=field, binade=522):
                payload = witness_payload(520, 521, 0, 0)
                payload[field] = bits(522, 0, sign=True)
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(certificate).is_valid
                )

    def test_zero_sum_is_rejected(self):
        # Equal magnitudes (only possible same-binade) give an exact zero
        # sum: slice-6 domain. scaledMantissa F 0 = -2^52 violates the
        # scaled range even though sum_nonpositive_holds holds.
        payload = witness_payload(520, 521, 0, 0)
        payload['left_exponent'] = 521
        payload['left_bits'] = bits(521, 0, sign=False)
        payload['left_value'] = wire(magnitude(521, 0))
        payload['down_bits'] = bits(520, 0, sign=True)
        payload['up_bits'] = bits(520, 0, sign=True)
        payload['down_value'] = wire(-magnitude(520, 0))
        payload['up_value'] = wire(-magnitude(520, 0))
        certificate = witness_certificate(payload)
        facts = (
            ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_facts(
                certificate.proof['inputs']
            )
        )
        self.assertIs(facts['sum_nonpositive_holds'], True)
        self.assertIs(facts['scaled_nonneg'], False)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'scaled_nonneg must be true',
            ' '.join(report.errors),
        )

    def test_positive_container_sign_is_rejected(self):
        # Containers must be sign-flipped (negative); positive containers
        # cannot enclose a nonpositive sum.
        payload = witness_payload(520, 521, 0, 0)
        payload['down_bits'] = bits(521, 0, sign=False)
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('left_exponent', 1.0),
            ('left_exponent', '1'),
            ('down_bits', bits(520, 0.0, sign=True)),
            ('left_bits', bits(520, 0.0)),
            ('right_bits', bits('521', 0, sign=True)),
            ('left_value', 1.0),
            ('sum_value', '1'),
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
                inputs.__setitem__('outward_addition_holds', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'outward_addition_holds must be true', ' '.join(report.errors)
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 automatic-binade mixed-sign addition inputs must '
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
            claim='kernel.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_other.v1',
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
