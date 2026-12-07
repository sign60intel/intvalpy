"""Tests for the C3-strict slice 6 tight full sin/cos outward enclosure."""

from dataclasses import replace
from fractions import Fraction
from math import factorial
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'order_positive',
    'format_unit_positive',
    'format_steps_positive',
    'period_lower_recomputed',
    'period_upper_recomputed',
    'reduced_equation_recomputed',
    'reduced_quality_recomputed',
    'case_valid_recomputed',
    'case_equation_recomputed',
    'symmetry_quality_recomputed',
    'ring_bound_within_ring',
    'symmetry_range_within_bound',
    'sin1_lower_recomputed',
    'sin1_upper_recomputed',
    'cos1_lower_recomputed',
    'cos1_upper_recomputed',
    'sin_lower_recomputed',
    'sin_upper_recomputed',
    'cos_lower_recomputed',
    'cos_upper_recomputed',
    'sin_lo_in_range',
    'sin_hi_in_range',
    'cos_lo_in_range',
    'cos_hi_in_range',
    'sin_cos_tight_full_outward_enclosure_q_holds',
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
    'sin cos tight full outward enclosure q checker inputs must use plain built-in wire values'
)
TWO_PI_LO = Fraction(628318530717958647692, 10 ** 20)
TWO_PI_HI = Fraction(628318530717958647694, 10 ** 20)
PI_HALF_LO = Fraction(157079632679489661923, 10 ** 20)
UNIT = Fraction(1, 10 ** 6)
STEPS = 10 ** 7
SIN1_LO = Fraction(5, 6)
SIN1_HI = Fraction(7, 6)
COS1_LO = Fraction(1, 2)
COS1_HI = Fraction(3, 2)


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


def series_bracket(primary, order, case):
    """Recompute the series bracket inside the unit ball independently."""
    magnitude = abs(primary)
    sin_partial = sum(
        (-1) ** index * magnitude ** (2 * index + 1)
        / factorial(2 * index + 1)
        for index in range(order)
    )
    sin_remainder = magnitude ** (2 * order + 1) / factorial(2 * order + 1)
    cos_partial = sum(
        (-1) ** index * magnitude ** (2 * index)
        / factorial(2 * index)
        for index in range(order)
    )
    cos_remainder = magnitude ** (2 * order) / factorial(2 * order)
    positive = primary >= 0
    if case == 2:
        if positive:
            sin_lo, sin_hi = -(sin_partial + sin_remainder), -(sin_partial - sin_remainder)
        else:
            sin_lo, sin_hi = sin_partial - sin_remainder, sin_partial + sin_remainder
    else:
        if positive:
            sin_lo, sin_hi = sin_partial - sin_remainder, sin_partial + sin_remainder
        else:
            sin_lo, sin_hi = -(sin_partial + sin_remainder), -(sin_partial - sin_remainder)
    if case == 0:
        cos_lo, cos_hi = cos_partial - cos_remainder, cos_partial + cos_remainder
    else:
        cos_lo, cos_hi = -(cos_partial + cos_remainder), -(cos_partial - cos_remainder)
    return sin_lo, sin_hi, cos_lo, cos_hi


def ring_bracket(primary, case):
    """Recompute the monotone ring bracket outside the unit ball independently."""
    if case == 2:
        sin_lo, sin_hi = Fraction(-1), -SIN1_LO
    elif primary >= 0:
        sin_lo, sin_hi = SIN1_LO, Fraction(1)
    else:
        sin_lo, sin_hi = Fraction(-1), -SIN1_LO
    if case == 0:
        cos_lo, cos_hi = Fraction(0), COS1_HI
    else:
        cos_lo, cos_hi = -COS1_HI, Fraction(0)
    return sin_lo, sin_hi, cos_lo, cos_hi


