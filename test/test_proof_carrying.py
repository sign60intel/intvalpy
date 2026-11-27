"""Tests for the minimal, solver-independent proof checker envelope."""

import copy
import unittest
from dataclasses import replace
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


class KernelArithmeticProofTests(unittest.TestCase):
    def test_public_kernel_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_ARITHMETIC_CLAIM,
            ip.KERNEL_INCLUSION_CLAIM,
            ip.KERNEL_ARITHMETIC_CLAIMS,
            ip.ProofCarryingKernelArithmeticCertificate,
            ip.proof_carrying_kernel_operation_certificate,
            ip.proof_carrying_kernel_inclusion_certificate,
            ip.check_kernel_arithmetic_proof,
        ):
            self.assertIsNotNone(exported)

    def test_ir_operation_endpoints_are_certified(self):
        certificate = ip.proof_carrying_kernel_operation_certificate(
            'IR', 'mul', ['-2', '3'], ['4', '5']
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.claim, ip.KERNEL_ARITHMETIC_CLAIM)
        self.assertEqual(certificate.result_endpoints, ('-10', '15'))
        self.assertTrue(certificate.is_result_proper)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_kr_operation_endpoints_are_certified(self):
        certificate = ip.proof_carrying_kernel_operation_certificate(
            'KR', 'div', ['1', '2'], ['3', '4']
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.result_endpoints, ('1/4', '2/3'))
        self.assertTrue(certificate.is_certified)

    def test_kr_multiplication_matches_the_cython_endpoint_formula(self):
        """Regression for the exact KR product with improper operands."""
        from fractions import Fraction

        cases = (
            (((-3, -3), (-3, -2)), (6, 9)),
            (((-3, -2), (-3, -3)), (6, 9)),
            (((-2, -3), (-2, -3)), (9, 4)),
            (((1, 2), (3, 4)), (3, 8)),
            (((-1, 2), (5, -3)), (0, 0)),
        )
        for (left, right), expected in cases:
            with self.subTest(left=left, right=right):
                pair = proof_carrying._kaucher_mul(
                    tuple(Fraction(value) for value in left),
                    tuple(Fraction(value) for value in right),
                )
                self.assertEqual(pair, tuple(Fraction(value) for value in expected))

    def test_kr_multiplication_is_commutative_in_the_checker(self):
        from fractions import Fraction

        operands = (
            ((-3, -3), (-3, -2)),
            ((-1, 2), (5, -3)),
            ((-2, -3), (-2, -3)),
            ((-3, -1), (2, 4)),
        )
        for left, right in operands:
            with self.subTest(left=left, right=right):
                first = proof_carrying._kaucher_mul(
                    tuple(Fraction(value) for value in left),
                    tuple(Fraction(value) for value in right),
                )
                second = proof_carrying._kaucher_mul(
                    tuple(Fraction(value) for value in right),
                    tuple(Fraction(value) for value in left),
                )
                self.assertEqual(first, second)

    def test_stale_buggy_kr_product_is_rejected(self):
        """The old wrong [6,6] result must not survive a recomputed hash."""
        certificate = ip.proof_carrying_kernel_operation_certificate(
            'KR', 'mul', ['-3', '-3'], ['-3', '-2']
        )
        self.assertEqual(certificate.result_endpoints, ('6', '9'))
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['result_endpoints'] = ['6', '6']
        tampered = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = tampered.check()
        self.assertFalse(report.is_valid)
        self.assertIn('exact kernel semantics', ' '.join(report.errors))
        self.assertFalse(tampered.is_certified)

    def test_ir_inclusion_is_certified(self):
        certificate = ip.proof_carrying_kernel_inclusion_certificate(
            'IR', 'mul', ['1', '2'], ['0', '3'], ['4', '5'], ['3', '6']
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.claim, ip.KERNEL_INCLUSION_CLAIM)
        self.assertEqual(certificate.result_inner_endpoints, ('4', '10'))
        self.assertEqual(certificate.result_outer_endpoints, ('0', '18'))
        self.assertTrue(certificate.is_certified)

    def test_kr_inclusion_is_certified(self):
        certificate = ip.proof_carrying_kernel_inclusion_certificate(
            'KR', 'mul', ['-1', '2'], ['-2', '3'], ['4', '5'], ['3', '6']
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.result_inner_endpoints, ('-5', '10'))
        self.assertEqual(certificate.result_outer_endpoints, ('-12', '18'))
        self.assertTrue(certificate.is_certified)

    def test_tampered_result_with_stale_hash_is_rejected(self):
        certificate = ip.proof_carrying_kernel_operation_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['result_endpoints'] = ['4', '7']
        certificate = replace(certificate, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_tampered_result_with_recomputed_hash_is_rejected(self):
        certificate = ip.proof_carrying_kernel_operation_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['result_endpoints'] = ['4', '7']
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        errors = ' '.join(report.errors)
        self.assertIn('exact kernel semantics', errors)
        self.assertIn('certificate result endpoints', errors)

    def test_tampered_inclusion_witness_is_rejected(self):
        certificate = ip.proof_carrying_kernel_inclusion_certificate(
            'IR', 'mul', ['1', '2'], ['0', '3'], ['4', '5'], ['3', '6']
        )
        certificate = replace(certificate, right_outer_endpoints=('3', '5'))
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('certificate right_outer_endpoints', ' '.join(report.errors))

    def test_non_inclusive_operands_are_rejected(self):
        certificate = ip.proof_carrying_kernel_inclusion_certificate(
            'IR', 'add', ['2', '3'], ['0', '1'], ['4', '5'], ['3', '6']
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('left operand inclusion', ' '.join(report.errors))
        self.assertFalse(certificate.is_certified)

    def test_divisor_spanning_zero_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'undefined'):
            ip.proof_carrying_kernel_operation_certificate(
                'IR', 'div', ['1', '2'], ['-1', '1']
            )

    def test_nonproper_ir_operand_is_rejected(self):
        certificate = ip.proof_carrying_kernel_operation_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['left_endpoints'] = ['2', '1']
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('IR operands must be proper', ' '.join(report.errors))

    def test_unknown_claim_is_rejected(self):
        certificate = ip.proof_carrying_kernel_operation_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        certificate = replace(certificate, claim='unknown.claim.v1')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('claim has no trusted-base checker', ' '.join(report.errors))

    def test_incompatible_checker_version_is_rejected(self):
        certificate = ip.proof_carrying_kernel_operation_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        certificate = replace(certificate, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        certificate = ip.proof_carrying_kernel_operation_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        report = ip.check_kernel_arithmetic_proof(
            certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


class KernelKaucherAlgebraProofTests(unittest.TestCase):
    LAW_OPERANDS = (
        ('dual_involution', (['2', '3'],)),
        ('dual_add', (['2', '3'], ['4', '5'])),
        ('dual_sub', (['2', '3'], ['4', '5'])),
        ('dual_mul', (['2', '3'], ['4', '5'])),
        ('dual_opp', (['2', '3'],)),
        ('opp_involution', (['2', '3'],)),
        ('opp_add', (['2', '3'], ['4', '5'])),
        ('inv_involution', (['2', '3'],)),
        ('inv_dual', (['2', '3'],)),
        ('pro_involution', (['3', '2'],)),
        ('pro_dual', (['3', '2'],)),
    )

    def test_public_kaucher_algebra_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_KAUCHER_LAW_CLAIM,
            ip.KERNEL_ZERO_DIVISOR_CLAIM,
            ip.KERNEL_LATTICE_LAW_CLAIM,
            ip.KERNEL_KAUCHER_ALGEBRA_CLAIMS,
            ip.ProofCarryingKaucherLawCertificate,
            ip.ProofCarryingKaucherZeroDivisorCertificate,
            ip.ProofCarryingKaucherLatticeCertificate,
            ip.proof_carrying_kaucher_law_certificate,
            ip.proof_carrying_kaucher_zero_divisor_certificate,
            ip.proof_carrying_kaucher_lattice_certificate,
            ip.kaucher_identity_proof_facts,
            ip.kaucher_zero_divisor_proof_facts,
            ip.kaucher_lattice_proof_facts,
            ip.check_kernel_kaucher_algebra_proof,
        ):
            self.assertIsNotNone(exported)

    def test_all_binary_and_unary_identities_are_certified(self):
        for law, operands in self.LAW_OPERANDS:
            with self.subTest(law=law):
                certificate = ip.proof_carrying_kaucher_law_certificate(
                    law, *operands
                )
                report = certificate.check()
                self.assertTrue(report.is_valid, report.errors)
                self.assertEqual(certificate.claim, ip.KERNEL_KAUCHER_LAW_CLAIM)
                self.assertTrue(certificate.identity_holds)
                self.assertTrue(report.claim_holds)
                self.assertTrue(certificate.is_certified)

    def test_identity_sides_are_recorded_for_independent_recomputation(self):
        certificate = ip.proof_carrying_kaucher_law_certificate(
            'dual_mul', ['2', '3'], ['4', '5']
        )
        self.assertEqual(certificate.expected_endpoints, ('15', '8'))
        self.assertEqual(certificate.recomputed_left, ('15', '8'))
        self.assertEqual(certificate.recomputed_right, ('15', '8'))

    def test_tampered_expected_endpoints_with_stale_hash_are_rejected(self):
        certificate = ip.proof_carrying_kaucher_law_certificate(
            'dual_involution', ['2', '3']
        )
        certificate = replace(certificate, expected_endpoints=('9', '9'))
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('expected endpoints', ' '.join(report.errors))

    def test_tampered_identity_proof_with_recomputed_hash_is_rejected(self):
        certificate = ip.proof_carrying_kaucher_law_certificate(
            'dual_involution', ['2', '3']
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['expected_endpoints'] = ['9', '9']
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        errors = ' '.join(report.errors)
        self.assertIn('claimed expected endpoints', errors)
        self.assertIn('identity flag', errors)

    def test_tampered_identity_operand_with_recomputed_hash_is_rejected(self):
        certificate = ip.proof_carrying_kaucher_law_certificate(
            'dual_involution', ['2', '3']
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['operands'] = [['4', '5']]
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        errors = ' '.join(report.errors)
        self.assertIn('identity operands', errors)
        self.assertIn('identity flag', errors)

    def test_unknown_identity_law_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown Kaucher identity law'):
            ip.proof_carrying_kaucher_law_certificate(
                'unknown_law', ['2', '3']
            )

    def test_inverse_law_with_zero_in_projection_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'undefined'):
            ip.proof_carrying_kaucher_law_certificate(
                'inv_involution', ['-1', '1']
            )

    def test_known_zero_divisor_is_certified(self):
        certificate = ip.proof_carrying_kaucher_zero_divisor_certificate(
            ['0', '1'], ['1', '0']
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.claim, ip.KERNEL_ZERO_DIVISOR_CLAIM)
        self.assertEqual(certificate.recomputed_product, ('0', '0'))
        self.assertTrue(certificate.is_zero_divisor)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_nonzero_product_is_a_valid_but_failing_zero_divisor_witness(self):
        certificate = ip.proof_carrying_kaucher_zero_divisor_certificate(
            ['1', '2'], ['3', '4']
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.recomputed_product, ('3', '8'))
        self.assertFalse(certificate.is_zero_divisor)
        self.assertFalse(report.claim_holds)
        self.assertFalse(certificate.is_certified)

    def test_tampered_zero_divisor_flag_is_rejected(self):
        certificate = ip.proof_carrying_kaucher_zero_divisor_certificate(
            ['1', '2'], ['3', '4']
        )
        certificate = replace(certificate, is_zero_divisor=True)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('zero-divisor flag', ' '.join(report.errors))

    def test_lattice_laws_are_certified_for_improper_operand(self):
        certificate = ip.proof_carrying_kaucher_lattice_certificate(
            ['1', '2'], ['3', '0']
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.claim, ip.KERNEL_LATTICE_LAW_CLAIM)
        self.assertEqual(certificate.meet_endpoints, ('3', '0'))
        self.assertEqual(certificate.join_endpoints, ('1', '2'))
        self.assertTrue(certificate.all_laws_hold)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_tampered_meet_endpoints_are_rejected(self):
        certificate = ip.proof_carrying_kaucher_lattice_certificate(
            ['1', '2'], ['3', '0']
        )
        certificate = replace(certificate, meet_endpoints=('9', '9'))
        report = certificate.check()
        self.assertFalse(report.is_valid)
        errors = ' '.join(report.errors)
        self.assertIn('meet endpoints', errors)
        self.assertIn('certificate meet', errors)

    def test_tampered_lattice_proof_with_recomputed_hash_is_rejected(self):
        certificate = ip.proof_carrying_kaucher_lattice_certificate(
            ['1', '2'], ['3', '0']
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['join_endpoints'] = ['9', '9']
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        errors = ' '.join(report.errors)
        self.assertIn('join endpoints', errors)
        self.assertIn('certificate join', errors)

    def test_incompatible_checker_version_is_rejected(self):
        certificate = ip.proof_carrying_kaucher_law_certificate(
            'dual_involution', ['2', '3']
        )
        certificate = replace(certificate, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        certificate = ip.proof_carrying_kaucher_lattice_certificate(
            ['1', '2'], ['3', '0']
        )
        report = ip.check_kernel_kaucher_algebra_proof(
            certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


class OutwardRoundingProofTests(unittest.TestCase):
    def test_public_outward_function_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_OUTWARD_FUNCTION_CLAIM,
            ip.ProofCarryingOutwardFunctionCertificate,
            ip.proof_carrying_outward_function_certificate,
            ip.outward_function_bounds,
            ip.outward_function_proof_facts,
            ip.check_outward_function_proof,
        ):
            self.assertIsNotNone(exported)

    def test_sqrt_certificate_uses_exact_square_comparison(self):
        certificate = ip.proof_carrying_outward_function_certificate('sqrt', '2')
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.claim, ip.KERNEL_OUTWARD_FUNCTION_CLAIM)
        self.assertEqual(certificate.lower, '0')
        self.assertEqual(certificate.upper, '2')
        self.assertTrue(certificate.is_enclosed)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_sqrt_bounds_match_the_stage_four_lean_canonical_form(self):
        for argument, expected in (('2', ('0', '2')), ('1/4', ('0', '1')),
                                   ('0', ('0', '1'))):
            with self.subTest(argument=argument):
                bounds = ip.outward_function_bounds('sqrt', argument, order=1)
                self.assertIsNotNone(bounds)
                self.assertEqual(
                    tuple(str(value) for value in bounds), expected
                )
        self.assertIsNone(ip.outward_function_bounds('sqrt', '-1', order=1))

    def test_wider_user_supplied_enclosure_is_accepted(self):
        certificate = ip.proof_carrying_outward_function_certificate(
            'exp', '1/2', lower='0', upper='2'
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(certificate.is_enclosed)
        self.assertTrue(certificate.is_certified)

    def test_insufficient_sqrt_lower_endpoint_fails_the_claim(self):
        certificate = ip.proof_carrying_outward_function_certificate(
            'sqrt', '2', lower='2', upper='2'
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(certificate.is_enclosed)
        self.assertFalse(report.claim_holds)
        self.assertFalse(certificate.is_certified)

    def test_positive_and_negative_exp_are_certified(self):
        for argument in ('1/2', '-1/2'):
            with self.subTest(argument=argument):
                certificate = ip.proof_carrying_outward_function_certificate(
                    'exp', argument, order=16
                )
                report = certificate.check()
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(certificate.is_enclosed)
                self.assertTrue(certificate.is_certified)

    def test_log_with_dyadic_reduction_is_certified(self):
        certificate = ip.proof_carrying_outward_function_certificate(
            'log', '1/4', order=16, dyadic_exponent=-2
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.dyadic_exponent, -2)
        self.assertTrue(certificate.is_enclosed)
        self.assertTrue(certificate.is_certified)

    def test_sine_and_cosine_are_certified(self):
        for function, argument in (('sin', '1'), ('sin', '-1'), ('cos', '1')):
            with self.subTest(function=function, argument=argument):
                certificate = ip.proof_carrying_outward_function_certificate(
                    function, argument, order=16
                )
                report = certificate.check()
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(certificate.is_enclosed)
                self.assertTrue(certificate.is_certified)

    def test_tampered_lower_endpoint_with_recomputed_hash_is_rejected(self):
        certificate = ip.proof_carrying_outward_function_certificate(
            'exp', '1/2', order=16
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['lower'] = '100'
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
            lower='100',
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('claimed lower endpoint', ' '.join(report.errors))

    def test_tampered_recomputed_upper_bound_is_rejected(self):
        certificate = ip.proof_carrying_outward_function_certificate(
            'log', '3/2', order=16
        )
        certificate = replace(certificate, recomputed_upper='0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('recomputed upper bound', ' '.join(report.errors))

    def test_unknown_function_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'undefined'):
            ip.proof_carrying_outward_function_certificate('tan', '1')

    def test_log_with_nonpositive_argument_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'undefined'):
            ip.proof_carrying_outward_function_certificate('log', '0')

    def test_sine_outside_unit_domain_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'undefined'):
            ip.proof_carrying_outward_function_certificate('sin', '2')

    def test_exp_with_insufficient_series_order_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'undefined'):
            ip.proof_carrying_outward_function_certificate(
                'exp', '100', order=5
            )

    def test_incompatible_checker_version_is_rejected(self):
        certificate = ip.proof_carrying_outward_function_certificate('sqrt', '2')
        certificate = replace(certificate, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        certificate = ip.proof_carrying_outward_function_certificate('sqrt', '2')
        report = ip.check_outward_function_proof(
            certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))


class BoundedOutwardRoundingProofTests(unittest.TestCase):
    def test_public_stage_three_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_OUTWARD_ARITHMETIC_CLAIM,
            ip.KERNEL_ROUNDING_CONTEXT_CLAIM,
            ip.ProofCarryingOutwardArithmeticCertificate,
            ip.proof_carrying_outward_arithmetic_certificate,
            ip.directed_rounding_value,
            ip.outward_arithmetic_proof_facts,
            ip.check_outward_arithmetic_proof,
            ip.ProofCarryingRoundingContextCertificate,
            ip.proof_carrying_rounding_context_certificate,
            ip.rounding_context_proof_facts,
            ip.check_rounding_context_proof,
        ):
            self.assertIsNotNone(exported)

    def test_canonical_outward_endpoints_are_certified(self):
        certificate = ip.proof_carrying_outward_arithmetic_certificate(
            '1/8', 4, '3/16'
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.claim, ip.KERNEL_OUTWARD_ARITHMETIC_CLAIM)
        self.assertEqual(certificate.lower, '1/8')
        self.assertEqual(certificate.upper, '1/4')
        self.assertTrue(certificate.is_enclosed)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_negative_value_rounds_outward(self):
        certificate = ip.proof_carrying_outward_arithmetic_certificate(
            '1/4', 8, '-5/16'
        )
        self.assertEqual(certificate.lower, '-1/2')
        self.assertEqual(certificate.upper, '-1/4')
        self.assertTrue(certificate.check().is_valid)
        self.assertTrue(certificate.is_certified)

    def test_in_range_endpoint_saturates_at_the_declared_limit(self):
        certificate = ip.proof_carrying_outward_arithmetic_certificate(
            '1/2', 2, '1'
        )
        self.assertEqual(certificate.lower, '1')
        self.assertEqual(certificate.upper, '1')
        self.assertTrue(certificate.check().is_valid)
        self.assertTrue(certificate.is_certified)

    def test_out_of_range_exact_value_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'undefined'):
            ip.proof_carrying_outward_arithmetic_certificate('1/2', 2, '3/2')

    def test_tampered_lower_endpoint_is_rejected(self):
        certificate = ip.proof_carrying_outward_arithmetic_certificate(
            '1/8', 4, '3/16'
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['lower'] = '0'
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
            lower='0',
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('canonical downward rounding', ' '.join(report.errors))

    def test_rounding_context_restores_the_caller_mode(self):
        certificate = ip.proof_carrying_rounding_context_certificate(
            'downward', 'upward'
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.claim, ip.KERNEL_ROUNDING_CONTEXT_CLAIM)
        self.assertEqual(certificate.active_mode, 'upward')
        self.assertEqual(certificate.restored_mode, 'downward')
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_tampered_restored_mode_is_rejected(self):
        certificate = ip.proof_carrying_rounding_context_certificate(
            'downward', 'upward'
        )
        certificate = replace(certificate, restored_mode='upward')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('restored_mode does not match', ' '.join(report.errors))

    def test_tampered_restoration_flag_is_rejected(self):
        certificate = ip.proof_carrying_rounding_context_certificate(
            'downward', 'upward'
        )
        certificate = replace(certificate, is_restored=False)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('restoration flag', ' '.join(report.errors))

    def test_invalid_rounding_mode_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'downward or upward'):
            ip.proof_carrying_rounding_context_certificate('sideways', 'upward')

    def test_unhashable_rounding_mode_is_rejected_cleanly(self):
        facts = ip.rounding_context_proof_facts({
            'outer_mode': ['downward'],
            'requested_mode': 'upward',
            'active_mode': 'upward',
            'restored_mode': 'downward',
        })
        self.assertTrue(facts['errors'])
        self.assertIn('outer_mode must be downward or upward', facts['errors'])


class KernelCythonBridgeProofTests(unittest.TestCase):
    def test_public_bridge_symbols_are_exported(self):
        for exported in (
            ip.KERNEL_BRIDGE_CLAIM,
            ip.KERNEL_BRIDGE_PROTOCOL_VERSION,
            ip.ProofCarryingKernelBridgeCertificate,
            ip.proof_carrying_kernel_bridge_certificate,
            ip.proof_carrying_kernel_binary_bridge_certificate,
            ip.proof_carrying_kernel_function_bridge_certificate,
            ip.kernel_bridge_case_facts,
            ip.check_kernel_bridge_proof,
        ):
            self.assertIsNotNone(exported)

    def test_ir_binary_bridge_case_is_certified(self):
        certificate = ip.proof_carrying_kernel_binary_bridge_certificate(
            'IR', 'mul', ['-2', '3'], ['4', '5']
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.claim, ip.KERNEL_BRIDGE_CLAIM)
        case = certificate.proof['inputs']['cases'][0]
        self.assertEqual(case['case_kind'], 'binary')
        self.assertEqual(case['exact_endpoints'], ['-10', '15'])
        self.assertTrue(certificate.all_cases_conform)
        self.assertTrue(report.claim_holds)
        self.assertTrue(certificate.is_certified)

    def test_kr_improper_binary_bridge_case_is_certified(self):
        certificate = ip.proof_carrying_kernel_binary_bridge_certificate(
            'KR', 'mul', ['2', '3'], ['5', '4']
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.conforming_case_count, 1)
        self.assertTrue(certificate.all_cases_conform)
        self.assertTrue(certificate.is_certified)

    def test_elementary_function_bridge_cases_are_certified(self):
        for function, argument in (
            ('sqrt', '2'),
            ('exp', '1/2'),
            ('log', '3/2'),
            ('sin', '1'),
            ('cos', '1'),
        ):
            with self.subTest(function=function):
                certificate = (
                    ip.proof_carrying_kernel_function_bridge_certificate(
                        function, argument
                    )
                )
                report = certificate.check()
                self.assertTrue(report.is_valid, report.errors)
                case = certificate.proof['inputs']['cases'][0]
                self.assertEqual(case['case_kind'], 'elementary_function')
                self.assertTrue(certificate.all_cases_conform)
                self.assertTrue(certificate.is_certified)

    def test_multiple_bridge_cases_are_aggregated(self):
        binary = ip.proof_carrying_kernel_binary_bridge_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        function = ip.proof_carrying_kernel_function_bridge_certificate(
            'exp', '1/2'
        )
        cases = (
            binary.proof['inputs']['cases']
            + function.proof['inputs']['cases']
        )
        certificate = ip.proof_carrying_kernel_bridge_certificate(*cases)
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(certificate.case_count, 2)
        self.assertEqual(certificate.conforming_case_count, 2)
        self.assertTrue(certificate.all_cases_conform)
        self.assertTrue(certificate.is_certified)

    def test_nonexact_binary_input_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'not exactly representable'):
            ip.proof_carrying_kernel_binary_bridge_certificate(
                'IR', 'add', ['1/3', '2'], ['3', '4']
            )

    def test_unknown_binary_operation_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown bridge operation'):
            ip.proof_carrying_kernel_binary_bridge_certificate(
                'IR', 'tan', ['1', '2'], ['3', '4']
            )

    def test_unknown_elementary_function_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown bridge function'):
            ip.proof_carrying_kernel_function_bridge_certificate('tan', '1')

    def test_stale_hash_after_observed_endpoint_change_is_rejected(self):
        certificate = ip.proof_carrying_kernel_binary_bridge_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['cases'][0]['observed_endpoints'] = ['100', '100']
        certificate = replace(certificate, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_recomputed_hash_with_nonconforming_case_is_rejected(self):
        certificate = ip.proof_carrying_kernel_binary_bridge_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['cases'][0]['observed_endpoints'] = ['100', '100']
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
            cases_digest=ip.canonical_digest(proof['inputs']['cases']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        errors = ' '.join(report.errors)
        self.assertIn('conforming case count', errors)
        self.assertIn('bridge conformance flag', errors)

    def test_recomputed_hash_with_tampered_build_metadata_is_rejected(self):
        certificate = ip.proof_carrying_kernel_binary_bridge_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        proof = copy.deepcopy(certificate.proof)
        proof['inputs']['build']['package_version'] = '0.0.0'
        certificate = replace(
            certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
            build_fingerprint=ip.canonical_digest(proof['inputs']['build']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('package_version does not match', ' '.join(report.errors))

    def test_tampered_conformance_flag_is_rejected(self):
        certificate = ip.proof_carrying_kernel_binary_bridge_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        certificate = replace(certificate, all_cases_conform=False)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('bridge conformance flag', ' '.join(report.errors))

    def test_incompatible_checker_version_is_rejected(self):
        certificate = ip.proof_carrying_kernel_binary_bridge_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        certificate = replace(certificate, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        certificate = ip.proof_carrying_kernel_binary_bridge_certificate(
            'IR', 'add', ['1', '2'], ['3', '4']
        )
        report = ip.check_kernel_bridge_proof(
            certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))

    def test_bridge_claim_is_not_a_verified_kernel_claim(self):
        self.assertNotIn('verified', ip.KERNEL_BRIDGE_CLAIM)


if __name__ == '__main__':
    unittest.main()
