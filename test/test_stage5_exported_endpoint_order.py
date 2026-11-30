"""Tests for the WP-5 exported-entry-point slice with native attestation."""

from dataclasses import replace
from fractions import Fraction
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import intvalpy as ip
from intvalpy.kernel import stage5_reference


CHECKED_FACTS = (
    'native_attestation_matches_pin',
    'native_wire_parsed',
    'positive_format_parameters',
    'attestation_inputs_match_wire',
    'native_endpoints_match_mirror',
    'native_endpoints_ordered',
    'stage5_exported_endpoint_order_holds',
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
    'stage5 exported endpoint order checker inputs must use plain built-in '
    'wire values'
)
ATTESTATION_VALUE_ERROR = (
    'stage5 native attestation fields must use plain built-in values'
)


class SpoofInt(int):
    """Integer subclass whose comparisons hide invalid values."""

    def __eq__(self, other):
        return True

    def __lt__(self, other):
        return False

    def __le__(self, other):
        return True


class SpoofStr(str):
    """String subclass whose equality operator always succeeds."""

    __hash__ = str.__hash__

    def __eq__(self, other):
        return True


class SpoofTuple(tuple):
    """Tuple subclass whose equality operator always succeeds."""

    __hash__ = tuple.__hash__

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


class AttestationSubclass(ip.Stage5NativeAttestation):
    """Subclass of the attestation record that must not be accepted."""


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


def endpoint_payload(unit_den=4, steps=10, numerator=5, denominator=3):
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
    specification = ip.stage5_exported_endpoint_order_spec_facts()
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


def attestation_for(payload, **overrides):
    """Build a trusted-looking attestation describing one native call."""
    values = {
        'library_sha256': ip.STAGE5_NATIVE_BUILD_PIN.library_sha256,
        'exported_symbols': ip.STAGE5_NATIVE_BUILD_PIN.exported_symbols,
        'unit_den': payload['unit_den'],
        'steps': payload['steps'],
        'numerator': payload['numerator'],
        'denominator': payload['denominator'],
        'native_down_scaled': payload['down_scaled'],
        'native_up_scaled': payload['up_scaled'],
    }
    values.update(overrides)
    return ip.Stage5NativeAttestation(**values)


def certificate_for(payload=None, attestation=None):
    """Recompute facts, hash the inputs and build a certificate."""
    wire = endpoint_payload() if payload is None else payload
    observation = attestation_for(wire) if attestation is None else attestation
    inputs = contract_inputs(wire)
    facts = ip.stage5_exported_endpoint_order_facts(inputs, observation)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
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


class ExportedOrderExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
            ip.STAGE5_NATIVE_BUILD_PIN,
            ip.Stage5NativeAttestation,
            ip.stage5_exported_endpoint_order_spec_facts,
            ip.stage5_exported_endpoint_order_facts,
            ip.check_stage5_exported_endpoint_order_proof,
            ip.stage5_native_attestation,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM
        self.assertEqual(claim, 'kernel.stage5_exported_endpoint_order.v1')
        self.assertNotIn('verified', claim)
        specification = ip.stage5_exported_endpoint_order_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'stage5_exported_endpoints_ordered',
        )
        self.assertEqual(
            specification['conclusion'],
            'stage5_exported_endpoints_ordered',
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )

    def test_build_pin_records_the_measured_artifacts(self):
        pin = ip.STAGE5_NATIVE_BUILD_PIN
        self.assertEqual(
            pin.compiler_version,
            'Ubuntu clang version 22.1.8 '
            '(++20260613092327+e80beda6e255-1~exp1~20260613092437.81)',
        )
        self.assertEqual(
            pin.cc_flags,
            (
                '-shared', '-fPIC', '-fno-fast-math',
                '-ffp-contract=off', '-fno-associative-math',
            ),
        )
        self.assertEqual(
            pin.generated_c_sha256,
            '926f501e848ad9b81aaefd03c3df89cb2711e962f8639e62d8f14e88675393d6',
        )
        self.assertEqual(
            pin.library_sha256,
            'c4b4a2dddb9abd8fec158cfae37ee0f53e0fc6027832fbff2024ef7595bb5ba0',
        )
        self.assertEqual(
            pin.exported_symbols,
            (
                'stage5a_round_down_scaled_i64',
                'stage5a_round_up_scaled_i64',
            ),
        )

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM],
            ip.check_stage5_exported_endpoint_order_proof,
        )
        self.assertIn(
            ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
            ip.trusted_base_claims(),
        )


