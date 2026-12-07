"""Tests for the C4-strict slice 16 automatic binade selection subtraction core."""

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
    'left_pattern_valid',
    'right_pattern_valid',
    'left_decode_matches',
    'right_decode_matches',
    'difference_matches_recomputed',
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


def magnitude(exponent, mantissa):
    """Return the exact positive-normal magnitude decode."""
    return Fraction(2 ** 52 + mantissa) * Fraction(2) ** (exponent - 1075)


def components(left_exponent, right_exponent, left_mantissa, right_mantissa):
    """Return exact decodes, positive difference and canonical output enclosure (F derived)."""
    left = magnitude(left_exponent, left_mantissa)
    right = magnitude(right_exponent, right_mantissa)
    total = left - right
    # Derived output binade: floor(log2(difference)) + 1023? Use the binade such
    # that scaled in [0, 2^52-1]: F = floor(log2(total/2^52)) + 1075, i.e.
    # smallest F with total < 2^(F-1074). Compute by scanning.
    F = 1
    while True:
        step = Fraction(2) ** (F - 1075)
        scaled = total / step - Fraction(2 ** 52)
        if scaled < 2 ** 52:
            break
        F += 1
    if F < 1:
        F = 1
    out_step = Fraction(2) ** (F - 1075)
    scaled = total / out_step - Fraction(2 ** 52)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down = magnitude(F, down_mantissa)
    up = magnitude(F, up_mantissa)
    return {
        'left': left,
        'right': right,
        'difference': total,
        'F': F,
        'scaled': scaled,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down': down,
        'up': up,
    }


CASES = (
    (2, 1, 0, 0),
    (6, 5, 7, 3),
    (101, 100, 0, 0),
)


def witness_payload(
    left_exponent=2,
    right_exponent=1,
    left_mantissa=0,
    right_mantissa=0,
):
    """Return a rational wire payload for one valid automatic selection (subtraction)."""
    parts = components(
        left_exponent, right_exponent, left_mantissa, right_mantissa
    )
    F = parts['F']
    return {
        'left_exponent': left_exponent,
        'right_exponent': right_exponent,
        'left_bits': bits(left_exponent, left_mantissa),
        'right_bits': bits(right_exponent, right_mantissa),
        'left_value': wire(parts['left']),
        'right_value': wire(parts['right']),
        'difference_value': wire(parts['difference']),
        'down_bits': bits(F, parts['down_mantissa']),
        'up_bits': bits(F, parts['up_mantissa']),
        'down_value': wire(parts['down']),
        'up_value': wire(parts['up']),
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_automatic_binade_selection_subtraction_spec_facts()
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
    facts = ip.binary64_automatic_binade_selection_subtraction_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_CLAIM,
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


class Binary64AutomaticBinadeSelectionSubtractionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_CLAIM,
            ip.binary64_automatic_binade_selection_subtraction_spec_facts,
            ip.binary64_automatic_binade_selection_subtraction_facts,
            ip.check_binary64_automatic_binade_selection_subtraction_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_selection_boundary(self):
        claim = ip.BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_CLAIM
        self.assertEqual(
            claim, 'kernel.binary64_automatic_binade_selection_subtraction.v1'
        )
        self.assertNotIn('verified', claim)
        specification = ip.binary64_automatic_binade_selection_subtraction_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_automatic_binade_selection_subtraction_outward',
        )
        self.assertEqual(len(specification['checked_facts']), 20)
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


class Binary64AutomaticBinadeSelectionSubtractionContracts(unittest.TestCase):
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
        direct = ip.check_binary64_automatic_binade_selection_subtraction_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_exact_difference_and_enclosure(self):
        for case in CASES:
            with self.subTest(case=case):
                certificate = witness_certificate(witness_payload(*case))
                facts = ip.binary64_automatic_binade_selection_subtraction_facts(
                    certificate.proof['inputs']
                )
                parts = components(*case)
                self.assertEqual(facts['errors'], ())
                self.assertEqual(facts['left_decoded'], parts['left'])
                self.assertEqual(facts['right_decoded'], parts['right'])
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

    def test_output_exponent_must_be_consistent(self):
        payload = witness_payload(2, 1, 0, 0)
        # tamper up_bits exponent to a different binade
        payload['up_bits'] = bits(5, payload['up_bits'][1] if isinstance(
            payload['up_bits'], tuple) else 0)
        # fallback: just set up_bits exponent to 5
        payload['up_bits'] = {'sign': False, 'exponent': 5, 'mantissa': 0}
        certificate = witness_certificate(payload)
        facts = ip.binary64_automatic_binade_selection_subtraction_facts(
            certificate.proof['inputs']
        )
        self.assertIs(facts['output_exponent_consistent'], False)
        self.assertFalse(
            ip.check_certificate_by_trusted_base(certificate).is_valid
        )

    def test_substituted_difference_with_recomputed_facts_is_rejected(self):
        payload = witness_payload(2, 1, 0, 0)
        payload['difference_value'] = wire(Fraction(1, 2))
        certificate = witness_certificate(payload)
        self.assertFalse(
            ip.binary64_automatic_binade_selection_subtraction_facts(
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
                payload = witness_payload(2, 1, 0, 0)
                payload[field] = wire(Fraction(1, 2))
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('must be true', ' '.join(report.errors))

    def test_invalid_exponents_are_rejected(self):
        for exponent in (0, 2045, -1):
            with self.subTest(exponent=exponent):
                payload = witness_payload(2, 1, 0, 0)
                payload['left_exponent'] = exponent
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'left_exponent_normal_holds must be true',
                    ' '.join(report.errors),
                )

    def test_invalid_input_patterns_are_rejected(self):
        mutations = (
            ('left_bits', bits(2, 2 ** 52)),
            ('left_bits', bits(2, -1)),
            ('left_bits', bits(1, 0)),
            ('right_bits', bits(1, 2 ** 52)),
            ('right_bits', bits(1, -1)),
            ('right_bits', bits(2, 0)),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(2, 1, 0, 0)
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)

    def test_wrong_output_bits_are_rejected(self):
        for field in ('down_bits', 'up_bits'):
            for mantissa in (-1, 2 ** 52):
                with self.subTest(field=field, mantissa=mantissa):
                    payload = witness_payload(2, 1, 0, 0)
                    payload[field] = bits(2, mantissa)
                    certificate = witness_certificate(payload)
                    self.assertFalse(
                        ip.check_certificate_by_trusted_base(
                            certificate
                        ).is_valid
                    )

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('left_exponent', 1.0),
            ('left_exponent', '1'),
            ('left_bits', bits(1, 0.0)),
            ('right_bits', bits('2', 0)),
            ('left_value', 1.0),
            ('difference_value', '1'),
            ('down_value', {'numerator': 1.0, 'denominator': 1}),
            ('up_value', {'numerator': 1, 'denominator': 0}),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(2, 1, 0, 0)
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
            claim=ip.BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 automatic binade selection subtraction inputs must be a dictionary',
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
            claim='kernel.binary64_automatic_binade_selection_subtraction_other.v1',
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
