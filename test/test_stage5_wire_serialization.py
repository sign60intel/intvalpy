"""Tests for the WP-5 step 4 wire-serialization boundary slice."""

import inspect
import json
import os
from pathlib import Path
from unittest import mock
import unittest

import intvalpy as ip
from intvalpy.kernel import proof_carrying


FACTS = (
    'subject_claims_parsed',
    'declared_checkers_parsed',
    'registered_checkers_match_claims',
    'boundary_scope_narrowed',
    'exact_wire_normalized',
    'canonical_digest_recomputed',
    'stage5_serialization_scope_holds',
)
EXCLUDED = (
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
SUBJECT_CLAIMS = (
    ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
    ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
    ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
)
DECLARED_CHECKERS = (
    'check_stage5_extracted_endpoint_order_proof',
    'check_stage5_exported_endpoint_order_proof',
    'check_stage5_bridge_role_proof',
)
TAGS = ('exact_builtin_wire', 'canonical_json_digest', 'recomputed_facts')
NARROWED_HYPOTHESIS = (
    'legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path'
)
BROAD_HYPOTHESIS = (
    'proof_inputs_faithfully_serialize_the_mathematical_objects'
)
WIRE_VALUE_ERROR = (
    'stage5 wire serialization inputs must use plain built-in wire values'
)


class SpoofStr(str):
    __hash__ = str.__hash__

    def __eq__(self, other):
        return True


class SpoofList(list):
    def __eq__(self, other):
        return True


class SpoofDict(dict):
    def items(self):
        return iter(())

    def keys(self):
        return iter(())

    def values(self):
        return iter(())


class CertificateSubclass(ip.Certificate):
    """Certificate subclass that must not be accepted by the checker."""


class StatefulEnvelope:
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


def source_root():
    return Path(
        os.environ.get(
            'INTVALPY_SOURCE_ROOT', str(Path(__file__).resolve().parents[1])
        )
    )


def contract_inputs():
    specification = ip.stage5_wire_serialization_spec_facts()
    return {
        'theorem_name': specification['theorem_name'],
        'external_hypotheses': list(specification['external_hypotheses']),
        'checked_facts': list(specification['checked_facts']),
        'excluded_claims': list(specification['excluded_claims']),
        'conclusion': specification['conclusion'],
        'subject_claims': list(SUBJECT_CLAIMS),
        'declared_checkers': list(DECLARED_CHECKERS),
        'declared_serialization': list(TAGS),
    }


def compute_facts(inputs, expected_inputs_hash=None):
    if expected_inputs_hash is None:
        expected_inputs_hash = ip.canonical_digest(inputs)
    return ip.stage5_wire_serialization_facts(inputs, expected_inputs_hash)


def certificate_for(mutate=None):
    inputs = contract_inputs()
    facts = compute_facts(inputs)
    for field in FACTS:
        inputs[field] = facts.get(field, False)
    if mutate is not None:
        mutate(inputs)
    return ip.Certificate(
        claim=ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_certificate(certificate, mutate):
    inputs = dict(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class WireSerializationExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM,
            ip.stage5_wire_serialization_spec_facts,
            ip.stage5_wire_serialization_facts,
            ip.check_stage5_wire_serialization_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM
        self.assertEqual(claim, 'kernel.stage5_wire_serialization.v1')
        self.assertNotIn('verified', claim)
        specification = ip.stage5_wire_serialization_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'canonical_record_serialization_preserves_multiset',
        )
        self.assertEqual(
            specification['conclusion'],
            'canonical_record_serialization_preserves_multiset',
        )
        self.assertEqual(tuple(specification['checked_facts']), FACTS)
        self.assertEqual(tuple(specification['excluded_claims']), EXCLUDED)

    def test_trusted_base_registers_the_slice_without_dispatch_change(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM],
            ip.check_stage5_wire_serialization_proof,
        )
        for claim, checker in zip(SUBJECT_CLAIMS, DECLARED_CHECKERS):
            self.assertIs(
                checkers[claim], getattr(proof_carrying, checker)
            )
        self.assertIn(
            ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM,
            ip.trusted_base_claims(),
        )
        signature = inspect.signature(ip.check_stage5_wire_serialization_proof)
        self.assertEqual(
            tuple(signature.parameters),
            ('certificate', 'expected_inputs_hash'),
        )
        self.assertNotIn('native_attestation', signature.parameters)

    def test_public_boundary_records_only_a_scope_declaration(self):
        boundary = ip.trusted_base_boundary_facts()
        self.assertIn(NARROWED_HYPOTHESIS, boundary['external_hypotheses'])
        self.assertNotIn(BROAD_HYPOTHESIS, boundary['external_hypotheses'])
        self.assertEqual(len(ip.ORACLE_NON_CLAIMS), 5)

    def test_lean_theorem_is_only_an_illustrative_analogue(self):
        theorem = (
            source_root()
            / 'proofs'
            / 'kernel'
            / 'Stage5WireSerialization.lean'
        ).read_text(encoding='utf-8')
        self.assertIn(
            'theorem canonical_record_serialization_preserves_multiset',
            theorem,
        )
        self.assertIn('Illustrative finite analogue', theorem)
        self.assertIn('no encoding, decoding, extraction or checker', theorem)
        code = theorem.replace('#print axioms ', '')
        for forbidden in ('sorry', 'admit', 'unsafe', 'axiom', '+native'):
            self.assertNotIn(forbidden, code)
        manifest = json.loads(
            (source_root() / 'proofs' / 'theorem_manifest.json').read_text(
                encoding='utf-8'
            )
        )
        theorem_entry = next(
            item for item in manifest['theorems']
            if item['theorem_id'] == 'kernel.stage5_wire_serialization.v1'
        )
        self.assertEqual(
            theorem_entry['trusted_axioms'], ['propext', 'quot.sound']
        )

    def test_post_does_not_reintroduce_the_broad_token_as_an_assumption(self):
        post = (
            source_root()
            / 'proofs'
            / 'POST_STAGE6_WIRE_SERIALIZATION.md'
        ).read_text(encoding='utf-8')
        self.assertIn(ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM, post)
        self.assertIn('illustrative finite analogue', post)
        self.assertIn(NARROWED_HYPOTHESIS, post)


class WireSerializationFacts(unittest.TestCase):
    def test_valid_subject_recomputes_every_fact(self):
        facts = compute_facts(contract_inputs())
        self.assertEqual(facts['errors'], ())
        for field in FACTS:
            self.assertIs(facts[field], True, field)

    def test_wrong_shortened_or_reordered_claims_are_rejected(self):
        for subject in (
            [ip.KERNEL_BRIDGE_CLAIM],
            [
                ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
                ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
                ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
            ],
            ['stage5_extracted_endpoint_order', 'stage5_exported', 'bridge'],
            [
                ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
                ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
                ip.KERNEL_BRIDGE_CLAIM,
            ],
        ):
            with self.subTest(subject=subject):
                inputs = contract_inputs()
                inputs['subject_claims'] = subject
                facts = compute_facts(inputs)
                self.assertIs(facts['subject_claims_parsed'], False)
                self.assertIs(facts['stage5_serialization_scope_holds'], False)

    def test_wrong_or_reordered_checkers_are_rejected(self):
        for declared in (
            ['check_stage5_bridge_role_proof'],
            list(reversed(DECLARED_CHECKERS)),
            ['check_kernel_bridge_proof'] + list(DECLARED_CHECKERS[1:]),
        ):
            with self.subTest(declared=declared):
                inputs = contract_inputs()
                inputs['declared_checkers'] = declared
                facts = compute_facts(inputs)
                self.assertIs(facts['declared_checkers_parsed'], False)
                self.assertIs(
                    facts['stage5_serialization_scope_holds'], False
                )

    def test_wrong_serialization_tags_are_rejected(self):
        for tags in (
            ['exact_builtin_wire'],
            list(reversed(TAGS)),
            ['exact_builtin_wire', 'canonical_json_digest', 'sha256'],
        ):
            with self.subTest(tags=tags):
                inputs = contract_inputs()
                inputs['declared_serialization'] = tags
                facts = compute_facts(inputs)
                self.assertIs(facts['exact_wire_normalized'], False)
                self.assertIs(
                    facts['stage5_serialization_scope_holds'], False
                )

    def test_registry_checker_drift_is_detected(self):
        inputs = contract_inputs()
        wrong_checkers = (
            proof_carrying.check_stage5_bridge_role_proof,
            proof_carrying.check_stage5_extracted_endpoint_order_proof,
            proof_carrying.check_stage5_exported_endpoint_order_proof,
        )
        wrapper = lambda certificate, expected_inputs_hash=None: (  # noqa: E731
            proof_carrying.check_stage5_extracted_endpoint_order_proof(
                certificate, expected_inputs_hash
            )
        )
        for claim, wrong in zip(SUBJECT_CLAIMS, wrong_checkers):
            for replacement in (wrong, wrapper):
                with self.subTest(claim=claim, replacement=replacement):
                    with mock.patch.dict(
                        proof_carrying._TRUSTED_BASE_CHECKERS,
                        {claim: replacement},
                    ):
                        facts = compute_facts(inputs)
                    self.assertIs(
                        facts['registered_checkers_match_claims'], False
                    )
                    self.assertIs(
                        facts['stage5_serialization_scope_holds'], False
                    )

    def test_boundary_scope_drift_is_detected(self):
        inputs = contract_inputs()
        for hypotheses in (
            tuple(
                h for h in ip.trusted_base_boundary_facts()[
                    'external_hypotheses'
                ] if h != NARROWED_HYPOTHESIS
            ),
            ip.trusted_base_boundary_facts()['external_hypotheses']
            + (BROAD_HYPOTHESIS,),
        ):
            with self.subTest(hypotheses=hypotheses):
                changed = dict(ip.trusted_base_boundary_facts())
                changed['external_hypotheses'] = hypotheses
                with mock.patch.object(
                    proof_carrying,
                    'trusted_base_boundary_facts',
                    return_value=changed,
                ):
                    facts = compute_facts(inputs)
                self.assertIs(facts['boundary_scope_narrowed'], False)
                self.assertIs(
                    facts['stage5_serialization_scope_holds'], False
                )

    def test_digest_binding_is_recomputed(self):
        inputs = contract_inputs()
        self.assertIs(
            compute_facts(inputs, ip.canonical_digest(inputs))[
                'canonical_digest_recomputed'
            ],
            True,
        )
        self.assertIs(
            compute_facts(inputs, 'stale-digest')[
                'canonical_digest_recomputed'
            ],
            False,
        )

    def test_wire_fields_require_exact_builtin_containers_and_strings(self):
        for value in (
            SpoofList(list(SUBJECT_CLAIMS)),
            tuple(SUBJECT_CLAIMS),
            [SpoofStr(SUBJECT_CLAIMS[0])] + list(SUBJECT_CLAIMS[1:]),
            [1] + list(SUBJECT_CLAIMS[1:]),
        ):
            with self.subTest(value=type(value).__name__):
                inputs = contract_inputs()
                inputs['subject_claims'] = value
                facts = compute_facts(inputs)
                self.assertIs(facts['subject_claims_parsed'], False)

    def test_inputs_must_be_a_plain_dictionary(self):
        for value in (SpoofDict(contract_inputs()), [], 'inputs'):
            with self.subTest(value=type(value).__name__):
                facts = compute_facts(value)
                self.assertIs(
                    facts['stage5_serialization_scope_holds'], False
                )
                self.assertTrue(facts['errors'])


class WireSerializationCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate_for()

    def test_direct_and_trusted_base_checkers_agree(self):
        for report in (
            ip.check_stage5_wire_serialization_proof(self.certificate),
            ip.check_certificate_by_trusted_base(self.certificate),
            ip.check_certificate_by_trusted_base(
                self.certificate, self.certificate.inputs_hash
            ),
        ):
            self.assertTrue(report.is_valid, report.errors)
            self.assertTrue(report.claim_holds, report.errors)

    def test_attestation_argument_is_not_forwarded_to_this_claim(self):
        report = ip.check_certificate_by_trusted_base(
            self.certificate, native_attestation=object()
        )
        self.assertTrue(report.is_valid, report.errors)
        with self.assertRaises(TypeError):
            ip.check_stage5_wire_serialization_proof(
                self.certificate, native_attestation=object()
            )

    def test_false_or_missing_facts_are_rejected(self):
        for field in FACTS:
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

    def test_declared_flags_and_public_pins_cannot_change_acceptance(self):
        accepted = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.update(
                    {
                        'library_sha256': (
                            ip.STAGE5_NATIVE_BUILD_PIN.library_sha256
                        ),
                        'exported_symbols': list(
                            ip.STAGE5_NATIVE_BUILD_PIN.exported_symbols
                        ),
                    }
                ),
            ),
        )
        self.assertTrue(
            ip.check_certificate_by_trusted_base(accepted).is_valid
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
        inputs = contract_inputs()
        for field in FACTS:
            inputs[field] = True
        inputs['unknown'] = SpoofList([])
        certificate = ip.Certificate(
            claim=ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash='dummy-hash',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_plain_wire_mapping_and_fields_are_rejected(self):
        inputs = contract_inputs()
        for field in FACTS:
            inputs[field] = True
        for proof_inputs in (
            SpoofDict(inputs),
            dict(inputs, subject_claims=SpoofList(inputs['subject_claims'])),
            dict(
                inputs,
                declared_checkers=[
                    SpoofStr(DECLARED_CHECKERS[0])
                ] + list(DECLARED_CHECKERS[1:]),
            ),
        ):
            certificate = ip.Certificate(
                claim=ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM,
                proof={'inputs': proof_inputs},
                checker_version=ip.CERTIFICATE_CHECKER_VERSION,
                inputs_hash='dummy-hash',
            )
            report = ip.check_certificate_by_trusted_base(certificate)
            self.assertFalse(report.is_valid)
            self.assertIn(WIRE_VALUE_ERROR, ' '.join(report.errors))

    def test_non_plain_envelope_objects_are_rejected(self):
        for certificate in (
            CertificateSubclass(
                claim=self.certificate.claim,
                proof=self.certificate.proof,
                checker_version=self.certificate.checker_version,
                inputs_hash=self.certificate.inputs_hash,
            ),
            StatefulEnvelope(self.certificate),
        ):
            with self.subTest(type=type(certificate).__name__):
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
        for field, value in (
            ('claim', SpoofStr(ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM)),
            ('checker_version', SpoofStr('other')),
            ('inputs_hash', SpoofStr('stale')),
        ):
            foreign = ip.Certificate(
                claim=value if field == 'claim' else self.certificate.claim,
                proof=self.certificate.proof,
                checker_version=(
                    value if field == 'checker_version'
                    else self.certificate.checker_version
                ),
                inputs_hash=(
                    value if field == 'inputs_hash'
                    else self.certificate.inputs_hash
                ),
            )
            report = ip.check_certificate_by_trusted_base(foreign)
            self.assertFalse(report.is_valid)

    def test_stale_hash_foreign_claim_and_version_are_rejected(self):
        stale = ip.Certificate(
            claim=self.certificate.claim,
            proof=self.certificate.proof,
            checker_version=self.certificate.checker_version,
            inputs_hash='stale-hash',
        )
        self.assertFalse(
            ip.check_certificate_by_trusted_base(stale).is_valid
        )
        foreign = ip.Certificate(
            claim=ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
            proof=self.certificate.proof,
            checker_version=self.certificate.checker_version,
            inputs_hash=self.certificate.inputs_hash,
        )
        self.assertFalse(
            ip.check_certificate_by_trusted_base(foreign).is_valid
        )
        wrong_version = ip.Certificate(
            claim=self.certificate.claim,
            proof=self.certificate.proof,
            checker_version='other',
            inputs_hash=self.certificate.inputs_hash,
        )
        self.assertFalse(
            ip.check_certificate_by_trusted_base(wrong_version).is_valid
        )


if __name__ == '__main__':
    unittest.main()
