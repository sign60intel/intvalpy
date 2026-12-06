"""Tests for the C3-strict slice 3 sin/cos primary enclosure."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'order_positive',
    'input_range_recomputed',
    'sin_series_recomputed',
    'cos_series_recomputed',
    'sin_lower_recomputed',
    'sin_upper_recomputed',
    'cos_lower_recomputed',
    'cos_upper_recomputed',
    'sin_cos_primary_enclosure_holds',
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
    'sin cos primary enclosure checker inputs must use plain built-in wire values'
)
TWO_PI_LO = (628318530717958647692, 10 ** 20)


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


def payload(kind='in_pos'):
    """Primary enclosure payloads: in-ball (±1/2), coarse ring (±3/2)."""
    base = {
        'argument': rational(1, 2),
        'order': 3,
        'period': rational(*TWO_PI_LO),
        'sin_lo': rational(309287, 645120),
        'sin_hi': rational(309289, 645120),
        'cos_lo': rational(40439, 46080),
        'cos_hi': rational(40441, 46080),
    }
    if kind == 'in_neg':
        base['argument'] = rational(-1, 2)
        base['sin_lo'] = rational(-309289, 645120)
        base['sin_hi'] = rational(-309287, 645120)
    elif kind == 'zero':
        base['argument'] = rational(0)
        base['sin_lo'] = rational(0)
        base['sin_hi'] = rational(0)
        base['cos_lo'] = rational(1)
        base['cos_hi'] = rational(1)
    elif kind == 'out_pos':
        base['argument'] = rational(3, 2)
        base['sin_lo'] = rational(-1)
        base['sin_hi'] = rational(1)
        base['cos_lo'] = rational(-1)
        base['cos_hi'] = rational(1)
    elif kind == 'out_neg':
        base['argument'] = rational(-3, 2)
        base['sin_lo'] = rational(-1)
        base['sin_hi'] = rational(1)
        base['cos_lo'] = rational(-1)
        base['cos_hi'] = rational(1)
    return base


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.sin_cos_primary_enclosure_spec_facts()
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
    facts = ip.sin_cos_primary_enclosure_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM,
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


class PrimaryEnclosureExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM,
            ip.sin_cos_primary_enclosure_spec_facts,
            ip.sin_cos_primary_enclosure_facts,
            ip.check_sin_cos_primary_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM
        self.assertEqual(claim, 'kernel.sin_cos_primary_enclosure.v1')
        self.assertNotIn('verified', claim)
        specification = ip.sin_cos_primary_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'sin_cos_primary_enclosure'
        )
        self.assertEqual(
            specification['conclusion'], 'sin_cos_primary_enclosure'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM],
            ip.check_sin_cos_primary_enclosure_proof,
        )
        self.assertIn(
            ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM, ip.trusted_base_claims()
        )


class PrimaryEnclosureFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        for kind in ('in_pos', 'in_neg', 'zero', 'out_pos', 'out_neg'):
            with self.subTest(kind=kind):
                facts = ip.sin_cos_primary_enclosure_facts(
                    contract_inputs(payload(kind))
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_series_bracket_is_recomputed_not_trusted(self):
        bad_lower = payload('in_pos')
        bad_lower['sin_lo'] = rational(1)
        facts = ip.sin_cos_primary_enclosure_facts(
            contract_inputs(bad_lower)
        )
        self.assertIs(facts['sin_lower_recomputed'], False)
        self.assertIs(facts['sin_cos_primary_enclosure_holds'], False)
        bad_upper = payload('in_pos')
        bad_upper['cos_hi'] = rational(0)
        facts = ip.sin_cos_primary_enclosure_facts(
            contract_inputs(bad_upper)
        )
        self.assertIs(facts['cos_upper_recomputed'], False)
        self.assertIs(facts['sin_cos_primary_enclosure_holds'], False)

    def test_negative_branch_flips_the_sine_bracket(self):
        flipped = payload('in_neg')
        flipped['sin_lo'] = rational(-309287, 645120)
        flipped['sin_hi'] = rational(-309289, 645120)
        facts = ip.sin_cos_primary_enclosure_facts(
            contract_inputs(flipped)
        )
        self.assertIs(facts['sin_lower_recomputed'], False)
        self.assertIs(facts['sin_cos_primary_enclosure_holds'], False)

    def test_outer_ring_uses_the_coarse_frame(self):
        tight = payload('out_pos')
        tight['sin_lo'] = rational(0)
        facts = ip.sin_cos_primary_enclosure_facts(
            contract_inputs(tight)
        )
        self.assertIs(facts['sin_lower_recomputed'], False)
        self.assertIs(facts['sin_cos_primary_enclosure_holds'], False)

    def test_input_range_is_enforced(self):
        wire_payload = payload('in_pos')
        wire_payload['argument'] = rational(2)
        facts = ip.sin_cos_primary_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['input_range_recomputed'], False)
        self.assertIs(facts['sin_cos_primary_enclosure_holds'], False)

    def test_order_must_be_an_exact_positive_builtin_integer(self):
        for order in (0, -1, True, SpoofInt(3), 3.0, '3', Fraction(3)):
            with self.subTest(order=order):
                wire_payload = payload('in_pos')
                wire_payload['order'] = order
                facts = ip.sin_cos_primary_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['order_positive'], False)
                self.assertIs(facts['sin_cos_primary_enclosure_holds'], False)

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
                wire_payload = payload('in_pos')
                wire_payload['sin_lo'] = value
                facts = ip.sin_cos_primary_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])


class PrimaryEnclosureCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_sin_cos_primary_enclosure_proof(self.certificate)
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

    def test_all_branch_certificates_are_accepted(self):
        for kind in ('in_neg', 'zero', 'out_pos', 'out_neg'):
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
        wire_payload = payload('in_pos')
        wire_payload['cos_hi']['numerator'] = SpoofInt(40441)
        report = ip.check_certificate_by_trusted_base(
            certificate(wire_payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        broken = ip.Certificate(
            claim=ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(broken)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sin cos primary enclosure inputs must be a dictionary',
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
            claim='kernel.sin_cos_primary_enclosure_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM)),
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