class ExportedOrderFacts(unittest.TestCase):
    def test_valid_fractional_and_saturated_payloads_recompute_every_fact(self):
        for payload in (endpoint_payload(), saturated_payload()):
            with self.subTest(payload=payload):
                attestation = attestation_for(payload)
                facts = ip.stage5_exported_endpoint_order_facts(
                    contract_inputs(payload), attestation
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_attestation_is_mandatory(self):
        facts = ip.stage5_exported_endpoint_order_facts(
            contract_inputs(endpoint_payload())
        )
        self.assertIs(facts['native_attestation_matches_pin'], False)
        self.assertIs(facts['stage5_exported_endpoint_order_holds'], False)
        self.assertTrue(facts['errors'])

    def test_pin_mismatches_are_rejected(self):
        payload = endpoint_payload()
        for field, value in (
            ('library_sha256', '0' * 64),
            ('exported_symbols', ('wrong_symbol',)),
        ):
            with self.subTest(field=field):
                facts = ip.stage5_exported_endpoint_order_facts(
                    contract_inputs(payload),
                    attestation_for(payload, **{field: value}),
                )
                self.assertIs(facts['native_attestation_matches_pin'], False)
                self.assertTrue(facts['errors'])

    def test_attestation_inputs_must_match_the_wire(self):
        payload = endpoint_payload()
        attestation = attestation_for(payload, numerator=99)
        facts = ip.stage5_exported_endpoint_order_facts(
            contract_inputs(payload), attestation
        )
        self.assertIs(facts['native_attestation_matches_pin'], True)
        self.assertIs(facts['attestation_inputs_match_wire'], False)
        self.assertIs(facts['native_endpoints_ordered'], False)

    def test_tampered_native_or_wire_endpoints_are_rejected(self):
        payload = endpoint_payload()
        for field in ('native_down_scaled', 'native_up_scaled'):
            with self.subTest(attestation_field=field):
                attestation = attestation_for(payload, **{field: 5})
                facts = ip.stage5_exported_endpoint_order_facts(
                    contract_inputs(payload), attestation
                )
                self.assertIs(facts['native_endpoints_match_mirror'], False)
                self.assertIs(facts['native_endpoints_ordered'], False)
        for field in ('down_scaled', 'up_scaled'):
            with self.subTest(wire_field=field):
                tampered = dict(payload)
                tampered[field] = 5
                facts = ip.stage5_exported_endpoint_order_facts(
                    contract_inputs(tampered), attestation_for(payload)
                )
                self.assertIs(facts['native_endpoints_match_mirror'], False)

    def test_reversed_order_cannot_pass(self):
        payload = endpoint_payload()
        payload['down_scaled'], payload['up_scaled'] = (
            payload['up_scaled'],
            payload['down_scaled'],
        )
        facts = ip.stage5_exported_endpoint_order_facts(
            contract_inputs(payload), attestation_for(payload)
        )
        self.assertIs(facts['native_endpoints_ordered'], False)
        self.assertIs(facts['stage5_exported_endpoint_order_holds'], False)

    def test_non_positive_parameters_fail_before_recomputation(self):
        for field in ('unit_den', 'steps', 'denominator'):
            for invalid in (0, -1):
                with self.subTest(field=field, invalid=invalid):
                    payload = endpoint_payload()
                    payload[field] = invalid
                    facts = ip.stage5_exported_endpoint_order_facts(
                        contract_inputs(payload), attestation_for(payload)
                    )
                    self.assertIs(facts['native_wire_parsed'], True)
                    self.assertIs(facts['positive_format_parameters'], False)
                    self.assertIs(facts['native_endpoints_match_mirror'], False)
                    self.assertTrue(facts['errors'])

    def test_wire_integer_fields_must_be_exact_builtin_ints(self):
        for value in (True, 1.0, '1', Fraction(1, 1), SpoofInt(4)):
            with self.subTest(value=value):
                payload = endpoint_payload()
                payload['unit_den'] = value
                facts = ip.stage5_exported_endpoint_order_facts(
                    contract_inputs(payload), attestation_for(endpoint_payload())
                )
                self.assertIs(facts['native_wire_parsed'], False)
                self.assertTrue(facts['errors'])

    def test_attestation_integer_fields_must_be_exact_builtin_ints(self):
        payload = endpoint_payload()
        for value in (True, 1.0, '4', Fraction(4, 1), SpoofInt(4)):
            with self.subTest(value=value):
                attestation = attestation_for(payload, unit_den=value)
                facts = ip.stage5_exported_endpoint_order_facts(
                    contract_inputs(payload), attestation
                )
                self.assertIs(facts['native_attestation_matches_pin'], False)
                self.assertTrue(facts['errors'])

    def test_attestation_field_subclasses_are_rejected(self):
        payload = endpoint_payload()
        cases = (
            attestation_for(payload, library_sha256=SpoofStr('0' * 64)),
            attestation_for(payload, exported_symbols=SpoofTuple(('x',))),
        )
        for attestation in cases:
            with self.subTest(type=type(attestation.exported_symbols).__name__):
                facts = ip.stage5_exported_endpoint_order_facts(
                    contract_inputs(payload), attestation
                )
                self.assertIs(facts['native_attestation_matches_pin'], False)
                self.assertTrue(
                    any('plain built-in' in error for error in facts['errors'])
                )

    def test_attestation_record_type_is_exact(self):
        payload = endpoint_payload()
        for attestation in (
            AttestationSubclass(**attestation_for(payload).__dict__),
            attestation_for(payload).__dict__,
        ):
            with self.subTest(type=type(attestation).__name__):
                facts = ip.stage5_exported_endpoint_order_facts(
                    contract_inputs(payload), attestation
                )
                self.assertTrue(facts['errors'])
                self.assertIs(facts['stage5_exported_endpoint_order_holds'], False)

    def test_int64_range_is_enforced(self):
        payload = endpoint_payload()
        for value in (-(1 << 63) - 1, 1 << 63):
            with self.subTest(value=value):
                tampered = dict(payload)
                tampered['numerator'] = value
                facts = ip.stage5_exported_endpoint_order_facts(
                    contract_inputs(tampered), attestation_for(payload)
                )
                self.assertIs(facts['native_wire_parsed'], False)


class ExportedOrderCertificates(unittest.TestCase):
    def setUp(self):
        self.payload = endpoint_payload()
        self.attestation = attestation_for(self.payload)
        self.certificate = certificate_for(self.payload, self.attestation)
        self.saturated_payload = saturated_payload()
        self.saturated_certificate = certificate_for(
            self.saturated_payload, attestation_for(self.saturated_payload)
        )

    def test_direct_and_trusted_base_checkers_agree_on_valid_proofs(self):
        for certificate, attestation in (
            (self.certificate, self.attestation),
            (
                self.saturated_certificate,
                attestation_for(self.saturated_payload),
            ),
        ):
            with self.subTest(hash=certificate.inputs_hash):
                direct = ip.check_stage5_exported_endpoint_order_proof(
                    certificate, native_attestation=attestation
                )
                routed = ip.check_certificate_by_trusted_base(
                    certificate, native_attestation=attestation
                )
                with_hash = ip.check_certificate_by_trusted_base(
                    certificate, certificate.inputs_hash,
                    native_attestation=attestation,
                )
                for report in (direct, routed, with_hash):
                    self.assertTrue(report.is_valid, report.errors)
                    self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(direct.errors, ())

    def test_no_attestation_means_no_acceptance(self):
        for certificate in (self.certificate, self.saturated_certificate):
            for report in (
                ip.check_stage5_exported_endpoint_order_proof(certificate),
                ip.check_certificate_by_trusted_base(certificate),
                ip.check_certificate_by_trusted_base(
                    certificate, certificate.inputs_hash
                ),
            ):
                self.assertFalse(report.is_valid)
                self.assertIn('attestation', ' '.join(report.errors).lower())

    def test_public_pins_in_the_certificate_cannot_replace_attestation(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.update(
                {
                    'library_sha256': ip.STAGE5_NATIVE_BUILD_PIN.library_sha256,
                    'exported_symbols': list(
                        ip.STAGE5_NATIVE_BUILD_PIN.exported_symbols
                    ),
                    'native_down_scaled': self.payload['down_scaled'],
                    'native_up_scaled': self.payload['up_scaled'],
                }
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('attestation', ' '.join(report.errors).lower())

    def test_false_or_missing_facts_are_rejected(self):
        for field in CHECKED_FACTS:
            with self.subTest(field=field):
                false_certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(
                        false_certificate, native_attestation=self.attestation
                    ).is_valid
                )
                missing_certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.pop(field),
                )
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(
                        missing_certificate, native_attestation=self.attestation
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
            ip.check_certificate_by_trusted_base(
                accepted, native_attestation=self.attestation
            ).is_valid
        )
        spoofed = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'stage5_exported_endpoint_order_holds', False
            ),
        )
        report = ip.check_certificate_by_trusted_base(
            spoofed, native_attestation=self.attestation
        )
        self.assertFalse(report.is_valid)
        self.assertIn('must be true', ' '.join(report.errors))

    def test_unknown_plain_fields_are_ignored(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('score', 0.5),
                inputs.__setitem__('labels', ['a', 'b']),
            ),
        )
        report = ip.check_certificate_by_trusted_base(
            certificate, native_attestation=self.attestation
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds, report.errors)

    def test_unknown_non_plain_fields_are_rejected_before_digest(self):
        for value in (SpoofInt(7), SpoofVerdict('x'), SpoofDict({})):
            with self.subTest(value=type(value).__name__):
                inputs = contract_inputs(self.payload)
                for field in CHECKED_FACTS:
                    inputs[field] = True
                inputs['unknown'] = value
                certificate = ip.Certificate(
                    claim=ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
                    proof={'inputs': inputs},
                    checker_version=ip.CERTIFICATE_CHECKER_VERSION,
                    inputs_hash='dummy-hash',
                )
                report = ip.check_certificate_by_trusted_base(
                    certificate, native_attestation=self.attestation
                )
                self.assertFalse(report.is_valid)
                self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_plain_wire_and_envelope_values_are_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('steps', SpoofInt(10)),
        )
        report = ip.check_certificate_by_trusted_base(
            certificate, native_attestation=self.attestation
        )
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))
        for field, value in (
            ('claim', SpoofVerdict(ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM)),
            ('checker_version', SpoofVerdict('other')),
            ('inputs_hash', SpoofVerdict('stale-hash')),
        ):
            with self.subTest(field=field):
                foreign = replace(self.certificate, **{field: value})
                report = ip.check_certificate_by_trusted_base(
                    foreign, native_attestation=self.attestation
                )
                self.assertFalse(report.is_valid)

    def test_non_plain_mapping_and_fraction_are_rejected_before_digest(self):
        inputs = contract_inputs(self.payload)
        for field in CHECKED_FACTS:
            inputs[field] = True
        for proof_inputs in (
            SpoofDict(inputs),
            dict(inputs, unit_den=Fraction(4, 1)),
        ):
            certificate = ip.Certificate(
                claim=ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
                proof={'inputs': proof_inputs},
                checker_version=ip.CERTIFICATE_CHECKER_VERSION,
                inputs_hash='dummy-hash',
            )
            report = ip.check_certificate_by_trusted_base(
                certificate, native_attestation=self.attestation
            )
            self.assertFalse(report.is_valid)
            self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_integer_fields_reject_non_integers(self):
        for value in (True, 1.0, '4'):
            with self.subTest(value=value):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, value=value: inputs.__setitem__(
                        'unit_den', value
                    ),
                )
                report = ip.check_certificate_by_trusted_base(
                    certificate, native_attestation=self.attestation
                )
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'must be an exact built-in integer',
                    ' '.join(report.errors),
                )

    def test_stateful_envelope_object_is_rejected(self):
        report = ip.check_certificate_by_trusted_base(
            StatefulEnvelope(self.certificate),
            native_attestation=self.attestation,
        )
        self.assertFalse(report.is_valid)
        self.assertIn(
            'certificate must be a built-in Certificate instance',
            ' '.join(report.errors),
        )

    def test_stale_hash_foreign_claim_and_version_are_rejected(self):
        stale = replace(self.certificate, inputs_hash='stale-hash')
        self.assertFalse(
            ip.check_certificate_by_trusted_base(
                stale, native_attestation=self.attestation
            ).is_valid
        )
        foreign_claim = replace(
            self.certificate,
            claim='kernel.stage5_exported_endpoint_order_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(
            foreign_claim, native_attestation=self.attestation
        )
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))
        foreign_version = replace(
            self.certificate, checker_version='other'
        )
        self.assertFalse(
            ip.check_certificate_by_trusted_base(
                foreign_version, native_attestation=self.attestation
            ).is_valid
        )

    def test_expected_inputs_hash_is_still_forwarded(self):
        accepted = ip.check_certificate_by_trusted_base(
            self.certificate, self.certificate.inputs_hash,
            native_attestation=self.attestation,
        )
        self.assertTrue(accepted.is_valid, accepted.errors)
        rejected = ip.check_certificate_by_trusted_base(
            self.certificate, '0' * 64,
            native_attestation=self.attestation,
        )
        self.assertFalse(rejected.is_valid)
        self.assertIn('expected inputs', ' '.join(rejected.errors))

    def test_non_plain_expected_hash_is_rejected(self):
        expected = SpoofVerdict(self.certificate.inputs_hash)
        routed = ip.check_certificate_by_trusted_base(
            self.certificate, expected,
            native_attestation=self.attestation,
        )
        direct = ip.check_stage5_exported_endpoint_order_proof(
            self.certificate, expected,
            native_attestation=self.attestation,
        )
        for report in (routed, direct):
            self.assertFalse(report.is_valid)
            self.assertIn(
                'expected_inputs_hash must be a plain built-in string',
                ' '.join(report.errors),
            )


