"""Tests for the WP-3 positive-normal binary64 decode core."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'bits_decoded',
    'sign_positive_holds',
    'exponent_normal_holds',
    'mantissa_field_holds',
    'value_rational_holds',
    'value_matches_recomputed',
    'decode_encode_holds',
    'binary64_positive_normal_decode_holds',
)


def expected_value(exponent, mantissa):
    """Return the exact rational binary64 normal value."""
    return Fraction(2 ** 52 + mantissa) * Fraction(2) ** (exponent - 1075)


def rational_wire(value):
    """Encode a Fraction in the strict integer wire format."""
    return {
        'numerator': value.numerator,
        'denominator': value.denominator,
    }


CASES = (
    (1, 0),
    (1075, 12345),
    (2046, 2 ** 52 - 1),
)


def witness_payload(exponent=1, mantissa=0):
    """Return a rational wire-format payload for one positive normal pattern."""
    return {
        'sign': False,
        'exponent': exponent,
        'mantissa': mantissa,
        'value': rational_wire(expected_value(exponent, mantissa)),
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_positive_normal_decode_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else witness_payload())
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    facts = ip.binary64_positive_normal_decode_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_POSITIVE_NORMAL_DECODE_CLAIM,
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


class Binary64PositiveNormalDecodeExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_POSITIVE_NORMAL_DECODE_CLAIM,
            ip.binary64_positive_normal_decode_spec_facts,
            ip.binary64_positive_normal_decode_facts,
            ip.check_binary64_positive_normal_decode_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_binary64_boundary(self):
        claim = ip.BINARY64_POSITIVE_NORMAL_DECODE_CLAIM
        self.assertEqual(
            claim, 'kernel.binary64_positive_normal_decode.v1'
        )
        self.assertNotIn('verified', claim)
        specification = ip.binary64_positive_normal_decode_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_positive_normal_decode_encode',
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'IEEE_754_rounding',
            'full_binary64_conformance',
            'binary64_arithmetic',
            'binary64_outward_rounding',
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


class Binary64PositiveNormalDecodeContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_positive_normal_patterns_are_accepted(self):
        for exponent, mantissa in CASES:
            with self.subTest(exponent=exponent, mantissa=mantissa):
                certificate = witness_certificate(
                    witness_payload(exponent, mantissa)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_positive_normal_decode_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_exact_negative_and_positive_exponents(self):
        for exponent, mantissa in CASES:
            with self.subTest(exponent=exponent, mantissa=mantissa):
                certificate = witness_certificate(
                    witness_payload(exponent, mantissa)
                )
                facts = ip.binary64_positive_normal_decode_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                self.assertEqual(
                    facts['recomputed_value'],
                    expected_value(exponent, mantissa),
                )
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True)
                    self.assertIs(certificate.proof['inputs'][field], True)

    def test_negative_exponent_is_not_nat_saturated(self):
        certificate = witness_certificate(witness_payload(1, 0))
        facts = ip.binary64_positive_normal_decode_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(
            facts['recomputed_value'],
            Fraction(2 ** 52) / Fraction(2) ** 1074,
        )

    def test_substituted_value_with_recomputed_facts_is_rejected(self):
        payload = witness_payload()
        payload['value'] = rational_wire(Fraction(1, 2))
        certificate = witness_certificate(payload)
        self.assertFalse(
            ip.binary64_positive_normal_decode_facts(
                certificate.proof['inputs']
            )['value_matches_recomputed']
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'value_matches_recomputed must be true',
            ' '.join(report.errors),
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
                report = ip.check_certificate_by_trusted_base(
                    false_certificate
                )
                self.assertFalse(report.is_valid)
                missing_certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.pop(field),
                )
                report = ip.check_certificate_by_trusted_base(
                    missing_certificate
                )
                self.assertFalse(report.is_valid)

    def test_invalid_bit_fields_are_rejected(self):
        mutations = (
            ('sign', True),
            ('exponent', 0),
            ('exponent', 2047),
            ('exponent', -1),
            ('mantissa', 2 ** 52),
            ('mantissa', -1),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload()
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)

    def test_non_integer_bit_fields_are_rejected(self):
        mutations = (
            ('sign', 0),
            ('exponent', 1.0),
            ('exponent', '1'),
            ('mantissa', 0.0),
            ('mantissa', '0'),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload()
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)

    def test_invalid_rational_wire_values_are_rejected(self):
        values = (
            1.0,
            '1',
            {'numerator': 1.0, 'denominator': 1},
            {'numerator': 1, 'denominator': 0},
            {'numerator': 1, 'denominator': -1},
            {'numerator': 1},
        )
        for value in values:
            with self.subTest(value=value):
                payload = witness_payload()
                payload['value'] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)

    def test_declared_flags_cannot_change_classification(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__('declared_conformant', True),
                inputs.__setitem__('value_matches_recomputed', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'value_matches_recomputed must be true',
            ' '.join(report.errors),
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_POSITIVE_NORMAL_DECODE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 positive-normal inputs must be a dictionary',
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
            claim='kernel.binary64_positive_normal_decode_other.v1',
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
