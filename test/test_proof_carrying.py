"""Tests for the minimal, solver-independent proof checker envelope."""

import unittest
from pathlib import Path

import intvalpy as ip
from intvalpy.kernel import proof_carrying


class CanonicalDigestTests(unittest.TestCase):
    def test_digest_is_stable_under_key_reordering(self):
        first = ip.canonical_digest({'a': [1, 2], 'b': {'c': 3.5}})
        second = ip.canonical_digest({'b': {'c': 3.5}, 'a': [1, 2]})
        self.assertEqual(first, second)
        self.assertEqual(len(first), 64)

    def test_nonfinite_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            ip.canonical_digest({'a': float('nan')})


class GenericCertificateTests(unittest.TestCase):
    def setUp(self):
        self.inputs = {'a': [1.0, 2.0]}
        self.proof = {'inputs': self.inputs, 'rule': 'example'}
        self.certificate = ip.Certificate(
            claim='example.rule.v1',
            proof=self.proof,
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(self.inputs),
        )

    def test_valid_envelope_is_accepted(self):
        report = ip.check_certificate(self.certificate, 'example.rule.v1')
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report)
        self.assertEqual(report.errors, ())

    def test_wrong_claim_is_rejected(self):
        report = ip.check_certificate(self.certificate, 'other.rule.v1')
        self.assertFalse(report.is_valid)
        self.assertIn('claim', ' '.join(report.errors))

    def test_wrong_checker_version_is_rejected(self):
        certificate = ip.Certificate(
            claim=self.certificate.claim,
            proof=self.proof,
            checker_version='0.0.0',
            inputs_hash=self.certificate.inputs_hash,
        )
        report = ip.check_certificate(certificate, 'example.rule.v1')
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_changed_inputs_are_rejected(self):
        proof = dict(self.proof)
        proof['inputs'] = {'a': [1.0, 3.0]}
        certificate = ip.Certificate(
            claim=self.certificate.claim,
            proof=proof,
            checker_version=self.certificate.checker_version,
            inputs_hash=self.certificate.inputs_hash,
        )
        report = ip.check_certificate(certificate, 'example.rule.v1')
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_external_hash_is_enforced(self):
        report = ip.check_certificate(
            self.certificate, 'example.rule.v1', expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))

    def test_non_dictionary_proof_is_rejected(self):
        certificate = ip.Certificate(
            claim='example.rule.v1',
            proof=['inputs'],
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=self.certificate.inputs_hash,
        )
        report = ip.check_certificate(certificate, 'example.rule.v1')
        self.assertFalse(report.is_valid)
        self.assertIn('dictionary', ' '.join(report.errors))

    def test_missing_inputs_are_rejected(self):
        certificate = ip.Certificate(
            claim='example.rule.v1',
            proof={'rule': 'example'},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=self.certificate.inputs_hash,
        )
        report = ip.check_certificate(certificate, 'example.rule.v1')
        self.assertFalse(report.is_valid)
        self.assertIn('no inputs', ' '.join(report.errors))

    def test_check_report_is_false_when_the_claim_does_not_hold(self):
        report = ip.CertificateCheck(True, (), False)
        self.assertTrue(report.is_valid)
        self.assertFalse(report)


class CheckerIndependenceTests(unittest.TestCase):
    def test_checker_imports_only_the_standard_library(self):
        source = Path(proof_carrying.__file__).read_text(encoding='utf-8')
        forbidden = ('import numpy', 'from ..linear', 'from ..nonlinear', 'import intvalpy')
        for fragment in forbidden:
            self.assertNotIn(fragment, source)


if __name__ == '__main__':
    unittest.main()