class SpoofVerdict(str):
    """String subclass used both for envelope and unknown-field spoofing."""

    __hash__ = str.__hash__

    def __eq__(self, other):
        return True


class NativeArtifactContract(unittest.TestCase):
    """Rebuild, attest and reject foreign native artifacts."""

    @classmethod
    def setUpClass(cls):
        if os.environ.get('INTVALPY_STAGE5_NATIVE_BUILD') != '1':
            raise unittest.SkipTest(
                'native Stage 5 rebuild is enabled only in the Ubuntu tests job'
            )
        source = os.environ.get('INTVALPY_SOURCE_ROOT')
        cls.script = (
            Path(source) / 'proofs' / 'build_stage5_reference.sh'
            if source
            else Path(__file__).resolve().parents[1] / 'proofs'
            / 'build_stage5_reference.sh'
        )
        if not cls.script.is_file():
            raise unittest.SkipTest('source build script is not available')
        cls.libraries = []
        cls.temporary = tempfile.TemporaryDirectory(prefix='stage5-exported-')
        for index in (1, 2):
            output = Path(cls.temporary.name) / (
                'libstage5_exported_%d.so' % index
            )
            cls.libraries.append(cls.build(output))

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    @classmethod
    def build(cls, output):
        environment = dict(os.environ)
        lean_bin = os.environ.get(
            'INTVALPY_LEAN_BIN',
            '/home/serg/.elan/toolchains/leanprover--lean4---v4.36.0/bin',
        )
        if Path(lean_bin).is_dir():
            environment['PATH'] = lean_bin + os.pathsep + environment.get(
                'PATH', ''
            )
        completed = subprocess.run(
            ['bash', str(cls.script), str(output)],
            capture_output=True,
            text=True,
            env=environment,
            check=False,
        )
        if completed.returncode != 0:
            raise AssertionError(
                'pinned build failed: ' + completed.stderr
            )
        digests = {}
        for line in completed.stdout.splitlines():
            if line.startswith('generated-c-sha256 '):
                digests['c'] = line.split(' ', 1)[1]
            elif line.startswith('library-sha256 '):
                digests['so'] = line.split(' ', 1)[1]
        if set(digests) != {'c', 'so'}:
            raise AssertionError('build script did not print both digests')
        return output, digests

    def test_two_rebuilds_match_the_pin_byte_for_byte(self):
        for _, digests in self.libraries:
            self.assertEqual(
                digests['c'], ip.STAGE5_NATIVE_BUILD_PIN.generated_c_sha256
            )
            self.assertEqual(
                digests['so'], ip.STAGE5_NATIVE_BUILD_PIN.library_sha256
            )
        self.assertEqual(
            self.libraries[0][1]['so'], self.libraries[1][1]['so']
        )

    def test_harness_round_trip_is_accepted(self):
        binding = stage5_reference.bind_library(self.libraries[0][0])
        attestation = ip.stage5_native_attestation(
            binding, ip.ReferenceFormat(4, 10), 5, 3
        )
        self.assertEqual(
            attestation.library_sha256,
            ip.STAGE5_NATIVE_BUILD_PIN.library_sha256,
        )
        self.assertEqual(
            attestation.exported_symbols,
            ip.STAGE5_NATIVE_BUILD_PIN.exported_symbols,
        )
        self.assertEqual(
            (attestation.native_down_scaled, attestation.native_up_scaled),
            (6, 7),
        )
        certificate = certificate_for(attestation=attestation)
        report = ip.check_certificate_by_trusted_base(
            certificate, native_attestation=attestation
        )
        self.assertTrue(report.is_valid, report.errors)

    def test_foreign_library_observation_is_rejected(self):
        foreign = Path(self.temporary.name) / 'libstage5_foreign.so'
        foreign.write_bytes(
            self.libraries[0][0].read_bytes() + b'\x00foreign-observation'
        )
        binding = stage5_reference.bind_library(foreign)
        attestation = ip.stage5_native_attestation(
            binding, ip.ReferenceFormat(4, 10), 5, 3
        )
        self.assertNotEqual(
            attestation.library_sha256,
            ip.STAGE5_NATIVE_BUILD_PIN.library_sha256,
        )
        report = ip.check_certificate_by_trusted_base(
            self.certificate(), native_attestation=attestation
        )
        self.assertFalse(report.is_valid)
        self.assertIn('digest', ' '.join(report.errors).lower())

    @staticmethod
    def certificate():
        payload = endpoint_payload()
        return certificate_for(payload, attestation_for(payload))

    def test_changed_library_during_call_is_rejected(self):
        binding = stage5_reference.bind_library(self.libraries[0][0])

        class Digest:
            def __init__(self, value):
                self.value = value

            def hexdigest(self):
                return self.value

        digests = [
            Digest(ip.STAGE5_NATIVE_BUILD_PIN.library_sha256),
            Digest('0' * 64),
        ]
        with mock.patch.object(
            stage5_reference, 'sha256', side_effect=digests
        ):
            with self.assertRaisesRegex(ValueError, 'changed during'):
                ip.stage5_native_attestation(
                    binding, ip.ReferenceFormat(4, 10), 5, 3
                )

    def test_binding_subclass_is_rejected(self):
        class BindingSubclass(ip.Stage5ReferenceBinding):
            pass

        binding = object.__new__(BindingSubclass)
        with self.assertRaisesRegex(TypeError, 'exact Stage5ReferenceBinding'):
            ip.stage5_native_attestation(
                binding, ip.ReferenceFormat(4, 10), 5, 3
            )

    def test_library_digest_is_computed_from_file_bytes(self):
        library = self.libraries[0][0]
        expected = hashlib.sha256(library.read_bytes()).hexdigest()
        self.assertEqual(expected, self.libraries[0][1]['so'])


if __name__ == '__main__':
    unittest.main()
