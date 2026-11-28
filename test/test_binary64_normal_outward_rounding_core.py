"""Tests for the WP-3 positive-normal binary64 outward-rounding core."""

import copy
from dataclasses import replace
from fractions import Fraction
import math
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'bits_encoded',
    'exponent_normal_holds',
    'value_rational_holds',
    'scaled_in_range',
    'down_mantissa_valid',
    'up_mantissa_valid',
    'down_decodes',
    'up_decodes',
    'down_le_value',
    'value_le_up',
    'outward_rounding_holds',
)


def wire(value):
    """Encode a Fraction in the strict integer wire format."""
    return {
        'numerator': value.numerator,
        'denominator': value.denominator,
    }


def components(exponent, scaled):
    """Return exact value, significand endpoints and their rational values."""
    step = Fraction(2) ** (exponent - 1075)
    lower = Fraction(2 ** 52) + scaled
    value = lower * step
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_value = (Fraction(2 ** 52) + down_mantissa) * step
    up_value = (Fraction(2 ** 52) + up_mantissa) * step
    return value, down_mantissa, up_mantissa, down_value, up_value


def witness_payload(exponent, scaled):
    """Return a complete rational wire payload for one scaled significand."""
    value, down, up, down_value, up_value = components(exponent, scaled)
    return {
        'exponent': exponent,
        'value': wire(value),
        'down_bits': {
            'sign': False,
            'exponent': exponent,
            'mantissa': down,
        },
        'up_bits': {
            'sign': False,
            'exponent': exponent,
            'mantissa': up,
        },
        'down_value': wire(down_value),
        'up_value': wire(up_value),
    }


CASES = (
    (1, Fraction(0)),
    (1, Fraction(1, 2)),
    (1075, Fraction(12345) + Fraction(1, 3)),
    (2045, Fraction(2 ** 52 - 1)),
)


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_normal_outward_rounding_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else witness_payload(1, Fraction(0))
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
    facts = ip.binary64_normal_outward_rounding_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM,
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


class Binary64NormalOutwardRoundingExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM,
            ip.binary64_normal_outward_rounding_spec_facts,
            ip.binary64_normal_outward_rounding_facts,
            ip.check_binary64_normal_outward_rounding_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_model_boundary(self):
        claim = ip.BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM
        self.assertEqual(claim, 'kernel.binary64_normal_outward_rounding.v1')
        self.assertNotIn('verified', claim)
        specification = ip.binary64_normal_outward_rounding_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_positive_normal_outward_rounding',
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'IEEE_754_rounding',
            'full_binary64_conformance',
            'binary64_arithmetic',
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


class Binary64NormalOutwardRoundingContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_safe_patterns_are_accepted(self):
        for exponent, scaled in CASES:
            with self.subTest(exponent=exponent, scaled=scaled):
                certificate = witness_certificate(
                    witness_payload(exponent, scaled)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_normal_outward_rounding_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_endpoints_and_inequalities(self):
        for exponent, scaled in CASES:
            with self.subTest(exponent=exponent, scaled=scaled):
                certificate = witness_certificate(
                    witness_payload(exponent, scaled)
                )
                facts = ip.binary64_normal_outward_rounding_facts(
                    certificate.proof['inputs']
                )
                _, down, up, down_value, up_value = components(
                    exponent, scaled
                )
                self.assertEqual(facts['errors'], ())
                self.assertEqual(facts['down_mantissa'], down)
                self.assertEqual(facts['up_mantissa'], up)
                self.assertEqual(facts['down_decoded'], down_value)
                self.assertEqual(facts['up_decoded'], up_value)
                self.assertTrue(facts['down_le_value'])
                self.assertTrue(facts['value_le_up'])
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True)
                    self.assertIs(certificate.proof['inputs'][field], True)

    def test_exact_boundaries_are_enclosed_by_equal_endpoints(self):
        for scaled in (Fraction(0), Fraction(2 ** 52 - 1)):
            with self.subTest(scaled=scaled):
                certificate = witness_certificate(witness_payload(1075, scaled))
                facts = ip.binary64_normal_outward_rounding_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(
                    facts['down_mantissa'], facts['up_mantissa']
                )
                self.assertEqual(facts['down_decoded'], facts['up_decoded'])

    def test_fractional_scaled_value_has_distinct_endpoints(self):
        certificate = witness_certificate(
            witness_payload(1075, Fraction(5, 2))
        )
        facts = ip.binary64_normal_outward_rounding_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(facts['down_mantissa'], 2)
        self.assertEqual(facts['up_mantissa'], 3)
        self.assertLess(facts['down_decoded'], facts['value'])
        self.assertLess(facts['value'], facts['up_decoded'])

    def test_substituted_endpoint_with_recomputed_facts_is_rejected(self):
        for field in ('down_value', 'up_value'):
            with self.subTest(field=field):
                payload = witness_payload(1075, Fraction(5, 2))
                payload[field] = wire(Fraction(1, 2))
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('must be true', ' '.join(report.errors))

    def test_wrong_bit_patterns_are_rejected(self):
        for field in ('down_bits', 'up_bits'):
            for mantissa in (-1, 2 ** 52):
                with self.subTest(field=field, mantissa=mantissa):
                    payload = witness_payload(1075, Fraction(5, 2))
                    payload[field] = {
                        'sign': False,
                        'exponent': 1075,
                        'mantissa': mantissa,
                    }
                    certificate = witness_certificate(payload)
                    report = ip.check_certificate_by_trusted_base(certificate)
                    self.assertFalse(report.is_valid)

    def test_out_of_range_values_are_rejected(self):
        for scaled in (Fraction(-1, 2), Fraction(2 ** 52)):
            with self.subTest(scaled=scaled):
                certificate = witness_certificate(witness_payload(1075, scaled))
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'scaled_in_range must be true', ' '.join(report.errors)
                )

    def test_out_of_range_exponents_are_rejected(self):
        for exponent in (0, 2046, -1):
            with self.subTest(exponent=exponent):
                certificate = witness_certificate(
                    witness_payload(exponent, Fraction(0))
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'exponent_normal_holds must be true',
                    ' '.join(report.errors),
                )

    def test_non_integer_or_float_fields_are_rejected(self):
        mutations = (
            ('exponent', 1075.0),
            ('exponent', '1075'),
            ('value', 1.0),
            ('down_bits', {'sign': False, 'exponent': 1075.0, 'mantissa': 0}),
            ('up_bits', {'sign': True, 'exponent': 1075, 'mantissa': 1}),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload(1075, Fraction(1, 2))
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)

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
                inputs.__setitem__('outward_rounding_holds', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'outward_rounding_holds must be true', ' '.join(report.errors)
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 outward-rounding inputs must be a dictionary',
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
            claim='kernel.binary64_normal_outward_rounding_other.v1',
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
