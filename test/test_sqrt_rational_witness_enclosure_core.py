"""Tests for the WP-4 rational square-root witness slice."""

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
    'sqrt_witness_recomputed',
    'sqrt_rational_witness_enclosure_holds',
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
    'sqrt rational witness checker inputs must use plain built-in wire values'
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


def witness_payload():
    """Return a valid payload: 1 <= sqrt(2) <= 2."""
    return {
        'argument': rational(2),
        'lo': rational(1),
        'hi': rational(2),
    }


def contract_inputs(payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(payload)
    specification = ip.sqrt_rational_witness_enclosure_spec_facts()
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


def witness_certificate(payload=None):
    """Recompute facts, hash the inputs and build a certificate."""
    inputs = contract_inputs(
        witness_payload() if payload is None else payload
    )
    facts = ip.sqrt_rational_witness_enclosure_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = dict(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class SqrtWitnessExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            ip.sqrt_rational_witness_enclosure_spec_facts,
            ip.sqrt_rational_witness_enclosure_facts,
            ip.check_sqrt_rational_witness_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM
        self.assertEqual(claim, 'kernel.sqrt_rational_witness_enclosure.v1')
        self.assertNotIn('verified', claim)
        specification = ip.sqrt_rational_witness_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'sqrt_rational_witness_enclosure'
        )
        self.assertEqual(
            specification['conclusion'], 'sqrt_rational_witness_enclosure'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM],
            ip.check_sqrt_rational_witness_enclosure_proof,
        )
        self.assertIn(
            ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            ip.trusted_base_claims(),
        )


class SqrtWitnessFacts(unittest.TestCase):
    def test_valid_witness_recomputes_every_fact(self):
        inputs = contract_inputs(witness_payload())
        facts = ip.sqrt_rational_witness_enclosure_facts(inputs)
        self.assertEqual(facts['errors'], ())
        for field in CHECKED_FACTS:
            self.assertIs(facts[field], True, field)

    def test_square_bracket_is_recomputed_not_trusted(self):
        bad_lower = contract_inputs(
            {
                'argument': rational(2),
                'lo': rational(3, 2),
                'hi': rational(2),
            }
        )
        facts = ip.sqrt_rational_witness_enclosure_facts(bad_lower)
        self.assertIs(facts['lower_square_bound'], False)
        self.assertIs(facts['sqrt_witness_recomputed'], False)
        bad_upper = contract_inputs(
            {
                'argument': rational(5),
                'lo': rational(1),
                'hi': rational(2),
            }
        )
        facts = ip.sqrt_rational_witness_enclosure_facts(bad_upper)
        self.assertIs(facts['upper_square_bound'], False)
        self.assertIs(
            facts['sqrt_rational_witness_enclosure_holds'], False
        )

    def test_endpoint_order_and_nonnegativity_are_derived(self):
        inputs = contract_inputs(
            {
                'argument': rational(2),
                'lo': rational(2),
                'hi': rational(1),
            }
        )
        facts = ip.sqrt_rational_witness_enclosure_facts(inputs)
        self.assertIs(facts['endpoint_order'], False)
        self.assertIs(facts['sqrt_witness_recomputed'], False)
        negative = contract_inputs(
            {
                'argument': rational(2),
                'lo': rational(-1),
                'hi': rational(2),
            }
        )
        facts = ip.sqrt_rational_witness_enclosure_facts(negative)
        self.assertIs(facts['endpoints_nonnegative'], False)

    def test_strict_rational_wire_rejects_non_plain_or_non_integer_values(self):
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
                payload = witness_payload()
                payload['lo'] = value
                inputs = contract_inputs(payload)
                facts = ip.sqrt_rational_witness_enclosure_facts(inputs)
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])

    def test_non_positive_denominator_is_rejected(self):
        for denominator in (0, -1):
            with self.subTest(denominator=denominator):
                payload = witness_payload()
                payload['argument'] = rational(2, denominator)
                inputs = contract_inputs(payload)
                facts = ip.sqrt_rational_witness_enclosure_facts(inputs)
                self.assertIs(facts['rational_wire_parsed'], False)


class SqrtWitnessCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_direct_and_trusted_base_checkers_agree_on_valid_proof(self):
        direct = ip.check_sqrt_rational_witness_enclosure_proof(
            self.certificate
        )
        routed = ip.check_certificate_by_trusted_base(self.certificate)
        for report in (direct, routed):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)
        self.assertEqual(direct.errors, ())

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

    def test_declared_flags_cannot_change_acceptance(self):
        accepted = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__('declared_conformant', True),
            ),
        )
        self.assertTrue(
            ip.check_certificate_by_trusted_base(accepted).is_valid
        )
        spoofed = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__(
                    'sqrt_witness_recomputed', False
                ),
            ),
        )
        report = ip.check_certificate_by_trusted_base(spoofed)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sqrt_witness_recomputed must be true',
            ' '.join(report.errors),
        )

    def test_unknown_plain_fields_are_ignored(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('score', 0.5),
                inputs.__setitem__('labels', ['a', 'b']),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds, report.errors)

    def test_non_plain_wire_values_are_rejected_before_digest(self):
        payload = witness_payload()
        payload['hi']['numerator'] = SpoofInt(2)
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_plain_mapping_is_rejected(self):
        inputs = contract_inputs(witness_payload())
        for field in CHECKED_FACTS:
            inputs[field] = True
        certificate = ip.Certificate(
            claim=ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            proof={'inputs': SpoofDict(inputs)},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        certificate = ip.Certificate(
            claim=ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
            proof={'inputs': 'not-a-dict'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest('not-a-dict'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'sqrt rational witness inputs must be a dictionary',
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

    def test_stale_hash_and_foreign_claim_or_version_are_rejected(self):
        stale = replace(self.certificate, inputs_hash='stale-hash')
        self.assertFalse(
            ip.check_certificate_by_trusted_base(stale).is_valid
        )
        foreign_claim = replace(
            self.certificate,
            claim='kernel.sqrt_rational_witness_enclosure_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(foreign_claim)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))
        foreign_version = replace(
            self.certificate, checker_version='other'
        )
        self.assertFalse(
            ip.check_certificate_by_trusted_base(foreign_version).is_valid
        )

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM)),
            ('checker_version', SpoofVerdict('other')),
            ('inputs_hash', SpoofVerdict('stale-hash')),
        )
        for field, value in cases:
            with self.subTest(field=field):
                certificate = replace(self.certificate, **{field: value})
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    f'certificate {field} must be a plain built-in string',
                    ' '.join(report.errors),
                )

    def test_non_plain_expected_hash_is_rejected(self):
        expected = SpoofVerdict(self.certificate.inputs_hash)
        routed = ip.check_certificate_by_trusted_base(
            self.certificate, expected
        )
        direct = ip.check_sqrt_rational_witness_enclosure_proof(
            self.certificate, expected
        )
        for report in (routed, direct):
            self.assertFalse(report.is_valid)
            self.assertIn(
                'expected_inputs_hash must be a plain built-in string',
                ' '.join(report.errors),
            )


if __name__ == '__main__':
    unittest.main()
