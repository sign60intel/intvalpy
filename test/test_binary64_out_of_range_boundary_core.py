"""Tests for the WP-3 finite-range boundary binary64 enclosure core."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


BOUND = Fraction(2) ** 1024
STEP0 = Fraction(1, 2 ** 1074)

CHECKED_FACTS = (
    'overflow_value_rational_holds',
    'finite_upper_bound_computed',
    'overflow_condition_holds',
    'no_finite_enclosure_holds',
    'underflow_value_rational_holds',
    'subnormal_step_computed',
    'underflow_scaled_positive',
    'underflow_scaled_lt_one',
    'underflow_down_exponent_zero_holds',
    'underflow_up_exponent_zero_holds',
    'underflow_down_mantissa_zero',
    'underflow_up_mantissa_one',
    'underflow_bits_encoded',
    'underflow_down_kind_matches',
    'underflow_up_kind_matches',
    'underflow_endpoints_decode',
    'underflow_down_le_value',
    'underflow_value_le_up',
    'out_of_range_boundary_policy_holds',
)


def wire(value):
    """Encode a Fraction in the strict integer wire format."""
    return {'numerator': value.numerator, 'denominator': value.denominator}


def bits(exponent, mantissa, sign=False):
    """Return a binary64 bit-container wire dictionary."""
    return {'sign': sign, 'exponent': exponent, 'mantissa': mantissa}


def witness_payload(overflow_value=None, underflow_value=None):
    """Return a rational wire payload valid on both boundary sides."""
    return {
        'overflow_value': wire(BOUND if overflow_value is None else overflow_value),
        'underflow_value': wire(
            STEP0 / 2 if underflow_value is None else underflow_value
        ),
        'underflow_down_bits': bits(0, 0),
        'underflow_up_bits': bits(0, 1),
        'underflow_down_value': wire(Fraction(0)),
        'underflow_up_value': wire(STEP0),
        'underflow_down_kind': 'zero',
        'underflow_up_kind': 'subnormal',
    }


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.binary64_out_of_range_boundary_spec_facts()
    inputs = copy.deepcopy(witness_payload() if payload is None else payload)
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    facts = ip.binary64_out_of_range_boundary_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM,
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


class Binary64OutOfRangeBoundaryExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM,
            ip.binary64_out_of_range_boundary_spec_facts,
            ip.binary64_out_of_range_boundary_facts,
            ip.check_binary64_out_of_range_boundary_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_boundary(self):
        claim = ip.BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM
        self.assertEqual(claim, 'kernel.binary64_out_of_range_boundary.v1')
        self.assertNotIn('verified', claim)
        specification = ip.binary64_out_of_range_boundary_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_out_of_range_boundary',
        )
        self.assertEqual(len(specification['checked_facts']), 19)
        excluded = specification['excluded_claims']
        self.assertEqual(len(excluded), 33)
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
            'overflow_exception_model',
            'underflow_exception_model',
            'infinity_substitution',
            'NaN_infinity_enclosure',
            'full_binary64_outward_rounding',
            'rounding_mode_conformance',
            'fraction_to_binary64_conversion',
            'fenv_state',
            'observed_endpoints_produced_by_the_declared_binary',
            'compiler_flags_conformance',
            'observed_float_inputs',
        ):
            self.assertIn(non_claim, excluded)
        for non_claim in (
            'division_support',
            'overflow_underflow_subnormal',
            'binary64_outward_rounding',
        ):
            self.assertNotIn(non_claim, excluded)


class Binary64OutOfRangeBoundaryContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_valid_boundary_witnesses_are_accepted(self):
        for overflow in (BOUND, BOUND + 1, BOUND * 2):
            for underflow in (
                STEP0 / 2,
                STEP0 / 3,
                Fraction(2 ** 1075 - 1, 2 ** 2149),
            ):
                with self.subTest(overflow=overflow, underflow=underflow):
                    certificate = witness_certificate(
                        witness_payload(overflow, underflow)
                    )
                    report = ip.check_certificate_by_trusted_base(certificate)
                    self.assertTrue(report.is_valid, report.errors)
                    self.assertTrue(report.claim_holds, report.errors)
                    self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_out_of_range_boundary_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_bound_scaling_endpoints_and_classes(self):
        underflow = STEP0 / 3
        certificate = witness_certificate(
            witness_payload(BOUND * 3, underflow)
        )
        facts = ip.binary64_out_of_range_boundary_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['overflow_value'], BOUND * 3)
        self.assertEqual(facts['finite_upper_bound'], BOUND)
        self.assertEqual(facts['underflow_value'], underflow)
        self.assertEqual(facts['step0'], STEP0)
        self.assertEqual(facts['scaled'], Fraction(1, 3))
        self.assertEqual(facts['down_mantissa'], 0)
        self.assertEqual(facts['up_mantissa'], 1)
        self.assertEqual(facts['down_decoded'], Fraction(0))
        self.assertEqual(facts['up_decoded'], STEP0)
        self.assertEqual(facts['underflow_down_kind'], 'zero')
        self.assertEqual(facts['underflow_up_kind'], 'subnormal')
        self.assertTrue(facts['underflow_down_le_value'])
        self.assertTrue(facts['underflow_value_le_up'])
        for field in CHECKED_FACTS:
            self.assertIs(facts[field], True)
            self.assertIs(certificate.proof['inputs'][field], True)

    def test_exact_finite_bound_is_accepted(self):
        certificate = witness_certificate(witness_payload(BOUND, STEP0 / 2))
        self.assertTrue(
            ip.check_certificate_by_trusted_base(certificate).is_valid
        )

    def test_overflow_value_below_the_bound_is_rejected(self):
        for overflow in (BOUND - 1, Fraction(0), Fraction(1)):
            with self.subTest(overflow=overflow):
                certificate = witness_certificate(
                    witness_payload(overflow, STEP0 / 2)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'overflow_condition_holds must be true',
                    ' '.join(report.errors),
                )

    def test_underflow_boundaries_are_rejected(self):
        for underflow in (Fraction(0), STEP0, STEP0 * 2):
            with self.subTest(underflow=underflow):
                payload = witness_payload(BOUND, underflow)
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('must be true', ' '.join(report.errors))

    def test_wrong_underflow_bits_are_rejected(self):
        mutations = (
            ('underflow_down_bits', bits(1, 0)),
            ('underflow_up_bits', bits(0, 0)),
            ('underflow_down_bits', bits(0, 1)),
            ('underflow_up_bits', bits(0, 2)),
            ('underflow_down_bits', bits(0, 0, sign=True)),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                payload = witness_payload()
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertTrue(report.errors)

    def test_wrong_underflow_classes_are_rejected(self):
        for field, value in (
            ('underflow_down_kind', 'subnormal'),
            ('underflow_up_kind', 'zero'),
        ):
            with self.subTest(field=field, value=value):
                payload = witness_payload()
                payload[field] = value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    f'{field}_matches must be true',
                    ' '.join(report.errors),
                )

    def test_substituted_endpoint_values_are_rejected(self):
        for field in ('underflow_down_value', 'underflow_up_value'):
            with self.subTest(field=field):
                payload = witness_payload()
                payload[field] = wire(STEP0 / 2)
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'underflow_endpoints_decode must be true',
                    ' '.join(report.errors),
                )

    def test_non_integer_and_float_fields_are_rejected(self):
        mutations = (
            ('overflow_value', 1.0),
            ('underflow_value', {'numerator': 1.0, 'denominator': 1}),
            ('underflow_down_value', {'numerator': 1, 'denominator': 0}),
            ('underflow_down_bits', bits(0, 1 + 0.0)),
            ('underflow_up_bits', bits(True, 1)),
            ('underflow_down_kind', 1),
            ('underflow_up_kind', True),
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
                inputs.__setitem__('overflow_condition_holds', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'overflow_condition_holds must be true',
            ' '.join(report.errors),
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 out-of-range boundary inputs must be a dictionary',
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
            claim='kernel.binary64_out_of_range_boundary_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_foreign_checker_version_is_rejected(self):
        certificate = replace(self.certificate, checker_version='other')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))
