"""Tests for the WP-5 bridge-role boundary slice."""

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
    'declared_roles_parsed',
    'registered_checkers_match_roles',
    'compiled_conformance_excluded',
    'declared_roles_match_recomputation',
    'stage5_bridge_role_holds',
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
REMOVED_HYPOTHESIS = (
    'cython_conformance_is_a_regression_bridge_not_a_kernel_proof'
)
BOUNDARY_HYPOTHESES = (
    'legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path',
    'other_transcendental_paths_are_outside_machine_checked_kernel_scope',
)
WIRE_VALUE_ERROR = (
    'stage5 bridge role checker inputs must use plain built-in wire values'
)


class SpoofStr(str):
    """String subclass whose equality operator always succeeds."""

    __hash__ = str.__hash__

    def __eq__(self, other):
        return True


class SpoofList(list):
    """List subclass whose equality operator always succeeds."""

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


class CertificateSubclass(ip.Certificate):
    """Certificate subclass that must not be accepted by the checker."""


class StatefulEnvelope:
    """Object whose string fields change after the first read."""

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
    specification = ip.stage5_bridge_role_spec_facts()
    inputs = {
        'theorem_name': specification['theorem_name'],
        'external_hypotheses': list(specification['external_hypotheses']),
        'checked_facts': list(specification['checked_facts']),
        'excluded_claims': list(specification['excluded_claims']),
        'conclusion': specification['conclusion'],
        'subject_claims': [
            ip.KERNEL_BRIDGE_CLAIM,
            ip.KERNEL_STAGE5_REFERENCE_CLAIM,
        ],
        'declared_roles': ['regression_bridge', 'reference_oracle'],
    }
    return inputs


def compute_facts(inputs):
    facts = ip.stage5_bridge_role_facts(inputs)
    return facts


def certificate_for(mutate=None):
    inputs = contract_inputs()
    facts = compute_facts(inputs)
    for field in FACTS:
        inputs[field] = facts.get(field, False)
    if mutate is not None:
        mutate(inputs)
    return ip.Certificate(
        claim=ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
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


class BridgeRoleExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
            ip.stage5_bridge_role_spec_facts,
            ip.stage5_bridge_role_facts,
            ip.check_stage5_bridge_role_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM
        self.assertEqual(claim, 'kernel.stage5_bridge_role.v1')
        self.assertNotIn('verified', claim)
        specification = ip.stage5_bridge_role_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'stage5_bridge_claims_are_not_kernel_conformance_proofs',
        )
        self.assertEqual(
            specification['conclusion'],
            'stage5_bridge_claims_are_not_kernel_conformance_proofs',
        )
        self.assertEqual(tuple(specification['checked_facts']), FACTS)
        self.assertEqual(tuple(specification['excluded_claims']), EXCLUDED)

    def test_trusted_base_registers_the_slice_without_dispatch_change(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM],
            ip.check_stage5_bridge_role_proof,
        )
        self.assertIn(
            ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
            ip.trusted_base_claims(),
        )
        signature = inspect.signature(ip.check_stage5_bridge_role_proof)
        self.assertEqual(
            tuple(signature.parameters),
            ('certificate', 'expected_inputs_hash'),
        )
        self.assertNotIn('native_attestation', signature.parameters)

    def test_public_boundary_drops_only_the_broad_hypothesis(self):
        boundary = ip.trusted_base_boundary_facts()
        self.assertEqual(
            tuple(boundary['external_hypotheses']), BOUNDARY_HYPOTHESES
        )
        self.assertNotIn(
            REMOVED_HYPOTHESIS, boundary['external_hypotheses']
        )
        self.assertEqual(len(ip.ORACLE_NON_CLAIMS), 5)

    def test_lean_theorem_records_only_the_finite_axiom(self):
        theorem = (
            source_root() / 'proofs' / 'kernel' / 'Stage5BridgeRole.lean'
        ).read_text(encoding='utf-8')
        self.assertIn(
            'theorem stage5_bridge_claims_are_not_kernel_conformance_proofs',
            theorem,
        )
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
            if item['theorem_id'] == 'kernel.stage5_bridge_role.v1'
        )
        self.assertEqual(theorem_entry['trusted_axioms'], ['propext'])

    def test_post_does_not_reintroduce_the_removed_token(self):
        post = (
            source_root() / 'proofs' / 'POST_STAGE6_BRIDGE_ROLE.md'
        ).read_text(encoding='utf-8')
        self.assertNotIn(REMOVED_HYPOTHESIS, post)
        self.assertIn(ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM, post)


