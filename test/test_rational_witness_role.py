"""Tests for the WP-6 rational-witness role boundary slice."""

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
    'declared_roles_match_recomputation',
    'boundary_scope_narrowed',
    'transcendental_exclusions_preserved',
    'exact_wire_normalized',
    'canonical_digest_recomputed',
    'rational_witness_role_holds',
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
    ip.EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
    ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM,
    ip.COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
    ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
)
DECLARED_CHECKERS = (
    'check_exp_rational_witness_enclosure_proof',
    'check_log_artanh_tail_witness_enclosure_proof',
    'check_cos_rational_witness_enclosure_proof',
    'check_sin_rational_witness_enclosure_proof',
)
ROLES = (
    'exp_mathlib_bound',
    'log_artanh_tail',
    'cos_alternating_tail',
    'sin_alternating_tail',
)
FORBIDDEN_ROLE = 'unproved_transcendental_enclosure'
NARROWED_HYPOTHESIS = (
    'other_transcendental_paths_are_outside_machine_checked_kernel_scope'
)
BROAD_HYPOTHESIS = (
    'rational_enclosures_for_exp_log_sin_and_cos_are_sound'
)
BOUNDARY_EXCLUSIONS = (
    'machine_checked_transcendental_theorems',
    'verified_compiled_kernel',
    'solver_decides_its_own_acceptance',
    'full_binary64_conformance',
    'compiled_fenv_conformance',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
    'stage5_extracted_kernel_implementation',
    'extracted_c_binary_conformance',
)
WIRE_VALUE_ERROR = (
    'rational witness role inputs must use plain built-in wire values'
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
    specification = ip.rational_witness_role_spec_facts()
    return {
        'theorem_name': specification['theorem_name'],
        'external_hypotheses': list(specification['external_hypotheses']),
        'checked_facts': list(specification['checked_facts']),
        'excluded_claims': list(specification['excluded_claims']),
        'conclusion': specification['conclusion'],
        'subject_claims': list(SUBJECT_CLAIMS),
        'declared_checkers': list(DECLARED_CHECKERS),
        'declared_roles': list(ROLES),
    }


def compute_facts(inputs, expected_inputs_hash=None):
    if expected_inputs_hash is None:
        expected_inputs_hash = ip.canonical_digest(inputs)
    return ip.rational_witness_role_facts(inputs, expected_inputs_hash)


def certificate_for(mutate=None):
    inputs = contract_inputs()
    facts = compute_facts(inputs)
    for field in FACTS:
        inputs[field] = facts.get(field, False)
    if mutate is not None:
        mutate(inputs)
    return ip.Certificate(
        claim=ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM,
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


class RationalWitnessRoleExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM,
            ip.rational_witness_role_spec_facts,
            ip.rational_witness_role_facts,
            ip.check_rational_witness_role_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_scoped_boundary(self):
        claim = ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM
        self.assertEqual(claim, 'kernel.rational_witness_role.v1')
        self.assertNotIn('verified', claim)
        specification = ip.rational_witness_role_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'wp4_rational_witness_claims_are_not_'
            'unproved_transcendental_enclosures',
        )
        self.assertEqual(
            specification['conclusion'], specification['theorem_name']
        )
        self.assertEqual(tuple(specification['checked_facts']), FACTS)
        self.assertEqual(tuple(specification['excluded_claims']), EXCLUDED)

    def test_trusted_base_registers_the_slice_without_dispatch_change(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM],
            ip.check_rational_witness_role_proof,
        )
        for claim, checker in zip(SUBJECT_CLAIMS, DECLARED_CHECKERS):
            self.assertIs(checkers[claim], getattr(proof_carrying, checker))
        self.assertIn(
            ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM, ip.trusted_base_claims()
        )
        signature = inspect.signature(ip.check_rational_witness_role_proof)
        self.assertEqual(
            tuple(signature.parameters),
            ('certificate', 'expected_inputs_hash'),
        )
        self.assertNotIn('native_attestation', signature.parameters)

    def test_public_boundary_records_only_a_scope_declaration(self):
        boundary = ip.trusted_base_boundary_facts()
        self.assertIn(NARROWED_HYPOTHESIS, boundary['external_hypotheses'])
        self.assertNotIn(BROAD_HYPOTHESIS, boundary['external_hypotheses'])
        for token in BOUNDARY_EXCLUSIONS:
            self.assertIn(token, boundary['excluded_claims'])
        self.assertEqual(len(ip.ORACLE_NON_CLAIMS), 5)

    def test_lean_theorem_is_only_a_finite_role_classification(self):
        theorem = (
            source_root()
            / 'proofs'
            / 'kernel'
            / 'RationalWitnessRole.lean'
        ).read_text(encoding='utf-8')
        self.assertIn(
            'theorem '
            'wp4_rational_witness_claims_are_not_'
            'unproved_transcendental_enclosures',
            theorem,
        )
        self.assertIn('finite role classification only', theorem)
        self.assertIn('not a proof of transcendental soundness', theorem)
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
            if item['theorem_id'] == 'kernel.rational_witness_role.v1'
        )
        self.assertEqual(theorem_entry['trusted_axioms'], ['propext'])

    def test_post_does_not_reintroduce_the_broad_token_as_an_assumption(self):
        post = (
            source_root()
            / 'proofs'
            / 'POST_STAGE6_RATIONAL_WITNESS_ROLE.md'
        ).read_text(encoding='utf-8')
        self.assertIn(ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM, post)
        self.assertIn('finite role classification only', post)
        self.assertIn(NARROWED_HYPOTHESIS, post)


