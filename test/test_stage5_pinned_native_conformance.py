"""Tests for the WP-5 strict C5 pinned native-conformance slice."""

from dataclasses import replace
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'native_attestation_matches_pin',
    'native_wire_parsed',
    'positive_format_parameters',
    'attestation_inputs_match_wire',
    'native_endpoints_match_mirror',
    'outward_enclosure_holds',
    'stage5_pinned_native_conformance_holds',
)
EXCLUDED_CLAIMS = (
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'full_binary64_conformance',
    'compiled_fenv_conformance',
    'out_of_range_overflow_enclosure',
    'stage5_extracted_kernel_implementation',
)
PIN = ip.STAGE5_NATIVE_BUILD_PIN


class SpoofInt(int):
    def __eq__(self, other):
        return True

    def __lt__(self, other):
        return False

    def __le__(self, other):
        return True


class SpoofStr(str):
    __hash__ = str.__hash__

    def __eq__(self, other):
        return True


class SpoofDict(dict):
    def items(self):
        return iter(())

    def keys(self):
        return iter(())

    def values(self):
        return iter(())


def payload(unit_den=10, steps=10, numerator=1, denominator=3):
    """Return one exact wire payload with recomputed native endpoints."""
    from fractions import Fraction
    scaled = Fraction(numerator, denominator) * unit_den
    down = max(-steps, min(steps, scaled.numerator // scaled.denominator))
    ceil = -((-scaled.numerator) // scaled.denominator)
    up = max(-steps, min(steps, ceil))
    return {
        'unit_den': unit_den,
        'steps': steps,
        'numerator': numerator,
        'denominator': denominator,
        'down_scaled': down,
        'up_scaled': up,
    }


def attestation(wire=None, **overrides):
    """Build a pinned native attestation matching the wire payload."""
    wire = payload() if wire is None else wire
    values = {
        'library_sha256': PIN.library_sha256,
        'exported_symbols': PIN.exported_symbols,
        'unit_den': wire['unit_den'],
        'steps': wire['steps'],
        'numerator': wire['numerator'],
        'denominator': wire['denominator'],
        'native_down_scaled': wire['down_scaled'],
        'native_up_scaled': wire['up_scaled'],
    }
    values.update(overrides)
    return ip.Stage5NativeAttestation(**values)


def certificate(wire=None, native=None):
    """Recompute facts and build the certificate."""
    wire = payload() if wire is None else wire
    native = attestation(wire) if native is None else native
    specification = ip.stage5_pinned_native_conformance_spec_facts()
    inputs = dict(wire)
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    facts = ip.stage5_pinned_native_conformance_facts(inputs, native)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class PinnedNativeConformanceExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM,
            ip.stage5_pinned_native_conformance_spec_facts,
            ip.stage5_pinned_native_conformance_facts,
            ip.check_stage5_pinned_native_conformance_proof,
        ):
            self.assertIsNotNone(exported)

    def test_spec_boundary(self):
        specification = ip.stage5_pinned_native_conformance_spec_facts()
        self.assertEqual(
            ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM,
            'kernel.stage5_pinned_native_conformance.v1',
        )
        self.assertNotIn(
            'verified', ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'stage5_pinned_native_endpoints_match_mirror',
        )
        self.assertEqual(
            specification['conclusion'], 'stage5_pinned_native_conformance'
        )
        self.assertEqual(tuple(specification['checked_facts']), CHECKED_FACTS)
        self.assertEqual(
            tuple(specification['excluded_claims']), EXCLUDED_CLAIMS
        )
        self.assertNotIn('verified_compiled_kernel', EXCLUDED_CLAIMS)

    def test_trusted_base_registers_the_slice(self):
        checkers = ip.trusted_base_checkers()
        self.assertIs(
            checkers[ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM],
            ip.check_stage5_pinned_native_conformance_proof,
        )
        self.assertIn(
            ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM,
            ip.trusted_base_claims(),
        )


class PinnedNativeConformanceFacts(unittest.TestCase):
    def test_valid_payloads_recompute_every_fact(self):
        for wire in (
            payload(10, 10, 1, 3),
            payload(4, 4, 3, 4),
            payload(8, 8, -5, 8),
            payload(2, 2, 0, 1),
        ):
            with self.subTest(wire=wire):
                facts = ip.stage5_pinned_native_conformance_facts(
                    {**wire,
                     'theorem_name': 'x',
                     'external_hypotheses': [],
                     'checked_facts': [],
                     'excluded_claims': [],
                     'conclusion': 'x'},
                    attestation(wire),
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIs(facts[field], True, field)

    def test_missing_attestation_is_rejected(self):
        facts = ip.stage5_pinned_native_conformance_facts(payload(), None)
        self.assertIn('attestation', ' '.join(facts['errors']))
        self.assertIs(
            facts['stage5_pinned_native_conformance_holds'], False
        )

    def test_wrong_digest_or_symbols_is_rejected(self):
        for change in (
            {'library_sha256': '0' * 64},
            {'exported_symbols': ('wrong',)},
        ):
            with self.subTest(change=change):
                facts = ip.stage5_pinned_native_conformance_facts(
                    payload(), attestation(**change)
                )
                self.assertTrue(facts['errors'])
                self.assertIs(
                    facts['stage5_pinned_native_conformance_holds'], False
                )

    def test_attestation_inputs_must_match_wire(self):
        facts = ip.stage5_pinned_native_conformance_facts(
            payload(), attestation(unit_den=99)
        )
        self.assertIs(facts['attestation_inputs_match_wire'], False)
        self.assertEqual(
            facts['errors'], ('attestation inputs do not match the wire',)
        )

    def test_native_endpoints_must_match_mirror(self):
        facts = ip.stage5_pinned_native_conformance_facts(
            payload(), attestation(native_down_scaled=99)
        )
        self.assertIs(facts['native_endpoints_match_mirror'], False)
        self.assertIs(
            facts['stage5_pinned_native_conformance_holds'], False
        )

    def test_out_of_range_value_is_rejected(self):
        facts = ip.stage5_pinned_native_conformance_facts(
            payload(1, 1, 3, 1), attestation(payload(1, 1, 3, 1))
        )
        self.assertIs(facts['outward_enclosure_holds'], False)
        self.assertIs(
            facts['stage5_pinned_native_conformance_holds'], False
        )

    def test_wire_tampering_is_rejected(self):
        wire = payload()
        wire['down_scaled'] = 99
        facts = ip.stage5_pinned_native_conformance_facts(
            wire, attestation()
        )
        self.assertIs(facts['native_endpoints_match_mirror'], False)

    def test_nonpositive_parameters_are_rejected(self):
        facts = ip.stage5_pinned_native_conformance_facts(
            {'unit_den': 0, 'steps': 1, 'numerator': 0,
             'denominator': 1, 'down_scaled': 0, 'up_scaled': 0},
            attestation({'unit_den': 0, 'steps': 1, 'numerator': 0,
                         'denominator': 1, 'down_scaled': 0,
                         'up_scaled': 0}),
        )
        self.assertIs(facts['positive_format_parameters'], False)

    def test_non_builtin_integers_are_rejected(self):
        wire = payload()
        wire['steps'] = SpoofInt(10)
        facts = ip.stage5_pinned_native_conformance_facts(
            wire, attestation()
        )
        self.assertTrue(facts['errors'])

    def test_int64_range_is_enforced(self):
        wire = payload()
        wire['numerator'] = 1 << 63
        facts = ip.stage5_pinned_native_conformance_facts(
            wire, attestation()
        )
        self.assertIn('Int64', ' '.join(facts['errors']))


class PinnedNativeConformanceContracts(unittest.TestCase):
    def test_trusted_base_accepts_with_attestation(self):
        certificate_ = certificate()
        report = ip.check_certificate_by_trusted_base(
            certificate_, native_attestation=attestation()
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds, report.errors)

    def test_trusted_base_rejects_without_attestation(self):
        report = ip.check_certificate_by_trusted_base(certificate())
        self.assertFalse(report.is_valid)

    def test_direct_checker_matches_trusted_base(self):
        certificate_ = certificate()
        direct = ip.check_stage5_pinned_native_conformance_proof(
            certificate_, native_attestation=attestation()
        )
        trusted = ip.check_certificate_by_trusted_base(
            certificate_, native_attestation=attestation()
        )
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_expected_hash_forwarding(self):
        certificate_ = certificate()
        report = ip.check_certificate_by_trusted_base(
            certificate_,
            certificate_.inputs_hash,
            native_attestation=attestation(),
        )
        self.assertTrue(report.is_valid, report.errors)

    def test_false_or_missing_facts_are_rejected(self):
        for field in CHECKED_FACTS:
            with self.subTest(field=field):
                inputs = dict(certificate().proof['inputs'])
                inputs[field] = False
                mutated = ip.Certificate(
                    claim=certificate().claim,
                    proof={'inputs': inputs},
                    checker_version=ip.CERTIFICATE_CHECKER_VERSION,
                    inputs_hash=ip.canonical_digest(inputs),
                )
                report = ip.check_certificate_by_trusted_base(
                    mutated, native_attestation=attestation()
                )
                self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        report = ip.check_certificate_by_trusted_base(
            replace(certificate(), inputs_hash='stale'),
            native_attestation=attestation(),
        )
        self.assertFalse(report.is_valid)

    def test_other_claim_is_rejected(self):
        report = ip.check_certificate_by_trusted_base(
            replace(certificate(), claim='kernel.other.v1'),
            native_attestation=attestation(),
        )
        self.assertFalse(report.is_valid)

    def test_subclassed_wire_is_rejected(self):
        inputs = dict(certificate().proof['inputs'])
        inputs['unit_den'] = SpoofDict({'x': 1})
        mutated = ip.Certificate(
            claim=certificate().claim,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(
            mutated, native_attestation=attestation()
        )
        self.assertFalse(report.is_valid)

    def test_boundary_keeps_broader_non_claims(self):
        boundary = ip.trusted_base_boundary_facts()
        for token in (
            'verified_compiled_kernel',
            'extracted_c_binary_conformance',
            'stage5_extracted_kernel_implementation',
        ):
            self.assertIn(token, boundary['excluded_claims'])


if __name__ == '__main__':
    unittest.main()
