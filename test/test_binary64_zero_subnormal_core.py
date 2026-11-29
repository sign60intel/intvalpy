"""Tests for the WP-3 positive zero/subnormal binary64 enclosure core."""

import copy
from dataclasses import replace
from fractions import Fraction
import math
import unittest

import intvalpy as ip


STEP0 = Fraction(1, 2 ** 1074)

CHECKED_FACTS = (
    'down_exponent_zero_holds',
    'up_exponent_zero_holds',
    'value_rational_holds',
    'scaled_in_range',
    'down_mantissa_valid',
    'up_mantissa_valid',
    'bits_encoded',
    'down_kind_matches',
    'up_kind_matches',
    'down_decodes',
    'up_decodes',
    'down_le_value',
    'value_le_up',
    'outward_zero_subnormal_holds',
)


def wire(value):
    """Encode a Fraction in the strict integer wire format."""
    return {'numerator': value.numerator, 'denominator': value.denominator}


def bits(exponent, mantissa, sign=False):
    """Return a binary64 bit-container wire dictionary."""
    return {'sign': sign, 'exponent': exponent, 'mantissa': mantissa}


def kind(mantissa):
    """Return the declared class of an exponent-zero significand."""
    return 'zero' if mantissa == 0 else 'subnormal'


def components(scaled):
    """Return exact decodes and canonical endpoints for a scaled value."""
    value = Fraction(scaled) * STEP0
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down = Fraction(down_mantissa) * STEP0
    up = Fraction(up_mantissa) * STEP0
    return {
        'value': value,
        'scaled': Fraction(scaled),
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down': down,
        'up': up,
    }


CASES = (
    Fraction(0),
    Fraction(1, 2),
    Fraction(1),
    Fraction(2 ** 52 - 1, 2),
    Fraction(2 ** 52 - 3, 2),
    Fraction(2 ** 52 - 1),
    Fraction(1501199875790165, 3),
)


