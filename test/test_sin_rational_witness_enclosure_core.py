"""Tests for the WP-4 Mathlib alternating-series sine witness slice."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'order_positive',
    'argument_in_unit_ball',
    'sign_branch_recomputed',
    'series_terms_recomputed',
    'lower_witness_recomputed',
    'upper_witness_recomputed',
    'sin_witness_recomputed',
    'sin_rational_witness_enclosure_holds',
)
EXCLUDED_CLAIMS = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
WIRE_VALUE_ERROR = (
    'sin rational witness checker inputs must use plain built-in wire values'
)
PARTIAL_SUM = Fraction(1841, 3840)
REMAINDER = Fraction(1, 645120)
POSITIVE_LOWER = PARTIAL_SUM - REMAINDER
POSITIVE_UPPER = PARTIAL_SUM + REMAINDER


class SpoofInt(int):
    """Integer subclass whose comparison operators hide invalid values."""

    def __eq__(self, other):
        return True

    def __lt__(self, other):
        return False

    def __le__(self, other):
        return True

    def __ge__(self, other):
        return True

    def __gt__(self, other):
        return False


class SpoofVerdict(str):
    """String subclass whose equality operator always succeeds."""

    __hash__ = str.__hash__

    def __eq__(self, other):
        return True


class SpoofDict(dict):
    """Mapping subclass whose views hide the real wire values."""

    def items(self):
        return iter(())

    def keys(self):
        return iter(())

    def values(self):
        return iter(())


class StatefulEnvelope:
    """Mutable envelope whose fields change after the first read."""

    def __init__(self, certificate):
        self._certificate = certificate
        self._reads = 0

    def _field(self, name):
        self._reads += 1
        if self._reads > 4:
            return 'stale'
        return getattr(self._certificate, name)

    @property
    def claim(self):
        return self._field('claim')

    @property
    def checker_version(self):
        return self._field('checker_version')

    @property
    def inputs_hash(self):
        return self._field('inputs_hash')

    @property
    def proof(self):
        return self._certificate.proof


def rational(numerator, denominator=1):
    """Return a strict rational wire value."""
    return {'numerator': numerator, 'denominator': denominator}


def fraction_wire(value):
    """Return a strict rational wire value from a Fraction."""
    return rational(value.numerator, value.denominator)


def witness_payload(argument_numerator=1):
    """Return a valid payload for ±1/2, order 3, with the oriented bracket."""
    argument = rational(argument_numerator, 2)
    if argument_numerator >= 0:
        lower = POSITIVE_LOWER
        upper = POSITIVE_UPPER
    else:
        lower = -POSITIVE_UPPER
        upper = -POSITIVE_LOWER
    return {
        'argument': argument,
        'lo': fraction_wire(lower),
        'hi': fraction_wire(upper),
        'order': 3,
    }


def contract_inputs(payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(payload)
    specification = ip.sin_rational_witness_enclosure_spec_facts()
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return inputs


def witness_certificate(payload=None):
    """Recompute facts, hash the inputs and build a certificate."""
    inputs = contract_inputs(
        witness_payload() if payload is None else payload
    )
    facts = ip.sin_rational_witness_enclosure_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = dict(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class SinWitnessExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            ip.sin_rational_witness_enclosure_spec_facts,
            ip.sin_rational_witness_enclosure_facts,
            ip.check_sin_rational_witness_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM
        self.assertEqual(claim, 'kernel.sin_rational_witness_enclosure.v1')
        self.assertNotIn('verified', claim)
        specification = ip.sin_rational_witness_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'sin_rational_witness_enclosure',
        )
        self.assertEqual(
            specification['conclusion'],
            'sin_rational_witness_enclosure',
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM],
            ip.check_sin_rational_witness_enclosure_proof,
        )
        self.assertIn(
            ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            ip.trusted_base_claims(),
        )


class SinWitnessFacts(unittest.TestCase):
    def test_valid_positive_and_negative_witnesses_recompute_every_fact(self):
        for numerator in (1, -1):
            with self.subTest(argument=numerator):
                inputs = contract_inputs(witness_payload(numerator))
                facts = ip.sin_rational_witness_enclosure_facts(inputs)
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_mathlib_symmetric_remainder_is_used(self):
        inputs = contract_inputs(witness_payload())
        facts = ip.sin_rational_witness_enclosure_facts(inputs)
        expected_partial = (
            Fraction(1, 2) - Fraction(1, 48) + Fraction(1, 3840)
        )
        expected_remainder = Fraction(1, 128 * 5040)
        self.assertEqual(PARTIAL_SUM, expected_partial)
        self.assertEqual(REMAINDER, expected_remainder)
        self.assertLessEqual(
            POSITIVE_LOWER, expected_partial - expected_remainder
        )
        self.assertGreaterEqual(
            POSITIVE_UPPER, expected_partial + expected_remainder
        )
        self.assertIs(facts['series_terms_recomputed'], True)
        self.assertIs(facts['lower_witness_recomputed'], True)
        self.assertIs(facts['upper_witness_recomputed'], True)

    def test_negative_argument_uses_the_flipped_bracket(self):
        inputs = contract_inputs(witness_payload(-1))
        facts = ip.sin_rational_witness_enclosure_facts(inputs)
        self.assertIs(facts['sign_branch_recomputed'], True)
        self.assertIs(facts['lower_witness_recomputed'], True)
        self.assertIs(facts['upper_witness_recomputed'], True)

    def test_wrong_sign_brackets_are_rejected(self):
        negative = witness_payload(-1)
        negative['lo'] = fraction_wire(POSITIVE_LOWER)
        negative['hi'] = fraction_wire(POSITIVE_UPPER)
        facts = ip.sin_rational_witness_enclosure_facts(
            contract_inputs(negative)
        )
        self.assertIs(facts['lower_witness_recomputed'], False)
        self.assertIs(facts['sin_witness_recomputed'], False)
        positive = witness_payload(1)
        positive['lo'] = fraction_wire(-POSITIVE_UPPER)
        positive['hi'] = fraction_wire(-POSITIVE_LOWER)
        facts = ip.sin_rational_witness_enclosure_facts(
            contract_inputs(positive)
        )
        self.assertIs(facts['upper_witness_recomputed'], False)
        self.assertIs(facts['sin_witness_recomputed'], False)

    def test_witness_brackets_are_recomputed_not_trusted(self):
        bad_lower = witness_payload()
        bad_lower['lo'] = fraction_wire(POSITIVE_UPPER)
        facts = ip.sin_rational_witness_enclosure_facts(
            contract_inputs(bad_lower)
        )
        self.assertIs(facts['lower_witness_recomputed'], False)
        self.assertIs(facts['sin_witness_recomputed'], False)
        bad_upper = witness_payload()
        bad_upper['hi'] = rational(0)
        facts = ip.sin_rational_witness_enclosure_facts(
            contract_inputs(bad_upper)
        )
        self.assertIs(facts['upper_witness_recomputed'], False)
        self.assertIs(
            facts['sin_rational_witness_enclosure_holds'], False
        )

    def test_arguments_outside_the_unit_ball_fail_before_recomputation(self):
        for argument_value in (rational(-6, 5), rational(3), rational(-3)):
            with self.subTest(argument=argument_value):
                payload = witness_payload()
                payload['argument'] = argument_value
                facts = ip.sin_rational_witness_enclosure_facts(
                    contract_inputs(payload)
                )
                self.assertIs(facts['argument_in_unit_ball'], False)
                self.assertIs(facts['sign_branch_recomputed'], False)
                self.assertIs(facts['series_terms_recomputed'], False)
                self.assertIs(facts['sin_witness_recomputed'], False)
                self.assertIn(
                    'argument must lie in the unit ball |argument| <= 1',
                    facts['errors'],
                )

    def test_order_must_be_an_exact_positive_builtin_integer(self):
        for order in (0, -1, True, SpoofInt(3), 3.0, '3', Fraction(3)):
            with self.subTest(order=order):
                payload = witness_payload()
                payload['order'] = order
                facts = ip.sin_rational_witness_enclosure_facts(
                    contract_inputs(payload)
                )
                self.assertIs(facts['order_positive'], False)
                self.assertTrue(facts['errors'])

    def test_strict_rational_wire_rejects_non_plain_or_non_integer_values(self):
        cases = (
            rational(True),
            rational(SpoofInt(1)),
            rational(1.0),
            {'numerator': 1, 'denominator': 1, 'extra': 0},
            {'numerator': 1},
            SpoofDict(rational(1)),
            Fraction(1, 1),
            '1',
        )
        for value in cases:
            with self.subTest(value=value):
                payload = witness_payload()
                payload['lo'] = value
                facts = ip.sin_rational_witness_enclosure_facts(
                    contract_inputs(payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])

    def test_non_positive_denominator_is_rejected(self):
        for denominator in (0, -1):
            with self.subTest(denominator=denominator):
                payload = witness_payload()
                payload['argument'] = rational(2, denominator)
                facts = ip.sin_rational_witness_enclosure_facts(
                    contract_inputs(payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)


class SinWitnessCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()
        self.negative_certificate = witness_certificate(witness_payload(-1))

    def test_direct_and_trusted_base_checkers_agree_on_valid_proofs(self):
        for certificate in (self.certificate, self.negative_certificate):
            with self.subTest(argument=certificate.proof['inputs']['argument']):
                direct = ip.check_sin_rational_witness_enclosure_proof(
                    certificate
                )
                routed = ip.check_certificate_by_trusted_base(certificate)
                for report in (direct, routed):
                    self.assertTrue(report.is_valid, report.errors)
                    self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(direct.errors, ())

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

    def test_declared_flags_cannot_change_acceptance(self):
        accepted = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__('declared_conformant', True),
            ),
        )
        self.assertTrue(
            ip.check_certificate_by_trusted_base(accepted).is_valid
        )
        spoofed = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__('sin_witness_recomputed', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(spoofed)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sin_witness_recomputed must be true',
            ' '.join(report.errors),
        )

    def test_unknown_plain_fields_are_ignored(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('score', 0.5),
                inputs.__setitem__('labels', ['a', 'b']),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds, report.errors)

    def test_non_plain_wire_values_are_rejected_before_digest(self):
        payload = witness_payload()
        payload['hi']['numerator'] = SpoofInt(309289)
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_plain_order_is_rejected_before_digest(self):
        payload = witness_payload()
        payload['order'] = SpoofInt(3)
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_plain_mapping_is_rejected(self):
        inputs = contract_inputs(witness_payload())
        for field in CHECKED_FACTS:
            inputs[field] = True
        certificate = ip.Certificate(
            claim=ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            proof={'inputs': SpoofDict(inputs)},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        certificate = ip.Certificate(
            claim=ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sin rational witness inputs must be a dictionary',
            ' '.join(report.errors),
        )

    def test_out_of_unit_ball_certificate_is_rejected(self):
        for argument_value in (rational(-6, 5), rational(3), rational(-3)):
            with self.subTest(argument=argument_value):
                payload = witness_payload()
                payload['argument'] = argument_value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'argument must lie in the unit ball |argument| <= 1',
                    ' '.join(report.errors),
                )

    def test_wrong_sign_bracket_certificate_is_rejected(self):
        payload = witness_payload(-1)
        payload['lo'] = fraction_wire(POSITIVE_LOWER)
        payload['hi'] = fraction_wire(POSITIVE_UPPER)
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_stateful_envelope_object_is_rejected(self):
        report = ip.check_certificate_by_trusted_base(
            StatefulEnvelope(self.certificate)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(
            'certificate must be a built-in Certificate instance',
            ' '.join(report.errors),
        )

    def test_stale_hash_and_foreign_claim_or_version_are_rejected(self):
        stale = replace(self.certificate, inputs_hash='stale-hash')
        self.assertFalse(
            ip.check_certificate_by_trusted_base(stale).is_valid
        )
        foreign_claim = replace(
            self.certificate,
            claim='kernel.sin_rational_witness_enclosure_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))
        foreign_version = replace(
            self.certificate, checker_version='other'
        )
        self.assertFalse(
            ip.check_certificate_by_trusted_base(foreign_version).is_valid
        )

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            (
                'claim',
                SpoofVerdict(ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM),
            ),
            ('checker_version', SpoofVerdict('other')),
            ('inputs_hash', SpoofVerdict('stale-hash')),
        )
        for field, value in cases:
            with self.subTest(field=field):
                certificate = replace(self.certificate, **{field: value})
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    f'certificate {field} must be a plain built-in string',
                    ' '.join(report.errors),
                )

    def test_non_plain_expected_hash_is_rejected(self):
        expected = SpoofVerdict(self.certificate.inputs_hash)
        routed = ip.check_certificate_by_trusted_base(
            self.certificate, expected
        )
        direct = ip.check_sin_rational_witness_enclosure_proof(
            self.certificate, expected
        )
        for report in (routed, direct):
            self.assertFalse(report.is_valid)
            self.assertIn(
                'expected_inputs_hash must be a plain built-in string',
                ' '.join(report.errors),
            )


if __name__ == '__main__':
    unittest.main()
