"""Tests for the WP-L4-1 slice 12 FM step-soundness core and its checker.

The checker is the executable counterpart of
``OrthantEliminationCore.fourier_motzkin_elimination_step_sound``: it
verifies the pivot signs and recomputes the eliminated row and bound
exactly. It proves no multi-step trace soundness, completeness,
enumeration, LP-solver or compiled claim; those remain excluded.
"""

import copy
import unittest

import intvalpy as ip


def step_inputs():
    """Return a sign-correct elimination step with matching derived row."""
    return {
        'upper_coefficients': ['2', '1'],
        'lower_coefficients': ['-1', '2'],
        'upper_bound': '0',
        'lower_bound': '0',
        'derived_coefficients': ['0', '5/2'],
        'derived_bound': '0',
        'pivot_index': 0,
        'step_soundness_holds': True,
    }


class FourierMotzkinStepSoundnessTest(unittest.TestCase):
    def certificate(self, **overrides):
        specification = ip.fourier_motzkin_step_soundness_core_spec_facts()
        inputs = {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
        inputs.update(step_inputs())
        inputs.update(overrides)
        return ip.Certificate(
            claim=ip.FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )

    def retampered(self, certificate, mutate):
        inputs = copy.deepcopy(certificate.proof['inputs'])
        mutate(inputs)
        return ip.Certificate(
            claim=certificate.claim,
            proof={'inputs': inputs},
            checker_version=certificate.checker_version,
            inputs_hash=ip.canonical_digest(inputs),
        )

    def test_spec_declares_no_external_hypotheses(self):
        specification = ip.fourier_motzkin_step_soundness_core_spec_facts()
        self.assertEqual(
            specification['theorem_name'],
            'fourier_motzkin_elimination_step_sound',
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertTrue(specification['checked_facts'])
        for excluded in (
            'multi_step_elimination_trace_soundness',
            'complete_orthant_enumeration',
            'full_subdivision_hull_guarantee',
            'jansson_graph_guarantee',
            'lp_solver_verification',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_claim_is_in_trusted_base(self):
        self.assertIn(
            ip.FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
            ip.trusted_base_checkers(),
        )
        self.assertIsNotNone(
            ip.solver_core_contract_facts(
                ip.FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM
            )
        )

    def test_valid_certificate_holds(self):
        report = ip.check_certificate_by_trusted_base(self.certificate())
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_deterministic(self):
        first = ip.check_certificate_by_trusted_base(self.certificate())
        second = ip.check_certificate_by_trusted_base(self.certificate())
        self.assertEqual(first, second)

    def test_nonpositive_upper_pivot_is_rejected(self):
        certificate = self.retampered(
            self.certificate(),
            lambda inputs: inputs.update(upper_coefficients=['0', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('upper pivot', ' '.join(report.errors))

    def test_nonnegative_lower_pivot_is_rejected(self):
        certificate = self.retampered(
            self.certificate(),
            lambda inputs: inputs.update(lower_coefficients=['0', '2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('lower pivot', ' '.join(report.errors))

    def test_derived_mismatch_is_rejected(self):
        certificate = self.retampered(
            self.certificate(),
            lambda inputs: inputs.update(derived_coefficients=['0', '5/3']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('derived coefficients', ' '.join(report.errors))

    def test_derived_bound_mismatch_is_rejected(self):
        certificate = self.retampered(
            self.certificate(),
            lambda inputs: inputs.update(derived_bound='1'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('derived bound', ' '.join(report.errors))

    def test_missing_flag_is_rejected(self):
        certificate = self.retampered(
            self.certificate(),
            lambda inputs: inputs.update(step_soundness_holds=False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('step soundness flag', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = self.retampered(
            self.certificate(),
            lambda inputs: inputs.update(conclusion='complete_orthant_enumeration'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_wrong_claim_is_rejected(self):
        import dataclasses

        certificate = self.certificate()
        wrong = dataclasses.replace(
            certificate, claim=ip.ORTHANT_ELIMINATION_CORE_CLAIM
        )
        report = ip.check_fourier_motzkin_step_soundness_core_proof(wrong)
        self.assertFalse(report.is_valid)

    def test_changed_inputs_without_hash_update_are_rejected(self):
        import dataclasses

        certificate = self.certificate()
        stale = dataclasses.replace(
            certificate,
            proof={'inputs': dict(
                certificate.proof['inputs'], upper_bound='1'
            )},
        )
        report = ip.check_certificate_by_trusted_base(stale)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_pivot_type_is_exact(self):
        for pivot in (True, '0', 0.0, None, 5):
            with self.subTest(pivot=pivot):
                certificate = self.retampered(
                    self.certificate(),
                    lambda inputs, p=pivot: inputs.update(pivot_index=p),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.claim_holds)

    def test_non_rational_inputs_are_rejected(self):
        certificate = self.retampered(
            self.certificate(),
            lambda inputs: inputs.update(upper_coefficients=['2', 'oops']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_dimension_mismatch_is_rejected(self):
        certificate = self.retampered(
            self.certificate(),
            lambda inputs: inputs.update(derived_coefficients=['0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)


if __name__ == '__main__':
    unittest.main()
