"""Tests for the C3-strict slice 11 sqrt tight full outward enclosure."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'format_unit_positive',
    'format_steps_positive',
    'scaling_shift_bounded',
    'doubling_equation_recomputed',
    'argument_ge_one',
    'reduced_in_bracket',
    'reduced_nonnegative',
    'lower_combined_recomputed',
    'upper_combined_recomputed',
    'lower_in_range',
    'upper_in_range',
    'sqrt_tight_full_outward_enclosure_holds',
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
    'sqrt tight full outward enclosure checker inputs must use plain built-in wire values'
)
UNIT = Fraction(1, 10 ** 6)
STEPS = 10 ** 8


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


def payload(kind='mid'):
    """Sqrt tight full-range payloads across branches and shifts."""
    if kind == 'one':
        reduced, shift = Fraction(1), 0
    elif kind == 'low':
        reduced, shift = Fraction(2), 1
    elif kind == 'split':
        reduced, shift = Fraction(9, 4), 0
    elif kind == 'high':
        reduced, shift = Fraction(3), 2
    elif kind == 'mid':
        reduced, shift = Fraction(5, 2), 1
    elif kind == 'four':
        reduced, shift = Fraction(4), 3
    else:
        raise ValueError(kind)
    if reduced <= Fraction(9, 4):
        low, high = Fraction(1), Fraction(3, 2)
    else:
        low, high = Fraction(3, 2), Fraction(2)
    argument = reduced * (4 ** shift)
    scale = 2 ** shift
    return {
        'argument': wire(argument),
        'reduced': wire(reduced),
        'scaling': shift,
        'lo': wire(scale * low),
        'hi': wire(scale * high),
        'format_unit': wire(UNIT),
        'format_steps': STEPS,
    }


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.sqrt_tight_full_outward_enclosure_spec_facts()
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
    facts = ip.sqrt_tight_full_outward_enclosure_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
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
        inputs_hash=original.inputs_hash,
    )


class SqrtTightFullEnclosureExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.sqrt_tight_full_outward_enclosure_spec_facts,
            ip.sqrt_tight_full_outward_enclosure_facts,
            ip.check_sqrt_tight_full_outward_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM
        self.assertEqual(claim, 'kernel.sqrt_tight_full_outward_enclosure.v1')
        self.assertNotIn('verified', claim)
        specification = ip.sqrt_tight_full_outward_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'sqrt_tight_full_outward_enclosure'
        )
        self.assertEqual(
            specification['conclusion'], 'sqrt_tight_full_outward_enclosure'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM],
            ip.check_sqrt_tight_full_outward_enclosure_proof,
        )
        self.assertIn(
            ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM, ip.trusted_base_claims()
        )


class SqrtTightFullEnclosureFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        for kind in ('one', 'low', 'split', 'high', 'mid', 'four'):
            with self.subTest(kind=kind):
                facts = ip.sqrt_tight_full_outward_enclosure_facts(
                    contract_inputs(payload(kind))
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_split_and_combination_are_recomputed_not_trusted(self):
        bad_split = payload('mid')
        bad_split['argument'] = rational(9)
        facts = ip.sqrt_tight_full_outward_enclosure_facts(
            contract_inputs(bad_split)
        )
        self.assertIs(facts['doubling_equation_recomputed'], False)
        self.assertIs(facts['sqrt_tight_full_outward_enclosure_holds'], False)
        bad_combined = payload('mid')
        bad_combined['hi'] = rational(1)
        facts = ip.sqrt_tight_full_outward_enclosure_facts(
            contract_inputs(bad_combined)
        )
        self.assertIs(facts['upper_combined_recomputed'], False)
        self.assertIs(facts['sqrt_tight_full_outward_enclosure_holds'], False)
        bad_low = payload('high')
        bad_low['lo'] = rational(100)
        facts = ip.sqrt_tight_full_outward_enclosure_facts(
            contract_inputs(bad_low)
        )
        self.assertIs(facts['lower_combined_recomputed'], False)
        self.assertIs(facts['sqrt_tight_full_outward_enclosure_holds'], False)

    def test_reduced_argument_must_be_in_bracket(self):
        wire_payload = payload('mid')
        wire_payload['reduced'] = rational(5)
        facts = ip.sqrt_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['reduced_in_bracket'], False)
        self.assertIs(facts['sqrt_tight_full_outward_enclosure_holds'], False)

    def test_argument_must_be_at_least_one(self):
        wire_payload = payload('low')
        wire_payload['argument'] = rational(1, 2)
        facts = ip.sqrt_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['doubling_equation_recomputed'], False)
        self.assertIs(facts['argument_ge_one'], False)
        self.assertIs(facts['sqrt_tight_full_outward_enclosure_holds'], False)

    def test_scaling_shift_is_bounded(self):
        wire_payload = payload('mid')
        wire_payload['scaling'] = 100
        facts = ip.sqrt_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['scaling_shift_bounded'], False)
        self.assertIs(facts['sqrt_tight_full_outward_enclosure_holds'], False)

    def test_scaling_must_be_an_exact_nonnegative_builtin_integer(self):
        for shift in (True, SpoofInt(1), 1.0, '1', -1, Fraction(1)):
            with self.subTest(shift=shift):
                wire_payload = payload('mid')
                wire_payload['scaling'] = shift
                facts = ip.sqrt_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertTrue(facts['errors'])
                self.assertIs(
                    facts['sqrt_tight_full_outward_enclosure_holds'], False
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
                wire_payload = payload('mid')
                wire_payload['lo'] = value
                facts = ip.sqrt_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])


class SqrtTightFullEnclosureCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_sqrt_tight_full_outward_enclosure_proof(
            self.certificate
        )
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

    def test_all_branch_certificates_are_accepted(self):
        for kind in ('one', 'low', 'split', 'high', 'four'):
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
        wire_payload = payload('mid')
        wire_payload['hi']['numerator'] = SpoofInt(5)
        report = ip.check_certificate_by_trusted_base(
            certificate(wire_payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        broken = ip.Certificate(
            claim=ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(broken)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sqrt tight full outward enclosure inputs must be a dictionary',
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
            claim='kernel.sqrt_tight_full_outward_enclosure_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM)),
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