class BridgeRoleFacts(unittest.TestCase):
    def test_valid_subject_claims_recompute_every_fact(self):
        facts = compute_facts(contract_inputs())
        self.assertEqual(facts['errors'], ())
        for field in FACTS:
            self.assertIs(facts[field], True, field)

    def test_wrong_or_shortened_subject_claims_are_rejected(self):
        for subject in (
            ['kernel.cython_conformance_bridge.v1'],
            [
                ip.KERNEL_STAGE5_REFERENCE_CLAIM,
                ip.KERNEL_BRIDGE_CLAIM,
            ],
            ['cython_conformance_bridge', 'stage5_reference_rounding'],
            [ip.KERNEL_BRIDGE_CLAIM, 'kernel.other.v1'],
        ):
            with self.subTest(subject=subject):
                inputs = contract_inputs()
                inputs['subject_claims'] = subject
                facts = compute_facts(inputs)
                self.assertIs(facts['subject_claims_parsed'], False)
                self.assertIs(facts['stage5_bridge_role_holds'], False)

    def test_conformance_or_wrong_roles_are_rejected(self):
        for roles in (
            ['kernel_conformance_proof', 'reference_oracle'],
            ['regression_bridge', 'kernel_conformance_proof'],
            ['reference_oracle', 'regression_bridge'],
            ['regression_bridge'],
        ):
            with self.subTest(roles=roles):
                inputs = contract_inputs()
                inputs['declared_roles'] = roles
                facts = compute_facts(inputs)
                self.assertIs(facts['declared_roles_parsed'], False)
                self.assertIs(facts['declared_roles_match_recomputation'], False)
                self.assertIs(facts['stage5_bridge_role_holds'], False)

    def test_registry_checker_drift_is_detected(self):
        inputs = contract_inputs()
        with mock.patch.dict(
            proof_carrying._TRUSTED_BASE_CHECKERS,
            {ip.KERNEL_BRIDGE_CLAIM: ip.check_stage5_reference_proof},
        ):
            facts = compute_facts(inputs)
        self.assertIs(facts['registered_checkers_match_roles'], False)
        self.assertIs(facts['stage5_bridge_role_holds'], False)
        self.assertTrue(facts['errors'])

    def test_missing_compiled_conformance_exclusion_is_detected(self):
        inputs = contract_inputs()
        changed = dict(ip.trusted_base_boundary_facts())
        changed['excluded_claims'] = tuple(
            token
            for token in changed['excluded_claims']
            if token != 'verified_compiled_kernel'
        )
        with mock.patch.object(
            proof_carrying, 'trusted_base_boundary_facts', return_value=changed
        ):
            facts = compute_facts(inputs)
        self.assertIs(facts['compiled_conformance_excluded'], False)
        self.assertIs(facts['stage5_bridge_role_holds'], False)

    def test_wire_fields_require_exact_builtin_containers_and_strings(self):
        for value in (
            SpoofList(
                [ip.KERNEL_BRIDGE_CLAIM, ip.KERNEL_STAGE5_REFERENCE_CLAIM]
            ),
            (ip.KERNEL_BRIDGE_CLAIM, ip.KERNEL_STAGE5_REFERENCE_CLAIM),
            [SpoofStr(ip.KERNEL_BRIDGE_CLAIM), ip.KERNEL_STAGE5_REFERENCE_CLAIM],
            [1, ip.KERNEL_STAGE5_REFERENCE_CLAIM],
        ):
            with self.subTest(value=type(value).__name__):
                inputs = contract_inputs()
                inputs['subject_claims'] = value
                facts = compute_facts(inputs)
                self.assertIs(facts['subject_claims_parsed'], False)
        for value in (
            SpoofList(['regression_bridge', 'reference_oracle']),
            ('regression_bridge', 'reference_oracle'),
            [SpoofStr('regression_bridge'), 'reference_oracle'],
            ['regression_bridge', 2],
        ):
            with self.subTest(value=type(value).__name__):
                inputs = contract_inputs()
                inputs['declared_roles'] = value
                facts = compute_facts(inputs)
                self.assertIs(facts['declared_roles_parsed'], False)

    def test_inputs_must_be_a_plain_dictionary(self):
        for value in (SpoofDict(contract_inputs()), [], 'inputs'):
            with self.subTest(value=type(value).__name__):
                facts = compute_facts(value)
                self.assertIs(facts['stage5_bridge_role_holds'], False)
                self.assertTrue(facts['errors'])


class BridgeRoleCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate_for()

    def test_direct_and_trusted_base_checkers_agree(self):
        for report in (
            ip.check_stage5_bridge_role_proof(self.certificate),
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
            ip.check_stage5_bridge_role_proof(
                self.certificate, native_attestation=object()
            )

    def test_false_or_missing_facts_are_rejected(self):
        for field in FACTS:
            with self.subTest(field=field):
                false_certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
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
            lambda inputs: inputs.__setitem__(
                'declared_roles_match_recomputation', False
            ),
        )
        report = ip.check_certificate_by_trusted_base(spoofed)
        self.assertFalse(report.is_valid)
        self.assertIn('must be true', ' '.join(report.errors))

    def test_public_pin_fields_cannot_replace_the_checked_invariant(self):
        copied = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.update(
                {
                    'library_sha256': (
                        ip.STAGE5_NATIVE_BUILD_PIN.library_sha256
                    ),
                    'exported_symbols': list(
                        ip.STAGE5_NATIVE_BUILD_PIN.exported_symbols
                    ),
                }
            ),
        )
        self.assertTrue(ip.check_certificate_by_trusted_base(copied).is_valid)
        missing = recompute_certificate(
            self.certificate,
            lambda inputs: [inputs.pop(field) for field in FACTS],
        )
        report = ip.check_certificate_by_trusted_base(missing)
        self.assertFalse(report.is_valid)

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
            claim=ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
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
                declared_roles=[SpoofStr('regression_bridge'), 'reference_oracle'],
            ),
        ):
            certificate = ip.Certificate(
                claim=ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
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
            ('claim', SpoofStr(ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM)),
            ('checker_version', SpoofStr('other')),
            ('inputs_hash', SpoofStr('stale')),
        ):
            foreign = ip.Certificate(
                claim=field == 'claim' and value or self.certificate.claim,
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
        foreign_claim = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'theorem_name', 'foreign_theorem'
            ),
        )
        self.assertFalse(
            ip.check_certificate_by_trusted_base(foreign_claim).is_valid
        )
        foreign = ip.Certificate(
            claim='kernel.stage5_bridge_role_other.v1',
            proof=self.certificate.proof,
            checker_version=self.certificate.checker_version,
            inputs_hash=self.certificate.inputs_hash,
        )
        report = ip.check_certificate_by_trusted_base(foreign)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_expected_inputs_hash_is_forwarded(self):
        accepted = ip.check_certificate_by_trusted_base(
            self.certificate, self.certificate.inputs_hash
        )
        self.assertTrue(accepted.is_valid, accepted.errors)
        rejected = ip.check_certificate_by_trusted_base(
            self.certificate, '0' * 64
        )
        self.assertFalse(rejected.is_valid)
        self.assertIn('expected inputs', ' '.join(rejected.errors))

    def test_non_plain_expected_hash_is_rejected(self):
        expected = SpoofStr(self.certificate.inputs_hash)
        for report in (
            ip.check_certificate_by_trusted_base(self.certificate, expected),
            ip.check_stage5_bridge_role_proof(self.certificate, expected),
        ):
            self.assertFalse(report.is_valid)
            self.assertIn(
                'expected_inputs_hash must be a plain built-in string',
                ' '.join(report.errors),
            )


if __name__ == '__main__':
    unittest.main()