class RationalWitnessRoleFacts(unittest.TestCase):
    def test_valid_subject_recomputes_every_fact(self):
        facts = compute_facts(contract_inputs())
        self.assertEqual(facts['errors'], ())
        for field in FACTS:
            self.assertIs(facts[field], True, field)

    def test_wrong_shortened_or_reordered_claims_are_rejected(self):
        for subject in (
            [ip.EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM],
            list(reversed(SUBJECT_CLAIMS)),
            ['exp', 'log', 'cos', 'sin'],
            list(SUBJECT_CLAIMS[:3]) + [ip.KERNEL_BRIDGE_CLAIM],
        ):
            with self.subTest(subject=subject):
                inputs = contract_inputs()
                inputs['subject_claims'] = subject
                facts = compute_facts(inputs)
                self.assertIs(facts['subject_claims_parsed'], False)
                self.assertIs(
                    facts['rational_witness_role_holds'], False
                )

    def test_wrong_or_reordered_checkers_are_rejected(self):
        for declared in (
            [DECLARED_CHECKERS[0]],
            list(reversed(DECLARED_CHECKERS)),
            ['check_kernel_bridge_proof'] + list(DECLARED_CHECKERS[1:]),
        ):
            with self.subTest(declared=declared):
                inputs = contract_inputs()
                inputs['declared_checkers'] = declared
                facts = compute_facts(inputs)
                self.assertIs(facts['declared_checkers_parsed'], False)
                self.assertIs(facts['rational_witness_role_holds'], False)

    def test_wrong_or_forbidden_roles_are_rejected(self):
        for roles in (
            [ROLES[0]],
            list(reversed(ROLES)),
            [FORBIDDEN_ROLE] + list(ROLES[1:]),
            list(ROLES[:3]),
        ):
            with self.subTest(roles=roles):
                inputs = contract_inputs()
                inputs['declared_roles'] = roles
                facts = compute_facts(inputs)
                self.assertIs(
                    facts['declared_roles_match_recomputation'], False
                )
                self.assertIs(facts['rational_witness_role_holds'], False)

    def test_registry_checker_drift_is_detected(self):
        inputs = contract_inputs()
        wrong_checkers = (
            proof_carrying.check_cos_rational_witness_enclosure_proof,
            proof_carrying.check_exp_rational_witness_enclosure_proof,
            proof_carrying.check_sin_rational_witness_enclosure_proof,
            proof_carrying.check_log_artanh_tail_witness_enclosure_proof,
        )
        wrapper = lambda certificate, expected_inputs_hash=None: (  # noqa: E731
            proof_carrying.check_exp_rational_witness_enclosure_proof(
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
                        facts['rational_witness_role_holds'], False
                    )

    def test_boundary_scope_drift_is_detected(self):
        inputs = contract_inputs()
        live = ip.trusted_base_boundary_facts()['external_hypotheses']
        for hypotheses in (
            tuple(h for h in live if h != NARROWED_HYPOTHESIS),
            live + (BROAD_HYPOTHESIS,),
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
                self.assertIs(facts['rational_witness_role_holds'], False)

    def test_exclusion_drift_is_detected(self):
        inputs = contract_inputs()
        for token in BOUNDARY_EXCLUSIONS:
            with self.subTest(token=token):
                changed = dict(ip.trusted_base_boundary_facts())
                changed['excluded_claims'] = tuple(
                    item for item in changed['excluded_claims']
                    if item != token
                )
                with mock.patch.object(
                    proof_carrying,
                    'trusted_base_boundary_facts',
                    return_value=changed,
                ):
                    facts = compute_facts(inputs)
                self.assertIs(
                    facts['transcendental_exclusions_preserved'], False
                )
                self.assertIs(facts['rational_witness_role_holds'], False)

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
                self.assertIs(facts['rational_witness_role_holds'], False)
                self.assertTrue(facts['errors'])


class RationalWitnessRoleCertificates(unittest.TestCase):
    def setUp(self):
        self.certificate = certificate_for()

    def test_direct_and_trusted_base_checkers_agree(self):
        for report in (
            ip.check_rational_witness_role_proof(self.certificate),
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
            ip.check_rational_witness_role_proof(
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

    def test_non_empty_external_hypotheses_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'external_hypotheses', [NARROWED_HYPOTHESIS]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('external_hypotheses', ' '.join(report.errors))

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
            claim=ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM,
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
                claim=ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM,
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
            ('claim', SpoofStr(ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM)),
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
