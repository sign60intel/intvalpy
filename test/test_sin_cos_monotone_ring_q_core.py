"""Tests for the C3-strict slice 12 q-independent monotone ring."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'order_positive',
    'bound_within_ring',
    'ring_range_recomputed',
    'sin1_series_recomputed',
    'cos1_series_recomputed',
    'sin1_lower_recomputed',
    'sin1_upper_recomputed',
    'cos1_lower_recomputed',
    'cos1_upper_recomputed',
    'sin_cos_monotone_ring_q_holds',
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
    'sin cos monotone ring q checker inputs must use plain built-in wire values'
)
TWO_PI_LO = (628318530717958647692, 10 ** 20)
PI_HALF_LO = (157079632679489661923, 10 ** 20)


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


def payload(kind='positive'):
    """Ring payloads with an explicit caller-supplied bound."""
    base = {
        'argument': rational(3, 2),
        'order': 1,
        'bound': rational(*PI_HALF_LO),
        'sin1_lo': rational(5, 6),
        'sin1_hi': rational(7, 6),
        'cos1_lo': rational(1, 2),
        'cos1_hi': rational(3, 2),
    }
    if kind == 'negative':
        base['argument'] = rational(-3, 2)
    elif kind == 'boundary':
        base['argument'] = rational(1)
    elif kind == 'upper':
        base['argument'] = rational(*PI_HALF_LO)
    elif kind == 'tight':
        base['argument'] = rational(6, 5)
        base['bound'] = rational(6, 5)
    return base


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.sin_cos_monotone_ring_q_spec_facts()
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
    facts = ip.sin_cos_monotone_ring_q_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SIN_COS_MONOTONE_RING_Q_CLAIM,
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


class MonotoneRingQExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SIN_COS_MONOTONE_RING_Q_CLAIM,
            ip.sin_cos_monotone_ring_q_spec_facts,
            ip.sin_cos_monotone_ring_q_facts,
            ip.check_sin_cos_monotone_ring_q_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SIN_COS_MONOTONE_RING_Q_CLAIM
        self.assertEqual(claim, 'kernel.sin_cos_monotone_ring_q.v1')
        self.assertNotIn('verified', claim)
        specification = ip.sin_cos_monotone_ring_q_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'sin_cos_monotone_ring_q_enclosure'
        )
        self.assertEqual(
            specification['conclusion'], 'sin_cos_monotone_ring_q_enclosure'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SIN_COS_MONOTONE_RING_Q_CLAIM],
            ip.check_sin_cos_monotone_ring_q_proof,
        )
        self.assertIn(
            ip.SIN_COS_MONOTONE_RING_Q_CLAIM, ip.trusted_base_claims()
        )


class MonotoneRingQFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        for kind in ('positive', 'negative', 'boundary', 'upper', 'tight'):
            with self.subTest(kind=kind):
                facts = ip.sin_cos_monotone_ring_q_facts(
                    contract_inputs(payload(kind))
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_bound_must_not_exceed_two_pi_lo_over_four(self):
        for value in (rational(2), rational(*TWO_PI_LO)):
            with self.subTest(value=value):
                wire_payload = payload('positive')
                wire_payload['bound'] = value
                facts = ip.sin_cos_monotone_ring_q_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['bound_within_ring'], False)
                self.assertIs(
                    facts['sin_cos_monotone_ring_q_holds'], False
                )

    def test_ring_range_is_checked_against_the_input_bound(self):
        wire_payload = payload('tight')
        wire_payload['argument'] = rational(3, 2)
        facts = ip.sin_cos_monotone_ring_q_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['ring_range_recomputed'], False)
        self.assertIs(facts['sin_cos_monotone_ring_q_holds'], False)

    def test_ring_range_excludes_the_unit_ball_and_the_coarse_ring(self):
        for kind, value in (
            ('inside', rational(1, 2)),
            ('above', rational(2)),
            ('negative_above', rational(-2)),
        ):
            with self.subTest(kind=kind):
                wire_payload = payload('positive')
                wire_payload['argument'] = value
                facts = ip.sin_cos_monotone_ring_q_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['ring_range_recomputed'], False)
                self.assertIs(
                    facts['sin_cos_monotone_ring_q_holds'], False
                )

    def test_endpoint_one_witnesses_are_recomputed_not_trusted(self):
        bad_lower = payload('positive')
        bad_lower['sin1_lo'] = rational(1)
        facts = ip.sin_cos_monotone_ring_q_facts(
            contract_inputs(bad_lower)
        )
        self.assertIs(facts['sin1_lower_recomputed'], False)
        self.assertIs(facts['sin_cos_monotone_ring_q_holds'], False)
        bad_upper = payload('positive')
        bad_upper['cos1_hi'] = rational(0)
        facts = ip.sin_cos_monotone_ring_q_facts(
            contract_inputs(bad_upper)
        )
        self.assertIs(facts['cos1_upper_recomputed'], False)
        self.assertIs(facts['sin_cos_monotone_ring_q_holds'], False)

    def test_order_must_be_an_exact_positive_builtin_integer(self):
        for order in (0, -1, True, SpoofInt(1), 1.0, '1', Fraction(1)):
            with self.subTest(order=order):
                wire_payload = payload('positive')
                wire_payload['order'] = order
                facts = ip.sin_cos_monotone_ring_q_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['order_positive'], False)
                self.assertIs(
                    facts['sin_cos_monotone_ring_q_holds'], False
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
                wire_payload = payload('positive')
                wire_payload['sin1_lo'] = value
                facts = ip.sin_cos_monotone_ring_q_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])


class MonotoneRingQCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_sin_cos_monotone_ring_q_proof(self.certificate)
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

    def test_all_branch_certificates_are_accepted(self):
        for kind in ('negative', 'boundary', 'upper', 'tight'):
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
        wire_payload = payload('positive')
        wire_payload['cos1_hi']['numerator'] = SpoofInt(3)
        report = ip.check_certificate_by_trusted_base(
            certificate(wire_payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        broken = ip.Certificate(
            claim=ip.SIN_COS_MONOTONE_RING_Q_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(broken)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sin cos monotone ring q inputs must be a dictionary',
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
            claim='kernel.sin_cos_monotone_ring_q_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.SIN_COS_MONOTONE_RING_Q_CLAIM)),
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
