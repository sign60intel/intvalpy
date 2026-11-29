"""Tests for the WP-5 extracted integer-mirror endpoint-order slice."""

from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'rational_wire_parsed',
    'positive_format_parameters',
    'endpoints_recomputed',
    'endpoints_ordered',
    'endpoint_order_witness_recomputed',
    'stage5_extracted_endpoint_order_holds',
)
EXCLUDED_CLAIMS = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'full_binary64_conformance',
    'compiled_fenv_conformance',
    'out_of_range_overflow_enclosure',
    'stage5_extracted_kernel_implementation',
    'extracted_c_binary_conformance',
)
WIRE_VALUE_ERROR = (
    'stage5 endpoint order checker inputs must use plain built-in wire values'
)


class SpoofInt(int):
    """Integer subclass with comparison operators that hide invalid values."""

    def __eq__(self, other):
        return True

    def __lt__(self, other):
        return False

    def __le__(self, other):
        return True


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
    """Mutable envelope whose string fields change after the first read."""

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


def endpoint_payload(
    unit_den=4, steps=10, numerator=5, denominator=3
):
    """Return a wire whose exact scaled value is 20/3, giving down=6, up=7."""
    scaled = Fraction(numerator, denominator) * unit_den
    down = max(-steps, min(steps, scaled.numerator // scaled.denominator))
    up = max(-steps, min(steps, -((-scaled.numerator) // scaled.denominator)))
    return {
        'unit_den': unit_den,
        'steps': steps,
        'numerator': numerator,
        'denominator': denominator,
        'down_scaled': down,
        'up_scaled': up,
    }


def saturated_payload():
    """Return a valid payload whose endpoints are both saturated."""
    return {
        'unit_den': 1,
        'steps': 3,
        'numerator': 1000,
        'denominator': 1,
        'down_scaled': 3,
        'up_scaled': 3,
    }


def contract_inputs(payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = dict(payload)
    specification = ip.stage5_extracted_endpoint_order_spec_facts()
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


def certificate_for(payload=None):
    """Recompute facts, hash the inputs and build a certificate."""
    inputs = contract_inputs(
        endpoint_payload() if payload is None else payload
    )
    facts = ip.stage5_extracted_endpoint_order_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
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


class EndpointOrderExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
            ip.stage5_extracted_endpoint_order_spec_facts,
            ip.stage5_extracted_endpoint_order_facts,
            ip.check_stage5_extracted_endpoint_order_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM
        self.assertEqual(claim, 'kernel.stage5_extracted_endpoint_order.v1')
        self.assertNotIn('verified', claim)
        specification = ip.stage5_extracted_endpoint_order_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'stage5_extracted_endpoints_ordered',
        )
        self.assertEqual(
            specification['conclusion'],
            'stage5_extracted_endpoints_ordered',
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM],
            ip.check_stage5_extracted_endpoint_order_proof,
        )
        self.assertIn(
            ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
            ip.trusted_base_claims(),
        )


class EndpointOrderFacts(unittest.TestCase):
    def test_valid_fractional_and_saturated_payloads_recompute_every_fact(self):
        for payload in (endpoint_payload(), saturated_payload()):
            with self.subTest(payload=payload):
                facts = ip.stage5_extracted_endpoint_order_facts(
                    contract_inputs(payload)
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_endpoints_are_recomputed_not_trusted(self):
        payload = endpoint_payload()
        facts = ip.stage5_extracted_endpoint_order_facts(
            contract_inputs(payload)
        )
        expected_down = Fraction(5, 3) * 4
        self.assertEqual(
            payload['down_scaled'], expected_down.numerator // expected_down.denominator
        )
        self.assertEqual(
            payload['up_scaled'],
            -((-expected_down.numerator) // expected_down.denominator),
        )
        self.assertIs(facts['endpoints_recomputed'], True)
        self.assertIs(facts['endpoints_ordered'], True)

    def test_tampered_endpoints_are_rejected(self):
        payload = endpoint_payload()
        payload['down_scaled'] = 5
        facts = ip.stage5_extracted_endpoint_order_facts(
            contract_inputs(payload)
        )
        self.assertIs(facts['endpoints_recomputed'], True)
        self.assertIs(facts['endpoints_ordered'], False)
        self.assertIs(
            facts['stage5_extracted_endpoint_order_holds'], False
        )

    def test_reversed_endpoint_order_is_rejected(self):
        payload = endpoint_payload()
        payload['down_scaled'], payload['up_scaled'] = (
            payload['up_scaled'],
            payload['down_scaled'],
        )
        facts = ip.stage5_extracted_endpoint_order_facts(
            contract_inputs(payload)
        )
        self.assertIs(facts['endpoints_ordered'], False)
        self.assertIs(
            facts['stage5_extracted_endpoint_order_holds'], False
        )

    def test_non_positive_parameters_fail_before_recomputation(self):
        for field in ('unit_den', 'steps', 'denominator'):
            for invalid in (0, -1):
                with self.subTest(field=field, invalid=invalid):
                    payload = endpoint_payload()
                    payload[field] = invalid
                    facts = ip.stage5_extracted_endpoint_order_facts(
                        contract_inputs(payload)
                    )
                    self.assertIs(facts['rational_wire_parsed'], True)
                    self.assertIs(facts['positive_format_parameters'], False)
                    self.assertIs(facts['endpoints_recomputed'], False)
                    self.assertTrue(facts['errors'])

    def test_integer_fields_must_be_exact_builtin_ints(self):
        for value in (True, 1.0, '1', Fraction(1, 1), SpoofInt(4)):
            with self.subTest(value=value):
                payload = endpoint_payload()
                payload['unit_den'] = value
                facts = ip.stage5_extracted_endpoint_order_facts(
                    contract_inputs(payload)
                )
                self.assertIs(facts['rational_wire_parsed'], False)
                self.assertTrue(facts['errors'])

    def test_non_dictionary_inputs_are_rejected(self):
        facts = ip.stage5_extracted_endpoint_order_facts([])
        self.assertIs(facts['rational_wire_parsed'], False)
        self.assertTrue(facts['errors'])


class EndpointOrderCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate_for()
        self.saturated_certificate = certificate_for(saturated_payload())

    def test_direct_and_trusted_base_checkers_agree_on_valid_proofs(self):
        for certificate in (self.certificate, self.saturated_certificate):
            with self.subTest(certificate=certificate.inputs_hash):
                direct = ip.check_stage5_extracted_endpoint_order_proof(
                    certificate
                )
                routed = ip.check_certificate_by_trusted_base(certificate)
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
                inputs.__setitem__('endpoints_ordered', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(spoofed)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'endpoints_ordered must be true',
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

    def test_unknown_non_plain_fields_are_rejected_before_digest(self):
        for value in (SpoofInt(7), SpoofVerdict('x'), SpoofDict({})):
            with self.subTest(value=type(value).__name__):
                inputs = contract_inputs(endpoint_payload())
                for field in CHECKED_FACTS:
                    inputs[field] = True
                inputs['unknown'] = value
                certificate = ip.Certificate(
                    claim=ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
                    proof={'inputs': inputs},
                    checker_version=ip.CERTIFICATE_CHECKER_VERSION,
                    inputs_hash='dummy-hash',
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_plain_wire_values_are_rejected_before_digest(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('steps', SpoofInt(10)),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_plain_mapping_is_rejected(self):
        inputs = contract_inputs(endpoint_payload())
        for field in CHECKED_FACTS:
            inputs[field] = True
        certificate = ip.Certificate(
            claim=ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
            proof={'inputs': SpoofDict(inputs)},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_plain_integer_values_are_rejected(self):
        for value in (True, 1.0, '4'):
            with self.subTest(value=value):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, value=value: inputs.__setitem__(
                        'unit_den', value
                    ),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'must be an exact built-in integer',
                    ' '.join(report.errors),
                )

    def test_fraction_integer_value_is_rejected_before_digest(self):
        inputs = contract_inputs(endpoint_payload())
        inputs['unit_den'] = Fraction(4, 1)
        for field in CHECKED_FACTS:
            inputs[field] = True
        certificate = ip.Certificate(
            claim=ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash='dummy-hash',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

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
            claim='kernel.stage5_extracted_endpoint_order_other.v1',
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
            (
                'claim',
                SpoofVerdict(ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM),
            ),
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
        direct = ip.check_stage5_extracted_endpoint_order_proof(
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
