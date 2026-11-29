"""Cross-cutting wire-hardening tests for all ten binary64 checkers.

GATE-3 found that the inherited 3a–3d3 checkers accepted certificates whose
built-in wire values were subclasses with overridden comparison/containment
methods. The follow-up fresh-context audit also found a stateful-envelope
read-twice path. These tests pin the exact-built-in discipline for every
binary64 checker, including 3e.
"""

import copy
from dataclasses import replace
import importlib
import inspect
import unittest

import intvalpy as ip


MODULES = (
    'test_binary64_positive_normal_decode_core',
    'test_binary64_normal_outward_rounding_core',
    'test_binary64_positive_normal_addition_core',
    'test_binary64_positive_normal_subtraction_core',
    'test_binary64_positive_normal_multiplication_core',
    'test_binary64_positive_normal_division_core',
    'test_binary64_zero_subnormal_core',
    'test_binary64_out_of_range_boundary_core',
    'test_binary64_infinity_nan_exclusion_core',
    'test_binary64_checker_fenv_independence_core',
)


FACTS_FUNCTIONS = (
    'binary64_positive_normal_decode_facts',
    'binary64_normal_outward_rounding_facts',
    'binary64_positive_normal_addition_facts',
    'binary64_positive_normal_subtraction_facts',
    'binary64_positive_normal_multiplication_facts',
    'binary64_positive_normal_division_facts',
    'binary64_zero_subnormal_facts',
    'binary64_out_of_range_boundary_facts',
    'binary64_infinity_nan_exclusion_facts',
    'binary64_checker_fenv_independence_facts',
)


class SpoofString(str):
    """String subclass whose equality always succeeds."""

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


class SpoofFloat(float):
    """Float subclass used as a hidden side-channel value."""


class SpoofInputs(dict):
    """Mapping whose getters expose clean values while items expose others."""

    def __init__(self, clean, tampered):
        super().__init__(tampered)
        self._clean = clean

    def get(self, key, default=None):
        return self._clean.get(key, default)

    def __contains__(self, key):
        return key in self._clean


class SpoofProof(dict):
    """Proof wrapper subclass that must never decide acceptance."""


class StatefulCertificate(ip.Certificate):
    """Certificate whose first field reads are clean and later ones spoofed."""

    FIELDS = ('claim', 'checker_version', 'inputs_hash', 'proof')

    def __init__(self, clean, poisoned):
        super().__init__(
            claim=clean.claim,
            proof=clean.proof,
            checker_version=clean.checker_version,
            inputs_hash=clean.inputs_hash,
        )
        object.__setattr__(self, '_poisoned', dict(poisoned))
        object.__setattr__(
            self, '_reads', {field: 0 for field in self.FIELDS}
        )

    def _read(self, field):
        count = self._reads[field]
        self._reads[field] = count + 1
        if count == 0:
            return getattr(self, '_' + field)
        return self._poisoned[field]

    @property
    def claim(self):
        return self._read('claim')

    @claim.setter
    def claim(self, value):
        object.__setattr__(self, '_claim', value)

    @property
    def checker_version(self):
        return self._read('checker_version')

    @checker_version.setter
    def checker_version(self, value):
        object.__setattr__(self, '_checker_version', value)

    @property
    def inputs_hash(self):
        return self._read('inputs_hash')

    @inputs_hash.setter
    def inputs_hash(self, value):
        object.__setattr__(self, '_inputs_hash', value)

    @property
    def proof(self):
        return self._read('proof')

    @proof.setter
    def proof(self, value):
        object.__setattr__(self, '_proof', value)


def build_certificate(certificate, inputs):
    """Rebuild a certificate with a digest matching the supplied inputs."""
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


def first_integer_wire_field(inputs, checked_facts):
    """Locate a top-level or nested wire field with a non-boolean integer."""
    containers = [inputs]
    containers.extend(
        value
        for value in inputs.values()
        if type(value) is dict
    )
    for container in containers:
        for key, value in container.items():
            if (
                type(value) is int and value not in (0, 1) and
                key not in checked_facts
            ):
                return container, key, value
    raise AssertionError('no non-boolean integer wire field found')


