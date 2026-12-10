"""Contract tests for the cross-platform proof job in CI."""

import os
import re
import unittest
from pathlib import Path


# Windows proof verification returned for Level 4 finalization (WP-L4-5);
# proofs/WINDOWS_PROOF_DEFERRED.md is marked SUPERSEDED. The deferral list is
# kept (empty) so any future documented deferral follows the same contract:
# only listed platforms may be absent from the proof matrix.
DEFERRED_PROOF_OS = frozenset()
DEFERRAL_DOC = 'WINDOWS_PROOF_DEFERRED.md'


PROOF_MODULES = (
    # WP-2 baseline trusted-base and solver proof contracts.
    'test_trusted_base',
    'test_proof_ci_workflow_contract',
    'test_generated_proof_specs',
    'test_proof_carrying',
    'test_end_to_end_proof_pipeline',
    'test_expression_dag_certificates',
    'test_expression_form_certificates',
    'test_solver_theorem_contracts',
    'test_solver_core_contracts',
    'test_solver_preconditioning_iterate_core',
    'test_solver_krawczyk_nstep_core',
    'test_solver_affine_nstep_core',
    'test_solver_oettli_batch_core',
    'test_solver_fm_step_sound_core',
    'test_solver_subdivision_refinement_core',
    'test_family_hull_refinement_monotonicity_core',
    'test_legacy_witness_marking',
    'test_theorem_contract_instantiation',
    'test_expression_dag_whitelist_core',
    'test_expression_inclusion_core_bridge',
    'test_form_polynomial_core_instantiation',
    'test_pipeline_center_linkage',
    'test_pipeline_excluded_families',
    'test_kernel_narrow_imports',
    'test_enumeration_theorem_contracts',
    'test_subdivision_theorem_contracts',
    'test_formal_ae_theorem_contracts',
    'test_computer_arithmetic_certificates',
    'test_existence_certificates',
    'test_preconditioning',
    'test_subdivision_certificates',
    'test_formal_ae_certificates',
    'test_inner_maximality',
    'test_theorem_manifest',
    # WP-3 executable binary64 model and checker boundary.
    'test_binary64_checker_fenv_independence_core',
    'test_binary64_checker_wire_hardening',
    'test_binary64_infinity_nan_exclusion_core',
    'test_binary64_normal_outward_rounding_core',
    'test_binary64_out_of_range_boundary_core',
    'test_binary64_positive_normal_addition_core',
    'test_binary64_negative_normal_addition_core',
    'test_binary64_positive_same_binade_addition_core',
    'test_binary64_negative_normal_subtraction_core',
    'test_binary64_negative_normal_subtraction_positive_core',
    'test_binary64_positive_same_binade_subtraction_positive_core',
    'test_binary64_negative_normal_multiplication_core',
    'test_binary64_positive_same_binade_multiplication_core',
    'test_binary64_negative_normal_division_core',
    'test_binary64_positive_same_binade_division_core',
    'test_binary64_negative_normal_zero_difference_core',
    'test_binary64_positive_normal_zero_difference_core',
    'test_binary64_mixed_sign_zero_sum_core',
    'test_binary64_mixed_sign_addition_positive_core',
    'test_binary64_mixed_sign_addition_nonpositive_core',
    'test_binary64_mixed_sign_addition_reversed_positive_core',
    'test_binary64_mixed_sign_addition_reversed_nonpositive_core',
    'test_binary64_mixed_sign_multiplication_negative_core',
    'test_binary64_mixed_sign_multiplication_reversed_negative_core',
    'test_binary64_mixed_sign_division_negative_core',
    'test_binary64_mixed_sign_division_reversed_negative_core',
    'test_binary64_mixed_sign_subtraction_positive_core',
    'test_binary64_cross_binade_addition_core',
    'test_binary64_cross_binade_negative_addition_core',
    'test_binary64_automatic_binade_negative_addition_core',
    'test_binary64_cross_binade_subtraction_positive_core',
    'test_binary64_cross_binade_negative_subtraction_core',
    'test_binary64_automatic_binade_negative_subtraction_core',
    'test_binary64_cross_binade_negative_normal_subtraction_core',
    'test_binary64_automatic_binade_negative_normal_subtraction_core',
    'test_binary64_cross_binade_mixed_sign_addition_positive_core',
    'test_binary64_automatic_binade_mixed_sign_addition_core',
    'test_binary64_cross_binade_mixed_sign_subtraction_negative_core',
    'test_binary64_automatic_binade_mixed_sign_subtraction_negative_core',
    'test_binary64_cross_binade_mixed_sign_multiplication_negative_core',
    'test_binary64_automatic_binade_mixed_sign_multiplication_negative_core',
    'test_binary64_cross_binade_mixed_sign_division_negative_core',
    'test_binary64_automatic_binade_mixed_sign_division_negative_core',
    'test_binary64_cross_binade_mixed_sign_multiplication_reversed_negative_core',
    'test_binary64_automatic_binade_mixed_sign_multiplication_reversed_negative_core',
    'test_binary64_cross_binade_mixed_sign_division_reversed_negative_core',
    'test_binary64_automatic_binade_mixed_sign_division_reversed_negative_core',
    'test_binary64_cross_binade_mixed_sign_subtraction_reversed_positive_core',
    'test_binary64_automatic_binade_negative_subtraction_positive_core',
    'test_binary64_cross_binade_negative_normal_subtraction_positive_core',
    'test_binary64_automatic_binade_mixed_sign_subtraction_reversed_positive_core',
    'test_binary64_cross_binade_mixed_sign_addition_reversed_positive_core',
    'test_binary64_automatic_binade_mixed_sign_addition_reversed_positive_core',
    'test_binary64_cross_binade_mixed_sign_addition_nonpositive_core',
    'test_binary64_automatic_binade_mixed_sign_addition_nonpositive_core',
    'test_binary64_cross_binade_mixed_sign_addition_reversed_nonpositive_core',
    'test_binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_core',
    'test_binary64_cross_binade_multiplication_core',
    'test_binary64_cross_binade_negative_normal_multiplication_core',
    'test_binary64_automatic_binade_negative_normal_multiplication_core',
    'test_binary64_cross_binade_division_core',
    'test_binary64_cross_binade_negative_normal_division_core',
    'test_binary64_automatic_binade_negative_normal_division_core',
    'test_binary64_automatic_binade_selection_core',
    'test_binary64_automatic_binade_selection_subtraction_core',
    'test_binary64_automatic_binade_selection_multiplication_core',
    'test_binary64_automatic_binade_selection_division_core',
    'test_binary64_mixed_sign_subtraction_negative_core',
    'test_binary64_positive_normal_decode_core',
    'test_binary64_positive_normal_division_core',
    'test_binary64_positive_normal_multiplication_core',
    'test_binary64_positive_normal_subtraction_core',
    'test_binary64_positive_normal_subtraction_negative_core',
    'test_binary64_zero_subnormal_core',
    # WP-4 rational witnesses and the scoped WP-6 role theorem.
    'test_sqrt_rational_witness_enclosure_core',
    'test_sqrt_outward_rounding_core',
    'test_exp_rational_witness_enclosure_core',
    'test_exp_outward_rounding_core',
    'test_log_artanh_tail_witness_enclosure_core',
    'test_log_outward_rounding_core',
    'test_cos_rational_witness_enclosure_core',
    'test_cos_outward_rounding_core',
    'test_sin_rational_witness_enclosure_core',
    'test_sin_outward_rounding_core',
    'test_sin_cos_period_reduction_core',
    'test_sin_cos_symmetry_reduction_core',
    'test_sin_cos_primary_enclosure_core',
    'test_sin_cos_full_outward_enclosure_core',
    'test_sin_cos_monotone_ring_core',
    'test_sin_cos_monotone_ring_q_core',
    'test_sin_cos_tight_full_outward_enclosure_core',
    'test_sin_cos_tight_full_outward_enclosure_q_core',
    'test_exp_full_outward_enclosure_core',
    'test_exp_tight_full_outward_enclosure_core',
    'test_log_full_outward_enclosure_core',
    'test_log_tight_full_outward_enclosure_core',
    'test_sqrt_full_outward_enclosure_core',
    'test_sqrt_tight_outward_enclosure_core',
    'test_sqrt_tight_full_outward_enclosure_core',
    'test_rational_witness_role',
    # WP-5 extracted/reference/bridge/wire role slices.
    'test_stage5_bridge_role',
    'test_stage5_ci_contract',
    'test_stage5_exported_endpoint_order',
    'test_stage5_pinned_native_conformance',
    'test_stage5_extracted_endpoint_order',
    'test_stage5_integration',
    'test_stage5_oracle_properties',
    'test_stage5_reference',
    'test_stage5_regression_oracle',
    'test_stage5_wire_serialization',
)


