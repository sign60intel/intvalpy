"""Tests for the C3-strict slice 15 log tight full-range outward enclosure."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'format_unit_positive',
    'format_steps_positive',
    'dyadic_shift_bounded',
    'doubling_equation_recomputed',
    'argument_positive',
    'reduced_in_bracket',
    'lower_branch_recomputed',
    'upper_branch_recomputed',
    'lower_combined_matches',
    'upper_combined_matches',
    'lower_in_range',
    'upper_in_range',
    'log_tight_full_outward_enclosure_holds',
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
    'log tight full outward enclosure checker inputs must use plain built-in wire values'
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
    if reduced <= Fraction(3, 2):
        return Fraction(0), Fraction(1, 2)
    return Fraction(3, 10), Fraction(7, 10)


def combined(reduced, shift):
    """Recompute the sign-selected combined endpoints independently."""
    low, high = branch(reduced)
    if shift >= 0:
        return low + shift * Fraction(693, 1000), high + shift * Fraction(7, 10)
    return low + shift * Fraction(7, 10), high + shift * Fraction(693, 1000)


def payload(reduced=Fraction(3, 2), shift=0):
    """Return a tight full-range payload for a reduced argument and shift."""
    reduced = Fraction(reduced)
    argument = reduced * (2 ** shift)
    lower, upper = combined(reduced, shift)
    return {
        'argument': wire(argument),
        'reduced': wire(reduced),
        'dyadic': shift,
        'lower_combined': wire(lower),
        'upper_combined': wire(upper),
        'format_unit': wire(UNIT),
        'format_steps': STEPS,
    }


def contract_inputs(wire_payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(wire_payload)
    specification = ip.log_tight_full_outward_enclosure_spec_facts()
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
    facts = ip.log_tight_full_outward_enclosure_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.LOG_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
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


class LogTightFullEnclosureExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.LOG_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.log_tight_full_outward_enclosure_spec_facts,
            ip.log_tight_full_outward_enclosure_facts,
            ip.check_log_tight_full_outward_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.LOG_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM
        self.assertEqual(
            claim, 'kernel.log_tight_full_outward_enclosure.v1'
        )
        self.assertNotIn('verified', claim)
        specification = ip.log_tight_full_outward_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'log_tight_full_outward_enclosure',
        )
        self.assertEqual(
            specification['conclusion'],
            'log_tight_full_outward_enclosure',
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.LOG_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM],
            ip.check_log_tight_full_outward_enclosure_proof,
        )
        self.assertIn(
            ip.LOG_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM,
            ip.trusted_base_claims(),
        )


class LogTightFullEnclosureFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        cases = (
            (Fraction(1), -2), (Fraction(5, 4), 0), (Fraction(3, 2), 1),
            (Fraction(7, 4), -1), (Fraction(2), 2),
        )
        for reduced, shift in cases:
            with self.subTest(reduced=reduced, shift=shift):
                facts = ip.log_tight_full_outward_enclosure_facts(
                    contract_inputs(payload(reduced, shift))
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_branch_selection_follows_the_fixed_split(self):
        for reduced, low, high in (
            (Fraction(1), Fraction(0), Fraction(1, 2)),
            (Fraction(3, 2), Fraction(0), Fraction(1, 2)),
            (Fraction(7, 4), Fraction(3, 10), Fraction(7, 10)),
            (Fraction(2), Fraction(3, 10), Fraction(7, 10)),
        ):
            with self.subTest(reduced=reduced):
                wire_payload = payload(reduced, 0)
                facts = ip.log_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertIs(facts['lower_combined_matches'], True)
                self.assertIs(facts['upper_combined_matches'], True)
                self.assertEqual(wire_payload['lower_combined'], wire(low))
                self.assertEqual(wire_payload['upper_combined'], wire(high))

    def test_split_and_endpoints_are_recomputed_not_trusted(self):
        bad_split = payload(Fraction(3, 2), 1)
        bad_split['argument'] = rational(2)
        facts = ip.log_tight_full_outward_enclosure_facts(
            contract_inputs(bad_split)
        )
        self.assertIs(facts['doubling_equation_recomputed'], False)
        self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)
        bad_lower = payload(Fraction(3, 2), 0)
        bad_lower['lower_combined'] = rational(1)
        facts = ip.log_tight_full_outward_enclosure_facts(
            contract_inputs(bad_lower)
        )
        self.assertIs(facts['lower_combined_matches'], False)
        self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)
        bad_upper = payload(Fraction(3, 2), 1)
        bad_upper['upper_combined'] = rational(1)
        facts = ip.log_tight_full_outward_enclosure_facts(
            contract_inputs(bad_upper)
        )
        self.assertIs(facts['upper_combined_matches'], False)
        self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)

    def test_reduced_argument_must_be_in_the_bracket(self):
        wire_payload = payload(Fraction(3, 2), 0)
        wire_payload['reduced'] = rational(3)
        facts = ip.log_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['reduced_in_bracket'], False)
        self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)

    def test_argument_must_be_positive(self):
        wire_payload = payload(Fraction(3, 2), 0)
        wire_payload['argument'] = rational(-1)
        facts = ip.log_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['argument_positive'], False)
        self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)

    def test_dyadic_shift_is_bounded(self):
        wire_payload = payload(Fraction(3, 2), 0)
        wire_payload['dyadic'] = 100
        facts = ip.log_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['dyadic_shift_bounded'], False)
        self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)

    def test_negative_shift_combination_is_recomputed(self):
        wire_payload = payload(Fraction(3, 2), -1)
        facts = ip.log_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertEqual(facts['errors'], ())
        self.assertIs(facts['lower_combined_matches'], True)
        self.assertIs(facts['upper_combined_matches'], True)
        self.assertIs(facts['log_tight_full_outward_enclosure_holds'], True)

    def test_endpoints_must_be_in_the_format_range(self):
        wire_payload = payload(Fraction(3, 2), 0)
        wire_payload['upper_combined'] = rational(2)
        wire_payload['format_steps'] = 1
        wire_payload['format_unit'] = wire(UNIT)
        facts = ip.log_tight_full_outward_enclosure_facts(
            contract_inputs(wire_payload)
        )
        self.assertIs(facts['upper_in_range'], False)
        self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)

    def test_dyadic_must_be_an_exact_builtin_integer(self):
        for shift in (True, SpoofInt(2), 2.0, '2', Fraction(2)):
            with self.subTest(shift=shift):
                wire_payload = payload(Fraction(3, 2), 0)
                wire_payload['dyadic'] = shift
                facts = ip.log_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertTrue(facts['errors'])
                self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)

    def test_steps_must_be_an_exact_positive_builtin_integer(self):
        for steps in (0, -1, True, SpoofInt(3), 3.0, '3', Fraction(3)):
            with self.subTest(steps=steps):
                wire_payload = payload(Fraction(3, 2), 0)
                wire_payload['format_steps'] = steps
                facts = ip.log_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertTrue(facts['errors'])
                self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)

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
                wire_payload = payload(Fraction(3, 2), 0)
                wire_payload['lower_combined'] = value
                facts = ip.log_tight_full_outward_enclosure_facts(
                    contract_inputs(wire_payload)
                )
                self.assertTrue(facts['errors'])
                self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)

    def test_non_dictionary_inputs_are_rejected(self):
        facts = ip.log_tight_full_outward_enclosure_facts('not-a-dict')
        self.assertTrue(facts['errors'])
        self.assertIs(facts['log_tight_full_outward_enclosure_holds'], False)


class LogTightFullEnclosureContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate()

    def test_valid_certificates_are_accepted(self):
        for reduced, shift in (
            (Fraction(1), -2), (Fraction(5, 4), 0), (Fraction(3, 2), 1),
            (Fraction(7, 4), -1), (Fraction(2), 2),
        ):
            with self.subTest(reduced=reduced, shift=shift):
                report = ip.check_certificate_by_trusted_base(
                    certificate(payload(reduced, shift))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_log_tight_full_outward_enclosure_proof(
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
                    'log_tight_full_outward_enclosure_holds', False
                ),
            ),
        )
        report = ip.check_certificate_by_trusted_base(mutated)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'log_tight_full_outward_enclosure_holds must be true',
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
                claim='kernel.log_tight_full_outward_enclosure_other.v1',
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
