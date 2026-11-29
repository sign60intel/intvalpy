"""Tests for the WP-3 binary64 infinity/NaN reserved-pattern exclusion core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'reserved_bits_parsed',
    'sign_positive_holds',
    'exponent_reserved_holds',
    'mantissa_field_holds',
    'non_finite_tag_matches',
    'finite_domain_excluded',
    'infinity_classification_holds',
    'nan_classification_holds',
    'no_rational_decode_claim_holds',
    'binary64_infinity_nan_exclusion_holds',
)


def bits(exponent, mantissa, sign=False):
    """Return a binary64 bit-container wire dictionary."""
    return {'sign': sign, 'exponent': exponent, 'mantissa': mantissa}


def tag(mantissa):
    """Return the syntactic tag for a reserved mantissa field."""
    return 'infinity' if mantissa == 0 else 'nan'


def witness_payload(mantissa=0):
    """Return a valid reserved-pattern wire payload."""
    return {
        'bits': bits(2047, mantissa),
        'declared_tag': tag(mantissa),
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_infinity_nan_exclusion_spec_facts()
    inputs = copy.deepcopy(
        witness_payload() if payload is None else payload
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
    facts = ip.binary64_infinity_nan_exclusion_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_INFINITY_NAN_EXCLUSION_CLAIM,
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


class Binary64InfinityNanExclusionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_INFINITY_NAN_EXCLUSION_CLAIM,
            ip.binary64_infinity_nan_exclusion_spec_facts,
            ip.binary64_infinity_nan_exclusion_facts,
            ip.check_binary64_infinity_nan_exclusion_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_exclusion_boundary(self):
        claim = ip.BINARY64_INFINITY_NAN_EXCLUSION_CLAIM
        self.assertEqual(claim, 'kernel.binary64_infinity_nan_exclusion.v1')
        self.assertNotIn('verified', claim)
        specification = ip.binary64_infinity_nan_exclusion_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_infinity_nan_exclusion',
        )
        self.assertEqual(len(specification['checked_facts']), 10)
        excluded = specification['excluded_claims']
        self.assertEqual(len(excluded), 39)
        for non_claim in (
            'IEEE_754_rounding',
            'verified_compiled_kernel',
            'infinity_substitution',
            'NaN_infinity_enclosure',
            'full_binary64_conformance',
            'binary64_arithmetic',
            'normal_subnormal_transition',
            'full_binary64_outward_rounding',
            'rounding_mode_conformance',
            'fenv_state',
            'IEEE_754_infinity_nan_conformance',
            'signed_infinity_semantics',
            'quiet_signaling_nan_distinction',
            'nan_payload_semantics',
            'invalid_operation_exception',
            'nan_comparison_semantics',
        ):
            self.assertIn(non_claim, excluded)
        for non_claim in (
            'division_support',
            'overflow_underflow_subnormal',
            'binary64_outward_rounding',
        ):
            self.assertNotIn(non_claim, excluded)


class Binary64InfinityNanExclusionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_valid_reserved_patterns_are_accepted(self):
        for mantissa in (0, 1, 2 ** 52 - 1):
            with self.subTest(mantissa=mantissa):
                certificate = witness_certificate(
                    witness_payload(mantissa)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_infinity_nan_exclusion_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_bits_tag_and_finite_domain_exclusion(self):
        certificate = witness_certificate(witness_payload(2 ** 52 - 1))
        facts = ip.binary64_infinity_nan_exclusion_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['bits'], (2047, 2 ** 52 - 1))
        self.assertEqual(facts['declared_tag'], 'nan')
        self.assertEqual(facts['expected_tag'], 'nan')
        self.assertEqual(facts['numeric_decode_fields'], ())
        self.assertTrue(facts['finite_domain_excluded'])
        self.assertTrue(facts['nan_classification_holds'])
        for field in CHECKED_FACTS:
            self.assertIs(facts[field], True)
            self.assertIs(certificate.proof['inputs'][field], True)

    def test_infinity_and_nan_tags_are_distinguished(self):
        for mantissa in (0, 1):
            with self.subTest(mantissa=mantissa):
                payload = witness_payload(mantissa)
                payload['declared_tag'] = (
                    'nan' if mantissa == 0 else 'infinity'
                )
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'non_finite_tag_matches must be true',
                    ' '.join(report.errors),
                )

    def test_wrong_exponents_are_rejected(self):
        for exponent in (0, 1, 2046, 2048, -2047):
            with self.subTest(exponent=exponent):
                payload = witness_payload()
                payload['bits'] = bits(exponent, 0)
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'exponent_reserved_holds must be true',
                    ' '.join(report.errors),
                )

    def test_wrong_mantissas_are_rejected(self):
        for mantissa in (-1, 2 ** 52, 2 ** 53):
            with self.subTest(mantissa=mantissa):
                certificate = witness_certificate(
                    witness_payload(mantissa)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'mantissa_field_holds must be true',
                    ' '.join(report.errors),
                )

    def test_negative_sign_is_rejected(self):
        payload = witness_payload()
        payload['bits'] = bits(2047, 0, sign=True)
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong binary64 bit shape', ' '.join(report.errors))

    def test_numeric_decode_fields_are_rejected(self):
        for field in ('value', 'finite_value', 'rational_value', 'decode'):
            with self.subTest(scope='inputs', field=field):
                payload = witness_payload()
                payload[field] = {'numerator': 0, 'denominator': 1}
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'no_rational_decode_claim_holds must be true',
                    ' '.join(report.errors),
                )
            with self.subTest(scope='bits', field=field):
                payload = witness_payload()
                payload['bits'][field] = {'numerator': 0, 'denominator': 1}
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'no_rational_decode_claim_holds must be true',
                    ' '.join(report.errors),
                )

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('bits', bits(2047.0, 0)),
            ('bits', bits(2047, True)),
            ('bits', bits(1, 0)),
            ('declared_tag', 1),
            ('declared_tag', True),
            ('declared_tag', 'NaN'),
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
                inputs.__setitem__('exponent_reserved_holds', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'exponent_reserved_holds must be true',
            ' '.join(report.errors),
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_INFINITY_NAN_EXCLUSION_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 infinity/NaN exclusion inputs must be a dictionary',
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
            claim='kernel.binary64_infinity_nan_exclusion_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_foreign_checker_version_is_rejected(self):
        certificate = replace(self.certificate, checker_version='other')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))
