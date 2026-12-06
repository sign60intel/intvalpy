"""Tests for the C3-strict slice 2 sin/cos symmetry reduction."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'case_wire_parsed',
    'period_bounds_recomputed',
    'case_valid_recomputed',
    'case_equation_recomputed',
    'quality_recomputed',
    'output_range_recomputed',
    'sin_cos_symmetry_reduction_holds',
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
    'sin cos symmetry reduction checker inputs must use plain built-in wire values'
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


def payload(case=1):
    """Case payloads: identity (k=0, r=1/2), reflections (k=1/2, r=±2)."""
    base = {
        'argument': rational(1, 2),
        'reduced': rational(1, 2),
        'period': rational(*TWO_PI_LO),
        'case': 0,
    }
    if case == 1:
        base['argument'] = rational(2)
        base['reduced'] = rational(
            57079632679489661923, 50000000000000000000
        )
        base['case'] = 1
    elif case == 2:
        base['argument'] = rational(-2)
        base['reduced'] = rational(
            57079632679489661923, 50000000000000000000
        )
        base['case'] = 2
    return base


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.sin_cos_symmetry_reduction_spec_facts()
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
    facts = ip.sin_cos_symmetry_reduction_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM,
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


class SymmetryReductionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM,
            ip.sin_cos_symmetry_reduction_spec_facts,
            ip.sin_cos_symmetry_reduction_facts,
            ip.check_sin_cos_symmetry_reduction_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM
        self.assertEqual(claim, 'kernel.sin_cos_symmetry_reduction.v1')
        self.assertNotIn('verified', claim)
        specification = ip.sin_cos_symmetry_reduction_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'sin_cos_symmetry_reduction'
        )
        self.assertEqual(
            specification['conclusion'], 'sin_cos_symmetry_reduction'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM],
            ip.check_sin_cos_symmetry_reduction_proof,
        )
        self.assertIn(
            ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM, ip.trusted_base_claims()
        )


class SymmetryReductionFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        for case in (0, 1, 2):
            with self.subTest(case=case):
                facts = ip.sin_cos_symmetry_reduction_facts(
                    contract_inputs(payload(case))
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
                wire_payload = payload(1)
                wire_payload['period'] = period
                facts = ip.sin_cos_symmetry_reduction_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['period_bounds_recomputed'], False)
                self.assertIs(
                    facts['sin_cos_symmetry_reduction_holds'], False
                )

    def test_case_must_stay_in_range(self):
        wire_payload = payload(1)
        wire_payload['case'] = 3
        facts = ip.sin_cos_symmetry_reduction_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['case_valid_recomputed'], False)
        self.assertIs(facts['sin_cos_symmetry_reduction_holds'], False)

    def test_case_equation_is_recomputed_not_trusted(self):
        wire_payload = payload(1)
        wire_payload['reduced'] = rational(1)
        facts = ip.sin_cos_symmetry_reduction_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['case_equation_recomputed'], False)
        self.assertIs(facts['sin_cos_symmetry_reduction_holds'], False)

    def test_quality_is_enforced_per_case(self):
        wire_payload = payload(0)
        wire_payload['argument'] = rational(2)
        wire_payload['reduced'] = rational(2)
        facts = ip.sin_cos_symmetry_reduction_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['quality_recomputed'], False)
        self.assertIs(facts['output_range_recomputed'], False)
        self.assertIs(facts['sin_cos_symmetry_reduction_holds'], False)

    def test_output_range_is_checked_independently(self):
        wire_payload = payload(1)
        wire_payload['reduced'] = rational(3)
        facts = ip.sin_cos_symmetry_reduction_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['case_equation_recomputed'], False)
        self.assertIs(facts['output_range_recomputed'], False)
        self.assertIs(facts['sin_cos_symmetry_reduction_holds'], False)

    def test_case_must_be_an_exact_nonnegative_builtin_integer(self):
        for case in (-1, True, SpoofInt(1), 1.0, '1', Fraction(1), None):
            with self.subTest(case=case):
                wire_payload = payload(1)
                wire_payload['case'] = case
                facts = ip.sin_cos_symmetry_reduction_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['case_wire_parsed'], False)
                self.assertIs(
                    facts['sin_cos_symmetry_reduction_holds'], False
                )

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
                wire_payload = payload(1)
                wire_payload['period'] = value
                facts = ip.sin_cos_symmetry_reduction_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])


class SymmetryReductionCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_sin_cos_symmetry_reduction_proof(self.certificate)
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

    def test_all_case_certificates_are_accepted(self):
        for case in (0, 1, 2):
            with self.subTest(case=case):
                report = ip.check_certificate_by_trusted_base(
                    certificate(payload(case))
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
        wire_payload = payload(1)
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
            claim=ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(broken)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sin cos symmetry reduction inputs must be a dictionary',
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
            claim='kernel.sin_cos_symmetry_reduction_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM)),
            ('checker_version', SpoofVerdict('other')),
            ('inputs_hash', SpoofVerdict('stale-hash')),
        )
        for field, value in cases:
            with self.subTest(field=value):
                broken = replace(self.certificate, **{field: value})
                report = ip.check_certificate_by_trusted_base(broken)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    f'certificate {field} must be a plain built-in string',
                    ' '.join(report.errors),
                )


if __name__ == '__main__':
    unittest.main()