class Binary64CheckerWireHardening(unittest.TestCase):
    def test_plain_witnesses_are_still_accepted(self):
        for name in MODULES:
            module = importlib.import_module(name)
            with self.subTest(module=name):
                report = ip.check_certificate_by_trusted_base(
                    module.witness_certificate()
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)

    def test_spoofed_facts_are_rejected(self):
        for name in MODULES:
            module = importlib.import_module(name)
            certificate = module.witness_certificate()
            clean = dict(certificate.proof['inputs'])
            tampered = dict(clean)
            tampered[module.CHECKED_FACTS[-1]] = False
            spoofed = SpoofInputs(clean, tampered)
            with self.subTest(module=name):
                report = ip.check_certificate_by_trusted_base(
                    build_certificate(certificate, spoofed)
                )
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'plain built-in wire values', ' '.join(report.errors)
                )

    def test_spoofed_envelope_strings_are_rejected(self):
        for name in MODULES:
            module = importlib.import_module(name)
            certificate = module.witness_certificate()
            cases = (
                ('claim', SpoofString(certificate.claim)),
                ('checker_version', SpoofString('other')),
                ('inputs_hash', SpoofString('stale-hash')),
            )
            for field, value in cases:
                with self.subTest(module=name, field=field):
                    report = ip.check_certificate_by_trusted_base(
                        replace(certificate, **{field: value})
                    )
                    self.assertFalse(report.is_valid)
                    self.assertIn(
                        f'certificate {field} must be a plain built-in string',
                        ' '.join(report.errors),
                    )

    def test_spoofed_proof_mapping_is_rejected(self):
        for name in MODULES:
            module = importlib.import_module(name)
            certificate = module.witness_certificate()
            spoofed = replace(
                certificate, proof=SpoofProof(certificate.proof)
            )
            with self.subTest(module=name):
                report = ip.check_certificate_by_trusted_base(spoofed)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'certificate proof must be a plain built-in dictionary',
                    ' '.join(report.errors),
                )

    def test_non_plain_expected_hash_is_rejected(self):
        for name in MODULES:
            module = importlib.import_module(name)
            certificate = module.witness_certificate()
            expected = SpoofString(certificate.inputs_hash)
            with self.subTest(module=name):
                report = ip.check_certificate_by_trusted_base(
                    certificate, expected
                )
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'expected_inputs_hash must be a plain built-in string',
                    ' '.join(report.errors),
                )

    def test_non_plain_numeric_values_are_rejected(self):
        for name in MODULES:
            module = importlib.import_module(name)
            certificate = module.witness_certificate()
            baseline = copy.deepcopy(certificate.proof['inputs'])
            container, field, value = first_integer_wire_field(
                baseline, module.CHECKED_FACTS
            )
            for spoofed in (SpoofInt(value), SpoofFloat(0.5)):
                inputs = copy.deepcopy(baseline)
                target = first_integer_wire_field(
                    inputs, module.CHECKED_FACTS
                )[0]
                target[field] = spoofed
                with self.subTest(module=name, value=type(spoofed).__name__):
                    report = ip.check_certificate_by_trusted_base(
                        build_certificate(certificate, inputs)
                    )
                    self.assertFalse(report.is_valid, report.errors)

    def test_non_plain_nested_container_is_rejected(self):
        for name in MODULES:
            module = importlib.import_module(name)
            certificate = module.witness_certificate()
            inputs = dict(certificate.proof['inputs'])
            field, nested = next(
                (key, value)
                for key, value in inputs.items()
                if type(value) is dict
            )
            inputs[field] = SpoofInputs(dict(nested), dict(nested))
            with self.subTest(module=name):
                report = ip.check_certificate_by_trusted_base(
                    build_certificate(certificate, inputs)
                )
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'plain built-in wire values', ' '.join(report.errors)
                )

    def test_bool_instead_of_integer_is_rejected(self):
        for name in MODULES:
            module = importlib.import_module(name)
            certificate = module.witness_certificate()
            inputs = copy.deepcopy(certificate.proof['inputs'])
            container, field, value = first_integer_wire_field(
                inputs, module.CHECKED_FACTS
            )
            self.assertNotIn(value, (0, 1))
            container[field] = True
            with self.subTest(module=name):
                report = ip.check_certificate_by_trusted_base(
                    build_certificate(certificate, inputs)
                )
                self.assertFalse(report.is_valid)

    def test_stateful_envelope_is_rejected(self):
        for name in MODULES:
            module = importlib.import_module(name)
            certificate = module.witness_certificate()
            inputs = dict(certificate.proof['inputs'])
            tampered = dict(inputs)
            tampered[module.CHECKED_FACTS[-1]] = False
            poisoned = {
                'claim': SpoofString('other'),
                'checker_version': SpoofString('other'),
                'inputs_hash': SpoofString('stale-hash'),
                'proof': SpoofProof({'inputs': tampered}),
            }
            stateful = StatefulCertificate(certificate, poisoned)
            with self.subTest(module=name):
                report = ip.check_certificate_by_trusted_base(stateful)
                self.assertFalse(report.is_valid)
                self.assertFalse(report.claim_holds)
                self.assertTrue(
                    any(
                        'plain built-in' in error
                        for error in report.errors
                    ),
                    report.errors,
                )

    def test_facts_wrappers_cannot_be_bypassed(self):
        for module_name, facts_name in zip(MODULES, FACTS_FUNCTIONS):
            module = importlib.import_module(module_name)
            certificate = module.witness_certificate()
            clean = dict(certificate.proof['inputs'])
            tampered = dict(clean)
            tampered[module.CHECKED_FACTS[-1]] = False
            spoofed = SpoofInputs(clean, tampered)
            facts_function = inspect.unwrap(getattr(ip, facts_name))
            with self.subTest(module=module_name):
                facts = facts_function(spoofed)
                self.assertIn('errors', facts)
                self.assertTrue(facts['errors'])

    def test_unknown_plain_float_fields_are_ignored(self):
        for name in MODULES:
            module = importlib.import_module(name)
            certificate = module.witness_certificate()
            inputs = dict(certificate.proof['inputs'])
            inputs['score'] = 0.5
            with self.subTest(module=name):
                report = ip.check_certificate_by_trusted_base(
                    build_certificate(certificate, inputs)
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)


if __name__ == '__main__':
    unittest.main()
