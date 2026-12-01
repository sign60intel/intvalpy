"""Tests for the WP-L4-1 slice 4 Krawczyk n-step nesting helper.

The helper is the executable counterpart of
``SolverContractCore.krawczyk_iteration_nsteps``: it recomputes the rational
iterates of a nonnegative box map and checks every consecutive nesting. It
proves no fixed-point existence, convergence rate, true Jacobian enclosure
or compiled execution; those remain excluded.
"""

from fractions import Fraction
import unittest

import intvalpy as ip


def nstep_inputs():
    """Return a nonnegative map whose image nests strictly inside the box."""
    return {
        'matrix': [['0', '1/2'], ['1/4', '0']],
        'box_lower': ['-1', '-2'],
        'box_upper': ['1', '2'],
    }


class KrawczykNstepNestingTest(unittest.TestCase):
    def call(self, steps, **overrides):
        payload = nstep_inputs()
        payload.update(overrides)
        return ip.krawczyk_nstep_nesting_bound(
            payload['matrix'],
            payload['box_lower'],
            payload['box_upper'],
            steps,
        )

    def test_zero_steps_returns_input_box(self):
        ok, final, errors = self.call(0)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(
            final, ((Fraction(-1), Fraction(-2)), (Fraction(1), Fraction(2)))
        )

    def test_one_step_nests(self):
        ok, final, errors = self.call(1)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        lower, upper = final
        self.assertEqual(lower, (Fraction(-1), Fraction(-1, 4)))
        self.assertEqual(upper, (Fraction(1), Fraction(1, 4)))

    def test_three_steps_nest_and_shrink(self):
        ok, final, errors = self.call(3)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        lower, upper = final
        for index in range(2):
            self.assertLessEqual(lower[index], upper[index])
            self.assertGreaterEqual(lower[index], Fraction(-1))
            self.assertLessEqual(upper[index], Fraction(1))

    def test_deterministic(self):
        self.assertEqual(self.call(2), self.call(2))

    def test_image_outside_box_is_rejected(self):
        ok, final, errors = self.call(
            1, box_upper=['-1/4', '-1/4'])
        self.assertFalse(ok)
        self.assertIsNone(final)
        self.assertTrue(any('n-step nesting fails' in e for e in errors))

    def test_unordered_box_is_rejected(self):
        ok, final, errors = self.call(1, box_lower=['2', '-2'])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_negative_matrix_is_rejected(self):
        ok, final, errors = self.call(
            1, matrix=[['-1/2', '0'], ['0', '1/2']])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_dimension_mismatch_is_rejected(self):
        ok, final, errors = self.call(1, box_lower=['-1'])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_non_square_matrix_is_rejected(self):
        ok, final, errors = self.call(
            1, matrix=[['0', '1/2', '0'], ['1/4', '0', '0']])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_non_rational_inputs_are_rejected(self):
        ok, final, errors = self.call(1, box_lower=['-1', 'oops'])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_steps_type_is_exact(self):
        for steps in (True, '1', 1.0, None, -1):
            with self.subTest(steps=steps):
                ok, final, errors = self.call(steps)
                self.assertFalse(ok)
                self.assertIsNone(final)

    def test_subclass_inputs_are_rejected(self):
        class Matrix(list):
            pass

        class Vector(list):
            pass

        ok, final, errors = ip.krawczyk_nstep_nesting_bound(
            Matrix([['0', '1/2'], ['1/4', '0']]),
            Vector(['-1', '-2']),
            Vector(['1', '2']),
            1,
        )
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_subclass_steps_are_rejected(self):
        class Steps(int):
            pass

        ok, final, errors = self.call(Steps(1))
        self.assertFalse(ok)
        self.assertIsNone(final)


def nstep_certificate(steps=2, **overrides):
    """Build a well-formed certificate for the n-step nesting core."""
    specification = ip.krawczyk_nstep_core_spec_facts()
    inputs = {
        'matrix': [['0', '1/2'], ['1/4', '0']],
        'box_lower': ['-1', '-2'],
        'box_upper': ['1', '2'],
        'steps': steps,
        'n_step_nesting': True,
        'theorem_name': specification['theorem_name'],
        'external_hypotheses': list(specification['external_hypotheses']),
        'checked_facts': list(specification['checked_facts']),
        'excluded_claims': list(specification['excluded_claims']),
        'conclusion': specification['conclusion'],
    }
    inputs.update(overrides)
    return ip.Certificate(
        claim=ip.KRAWCZYK_NSTEP_CORE_CLAIM,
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


class KrawczykNstepCoreCheckerTest(unittest.TestCase):
    def test_spec_declares_no_external_hypotheses(self):
        specification = ip.krawczyk_nstep_core_spec_facts()
        self.assertEqual(
            specification['theorem_name'], 'krawczyk_iteration_nsteps'
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertTrue(specification['checked_facts'])
        for excluded in (
            'fixed_point_existence',
            'global_uniqueness_outside_the_box',
            'true_jacobian_enclosure',
            'iteration_convergence_rate',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_claim_is_in_trusted_base(self):
        self.assertIn(
            ip.KRAWCZYK_NSTEP_CORE_CLAIM, ip.trusted_base_checkers()
        )
        self.assertIsNotNone(
            ip.solver_core_contract_facts(ip.KRAWCZYK_NSTEP_CORE_CLAIM)
        )

    def test_valid_certificate_holds(self):
        report = ip.check_certificate_by_trusted_base(nstep_certificate())
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_zero_steps_hold(self):
        report = ip.check_certificate_by_trusted_base(
            nstep_certificate(steps=0)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_broken_nesting_is_rejected(self):
        certificate = retampered_certificate(
            nstep_certificate(),
            lambda inputs: inputs.update(box_upper=['-1/4', '-1/4']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)

    def test_missing_flag_is_rejected(self):
        certificate = retampered_certificate(
            nstep_certificate(),
            lambda inputs: inputs.update(n_step_nesting=False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('n-step nesting flag', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = retampered_certificate(
            nstep_certificate(),
            lambda inputs: inputs.update(conclusion='fixed_point_existence'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_wrong_claim_is_rejected(self):
        import dataclasses

        certificate = nstep_certificate()
        wrong = dataclasses.replace(
            certificate, claim=ip.KRAWCZYK_ITERATION_CORE_CLAIM
        )
        report = ip.check_krawczyk_nstep_core_proof(wrong)
        self.assertFalse(report.is_valid)

    def test_changed_inputs_without_hash_update_are_rejected(self):
        import dataclasses

        certificate = nstep_certificate()
        stale = dataclasses.replace(
            certificate,
            proof={'inputs': dict(
                certificate.proof['inputs'], steps=5
            )},
        )
        report = ip.check_certificate_by_trusted_base(stale)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_steps_type_is_exact_in_checker(self):
        for steps in (True, '2', 2.0, None):
            with self.subTest(steps=steps):
                certificate = retampered_certificate(
                    nstep_certificate(),
                    lambda inputs, s=steps: inputs.update(steps=s),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.claim_holds)


if __name__ == '__main__':
    unittest.main()
