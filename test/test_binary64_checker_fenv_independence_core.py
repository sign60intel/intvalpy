"""Tests for WP-3 checker-context independence in the binary64 model."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'bits_parsed',
    'declared_verdict_parsed',
    'pure_wire_fields_only',
    'reserved_pattern_verdict_recomputed',
    'declared_verdict_matches',
    'no_fenv_fields',
    'no_compiled_context_fields',
    'no_numeric_decode_fields',
    'context_independence_recorded',
    'binary64_checker_fenv_independence_holds',
)

class SpoofVerdict(str):
    """String subclass whose equality operator always succeeds."""

    __hash__ = str.__hash__

    def __eq__(self, other):
        return True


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


class SpoofDict(dict):
    """Mapping subclass whose containment and views hide forbidden fields."""

    def __contains__(self, key):
        return False

    def items(self):
        return iter(())

    def keys(self):
        return iter(())

    def values(self):
        return iter(())


FORBIDDEN_FIELDS = (
    'fenv',
    'rounding_mode',
    'roundingMode',
    'exception_flags',
    'exception_flag',
    'exceptionFlags',
    'compiled_context',
    'llvm_context',
    'cython_context',
    'interfaceTag',
    'value',
    'finite_value',
    'rational_value',
    'decode',
    'real_double',
    'float_value',
)


def bits(exponent, mantissa, sign=False):
    """Return a binary64 bit-container wire dictionary."""
    return {'sign': sign, 'exponent': exponent, 'mantissa': mantissa}


def witness_payload(exponent=2047, mantissa=0):
    """Return a valid wire payload for the declared verdict."""
    verdict = 'accept' if exponent == 2047 else 'reject'
    return {'bits': bits(exponent, mantissa), 'declared_verdict': verdict}


def contract_inputs(payload):
    """Attach the declared contract fields to a wire payload."""
    inputs = copy.deepcopy(payload)
    specification = ip.binary64_checker_fenv_independence_spec_facts()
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
    facts = ip.binary64_checker_fenv_independence_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts.get(field, False)
    return ip.Certificate(
        claim=ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class Binary64CheckerFenvIndependenceExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM,
            ip.binary64_checker_fenv_independence_spec_facts,
            ip.binary64_checker_fenv_independence_facts,
            ip.check_binary64_checker_fenv_independence_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_independence_boundary(self):
        claim = ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM
        self.assertEqual(
            claim, 'kernel.binary64_checker_fenv_independence.v1'
        )
        self.assertNotIn('verified', claim)
        specification = ip.binary64_checker_fenv_independence_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'binary64_checker_fenv_independence',
        )
        self.assertEqual(len(specification['checked_facts']), 10)
        excluded = specification['excluded_claims']
        self.assertEqual(len(excluded), 45)
        self.assertEqual(len(set(excluded)), 45)
        for non_claim in (
            'IEEE_754_rounding',
            'verified_compiled_kernel',
            'compiled_fenv_conformance',
            'rounding_mode_conformance',
            'fenv_state',
            'observed_float_inputs',
            'nan_comparison_semantics',
            'verified_process_fenv_independence',
            'LLVM_Cython_implementation_contract',
            'observed_exception_flags',
            'observed_process_rounding_mode',
            'real_double_link',
            'compiled_interface_conformance',
        ):
            self.assertIn(non_claim, excluded)
        for non_claim in (
            'division_support',
            'overflow_underflow_subnormal',
            'binary64_outward_rounding',
        ):
            self.assertNotIn(non_claim, excluded)


class Binary64CheckerFenvIndependenceContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_reserved_patterns_are_accepted(self):
        for mantissa in (0, 1, 2 ** 52 - 1):
            with self.subTest(mantissa=mantissa):
                certificate = witness_certificate(
                    witness_payload(2047, mantissa)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_non_reserved_patterns_are_rejected_by_verdict(self):
        for exponent in (0, 1, 2046):
            with self.subTest(exponent=exponent):
                certificate = witness_certificate(
                    witness_payload(exponent, 0)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertTrue(report.is_valid, report.errors)
                facts = ip.binary64_checker_fenv_independence_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['expected_verdict'], 'reject')

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_binary64_checker_fenv_independence_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_verdict_and_pure_wire_shape(self):
        certificate = witness_certificate(
            witness_payload(2046, 2 ** 52 - 1)
        )
        facts = ip.binary64_checker_fenv_independence_facts(
            certificate.proof['inputs']
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['bits'], (2046, 2 ** 52 - 1))
        self.assertEqual(facts['declared_verdict'], 'reject')
        self.assertEqual(facts['expected_verdict'], 'reject')
        self.assertEqual(facts['forbidden_fields'], ())
        self.assertTrue(facts['context_independence_recorded'])
        for field in CHECKED_FACTS:
            self.assertIs(facts[field], True)
            self.assertIs(certificate.proof['inputs'][field], True)

    def test_wrong_verdict_tags_are_rejected(self):
        for exponent in (2047, 2046):
            with self.subTest(exponent=exponent):
                payload = witness_payload(exponent, 0)
                payload['declared_verdict'] = (
                    'reject' if exponent == 2047 else 'accept'
                )
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'declared_verdict_matches must be true',
                    ' '.join(report.errors),
                )

    def test_non_string_verdicts_are_rejected(self):
        for verdict in (True, 1, None, 'ACCEPT', 'accept '):
            with self.subTest(verdict=verdict):
                payload = witness_payload()
                payload['declared_verdict'] = verdict
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'declared_verdict must be an exact accept/reject string',
                    ' '.join(report.errors),
                )

    def test_nat_bounds_are_rejected(self):
        mutations = (
            bits(-1, 0),
            bits(2047, -1),
            bits(2047, 2 ** 52),
            bits(2047, 2 ** 53),
        )
        for bad_bits in mutations:
            with self.subTest(bits=bad_bits):
                payload = witness_payload()
                payload['bits'] = bad_bits
                certificate = witness_certificate(payload)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'bits must be a strict binary64 container with Nat '
                    'exponent and 52-bit mantissa',
                    ' '.join(report.errors),
                )

    def test_non_integer_and_negative_sign_fields_are_rejected(self):
        mutations = (
            bits(2047.0, 0),
            bits(True, 0),
            bits(2047, '0'),
            bits(2047, 1.0),
            bits(2047, 0, sign=True),
            bits(2047, 0, sign=1),
        )
        for bad_bits in mutations:
            with self.subTest(bits=bad_bits):
                payload = witness_payload()
                payload['bits'] = bad_bits
                certificate = witness_certificate(payload)
                self.assertFalse(
                    ip.check_certificate_by_trusted_base(certificate).is_valid
                )

    def test_forbidden_fields_are_rejected_at_both_scopes(self):
        for field in FORBIDDEN_FIELDS:
            for scope in ('inputs', 'bits'):
                with self.subTest(scope=scope, field=field):
                    payload = witness_payload()
                    if scope == 'inputs':
                        payload[field] = 'side-channel'
                    else:
                        payload['bits'][field] = 'side-channel'
                    certificate = witness_certificate(payload)
                    report = ip.check_certificate_by_trusted_base(
                        certificate
                    )
                    self.assertFalse(report.is_valid)
                    facts = ip.binary64_checker_fenv_independence_facts(
                        certificate.proof['inputs']
                    )
                    expected = (
                        field if scope == 'inputs' else 'bits.' + field
                    )
                    self.assertIn(expected, facts['forbidden_fields'])
                    self.assertIn(
                        'pure_wire_fields_only must be true',
                        ' '.join(report.errors),
                    )

    def test_non_plain_string_verdict_is_rejected(self):
        payload = witness_payload()
        payload['declared_verdict'] = SpoofVerdict('reject')
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 checker inputs must use plain built-in wire values',
            ' '.join(report.errors),
        )

    def test_non_plain_integer_fields_are_rejected(self):
        payload = witness_payload()
        payload['bits']['exponent'] = SpoofInt(-1)
        payload['bits']['mantissa'] = SpoofInt(2 ** 60)
        certificate = witness_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 checker inputs must use plain built-in wire values',
            ' '.join(report.errors),
        )

    def test_non_plain_mapping_is_rejected(self):
        inputs = contract_inputs(witness_payload())
        inputs['fenv'] = 'hidden-side-channel'
        for field in CHECKED_FACTS:
            inputs[field] = True
        spoofed = SpoofDict(inputs)
        certificate = ip.Certificate(
            claim=ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM,
            proof={'inputs': spoofed},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(spoofed),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 checker inputs must use plain built-in wire values',
            ' '.join(report.errors),
        )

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
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__('declared_conformant', True),
                inputs.__setitem__('declared_verdict_matches', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'declared_verdict_matches must be true',
            ' '.join(report.errors),
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'binary64 checker fenv independence inputs must be a dictionary',
            ' '.join(report.errors),
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.binary64_checker_fenv_independence_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_foreign_checker_version_is_rejected(self):
        certificate = replace(self.certificate, checker_version='other')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_unknown_fields_with_float_values_are_ignored(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('score', 0.5),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds, report.errors)

        with_bits = recompute_certificate(
            self.certificate,
            lambda inputs: inputs['bits'].__setitem__('score', 0.25),
        )
        report = ip.check_certificate_by_trusted_base(with_bits)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds, report.errors)

    def test_non_plain_envelope_strings_are_rejected(self):
        cases = (
            ('claim', SpoofVerdict(ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM)),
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
        report = ip.check_certificate_by_trusted_base(
            self.certificate, expected
        )
        self.assertFalse(report.is_valid)
        self.assertIn(
            'expected_inputs_hash must be a plain built-in string',
            ' '.join(report.errors),
        )
        direct = ip.check_binary64_checker_fenv_independence_proof(
            self.certificate, expected
        )
        self.assertFalse(direct.is_valid)
        self.assertIn(
            'expected_inputs_hash must be a plain built-in string',
            ' '.join(direct.errors),
        )
