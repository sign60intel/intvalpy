"""Tests for the WP-4 sin directed (outward) rounding slice."""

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
    'format_unit_positive',
    'format_steps_positive',
    'lower_in_range',
    'upper_in_range',
    'rounddown_lower_recomputed',
    'roundup_upper_recomputed',
    'directed_lower_witness',
    'directed_upper_witness',
    'sin_outward_rounding_holds',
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
    'sin outward rounding checker inputs must use plain built-in wire values'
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


def payload():
    """309287/645120 <= sin(1/2) <= 309289/645120 inside a 1/1000 format."""
    return {
        'argument': rational(1, 2),
        'order': 3,
        'lo': rational(309287, 645120),
        'hi': rational(309289, 645120),
        'format_unit': rational(1, 1000),
        'format_steps': 1000,
    }


def negative_payload():
    """The sign-flipped bracket for sin(-1/2) on the same format."""
    return {
        'argument': rational(-1, 2),
        'order': 3,
        'lo': rational(-309289, 645120),
        'hi': rational(-309287, 645120),
        'format_unit': rational(1, 1000),
        'format_steps': 1000,
    }


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.sin_outward_rounding_spec_facts()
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
    facts = ip.sin_outward_rounding_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SIN_OUTWARD_ROUNDING_CLAIM,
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


class SinOutwardExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SIN_OUTWARD_ROUNDING_CLAIM,
            ip.sin_outward_rounding_spec_facts,
            ip.sin_outward_rounding_facts,
            ip.check_sin_outward_rounding_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SIN_OUTWARD_ROUNDING_CLAIM
        self.assertEqual(claim, 'kernel.sin_outward_rounding.v1')
        self.assertNotIn('verified', claim)
        specification = ip.sin_outward_rounding_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'sin_outward_rounding'
        )
        self.assertEqual(
            specification['conclusion'], 'sin_outward_rounding'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SIN_OUTWARD_ROUNDING_CLAIM],
            ip.check_sin_outward_rounding_proof,
        )
        self.assertIn(
            ip.SIN_OUTWARD_ROUNDING_CLAIM, ip.trusted_base_claims()
        )


class SinOutwardFacts(unittest.TestCase):
    def test_valid_positive_payload_recomputes_every_fact(self):
        facts = ip.sin_outward_rounding_facts(contract_inputs(payload()))
        self.assertEqual(facts['errors'], ())
        for field in CHECKED_FACTS:
            self.assertIs(facts[field], True, field)

    def test_valid_negative_payload_recomputes_every_fact(self):
        facts = ip.sin_outward_rounding_facts(
            contract_inputs(negative_payload())
        )
        self.assertEqual(facts['errors'], ())
        for field in CHECKED_FACTS:
            self.assertIs(facts[field], True, field)

    def test_sign_branch_flips_the_bracket(self):
        flipped = negative_payload()
        flipped['lo'] = rational(-309287, 645120)
        flipped['hi'] = rational(-309289, 645120)
        facts = ip.sin_outward_rounding_facts(contract_inputs(flipped))
        self.assertIs(facts['lower_witness_recomputed'], False)
        self.assertIs(facts['sin_outward_rounding_holds'], False)

    def test_witness_bracket_is_recomputed_not_trusted(self):
        bad_lower = payload()
        bad_lower['lo'] = rational(1)
        facts = ip.sin_outward_rounding_facts(
            contract_inputs(bad_lower)
        )
        self.assertIs(facts['lower_witness_recomputed'], False)
        self.assertIs(facts['sin_outward_rounding_holds'], False)
        bad_upper = payload()
        bad_upper['hi'] = rational(0)
        facts = ip.sin_outward_rounding_facts(
            contract_inputs(bad_upper)
        )
        self.assertIs(facts['upper_witness_recomputed'], False)
        self.assertIs(facts['sin_outward_rounding_holds'], False)

    def test_argument_bracket_is_recomputed(self):
        for argument in (rational(3, 2), rational(-2)):
            with self.subTest(argument=argument):
                wire_payload = payload()
                wire_payload['argument'] = argument
                facts = ip.sin_outward_rounding_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['argument_in_unit_ball'], False)
                self.assertIs(facts['sin_outward_rounding_holds'], False)

    def test_format_unit_must_be_positive(self):
        for unit in (rational(0), rational(-1, 1000)):
            with self.subTest(unit=unit):
                wire_payload = payload()
                wire_payload['format_unit'] = unit
                facts = ip.sin_outward_rounding_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['format_unit_positive'], False)
                self.assertIs(facts['sin_outward_rounding_holds'], False)

    def test_format_steps_must_be_an_exact_positive_builtin_integer(self):
        for steps in (0, -1, True, SpoofInt(1000), 1000.0, '1000', Fraction(1000)):
            with self.subTest(steps=steps):
                wire_payload = payload()
                wire_payload['format_steps'] = steps
                facts = ip.sin_outward_rounding_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['format_steps_positive'], False)
                self.assertIs(facts['sin_outward_rounding_holds'], False)

    def test_order_must_be_an_exact_positive_builtin_integer(self):
        for order in (0, -1, True, SpoofInt(3), 3.0, '3', Fraction(3)):
            with self.subTest(order=order):
                wire_payload = payload()
                wire_payload['order'] = order
                facts = ip.sin_outward_rounding_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['order_positive'], False)
                self.assertIs(facts['sin_outward_rounding_holds'], False)

    def test_endpoints_must_stay_inside_the_format_range(self):
        wire_payload = payload()
        wire_payload['format_steps'] = 1
        facts = ip.sin_outward_rounding_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['upper_in_range'], False)
        self.assertIs(facts['sin_outward_rounding_holds'], False)

    def test_directed_rounding_moves_the_endpoints(self):
        wire_payload = payload()
        wire_payload['format_unit'] = rational(1, 10000)
        wire_payload['format_steps'] = 10000
        facts = ip.sin_outward_rounding_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['lower_in_range'], True)
        self.assertIs(facts['upper_in_range'], True)
        self.assertIs(facts['directed_lower_witness'], True)
        self.assertIs(facts['directed_upper_witness'], True)
        self.assertIs(facts['sin_outward_rounding_holds'], True)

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
                wire_payload = payload()
                wire_payload['format_unit'] = value
                facts = ip.sin_outward_rounding_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])


class SinOutwardCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_sin_outward_rounding_proof(self.certificate)
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

    def test_negative_argument_certificate_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(
            certificate(negative_payload())
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds, report.errors)

    def test_rounding_unit_changes_the_recomputed_proof(self):
        wire_payload = payload()
        wire_payload['format_unit'] = rational(1, 10000)
        wire_payload['format_steps'] = 10000
        moved = certificate(wire_payload)
        report = ip.check_certificate_by_trusted_base(moved)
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
        wire_payload = payload()
        wire_payload['hi']['numerator'] = SpoofInt(309289)
        report = ip.check_certificate_by_trusted_base(
            certificate(wire_payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        broken = ip.Certificate(
            claim=ip.SIN_OUTWARD_ROUNDING_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(broken)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sin outward rounding inputs must be a dictionary',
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
            claim='kernel.sin_outward_rounding_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.SIN_OUTWARD_ROUNDING_CLAIM)),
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
