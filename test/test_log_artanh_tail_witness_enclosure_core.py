"""Tests for the WP-4 Mathlib artanh-tail log witness slice."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'order_positive',
    'argument_in_bracket',
    'z_nonneg',
    'z_lt_one',
    'lower_witness_recomputed',
    'upper_witness_recomputed',
    'log_witness_recomputed',
    'log_artanh_tail_rational_witness_enclosure_holds',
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
    'log artanh tail witness checker inputs must use plain built-in wire values'
)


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


def witness_payload():
    """Return a valid payload for argument 3/2 and order 3."""
    return {
        'argument': rational(3, 2),
        'lo': rational(81, 200),
        'hi': rational(41, 100),
        'order': 3,
    }


def contract_inputs(payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(payload)
    specification = (
        ip.log_artanh_tail_witness_enclosure_spec_facts()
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
    return inputs


def witness_certificate(payload=None):
    """Recompute facts, hash the inputs and build a certificate."""
    inputs = contract_inputs(
        witness_payload() if payload is None else payload
    )
    facts = ip.log_artanh_tail_witness_enclosure_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM,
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


class LogWitnessExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM,
            ip.log_artanh_tail_witness_enclosure_spec_facts,
            ip.log_artanh_tail_witness_enclosure_facts,
            ip.check_log_artanh_tail_witness_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM
        self.assertEqual(
            claim,
            'kernel.log_artanh_tail_rational_witness_enclosure.v1',
        )
        self.assertNotIn('verified', claim)
        specification = (
            ip.log_artanh_tail_witness_enclosure_spec_facts()
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'log_artanh_tail_rational_witness_enclosure',
        )
        self.assertEqual(
            specification['conclusion'],
            'log_artanh_tail_rational_witness_enclosure',
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM],
            ip.check_log_artanh_tail_witness_enclosure_proof,
        )
        self.assertIn(
            ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM,
            ip.trusted_base_claims(),
        )


class LogWitnessFacts(unittest.TestCase):
    def test_valid_witness_recomputes_every_fact(self):
        inputs = contract_inputs(witness_payload())
        facts = ip.log_artanh_tail_witness_enclosure_facts(inputs)
        self.assertEqual(facts['errors'], ())
        for field in CHECKED_FACTS:
            self.assertIs(facts[field], True, field)

    def test_mathlib_tail_remainder_is_used_without_extra_divisor(self):
        inputs = contract_inputs(witness_payload())
        facts = ip.log_artanh_tail_witness_enclosure_facts(inputs)
        self.assertIs(facts['z_nonneg'], True)
        self.assertIs(facts['z_lt_one'], True)
        partial_sum = Fraction(9503, 46875)
        remainder = Fraction(1, 75000)
        self.assertLessEqual(Fraction(81, 200), 2 * partial_sum)
        self.assertGreaterEqual(
            Fraction(41, 100), 2 * partial_sum + 2 * remainder
        )
        self.assertIs(facts['upper_witness_recomputed'], True)

    def test_witness_brackets_are_recomputed_not_trusted(self):
        bad_lower = witness_payload()
        bad_lower['lo'] = rational(1)
        facts = ip.log_artanh_tail_witness_enclosure_facts(
            contract_inputs(bad_lower)
        )
        self.assertIs(facts['lower_witness_recomputed'], False)
        self.assertIs(facts['log_witness_recomputed'], False)
        bad_upper = witness_payload()
        bad_upper['hi'] = rational(1, 3)
        facts = ip.log_artanh_tail_witness_enclosure_facts(
            contract_inputs(bad_upper)
        )
        self.assertIs(facts['upper_witness_recomputed'], False)
        self.assertIs(
            facts['log_artanh_tail_rational_witness_enclosure_holds'], False
        )

    def test_out_of_range_arguments_fail_before_rational_division(self):
        for argument_value in (rational(-1), rational(0), rational(3)):
            with self.subTest(argument=argument_value):
                payload = witness_payload()
                payload['argument'] = argument_value
                facts = ip.log_artanh_tail_witness_enclosure_facts(
                    contract_inputs(payload)
                )
                self.assertIs(facts['argument_in_bracket'], False)
                self.assertIs(facts['z_nonneg'], False)
                self.assertIs(facts['z_lt_one'], False)
                self.assertIs(facts['log_witness_recomputed'], False)
                self.assertTrue(facts['errors'])

    def test_order_must_be_an_exact_positive_builtin_integer(self):
        for order in (0, -1, True, SpoofInt(3), 3.0, '3', Fraction(3)):
            with self.subTest(order=order):
                payload = witness_payload()
                payload['order'] = order
                facts = ip.log_artanh_tail_witness_enclosure_facts(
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
                facts = ip.log_artanh_tail_witness_enclosure_facts(
                    contract_inputs(payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])

    def test_non_positive_denominator_is_rejected(self):
        for denominator in (0, -1):
            with self.subTest(denominator=denominator):
                payload = witness_payload()
                payload['argument'] = rational(2, denominator)
                facts = ip.log_artanh_tail_witness_enclosure_facts(
                    contract_inputs(payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)


class LogWitnessCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_log_artanh_tail_witness_enclosure_proof(
            self.certificate
        )
        routed = ip.check_certificate_by_trusted_base(self.certificate)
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
                inputs.__setitem__('log_witness_recomputed', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(spoofed)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'log_witness_recomputed must be true',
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
        payload['hi']['numerator'] = SpoofInt(41)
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
            claim=ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM,
            proof={'inputs': SpoofDict(inputs)},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        certificate = ip.Certificate(
            claim=ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'log artanh tail witness inputs must be a dictionary',
            ' '.join(report.errors),
        )

    def test_out_of_range_argument_certificate_is_rejected(self):
        for argument_value in (rational(-1), rational(0), rational(3)):
            with self.subTest(argument=argument_value):
                payload = witness_payload()
                payload['argument'] = argument_value
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'argument must lie in [1, 2]',
                    ' '.join(report.errors),
                )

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
            claim='kernel.log_artanh_tail_rational_witness_enclosure_other.v1',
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
                SpoofVerdict(
                    ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM
                ),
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
        direct = ip.check_log_artanh_tail_witness_enclosure_proof(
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