def payload(kind='case0_pos'):
    """Tight full-enclosure payloads across the in-ball and ring branches."""
    period = TWO_PI_LO
    order = 1
    multiple = 0
    if kind == 'case0_pos':
        reduced, case = Fraction(1, 2), 0
    elif kind == 'case0_neg':
        reduced, case = Fraction(-1, 2), 0
    elif kind == 'case0_outer':
        reduced, case = Fraction(3, 2), 0
    elif kind == 'case0_neg_outer':
        reduced, case = Fraction(-3, 2), 0
    elif kind == 'case1_outer':
        reduced, case = Fraction(9, 5), 1
    elif kind == 'case2_outer':
        reduced, case = Fraction(-9, 5), 2
    elif kind == 'case0_n1':
        multiple, reduced, case = 1, Fraction(1, 2), 0
    else:
        raise ValueError(kind)
    if case == 0:
        primary = reduced
    elif case == 1:
        primary = period / 2 - reduced
    else:
        primary = period / 2 + reduced
    argument = reduced + multiple * period
    error = (
        (TWO_PI_HI - TWO_PI_LO) / 2
        + abs(multiple) * (TWO_PI_HI - TWO_PI_LO)
    )
    if abs(primary) <= 1:
        sin_lo, sin_hi, cos_lo, cos_hi = series_bracket(
            primary, order, case
        )
    else:
        sin_lo, sin_hi, cos_lo, cos_hi = ring_bracket(primary, case)
    return {
        'argument': wire(argument),
        'period': wire(period),
        'bound': wire(PI_HALF_LO),
        'reduced': wire(reduced),
        'primary': wire(primary),
        'period_multiple': multiple,
        'case': case,
        'order': order,
        'format_unit': wire(UNIT),
        'format_steps': STEPS,
        'sin1_lo': wire(SIN1_LO),
        'sin1_hi': wire(SIN1_HI),
        'cos1_lo': wire(COS1_LO),
        'cos1_hi': wire(COS1_HI),
        'sin_lo': wire(sin_lo - error),
        'sin_hi': wire(sin_hi + error),
        'cos_lo': wire(cos_lo - error),
        'cos_hi': wire(cos_hi + error),
    }


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.sin_cos_tight_full_outward_enclosure_q_spec_facts()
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
    facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM,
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


class TightFullQExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM,
            ip.sin_cos_tight_full_outward_enclosure_q_spec_facts,
            ip.sin_cos_tight_full_outward_enclosure_q_facts,
            ip.check_sin_cos_tight_full_outward_enclosure_q_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM
        self.assertEqual(
            claim, 'kernel.sin_cos_tight_full_outward_enclosure_q.v1'
        )
        self.assertNotIn('verified', claim)
        specification = ip.sin_cos_tight_full_outward_enclosure_q_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'sin_cos_tight_full_outward_enclosure_q',
        )
        self.assertEqual(
            specification['conclusion'],
            'sin_cos_tight_full_outward_enclosure_q',
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM],
            ip.check_sin_cos_tight_full_outward_enclosure_q_proof,
        )
        self.assertIn(
            ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM,
            ip.trusted_base_claims(),
        )


class TightFullQFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        for kind in (
            'case0_pos',
            'case0_neg',
            'case0_outer',
            'case0_neg_outer',
            'case1_outer',
            'case2_outer',
            'case0_n1',
        ):
            with self.subTest(kind=kind):
                facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
                    contract_inputs(payload(kind))
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_endpoints_are_recomputed_not_trusted(self):
        bad_lower = payload('case0_outer')
        bad_lower['sin_lo'] = rational(1)
        facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
            contract_inputs(bad_lower)
        )
        self.assertIs(facts['sin_lower_recomputed'], False)
        self.assertIs(
            facts['sin_cos_tight_full_outward_enclosure_q_holds'], False
        )
        bad_upper = payload('case0_outer')
        bad_upper['cos_hi'] = rational(1)
        facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
            contract_inputs(bad_upper)
        )
        self.assertIs(facts['cos_upper_recomputed'], False)
        self.assertIs(
            facts['sin_cos_tight_full_outward_enclosure_q_holds'], False
        )

    def test_endpoint_one_witnesses_are_recomputed_not_trusted(self):
        bad = payload('case0_outer')
        bad['sin1_lo'] = rational(1)
        facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
            contract_inputs(bad)
        )
        self.assertIs(facts['sin1_lower_recomputed'], False)
        self.assertIs(
            facts['sin_cos_tight_full_outward_enclosure_q_holds'], False
        )

    def test_ring_branch_accepts_a_lower_endpoint_above_the_coarse_frame(self):
        # The tight sine lower bound is sin1_lo = 5/6, not the coarse -1, so
        # sin_lo = 0 is accepted here (the coarse frame would reject it).
        tight = payload('case0_outer')
        tight['sin_lo'] = rational(0)
        facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
            contract_inputs(tight)
        )
        self.assertIs(facts['sin_lower_recomputed'], True)
        self.assertIs(
            facts['sin_cos_tight_full_outward_enclosure_q_holds'], True
        )

    def test_period_must_stay_inside_the_slice12_range(self):
        below = payload('case0_pos')
        below['period'] = rational(*TWO_PI_LO.as_integer_ratio())
        below['period']['numerator'] -= 1
        facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
            contract_inputs(below)
        )
        self.assertIs(facts['period_lower_recomputed'], False)
        self.assertIs(
            facts['sin_cos_tight_full_outward_enclosure_q_holds'], False
        )
        above = payload('case0_pos')
        above['period'] = rational(*TWO_PI_HI.as_integer_ratio())
        above['period']['numerator'] += 1
        facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
            contract_inputs(above)
        )
        self.assertIs(facts['period_upper_recomputed'], False)
        self.assertIs(
            facts['sin_cos_tight_full_outward_enclosure_q_holds'], False
        )

    def test_ring_bound_must_not_exceed_two_pi_lo_over_four(self):
        wire_payload = payload('case0_outer')
        wire_payload['bound'] = rational(2)
        facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['ring_bound_within_ring'], False)
        self.assertIs(
            facts['sin_cos_tight_full_outward_enclosure_q_holds'], False
        )

    def test_symmetry_range_must_fit_inside_the_bound(self):
        wire_payload = payload('case0_outer')
        wire_payload['bound'] = rational(1)
        facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['symmetry_range_within_bound'], False)
        self.assertIs(
            facts['sin_cos_tight_full_outward_enclosure_q_holds'], False
        )

    def test_order_must_be_an_exact_positive_builtin_integer(self):
        for order in (0, -1, True, SpoofInt(1), 1.0, '1', Fraction(1)):
            with self.subTest(order=order):
                wire_payload = payload('case0_pos')
                wire_payload['order'] = order
                facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['order_positive'], False)
                self.assertIs(
                    facts['sin_cos_tight_full_outward_enclosure_q_holds'],
                    False,
                )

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
                wire_payload = payload('case0_pos')
                wire_payload['sin_lo'] = value
                facts = ip.sin_cos_tight_full_outward_enclosure_q_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])


class TightFullQCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_sin_cos_tight_full_outward_enclosure_q_proof(
            self.certificate
        )
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

    def test_all_branch_certificates_are_accepted(self):
        for kind in (
            'case0_neg',
            'case0_outer',
            'case0_neg_outer',
            'case1_outer',
            'case2_outer',
            'case0_n1',
        ):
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
        wire_payload = payload('case0_pos')
        wire_payload['cos1_hi']['numerator'] = SpoofInt(3)
        report = ip.check_certificate_by_trusted_base(
            certificate(wire_payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        broken = ip.Certificate(
            claim=ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(broken)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sin cos tight full outward enclosure q inputs must be a dictionary',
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
            claim='kernel.sin_cos_tight_full_outward_enclosure_q_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            (
                'claim',
                SpoofVerdict(ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM),
            ),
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
