"""Tests for the C3-strict slice 14 exp tight full-range outward enclosure."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'format_unit_positive',
    'format_steps_positive',
    'doubling_shift_bounded',
    'doubling_equation_recomputed',
    'reduced_in_unit_ball',
    'lower_branch_recomputed',
    'upper_branch_recomputed',
    'lower_power_matches',
    'upper_power_matches',
    'lower_power_nonnegative',
    'lower_in_range',
    'upper_in_range',
    'exp_tight_full_outward_enclosure_holds',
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
    'exp tight full outward enclosure checker inputs must use plain built-in wire values'
)
UNIT = Fraction(1)
STEPS = 10 ** 6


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


def branch(reduced):
    """Recompute the fixed rational branch bracket independently."""
    if reduced <= Fraction(-1, 2):
        return Fraction(1, 3), Fraction(2, 3)
    if reduced <= 0:
        return Fraction(1, 2), Fraction(1)
    if reduced <= Fraction(1, 2):
        return Fraction(1), Fraction(2)
    return Fraction(3, 2), Fraction(3)


def payload(reduced=Fraction(1, 4), shift=0):
    """Return a tight full-range payload for a reduced argument and shift."""
    reduced = Fraction(reduced)
    argument = reduced * (2 ** shift)
    low, high = branch(reduced)
    power = 2 ** shift
    return {
        'argument': wire(argument),
        'reduced': wire(reduced),
        'doubling': shift,
        'lower_power': wire(low ** power),
        'upper_power': wire(high ** power),
        'format_unit': wire(UNIT),
        'format_steps': STEPS,
    }


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.exp_tight_full_outward_enclosure_spec_facts()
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
    facts = ip.exp_tight_full_outward_enclosure_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.EXP_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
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


class ExpTightFullEnclosureExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.EXP_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.exp_tight_full_outward_enclosure_spec_facts,
            ip.exp_tight_full_outward_enclosure_facts,
            ip.check_exp_tight_full_outward_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.EXP_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM
        self.assertEqual(
            claim, 'kernel.exp_tight_full_outward_enclosure.v1'
        )
        self.assertNotIn('verified', claim)
        specification = ip.exp_tight_full_outward_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'exp_tight_full_outward_enclosure',
        )
        self.assertEqual(
            specification['conclusion'],
            'exp_tight_full_outward_enclosure',
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.EXP_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM],
            ip.check_exp_tight_full_outward_enclosure_proof,
        )
        self.assertIn(
            ip.EXP_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.trusted_base_claims(),
        )


class ExpTightFullEnclosureFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        cases = (
            (-1, 0), (-3 / 4, 1), (-1 / 2, 2), (-1 / 4, 0),
            (0, 3), (1 / 4, 1), (1 / 2, 0), (3 / 4, 2), (1, 3),
        )
        for reduced, shift in cases:
            with self.subTest(reduced=reduced, shift=shift):
                facts = ip.exp_tight_full_outward_enclosure_facts(
                    contract_inputs(payload(reduced, shift))
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_branch_selection_follows_the_fixed_split(self):
        for reduced, low, high in (
            (Fraction(-1), Fraction(1, 3), Fraction(2, 3)),
            (Fraction(-1, 2), Fraction(1, 3), Fraction(2, 3)),
            (Fraction(-1, 4), Fraction(1, 2), Fraction(1)),
            (Fraction(0), Fraction(1, 2), Fraction(1)),
            (Fraction(1, 4), Fraction(1), Fraction(2)),
            (Fraction(1, 2), Fraction(1), Fraction(2)),
            (Fraction(3, 4), Fraction(3, 2), Fraction(3)),
            (Fraction(1), Fraction(3, 2), Fraction(3)),
        ):
            with self.subTest(reduced=reduced):
                wire_payload = payload(reduced, 0)
                facts = ip.exp_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertEqual(
                    facts['lower_power_matches'], True
                )
                self.assertEqual(
                    wire_payload['lower_power'], wire(low)
                )
                self.assertEqual(
                    wire_payload['upper_power'], wire(high)
                )

    def test_split_and_endpoints_are_recomputed_not_trusted(self):
        bad_split = payload(Fraction(1, 4), 2)
        bad_split['argument'] = rational(2)
        facts = ip.exp_tight_full_outward_enclosure_facts(
            contract_inputs(bad_split)
        )
        self.assertIs(facts['doubling_equation_recomputed'], False)
        self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)
        bad_lower = payload(Fraction(1, 4), 0)
        bad_lower['lower_power'] = rational(2)
        facts = ip.exp_tight_full_outward_enclosure_facts(
            contract_inputs(bad_lower)
        )
        self.assertIs(facts['lower_power_matches'], False)
        self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)
        bad_upper = payload(Fraction(1, 4), 1)
        bad_upper['upper_power'] = rational(1)
        facts = ip.exp_tight_full_outward_enclosure_facts(
            contract_inputs(bad_upper)
        )
        self.assertIs(facts['upper_power_matches'], False)
        self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)

    def test_reduced_argument_must_be_in_the_unit_ball(self):
        wire_payload = payload(Fraction(1, 4), 0)
        wire_payload['reduced'] = rational(2)
        facts = ip.exp_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['reduced_in_unit_ball'], False)
        self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)

    def test_lower_power_must_be_nonnegative(self):
        wire_payload = payload(Fraction(1, 4), 0)
        wire_payload['lower_power'] = rational(-1)
        facts = ip.exp_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['lower_power_nonnegative'], False)
        self.assertIs(facts['lower_power_matches'], False)
        self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)

    def test_doubling_shift_is_bounded(self):
        wire_payload = payload(Fraction(1, 4), 0)
        wire_payload['doubling'] = 20
        facts = ip.exp_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['doubling_shift_bounded'], False)
        self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)

    def test_endpoints_must_be_in_the_format_range(self):
        wire_payload = payload(Fraction(1, 4), 0)
        wire_payload['upper_power'] = rational(2)
        wire_payload['format_steps'] = 1
        wire_payload['format_unit'] = wire(UNIT)
        facts = ip.exp_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['upper_in_range'], False)
        self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)

    def test_doubling_must_be_an_exact_nonnegative_builtin_integer(self):
        for shift in (True, SpoofInt(2), 2.0, '2', -1, Fraction(2)):
            with self.subTest(shift=shift):
                wire_payload = payload(Fraction(1, 4), 0)
                wire_payload['doubling'] = shift
                facts = ip.exp_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertTrue(facts['errors'])
                self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)

    def test_steps_must_be_an_exact_positive_builtin_integer(self):
        for steps in (0, -1, True, SpoofInt(3), 3.0, '3', Fraction(3)):
            with self.subTest(steps=steps):
                wire_payload = payload(Fraction(1, 4), 0)
                wire_payload['format_steps'] = steps
                facts = ip.exp_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertTrue(facts['errors'])
                self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)

    def test_strict_rational_wire_rejects_non_plain_values(self):
        cases = (
            rational(True),
            rational(SpoofInt(1)),
            rational(1.0),
            {'numerator': 1, 'denominator': 1, 'extra': 0},
            {'numerator': 1},
            SpoofDict(rational(1)),
        )
        for value in cases:
            with self.subTest(value=value):
                wire_payload = payload(Fraction(1, 4), 0)
                wire_payload['lower_power'] = value
                facts = ip.exp_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertTrue(facts['errors'])
                self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)

    def test_non_dictionary_inputs_are_rejected(self):
        facts = ip.exp_tight_full_outward_enclosure_facts('not-a-dict')
        self.assertTrue(facts['errors'])
        self.assertIs(facts['exp_tight_full_outward_enclosure_holds'], False)


class ExpTightFullEnclosureContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_valid_certificates_are_accepted(self):
        for reduced, shift in (
            (Fraction(-3, 4), 1),
            (Fraction(0), 0),
            (Fraction(1, 2), 2),
            (Fraction(1), 3),
        ):
            with self.subTest(reduced=reduced, shift=shift):
                report = ip.check_certificate_by_trusted_base(
                    certificate(payload(reduced, shift))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_exp_tight_full_outward_enclosure_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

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

    def test_declared_flags_cannot_change_classification(self):
        mutated = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__(
                    'exp_tight_full_outward_enclosure_holds', False
                ),
            ),
        )
        report = ip.check_certificate_by_trusted_base(mutated)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'exp_tight_full_outward_enclosure_holds must be true',
            ' '.join(report.errors),
        )

    def test_stale_inputs_hash_is_rejected(self):
        report = ip.check_certificate_by_trusted_base(
            replace(self.certificate, inputs_hash='stale-hash')
        )
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        report = ip.check_certificate_by_trusted_base(
            replace(
                self.certificate,
                claim='kernel.exp_tight_full_outward_enclosure_other.v1',
            )
        )
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_other_checker_version_is_rejected(self):
        report = ip.check_certificate_by_trusted_base(
            replace(
                self.certificate,
                checker_version=ip.CERTIFICATE_CHECKER_VERSION + '-other',
            )
        )
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_subclassed_envelope_is_rejected(self):
        report = ip.check_certificate_by_trusted_base(
            StatefulEnvelope(self.certificate)
        )
        self.assertFalse(report.is_valid)

    def test_subclassed_wire_values_are_rejected(self):
        inputs = dict(self.certificate.proof['inputs'])
        inputs['format_unit'] = SpoofDict(rational(1))
        mutated = ip.Certificate(
            claim=self.certificate.claim,
            proof={'inputs': inputs},
            checker_version=self.certificate.checker_version,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(mutated)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
