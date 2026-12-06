"""Tests for the C3-strict slice 1 sin/cos period reduction."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'integer_wire_parsed',
    'period_bounds_recomputed',
    'reduced_argument_recomputed',
    'reduction_quality_recomputed',
    'sin_cos_period_reduction_holds',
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
    'sin cos period reduction checker inputs must use plain built-in wire values'
)
TWO_PI_LO = (628318530717958647692, 10 ** 20)
TWO_PI_HI = (628318530717958647694, 10 ** 20)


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
    """Strip one period from argument 7: r = 7 - twoPiLo."""
    return {
        'argument': rational(7),
        'period': rational(*TWO_PI_LO),
        'count': 1,
        'reduced': rational(17920367320510338077, 25000000000000000000),
    }


def negative_payload():
    """Strip minus one period from argument -7."""
    return {
        'argument': rational(-7),
        'period': rational(*TWO_PI_LO),
        'count': -1,
        'reduced': rational(-17920367320510338077, 25000000000000000000),
    }


def zero_payload():
    """Zero argument needs zero periods."""
    return {
        'argument': rational(0),
        'period': rational(*TWO_PI_HI),
        'count': 0,
        'reduced': rational(0),
    }


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.sin_cos_period_reduction_spec_facts()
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
    facts = ip.sin_cos_period_reduction_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SIN_COS_PERIOD_REDUCTION_CLAIM,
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


class PeriodReductionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SIN_COS_PERIOD_REDUCTION_CLAIM,
            ip.sin_cos_period_reduction_spec_facts,
            ip.sin_cos_period_reduction_facts,
            ip.check_sin_cos_period_reduction_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SIN_COS_PERIOD_REDUCTION_CLAIM
        self.assertEqual(claim, 'kernel.sin_cos_period_reduction.v1')
        self.assertNotIn('verified', claim)
        specification = ip.sin_cos_period_reduction_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'sin_cos_period_reduction'
        )
        self.assertEqual(
            specification['conclusion'], 'sin_cos_period_reduction'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SIN_COS_PERIOD_REDUCTION_CLAIM],
            ip.check_sin_cos_period_reduction_proof,
        )
        self.assertIn(
            ip.SIN_COS_PERIOD_REDUCTION_CLAIM, ip.trusted_base_claims()
        )


class PeriodReductionFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        for wire_payload in (payload(), negative_payload(), zero_payload()):
            with self.subTest(wire_payload=wire_payload):
                facts = ip.sin_cos_period_reduction_facts(
                    contract_inputs(wire_payload)
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_period_must_stay_inside_the_d20_bounds(self):
        for period in (
            rational(6),
            rational(7),
            rational(628318530717958647691, 10 ** 20),
            rational(628318530717958647695, 10 ** 20),
        ):
            with self.subTest(period=period):
                wire_payload = payload()
                wire_payload['period'] = period
                wire_payload['reduced'] = rational(1)
                facts = ip.sin_cos_period_reduction_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['period_bounds_recomputed'], False)
                self.assertIs(
                    facts['sin_cos_period_reduction_holds'], False
                )

    def test_reduced_argument_is_recomputed_not_trusted(self):
        wire_payload = payload()
        wire_payload['reduced'] = rational(1)
        facts = ip.sin_cos_period_reduction_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['reduced_argument_recomputed'], False)
        self.assertIs(facts['sin_cos_period_reduction_holds'], False)

    def test_reduction_quality_is_enforced(self):
        wire_payload = payload()
        wire_payload['count'] = 0
        wire_payload['reduced'] = rational(7)
        facts = ip.sin_cos_period_reduction_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['reduced_argument_recomputed'], True)
        self.assertIs(facts['reduction_quality_recomputed'], False)
        self.assertIs(facts['sin_cos_period_reduction_holds'], False)

    def test_count_must_be_an_exact_builtin_integer(self):
        for count in (True, SpoofInt(1), 1.0, '1', Fraction(1), None):
            with self.subTest(count=count):
                wire_payload = payload()
                wire_payload['count'] = count
                facts = ip.sin_cos_period_reduction_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['integer_wire_parsed'], False)
                self.assertIs(
                    facts['sin_cos_period_reduction_holds'], False
                )

    def test_negative_counts_are_accepted(self):
        facts = ip.sin_cos_period_reduction_facts(
            contract_inputs(negative_payload())
        )
        self.assertEqual(facts['errors'], ())
        self.assertIs(facts['integer_wire_parsed'], True)
        self.assertIs(facts['sin_cos_period_reduction_holds'], True)

    def test_strict_rational_wire_rejects_non_plain_values(self):
        cases = (
            rational(True),
            rational(SpoofInt(628318530717958647692)),
            rational(6.283185307179586),
            {'numerator': 1, 'denominator': 1, 'extra': 0},
            {'numerator': 1},
            SpoofDict(rational(1)),
            Fraction(1, 1),
            '1',
        )
        for value in cases:
            with self.subTest(value=value):
                wire_payload = payload()
                wire_payload['period'] = value
                facts = ip.sin_cos_period_reduction_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])


class PeriodReductionCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_sin_cos_period_reduction_proof(self.certificate)
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

    def test_negative_and_zero_certificates_are_accepted(self):
        for wire_payload in (negative_payload(), zero_payload()):
            with self.subTest(wire_payload=wire_payload):
                report = ip.check_certificate_by_trusted_base(
                    certificate(wire_payload)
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
        wire_payload = payload()
        wire_payload['period']['numerator'] = SpoofInt(
            628318530717958647692
        )
        report = ip.check_certificate_by_trusted_base(
            certificate(wire_payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        broken = ip.Certificate(
            claim=ip.SIN_COS_PERIOD_REDUCTION_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(broken)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sin cos period reduction inputs must be a dictionary',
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
            claim='kernel.sin_cos_period_reduction_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.SIN_COS_PERIOD_REDUCTION_CLAIM)),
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