def witness_payload(scaled):
    """Return a rational wire payload for one valid zero/subnormal enclosure."""
    parts = components(scaled)
    return {
        'value': wire(parts['value']),
        'down_bits': bits(0, parts['down_mantissa']),
        'up_bits': bits(0, parts['up_mantissa']),
        'down_value': wire(parts['down']),
        'up_value': wire(parts['up']),
        'down_kind': kind(parts['down_mantissa']),
        'up_kind': kind(parts['up_mantissa']),
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_zero_subnormal_spec_facts()
    inputs = copy.deepcopy(
        witness_payload(Fraction(1, 2))
        if payload is None
        else payload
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
    facts = ip.binary64_zero_subnormal_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_ZERO_SUBNORMAL_CLAIM,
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


class Binary64ZeroSubnormalExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_ZERO_SUBNORMAL_CLAIM,
            ip.binary64_zero_subnormal_spec_facts,
            ip.binary64_zero_subnormal_facts,
            ip.check_binary64_zero_subnormal_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_zero_subnormal_boundary(self):
        claim = ip.BINARY64_ZERO_SUBNORMAL_CLAIM
        self.assertEqual(claim, 'kernel.binary64_zero_subnormal.v1')
        self.assertNotIn('verified', claim)
        specification = ip.binary64_zero_subnormal_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_zero_subnormal_outward',
        )
        self.assertEqual(len(specification['checked_facts']), 14)
        excluded = specification['excluded_claims']
        for non_claim in (
            'IEEE_754_rounding',
            'verified_compiled_kernel',
            'full_binary64_conformance',
            'binary64_arithmetic',
            'full_binary64_addition',
            'full_binary64_subtraction',
            'full_binary64_multiplication',
            'full_binary64_division',
            'cross_binade_renormalization',
            'binary64_exact_product',
            'binary64_exact_quotient',
            'binary64_exact_subnormal',
            'normal_subnormal_transition',
            'overflow_underflow_policy',
            'underflow_exception_model',
            'full_binary64_outward_rounding',
            'rounding_mode_conformance',
            'fraction_to_binary64_conversion',
            'NaN_infinity_enclosure',
            'fenv_state',
            'observed_endpoints_produced_by_the_declared_binary',
            'compiler_flags_conformance',
            'observed_float_inputs',
        ):
            self.assertIn(non_claim, excluded)
        for non_claim in (
            'binary64_outward_rounding',
            'overflow_underflow_subnormal',
            'division_support',
            'binary64_division',
        ):
            self.assertNotIn(non_claim, excluded)


class Binary64ZeroSubnormalContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_valid_zero_subnormal_enclosures_are_accepted(self):
        for scaled in CASES:
            with self.subTest(scaled=scaled):
                certificate = witness_certificate(witness_payload(scaled))
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_zero_subnormal_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_scaling_endpoints_and_classes(self):
        for scaled in CASES:
            with self.subTest(scaled=scaled):
                certificate = witness_certificate(witness_payload(scaled))
                facts = ip.binary64_zero_subnormal_facts(
                    certificate.proof['inputs']
                )
                parts = components(scaled)
                self.assertEqual(facts['errors'], ())
                self.assertEqual(facts['value'], parts['value'])
                self.assertEqual(facts['step0'], STEP0)
                self.assertEqual(facts['scaled'], parts['scaled'])
                self.assertEqual(
                    facts['down_mantissa'], parts['down_mantissa']
                )
                self.assertEqual(facts['up_mantissa'], parts['up_mantissa'])
                self.assertEqual(facts['down_decoded'], parts['down'])
                self.assertEqual(facts['up_decoded'], parts['up'])
                self.assertEqual(facts['down_kind'], kind(parts['down_mantissa']))
                self.assertEqual(facts['up_kind'], kind(parts['up_mantissa']))
                self.assertTrue(facts['down_le_value'])
                self.assertTrue(facts['value_le_up'])
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True)
                    self.assertIs(certificate.proof['inputs'][field], True)

    def test_exact_zero_is_accepted_with_zero_classification(self):
        certificate = witness_certificate(witness_payload(Fraction(0)))
        facts = ip.binary64_zero_subnormal_facts(certificate.proof['inputs'])
        self.assertEqual(facts['scaled'], Fraction(0))
        self.assertEqual(facts['down_mantissa'], 0)
        self.assertEqual(facts['up_mantissa'], 0)
        self.assertEqual(facts['down_kind'], 'zero')
        self.assertEqual(facts['up_kind'], 'zero')
        self.assertTrue(
            ip.check_certificate_by_trusted_base(certificate).is_valid
        )

    def test_exact_subnormal_endpoint_is_accepted(self):
        certificate = witness_certificate(
            witness_payload(Fraction(2 ** 52 - 1))
        )
        facts = ip.binary64_zero_subnormal_facts(certificate.proof['inputs'])
        self.assertEqual(facts['down_mantissa'], 2 ** 52 - 1)
        self.assertEqual(facts['up_mantissa'], 2 ** 52 - 1)
        self.assertEqual(facts['down_kind'], 'subnormal')
        self.assertEqual(facts['up_kind'], 'subnormal')
        self.assertTrue(
            ip.check_certificate_by_trusted_base(certificate).is_valid
        )

    def test_inexact_value_uses_distinct_floor_and_ceil(self):
        certificate = witness_certificate(witness_payload(Fraction(1, 2)))
        facts = ip.binary64_zero_subnormal_facts(certificate.proof['inputs'])
        self.assertNotEqual(facts['scaled'].denominator, 1)
        self.assertEqual(facts['down_mantissa'], 0)
        self.assertEqual(facts['up_mantissa'], 1)
        self.assertEqual(facts['down_kind'], 'zero')
        self.assertEqual(facts['up_kind'], 'subnormal')

    def test_out_of_range_scaled_values_are_rejected(self):
        for scaled in (Fraction(-1, 2), Fraction(2 ** 52)):
            with self.subTest(scaled=scaled):
                certificate = witness_certificate(witness_payload(scaled))
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'scaled_in_range must be true',
                    ' '.join(report.errors),
                )

    def test_wrong_output_exponents_are_rejected(self):
        for field in ('down_bits', 'up_bits'):
            with self.subTest(field=field):
                payload = witness_payload(Fraction(1, 2))
                payload[field] = bits(1, payload[field]['mantissa'])
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('exponent_zero_holds must be true', ' '.join(report.errors))

    def test_wrong_output_mantissas_are_rejected(self):
        for field in ('down_bits', 'up_bits'):
            for mantissa in (-1, 2 ** 52):
                with self.subTest(field=field, mantissa=mantissa):
                    payload = witness_payload(Fraction(1, 2))
                    payload[field] = bits(0, mantissa)
                    certificate = witness_certificate(payload)
                    report = ip.check_certificate_by_trusted_base(certificate)
                    self.assertFalse(report.is_valid)
                    self.assertIn('must be true', ' '.join(report.errors))

    def test_signed_bits_are_rejected(self):
        payload = witness_payload(Fraction(1, 2))
        payload['down_bits'] = bits(0, 0, sign=True)
        certificate = witness_certificate(payload)
        self.assertFalse(
            ip.check_certificate_by_trusted_base(certificate).is_valid
        )

    def test_wrong_zero_subnormal_classes_are_rejected(self):
        for field in ('down_kind', 'up_kind'):
            with self.subTest(field=field):
                payload = witness_payload(Fraction(1, 2))
                payload[field] = 'subnormal' if field == 'down_kind' else 'zero'
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    f'{field}_matches must be true',
                    ' '.join(report.errors),
                )

    def test_substituted_endpoint_values_are_rejected(self):
        for field in ('down_value', 'up_value'):
            with self.subTest(field=field):
                payload = witness_payload(Fraction(1, 2))
                payload[field] = wire(Fraction(1, 2))
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('must be true', ' '.join(report.errors))

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('value', 1.0),
            ('down_bits', bits(0, 1 + 0.0)),
            ('up_bits', bits(True, 1)),
            ('down_value', {'numerator': 1.0, 'denominator': 1}),
            ('up_value', {'numerator': 1, 'denominator': 0}),
            ('down_kind', 1),
            ('up_kind', True),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(Fraction(1, 2))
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
                inputs.__setitem__('outward_zero_subnormal_holds', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'outward_zero_subnormal_holds must be true',
            ' '.join(report.errors),
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_ZERO_SUBNORMAL_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 zero/subnormal inputs must be a dictionary',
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
            claim='kernel.binary64_zero_subnormal_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_foreign_checker_version_is_rejected(self):
        certificate = replace(self.certificate, checker_version='other')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))
