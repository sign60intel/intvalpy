"""Tests for the C4-strict slice 56 (G1) same-binade positive addition core."""

import copy
from dataclasses import replace
from fractions import Fraction
import math
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'exponent_normal_holds',
    'left_sign_positive',
    'right_sign_positive',
    'left_pattern_valid',
    'right_pattern_valid',
    'left_decode_matches',
    'right_decode_matches',
    'sum_matches_recomputed',
    'scaled_matches_average',
    'scaled_in_range',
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
    """Return a positive binary64 bit-container wire dictionary."""
    return {'sign': sign, 'exponent': exponent, 'mantissa': mantissa}


def decode(exponent, mantissa):
    """Return the exact positive-normal rational decode."""
    return Fraction(2 ** 52 + mantissa) * Fraction(2) ** (exponent - 1075)


def components(exponent, left_mantissa, right_mantissa):
    """Return exact signed decodes, sum and canonical output enclosure."""
    left = decode(exponent, left_mantissa)
    right = decode(exponent, right_mantissa)
    total = left + right
    scaled = Fraction(left_mantissa + right_mantissa, 2)
    # Positive containers: down holds the magnitude floor, up holds the
    # magnitude ceil.
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down = Fraction(2 ** 52 + down_mantissa) * Fraction(2) ** (exponent + 1 - 1075)
    up = Fraction(2 ** 52 + up_mantissa) * Fraction(2) ** (exponent + 1 - 1075)
    return {
        'left': left,
        'right': right,
        'sum': total,
        'scaled': scaled,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down': down,
        'up': up,
    }


CASES = (
    (1, 0, 0),
    (1, 2 ** 52 - 1, 2 ** 52 - 1),
    (1075, 12345, 6789),
    (2044, 0, 2 ** 52 - 1),
)


def witness_payload(exponent=1, left_mantissa=0, right_mantissa=0):
    """Return a rational wire payload for one valid positive addition."""
    parts = components(exponent, left_mantissa, right_mantissa)
    return {
        'exponent': exponent,
        'left_bits': bits(exponent, left_mantissa),
        'right_bits': bits(exponent, right_mantissa),
        'left_value': wire(parts['left']),
        'right_value': wire(parts['right']),
        'sum_value': wire(parts['sum']),
        'down_bits': bits(exponent + 1, parts['down_mantissa']),
        'up_bits': bits(exponent + 1, parts['up_mantissa']),
        'down_value': wire(parts['down']),
        'up_value': wire(parts['up']),
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_positive_same_binade_addition_spec_facts()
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
    facts = ip.binary64_positive_same_binade_addition_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_POSITIVE_SAME_BINADE_ADDITION_CLAIM,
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


class Binary64PositiveSameBinadeAdditionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_POSITIVE_SAME_BINADE_ADDITION_CLAIM,
            ip.binary64_positive_same_binade_addition_spec_facts,
            ip.binary64_positive_same_binade_addition_facts,
            ip.check_binary64_positive_same_binade_addition_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_addition_boundary(self):
        claim = ip.BINARY64_POSITIVE_SAME_BINADE_ADDITION_CLAIM
        self.assertEqual(
            claim, 'kernel.binary64_positive_same_binade_addition.v1'
        )
        self.assertNotIn('verified', claim)
        specification = ip.binary64_positive_same_binade_addition_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_positive_same_binade_addition_outward',
        )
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


class Binary64PositiveSameBinadeAdditionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_valid_additions_are_accepted(self):
        for exponent, left_mantissa, right_mantissa in CASES:
            with self.subTest(
                exponent=exponent,
                left_mantissa=left_mantissa,
                right_mantissa=right_mantissa,
            ):
                certificate = witness_certificate(
                    witness_payload(exponent, left_mantissa, right_mantissa)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_positive_same_binade_addition_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_exact_sum_and_enclosure(self):
        for exponent, left_mantissa, right_mantissa in CASES:
            with self.subTest(
                exponent=exponent,
                left_mantissa=left_mantissa,
                right_mantissa=right_mantissa,
            ):
                certificate = witness_certificate(
                    witness_payload(exponent, left_mantissa, right_mantissa)
                )
                facts = ip.binary64_positive_same_binade_addition_facts(
                    certificate.proof['inputs']
                )
                parts = components(exponent, left_mantissa, right_mantissa)
                self.assertEqual(facts['errors'], ())
                self.assertEqual(facts['left_signed'], parts['left'])
                self.assertEqual(facts['right_signed'], parts['right'])
                self.assertEqual(facts['sum_recomputed'], parts['sum'])
                self.assertEqual(facts['scaled'], parts['scaled'])
                self.assertEqual(
                    facts['down_mantissa'], parts['down_mantissa']
                )
                self.assertEqual(facts['up_mantissa'], parts['up_mantissa'])
                self.assertEqual(facts['down_magnitude'], parts['down'])
                self.assertEqual(facts['up_magnitude'], parts['up'])
                self.assertTrue(facts['down_le_sum'])
                self.assertTrue(facts['sum_le_up'])
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True)
                    self.assertIs(certificate.proof['inputs'][field], True)

    def test_positive_containers_hold_floor_and_ceil(self):
        certificate = witness_certificate(
            witness_payload(1075, 1, 2)
        )
        facts = ip.binary64_positive_same_binade_addition_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(facts['scaled'], Fraction(3, 2))
        self.assertEqual(facts['down_mantissa'], 1)
        self.assertEqual(facts['up_mantissa'], 2)
        self.assertLess(facts['down_magnitude'], facts['sum_recomputed'])
        self.assertLess(facts['sum_recomputed'], facts['up_magnitude'])

    def test_maximal_mantissas_reach_top_of_next_binade(self):
        certificate = witness_certificate(
            witness_payload(2044, 2 ** 52 - 1, 2 ** 52 - 1)
        )
        facts = ip.binary64_positive_same_binade_addition_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(facts['scaled'], Fraction(2 ** 52 - 1))
        self.assertEqual(facts['down_mantissa'], facts['up_mantissa'])
        self.assertEqual(facts['down_magnitude'], facts['up_magnitude'])

    def test_substituted_sum_with_recomputed_facts_is_rejected(self):
        payload = witness_payload(1075, 10, 20)
        payload['sum_value'] = wire(Fraction(1, 2))
        certificate = witness_certificate(payload)
        self.assertFalse(
            ip.binary64_positive_same_binade_addition_facts(
                certificate.proof['inputs']
            )['sum_matches_recomputed']
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sum_matches_recomputed must be true', ' '.join(report.errors)
        )

    def test_substituted_endpoint_with_recomputed_facts_is_rejected(self):
        for field in ('down_value', 'up_value'):
            with self.subTest(field=field):
                payload = witness_payload(1075, 10, 21)
                payload[field] = wire(Fraction(1, 2))
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('must be true', ' '.join(report.errors))

    def test_invalid_exponents_are_rejected(self):
        for exponent in (0, 2045, -1):
            with self.subTest(exponent=exponent):
                certificate = witness_certificate(
                    witness_payload(exponent, 0, 0)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'exponent_normal_holds must be true',
                    ' '.join(report.errors),
                )

    def test_invalid_input_patterns_are_rejected(self):
        mutations = (
            ('left_bits', bits(1, 2 ** 52)),
            ('left_bits', bits(1, -1)),
            ('left_bits', bits(2, 0)),
            ('left_bits', bits(1, 0, sign=True)),
            ('right_bits', bits(2, 0)),
            ('right_bits', bits(1, 2 ** 52)),
            ('right_bits', bits(1, 0, sign=True)),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(1, 5, 6)
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)

    def test_wrong_output_bits_are_rejected(self):
        # Floor/ceil containers are mandatory: down must hold the
        # magnitude floor, up the magnitude ceil.
        for field, mantissa in (
            ('down_bits', 2),
            ('up_bits', 3),
        ):
            with self.subTest(field=field, mantissa=mantissa):
                payload = witness_payload(1, 5, 6)
                payload[field] = bits(2, mantissa)
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(
                        certificate
                    ).is_valid
                )
        for field in ('down_bits', 'up_bits'):
            with self.subTest(field=field):
                payload = witness_payload(1, 5, 6)
                payload[field] = bits(1, 0)
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(certificate).is_valid
                )

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('exponent', 1.0),
            ('exponent', '1'),
            ('left_bits', bits(1, 0.0)),
            ('right_bits', bits('1', 0)),
            ('left_value', 1.0),
            ('sum_value', '1'),
            ('down_value', {'numerator': 1.0, 'denominator': 1}),
            ('up_value', {'numerator': 1, 'denominator': 0}),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(1, 5, 6)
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
            claim=ip.BINARY64_POSITIVE_SAME_BINADE_ADDITION_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 positive same-binade addition inputs must be a dictionary',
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
            claim='kernel.binary64_positive_same_binade_addition_other.v1',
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
