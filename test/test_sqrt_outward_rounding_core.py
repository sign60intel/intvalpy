"""Tests for the WP-4 sqrt directed (outward) rounding slice."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'argument_nonnegative',
    'endpoints_nonnegative',
    'endpoint_order',
    'lower_square_bound',
    'upper_square_bound',
    'format_unit_positive',
    'format_steps_positive',
    'lower_in_range',
    'upper_in_range',
    'rounddown_lower_recomputed',
    'roundup_upper_recomputed',
    'directed_lower_witness',
    'directed_upper_witness',
    'sqrt_outward_rounding_holds',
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
    'sqrt outward rounding checker inputs must use plain built-in wire values'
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
    """141/100 <= sqrt(2) <= 142/100 inside a 1/1000 format."""
    return {
        'argument': rational(2),
        'lo': rational(141, 100),
        'hi': rational(142, 100),
        'format_unit': rational(1, 1000),
        'format_steps': 2000,
    }


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.sqrt_outward_rounding_spec_facts()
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
    facts = ip.sqrt_outward_rounding_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SQRT_OUTWARD_ROUNDING_CLAIM,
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


class SqrtOutwardExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SQRT_OUTWARD_ROUNDING_CLAIM,
            ip.sqrt_outward_rounding_spec_facts,
            ip.sqrt_outward_rounding_facts,
            ip.check_sqrt_outward_rounding_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SQRT_OUTWARD_ROUNDING_CLAIM
        self.assertEqual(claim, 'kernel.sqrt_outward_rounding.v1')
        self.assertNotIn('verified', claim)
        specification = ip.sqrt_outward_rounding_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'sqrt_outward_rounding'
        )
        self.assertEqual(
            specification['conclusion'], 'sqrt_outward_rounding'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SQRT_OUTWARD_ROUNDING_CLAIM],
            ip.check_sqrt_outward_rounding_proof,
        )
        self.assertIn(
            ip.SQRT_OUTWARD_ROUNDING_CLAIM, ip.trusted_base_claims()
        )


class SqrtOutwardFacts(unittest.TestCase):
    def test_valid_payload_recomputes_every_fact(self):
        facts = ip.sqrt_outward_rounding_facts(contract_inputs(payload()))
        self.assertEqual(facts['errors'], ())
        for field in CHECKED_FACTS:
            self.assertIs(facts[field], True, field)

    def test_square_bracket_is_recomputed_not_trusted(self):
        bad_lower = payload()
        bad_lower['lo'] = rational(3, 2)
        facts = ip.sqrt_outward_rounding_facts(
            contract_inputs(bad_lower)
        )
        self.assertIs(facts['lower_square_bound'], False)
        self.assertIs(facts['sqrt_outward_rounding_holds'], False)
        bad_upper = payload()
        bad_upper['hi'] = rational(1)
        facts = ip.sqrt_outward_rounding_facts(
            contract_inputs(bad_upper)
        )
        self.assertIs(facts['upper_square_bound'], False)
        self.assertIs(facts['sqrt_outward_rounding_holds'], False)

    def test_argument_must_be_nonnegative(self):
        wire_payload = payload()
        wire_payload['argument'] = rational(-2)
        wire_payload['lo'] = rational(0)
        wire_payload['hi'] = rational(0)
        facts = ip.sqrt_outward_rounding_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['argument_nonnegative'], False)
        self.assertIs(facts['sqrt_outward_rounding_holds'], False)

    def test_endpoints_must_be_nonnegative_and_ordered(self):
        negative = payload()
        negative['lo'] = rational(-1)
        facts = ip.sqrt_outward_rounding_facts(
            contract_inputs(negative)
        )
        self.assertIs(facts['endpoints_nonnegative'], False)
        self.assertIs(facts['sqrt_outward_rounding_holds'], False)
        flipped = payload()
        flipped['lo'] = rational(142, 100)
        flipped['hi'] = rational(141, 100)
        facts = ip.sqrt_outward_rounding_facts(
            contract_inputs(flipped)
        )
        self.assertIs(facts['endpoint_order'], False)
        self.assertIs(facts['sqrt_outward_rounding_holds'], False)

    def test_format_unit_must_be_positive(self):
        for unit in (rational(0), rational(-1, 1000)):
            with self.subTest(unit=unit):
                wire_payload = payload()
                wire_payload['format_unit'] = unit
                facts = ip.sqrt_outward_rounding_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['format_unit_positive'], False)
                self.assertIs(facts['sqrt_outward_rounding_holds'], False)

    def test_format_steps_must_be_an_exact_positive_builtin_integer(self):
        for steps in (0, -1, True, SpoofInt(2000), 2000.0, '2000', Fraction(2000)):
            with self.subTest(steps=steps):
                wire_payload = payload()
                wire_payload['format_steps'] = steps
                facts = ip.sqrt_outward_rounding_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['format_steps_positive'], False)
                self.assertIs(facts['sqrt_outward_rounding_holds'], False)

    def test_endpoints_must_stay_inside_the_format_range(self):
        wire_payload = payload()
        wire_payload['format_steps'] = 1
        facts = ip.sqrt_outward_rounding_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['upper_in_range'], False)
        self.assertIs(facts['sqrt_outward_rounding_holds'], False)

    def test_directed_rounding_moves_the_endpoints(self):
        wire_payload = payload()
        wire_payload['format_unit'] = rational(1, 10)
        wire_payload['format_steps'] = 20
        facts = ip.sqrt_outward_rounding_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['lower_in_range'], True)
        self.assertIs(facts['upper_in_range'], True)
        self.assertIs(facts['directed_lower_witness'], True)
        self.assertIs(facts['directed_upper_witness'], True)
        self.assertIs(facts['sqrt_outward_rounding_holds'], True)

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
                facts = ip.sqrt_outward_rounding_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])


class SqrtOutwardCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_sqrt_outward_rounding_proof(self.certificate)
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

    def test_rounding_unit_changes_the_recomputed_proof(self):
        wire_payload = payload()
        wire_payload['format_unit'] = rational(1, 10)
        wire_payload['format_steps'] = 20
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
        wire_payload['hi']['numerator'] = SpoofInt(142)
        report = ip.check_certificate_by_trusted_base(
            certificate(wire_payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        broken = ip.Certificate(
            claim=ip.SQRT_OUTWARD_ROUNDING_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(broken)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sqrt outward rounding inputs must be a dictionary',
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
            claim='kernel.sqrt_outward_rounding_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.SQRT_OUTWARD_ROUNDING_CLAIM)),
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
