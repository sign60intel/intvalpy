"""Tests for the C3-strict slice 8 log full-range outward enclosure."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'order_positive',
    'format_unit_positive',
    'format_steps_positive',
    'dyadic_shift_bounded',
    'doubling_equation_recomputed',
    'argument_positive',
    'reduced_in_bracket',
    'series_recomputed',
    'log2_series_recomputed',
    'lower_y_recomputed',
    'upper_y_recomputed',
    'log2_lower_recomputed',
    'log2_upper_recomputed',
    'lower_combined_recomputed',
    'upper_combined_recomputed',
    'lower_in_range',
    'upper_in_range',
    'log_full_outward_enclosure_holds',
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
    'log full outward enclosure checker inputs must use plain built-in wire values'
)
UNIT = Fraction(1, 10 ** 6)
STEPS = 10 ** 7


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


def wire(value):
    """Return an exact rational wire value for a Fraction."""
    value = Fraction(value)
    return {'numerator': value.numerator, 'denominator': value.denominator}


def rational(numerator, denominator=1):
    """Return a strict rational wire value."""
    return {'numerator': numerator, 'denominator': denominator}


def artanh_bracket(argument, order):
    """Recompute the artanh-tail bracket independently."""
    argument = Fraction(argument)
    z_value = (argument - 1) / (argument + 1)
    partial_sum = Fraction(0)
    power = z_value
    for index in range(order):
        partial_sum += power / (2 * index + 1)
        power *= z_value * z_value
    remainder = power / (1 - z_value * z_value)
    lower_bound = 2 * partial_sum
    return lower_bound, lower_bound + 2 * remainder


def payload(kind='base'):
    """Log full-range payloads across zero, positive and negative shifts."""
    order = 2
    if kind == 'base':
        reduced, shift = Fraction(3, 2), 0
    elif kind == 'up':
        reduced, shift = Fraction(3, 2), 2
    elif kind == 'down':
        reduced, shift = Fraction(3, 2), -2
    elif kind == 'one':
        reduced, shift = Fraction(1), 0
    elif kind == 'two':
        reduced, shift = Fraction(2), 0
    elif kind == 'small':
        reduced, shift = Fraction(3, 2), -3
    else:
        raise ValueError(kind)
    argument = reduced * (Fraction(2) ** shift)
    lo_y, hi_y = artanh_bracket(reduced, order)
    lo2, hi2 = artanh_bracket(Fraction(2), order)
    if shift >= 0:
        combined_lo = lo_y + shift * lo2
        combined_hi = hi_y + shift * hi2
    else:
        combined_lo = lo_y + shift * hi2
        combined_hi = hi_y + shift * lo2
    return {
        'argument': wire(argument),
        'reduced': wire(reduced),
        'dyadic': shift,
        'order': order,
        'lo_y': wire(lo_y),
        'hi_y': wire(hi_y),
        'lo2': wire(lo2),
        'hi2': wire(hi2),
        'lo': wire(combined_lo),
        'hi': wire(combined_hi),
        'format_unit': wire(UNIT),
        'format_steps': STEPS,
    }


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.log_full_outward_enclosure_spec_facts()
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


def certificate(wire_payload=None):
    """Recompute facts, hash the inputs and build a certificate."""
    inputs = contract_inputs(
        payload() if wire_payload is None else wire_payload
    )
    facts = ip.log_full_outward_enclosure_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_certificate(original, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = dict(original.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=original.claim,
        proof={'inputs': inputs},
        checker_version=original.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class LogFullEnclosureExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.log_full_outward_enclosure_spec_facts,
            ip.log_full_outward_enclosure_facts,
            ip.check_log_full_outward_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM
        self.assertEqual(claim, 'kernel.log_full_outward_enclosure.v1')
        self.assertNotIn('verified', claim)
        specification = ip.log_full_outward_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'log_full_outward_enclosure'
        )
        self.assertEqual(
            specification['conclusion'], 'log_full_outward_enclosure'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM],
            ip.check_log_full_outward_enclosure_proof,
        )
        self.assertIn(
            ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM, ip.trusted_base_claims()
        )


class LogFullEnclosureFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        for kind in ('base', 'up', 'down', 'one', 'two', 'small'):
            with self.subTest(kind=kind):
                facts = ip.log_full_outward_enclosure_facts(
                    contract_inputs(payload(kind))
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_split_and_combination_are_recomputed_not_trusted(self):
        bad_split = payload('up')
        bad_split['argument'] = rational(7)
        facts = ip.log_full_outward_enclosure_facts(
            contract_inputs(bad_split)
        )
        self.assertIs(facts['doubling_equation_recomputed'], False)
        self.assertIs(facts['log_full_outward_enclosure_holds'], False)
        bad_combined = payload('up')
        bad_combined['hi'] = rational(0)
        facts = ip.log_full_outward_enclosure_facts(
            contract_inputs(bad_combined)
        )
        self.assertIs(facts['upper_combined_recomputed'], False)
        self.assertIs(facts['log_full_outward_enclosure_holds'], False)

    def test_negative_shift_uses_the_flipped_endpoint(self):
        # With k < 0 the lower bound uses hi2: loosening hi2 must break
        # the lower combination (lower_expected drops far below lo).
        loose = payload('down')
        loose['hi2'] = rational(10)
        facts = ip.log_full_outward_enclosure_facts(
            contract_inputs(loose)
        )
        self.assertIs(facts['log2_upper_recomputed'], True)
        self.assertIs(facts['lower_combined_recomputed'], False)
        self.assertIs(facts['log_full_outward_enclosure_holds'], False)

    def test_reduced_argument_must_be_in_bracket(self):
        wire_payload = payload('base')
        wire_payload['reduced'] = rational(3)
        facts = ip.log_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['reduced_in_bracket'], False)
        self.assertIs(facts['log_full_outward_enclosure_holds'], False)

    def test_argument_must_be_positive(self):
        wire_payload = payload('base')
        wire_payload['argument'] = rational(-1)
        facts = ip.log_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['doubling_equation_recomputed'], False)
        self.assertIs(facts['argument_positive'], False)
        self.assertIs(facts['log_full_outward_enclosure_holds'], False)

    def test_dyadic_shift_is_bounded(self):
        wire_payload = payload('base')
        wire_payload['dyadic'] = 100
        facts = ip.log_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['dyadic_shift_bounded'], False)
        self.assertIs(facts['log_full_outward_enclosure_holds'], False)

    def test_dyadic_must_be_an_exact_builtin_integer(self):
        for shift in (True, SpoofInt(0), 0.0, '0', Fraction(0)):
            with self.subTest(shift=shift):
                wire_payload = payload('base')
                wire_payload['dyadic'] = shift
                facts = ip.log_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertTrue(facts['errors'])
                self.assertIs(facts['log_full_outward_enclosure_holds'], False)

    def test_order_must_be_an_exact_positive_builtin_integer(self):
        for order in (0, -1, True, SpoofInt(2), 2.0, '2', Fraction(2)):
            with self.subTest(order=order):
                wire_payload = payload('base')
                wire_payload['order'] = order
                facts = ip.log_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['order_positive'], False)
                self.assertIs(facts['log_full_outward_enclosure_holds'], False)

    def test_strict_rational_wire_rejects_non_plain_values(self):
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
                wire_payload = payload('base')
                wire_payload['lo_y'] = value
                facts = ip.log_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])


class LogFullEnclosureCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_log_full_outward_enclosure_proof(self.certificate)
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

    def test_all_branch_certificates_are_accepted(self):
        for kind in ('up', 'down', 'one', 'two', 'small'):
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    certificate(payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)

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

    def test_non_plain_wire_values_are_rejected_before_digest(self):
        wire_payload = payload('base')
        wire_payload['hi_y']['numerator'] = SpoofInt(1)
        report = ip.check_certificate_by_trusted_base(
            certificate(wire_payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        broken = ip.Certificate(
            claim=ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(broken)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'log full outward enclosure inputs must be a dictionary',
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

    def test_stale_hash_and_foreign_claim_are_rejected(self):
        stale = replace(self.certificate, inputs_hash='stale-hash')
        self.assertFalse(
            ip.check_certificate_by_trusted_base(stale).is_valid
        )
        foreign_claim = replace(
            self.certificate,
            claim='kernel.log_full_outward_enclosure_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM)),
            ('checker_version', SpoofVerdict('other')),
            ('inputs_hash', SpoofVerdict('stale-hash')),
        )
        for field, value in cases:
            with self.subTest(field=field):
                broken = replace(self.certificate, **{field: value})
                report = ip.check_certificate_by_trusted_base(broken)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    f'certificate {field} must be a plain built-in string',
                    ' '.join(report.errors),
                )


if __name__ == '__main__':
    unittest.main()
