"""Tests for the WP-L4-1 slice 1 k-step Collatz contraction helper.

The helper is the executable counterpart of
``SolverContractCore.preconditioning_weighted_iterate``: it recomputes
``C^k * x`` with exact rationals and checks ``|image| <= r^k * v``. It proves
no spectral-radius, Collatz-Wielandt, preconditioner applicability or
solution-set claim; those remain external hypotheses.
"""

from fractions import Fraction
import unittest

import intvalpy as ip


def kstep_inputs():
    """Return a 2x2 half-contraction with a strictly bounded vector."""
    return {
        'matrix': [['1/2', '0'], ['0', '1/2']],
        'positive_vector': ['1', '1'],
        'radius': '1/2',
        'bounded_vector': ['1/2', '-1/2'],
    }


class CollatzKStepContractionTest(unittest.TestCase):
    def call(self, steps, **overrides):
        payload = kstep_inputs()
        payload.update(overrides)
        return ip.collatz_kstep_contraction_bound(
            payload['matrix'],
            payload['positive_vector'],
            payload['radius'],
            payload['bounded_vector'],
            steps,
        )

    def test_zero_steps_is_identity(self):
        ok, image, errors = self.call(0)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(image, (Fraction(1, 2), Fraction(-1, 2)))

    def test_one_step_halves(self):
        ok, image, errors = self.call(1)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(image, (Fraction(1, 4), Fraction(-1, 4)))

    def test_three_steps_scale(self):
        ok, image, errors = self.call(3)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(image, (Fraction(1, 16), Fraction(-1, 16)))

    def test_deterministic(self):
        first = self.call(2)
        second = self.call(2)
        self.assertEqual(first, second)

    def test_collatz_bound_violation_rejected(self):
        ok, image, errors = self.call(1, radius='1/4')
        self.assertFalse(ok)
        self.assertIsNone(image)
        self.assertTrue(any('Collatz bound fails' in e for e in errors))

    def test_image_violation_rejected(self):
        ok, image, errors = self.call(
            0, bounded_vector=['2', '0'])
        self.assertFalse(ok)
        self.assertIsNone(image)
        self.assertTrue(any('k-step contraction fails' in e for e in errors))

    def test_nonpositive_radius_rejected(self):
        for radius in ('0', '-1/2'):
            with self.subTest(radius=radius):
                ok, image, errors = self.call(1, radius=radius)
                self.assertFalse(ok)
                self.assertIsNone(image)

    def test_nonpositive_vector_rejected(self):
        ok, image, errors = self.call(
            1, positive_vector=['0', '1'])
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_negative_matrix_rejected(self):
        ok, image, errors = self.call(
            1, matrix=[['-1/2', '0'], ['0', '1/2']])
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_dimension_mismatch_rejected(self):
        ok, image, errors = self.call(
            1, bounded_vector=['1/2'])
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_non_square_matrix_rejected(self):
        ok, image, errors = self.call(
            1, matrix=[['1/2', '0', '0'], ['0', '1/2', '0']])
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_non_rational_inputs_rejected(self):
        ok, image, errors = self.call(1, radius='nan-x')
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_steps_type_is_exact(self):
        for steps in (True, '1', 1.0, None, -1):
            with self.subTest(steps=steps):
                ok, image, errors = self.call(steps)
                self.assertFalse(ok)
                self.assertIsNone(image)

    def test_subclass_inputs_rejected(self):
        class Matrix(list):
            pass

        class Vector(list):
            pass

        ok, image, errors = ip.collatz_kstep_contraction_bound(
            Matrix([['1/2', '0'], ['0', '1/2']]),
            Vector(['1', '1']),
            '1/2',
            Vector(['1/2', '-1/2']),
            1,
        )
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_subclass_steps_rejected(self):
        class Steps(int):
            pass

        ok, image, errors = self.call(Steps(1))
        self.assertFalse(ok)
        self.assertIsNone(image)


def iterate_certificate(steps=2, **overrides):
    """Build a well-formed certificate for the k-step contraction core."""
    specification = ip.preconditioning_iterate_core_spec_facts()
    inputs = {
        'matrix': [['1/2', '0'], ['0', '1/2']],
        'positive_vector': ['1', '1'],
        'radius': '1/2',
        'bounded_vector': ['1/2', '-1/2'],
        'steps': steps,
        'k_step_contraction': True,
        'theorem_name': specification['theorem_name'],
        'external_hypotheses': list(specification['external_hypotheses']),
        'checked_facts': list(specification['checked_facts']),
        'excluded_claims': list(specification['excluded_claims']),
        'conclusion': specification['conclusion'],
    }
    inputs.update(overrides)
    return ip.Certificate(
        claim=ip.PRECONDITIONING_ITERATE_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def retampered_certificate(certificate, mutate):
    """Return a certificate whose hash matches mutated inputs."""
    import copy

    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class PreconditioningIterateCoreCheckerTest(unittest.TestCase):
    def test_spec_declares_no_external_hypotheses(self):
        specification = ip.preconditioning_iterate_core_spec_facts()
        self.assertEqual(specification['theorem_name'],
                         'preconditioning_weighted_iterate')
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertTrue(specification['checked_facts'])
        for excluded in (
            'collatz_wielandt_spectral_theorem',
            'gelfand_spectral_radius_formula',
            'preconditioner_applicability',
            'solution_set_preservation',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_claim_is_in_trusted_base(self):
        self.assertIn(
            ip.PRECONDITIONING_ITERATE_CORE_CLAIM,
            ip.trusted_base_checkers(),
        )
        self.assertIsNotNone(
            ip.solver_core_contract_facts(
                ip.PRECONDITIONING_ITERATE_CORE_CLAIM
            )
        )

    def test_valid_certificate_holds(self):
        report = ip.check_certificate_by_trusted_base(iterate_certificate())
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_zero_steps_hold(self):
        report = ip.check_certificate_by_trusted_base(
            iterate_certificate(steps=0)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_violated_bound_is_rejected(self):
        certificate = retampered_certificate(
            iterate_certificate(), lambda inputs: inputs.update(radius='1/4')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)

    def test_missing_flag_is_rejected(self):
        certificate = retampered_certificate(
            iterate_certificate(),
            lambda inputs: inputs.update(k_step_contraction=False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('k-step contraction flag', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = retampered_certificate(
            iterate_certificate(),
            lambda inputs: inputs.update(conclusion='fixed_point_existence'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_wrong_claim_is_rejected(self):
        import dataclasses

        certificate = iterate_certificate()
        wrong = dataclasses.replace(
            certificate, claim=ip.PRECONDITIONING_CORE_CLAIM
        )
        report = ip.check_preconditioning_iterate_core_proof(wrong)
        self.assertFalse(report.is_valid)

    def test_changed_inputs_without_hash_update_are_rejected(self):
        import dataclasses

        certificate = iterate_certificate()
        stale = dataclasses.replace(
            certificate,
            proof={'inputs': dict(
                certificate.proof['inputs'], radius='1/4'
            )},
        )
        report = ip.check_certificate_by_trusted_base(stale)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_steps_type_is_exact_in_checker(self):
        for steps in (True, '2', 2.0, None):
            with self.subTest(steps=steps):
                certificate = retampered_certificate(
                    iterate_certificate(), lambda inputs, s=steps: inputs.update(steps=s)
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.claim_holds)


if __name__ == '__main__':
    unittest.main()