def matrix_oses(text: str) -> set:
    """Read the operating-system matrix from a workflow text."""
    start = text.index('os: [')
    end = text.index(']', start)
    return set(re.findall(r'[a-z]+-latest', text[start:end]))


def workflow_proof_modules(text: str) -> tuple:
    """Read the exact ordered unittest module list from a workflow text."""
    invocation = text[text.index('python -W ignore -m unittest'):]
    modules = []
    for raw_line in invocation.splitlines()[1:]:
        line = raw_line.strip()
        if not line:
            break
        continued = line.endswith('\\')
        if continued:
            line = line[:-1].strip()
        modules.append(line)
        if not continued:
            break
    return tuple(modules)


class ProofCIWorkflowContractTests(unittest.TestCase):
    """Keep the proof job present and aligned with the wheel-build matrix."""

    @classmethod
    def setUpClass(cls):
        workspace = os.environ.get('GITHUB_WORKSPACE')
        candidates = []
        if workspace:
            candidates.append(
                Path(workspace) / '.github' / 'workflows' / 'proof.yml'
            )
        candidates.append(
            Path(__file__).resolve().parents[1]
            / '.github'
            / 'workflows'
            / 'proof.yml'
        )
        cls.workflow_path = next(
            (path for path in candidates if path.is_file()), None
        )
        if cls.workflow_path is None:
            raise unittest.SkipTest('proof workflow file is not available')
        cls.workflow_text = cls.workflow_path.read_text(encoding='utf-8')
        cls.build_text = (
            cls.workflow_path.with_name('build_wheels.yml').read_text(
                encoding='utf-8'
            )
        )

    def test_workflow_file_is_not_empty(self):
        self.assertTrue(self.workflow_text.strip())

    def test_workflow_runs_on_push_pull_request_and_dispatch(self):
        for trigger in ('push:', 'pull_request:', 'workflow_dispatch:'):
            with self.subTest(trigger=trigger):
                self.assertIn(trigger, self.workflow_text)
        self.assertIn('branches: [main, master]', self.workflow_text)

    def test_all_supported_platforms_are_covered(self):
        wheel_oses = matrix_oses(self.build_text)
        proof_oses = matrix_oses(self.workflow_text)
        self.assertTrue(wheel_oses)
        self.assertTrue(proof_oses)
        # The proof matrix must be a subset of the wheel-build matrix: every
        # proof platform also ships wheels.
        self.assertLessEqual(proof_oses, wheel_oses)
        # A platform may be missing from the proof matrix only if it is on the
        # explicit deferral list and that deferral is documented.
        deferred = wheel_oses - proof_oses
        self.assertLessEqual(deferred, set(DEFERRED_PROOF_OS))
        if deferred:
            doc = (
                self.workflow_path.parents[2] / 'proofs' / DEFERRAL_DOC
            ).read_text(encoding='utf-8')
            self.assertIn('Level 4', doc)
            self.assertIn('F-04', doc)
            self.assertIn('Level 3', doc)
        self.assertIn('runs-on: ${{ matrix.os }}', self.workflow_text)
        self.assertIn('fail-fast: false', self.workflow_text)

    def test_installed_wheel_is_used_outside_the_checkout(self):
        self.assertIn('python -m pip install ".[viz]"', self.workflow_text)
        self.assertLess(
            self.workflow_text.index('python -m pip install'),
            self.workflow_text.index('python -W ignore -m unittest'),
        )
        self.assertIn(
            'working-directory: ${{ runner.temp }}/intvalpy-proof-tests',
            self.workflow_text,
        )
        self.assertIn('PYTHONPATH: ${{ github.workspace }}/test', self.workflow_text)
        self.assertIn(
            'source tree shadows the installed wheel', self.workflow_text
        )

    def test_generated_specs_are_checked_before_the_proof_suite(self):
        check_command = (
            'python "$GITHUB_WORKSPACE/doc/generate_proof_specs.py" --check'
        )
        self.assertIn(check_command, self.workflow_text)
        self.assertLess(
            self.workflow_text.index(check_command),
            self.workflow_text.index('python -W ignore -m unittest'),
        )

    def test_formal_theorem_manifest_is_checked_before_the_proof_suite(self):
        check_command = (
            'python "$GITHUB_WORKSPACE/proofs/manage_theorem_manifest.py" --check'
        )
        self.assertIn(check_command, self.workflow_text)
        self.assertLess(
            self.workflow_text.index(check_command),
            self.workflow_text.index('python -W ignore -m unittest'),
        )

    def test_pinned_lean_proofs_are_compiled_before_the_proof_suite(self):
        manifest_check = (
            'python "$GITHUB_WORKSPACE/proofs/manage_theorem_manifest.py" --check'
        )
        install_step = 'name: Install pinned Lean toolchain'
        cache_step = 'run: lake exe cache get'
        compile_step = 'run: lake build IntvalpyKernel'
        self.assertIn(install_step, self.workflow_text)
        self.assertIn('default-toolchain none', self.workflow_text)
        self.assertIn('elan toolchain install "$(cat lean-toolchain)"', self.workflow_text)
        self.assertIn(cache_step, self.workflow_text)
        self.assertIn(compile_step, self.workflow_text)
        self.assertLess(
            self.workflow_text.index(manifest_check),
            self.workflow_text.index(install_step),
        )
        self.assertLess(
            self.workflow_text.index(install_step),
            self.workflow_text.index(cache_step),
        )
        self.assertLess(
            self.workflow_text.index(cache_step),
            self.workflow_text.index(compile_step),
        )
        self.assertLess(
            self.workflow_text.index(compile_step),
            self.workflow_text.index('python -W ignore -m unittest'),
        )

    def test_every_run_step_uses_bash_for_cross_platform_paths(self):
        run_steps = len(re.findall(r'^\s+run: ', self.workflow_text, re.M))
        self.assertGreaterEqual(run_steps, 5)
        self.assertGreaterEqual(
            self.workflow_text.count('shell: bash'), run_steps
        )

    def test_proof_modules_are_explicit(self):
        # Exact equality catches both a missing/extra workflow module and a
        # drift in PROOF_MODULES itself (NA-01 from AUDIT70).
        self.assertEqual(workflow_proof_modules(self.workflow_text), PROOF_MODULES)

    def test_trusted_base_and_negative_tests_are_in_the_job(self):
        self.assertIn('test_trusted_base', self.workflow_text)
        self.assertIn('test_end_to_end_proof_pipeline', self.workflow_text)
        self.assertIn('test_solver_theorem_contracts', self.workflow_text)

    def test_there_is_one_unittest_invocation(self):
        self.assertEqual(
            self.workflow_text.count('python -W ignore -m unittest'), 1
        )
        self.assertNotIn('pytest', self.workflow_text.lower())

    def test_no_step_can_be_skipped(self):
        self.assertNotIn('continue-on-error:', self.workflow_text)
        self.assertNotIn('  if:', self.workflow_text)

    def test_text_files_are_checked_out_with_lf_endings(self):
        root = self.workflow_path.parents[2]
        attributes = (root / '.gitattributes').read_text(encoding='utf-8')
        self.assertIn('* text=auto eol=lf', attributes)

    def test_kernel_slice_checker_tests_are_in_the_job(self):
        modules = workflow_proof_modules(self.workflow_text)
        slice_modules = (
            'test_binary64_positive_normal_addition_core',
            'test_binary64_checker_wire_hardening',
            'test_sqrt_rational_witness_enclosure_core',
            'test_rational_witness_role',
            'test_stage5_bridge_role',
            'test_stage5_wire_serialization',
        )
        for module in slice_modules:
            with self.subTest(module=module):
                self.assertIn(module, modules)

    def test_native_stage5_rebuild_is_not_enabled_in_the_proof_job(self):
        self.assertNotIn('INTVALPY_STAGE5_NATIVE_BUILD', self.workflow_text)

    def test_native_stage5_library_stays_in_the_ubuntu_job(self):
        self.assertNotIn('build_stage5_reference.sh', self.workflow_text)
        tests_workflow = self.workflow_path.with_name('tests.yml').read_text(
            encoding='utf-8'
        )
        self.assertIn('proofs/build_stage5_reference.sh', tests_workflow)
        self.assertIn('INTVALPY_STAGE5_REFERENCE_LIBRARY', tests_workflow)


if __name__ == '__main__':
    unittest.main()
