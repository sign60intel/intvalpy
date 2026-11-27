"""Tests for the end-to-end expression-to-theorem proof pipeline."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def sqrt_expression_and_box():
    """Return an expression for which the Krawczyk test succeeds."""
    x_coordinate, = ip.interval_variables('x_coordinate')
    return x_coordinate ** 2 - 2, (ip.Interval(1, 2),)


class PipelineConstruction(unittest.TestCase):
    def setUp(self):
        self.expression, self.box = sqrt_expression_and_box()
        self.pipeline = ip.end_to_end_pipeline_certificate(self.expression, self.box)

    def test_public_symbols_are_exported(self):
        for exported in (
            ip.END_TO_END_PIPELINE_CLAIM,
            ip.ProofPipelineCertificate,
            ip.end_to_end_pipeline_certificate,
            ip.end_to_end_pipeline_spec_facts,
            ip.check_end_to_end_pipeline_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_is_not_labelled_verified(self):
        self.assertIn('pipeline', ip.END_TO_END_PIPELINE_CLAIM)
        self.assertNotIn('verified', ip.END_TO_END_PIPELINE_CLAIM)

    def test_pipeline_is_accepted(self):
        report = self.pipeline.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.pipeline.is_certified)
        self.assertEqual(self.pipeline.claim, ip.END_TO_END_PIPELINE_CLAIM)

    def test_four_stages_are_linked_in_order(self):
        stages = self.pipeline.stage_certificates
        self.assertEqual(
            tuple(stage.claim for stage in stages),
            ip.end_to_end_pipeline_spec_facts()['stage_claims'],
        )
        for stage in stages:
            self.assertTrue(stage.check().is_valid, stage.check().errors)

    def test_every_stage_is_certified_on_its_own(self):
        for stage in self.pipeline.stage_certificates:
            with self.subTest(stage=stage.claim):
                self.assertTrue(stage.is_certified)

    def test_stage_metadata_matches_the_certificates(self):
        stages = self.pipeline.stage_certificates
        self.assertEqual(
            self.pipeline.stage_inputs_hashes,
            tuple(stage.inputs_hash for stage in stages),
        )
        self.assertEqual(
            self.pipeline.stage_proof_digests,
            tuple(ip.canonical_digest(stage.proof) for stage in stages),
        )
        inputs = self.pipeline.proof['inputs']
        self.assertEqual(
            tuple(inputs['stage_inputs_hashes']), self.pipeline.stage_inputs_hashes
        )
        self.assertEqual(
            tuple(inputs['stage_proof_digests']), self.pipeline.stage_proof_digests
        )

    def test_dag_box_and_jacobian_digests_link_the_stages(self):
        stages = self.pipeline.stage_certificates
        self.assertEqual(
            self.pipeline.expression_dag_digest,
            ip.canonical_digest(stages[0].proof['inputs']['dag']),
        )
        self.assertEqual(
            self.pipeline.expression_dag_digest,
            ip.canonical_digest(stages[1].proof['inputs']['dag']),
        )
        self.assertEqual(
            self.pipeline.box_digest,
            ip.canonical_digest(
                stages[1].proof['inputs']['box']
            ),
        )
        self.assertEqual(
            self.pipeline.jacobian_digest,
            ip.canonical_digest(stages[1].proof['inputs']['jacobian']),
        )

    def test_specification_separates_hypotheses_facts_and_exclusions(self):
        spec = ip.end_to_end_pipeline_spec_facts()
        self.assertEqual(self.pipeline.external_hypotheses, tuple(spec['external_hypotheses']))
        self.assertEqual(self.pipeline.checked_facts, tuple(spec['checked_facts']))
        self.assertEqual(self.pipeline.excluded_claims, tuple(spec['excluded_claims']))
        self.assertEqual(self.pipeline.conclusion, spec['conclusion'])
        self.assertIn('supplied_jacobian_box_encloses_the_true_jacobian', spec['external_hypotheses'])
        self.assertIn('compiled_kernel_verification', spec['excluded_claims'])

    def test_certificate_envelope_is_canonical(self):
        self.assertIsInstance(self.pipeline, ip.Certificate)
        self.assertEqual(
            self.pipeline.checker_version, ip.CERTIFICATE_CHECKER_VERSION
        )
        self.assertEqual(
            self.pipeline.inputs_hash,
            ip.canonical_digest(self.pipeline.proof['inputs']),
        )

    def test_builder_rejects_a_failing_solver_stage(self):
        x_coordinate, = ip.interval_variables('x_coordinate')
        expression = x_coordinate ** 2 + 100
        with self.assertRaisesRegex(ValueError, 'Krawczyk stage'):
            ip.end_to_end_pipeline_certificate(expression, (ip.Interval(1, 2),))


class RejectedPipelineCertificates(unittest.TestCase):
    def setUp(self):
        self.expression, self.box = sqrt_expression_and_box()
        self.pipeline = ip.end_to_end_pipeline_certificate(self.expression, self.box)

    def _with_inputs(self, **changes):
        proof = copy.deepcopy(self.pipeline.proof)
        proof['inputs'].update(changes)
        return replace(
            self.pipeline,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )

    def _with_stage(self, index, stage):
        stages = list(self.pipeline.stage_certificates)
        stages[index] = stage
        return self._with_rebuilt_stages(stages)

    def _with_rebuilt_stages(self, stages):
        proof = copy.deepcopy(self.pipeline.proof)
        proof['inputs']['stage_inputs_hashes'] = [
            stage.inputs_hash for stage in stages
        ]
        proof['inputs']['stage_proof_digests'] = [
            ip.canonical_digest(stage.proof) for stage in stages
        ]
        return replace(
            self.pipeline,
            stage_certificates=tuple(stages),
            stage_inputs_hashes=tuple(stage.inputs_hash for stage in stages),
            stage_proof_digests=tuple(
                ip.canonical_digest(stage.proof) for stage in stages
            ),
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )

    def _assert_rejected(self, certificate, expected_message):
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertFalse(certificate.is_certified)
        self.assertIn(expected_message, ' '.join(report.errors))

    def test_wrong_stage_claim_is_rejected(self):
        stages = list(self.pipeline.stage_certificates)
        stages[1] = replace(
            stages[1], claim='expression.other_form.v1'
        )
        certificate = self._with_rebuilt_stages(stages)
        self._assert_rejected(certificate, 'stage 1 claim')

    def test_swapped_form_stage_is_rejected_by_dag_digest(self):
        x_coordinate, = ip.interval_variables('x_coordinate')
        other_expression = x_coordinate ** 2 + x_coordinate
        other_form = ip.centered_form_certificate(other_expression, self.box)
        certificate = self._with_stage(1, other_form)
        self._assert_rejected(certificate, 'expression DAG differs')

    def test_tampered_stage_inputs_hash_is_rejected(self):
        certificate = self._with_inputs(
            stage_inputs_hashes=['0' * 64] + list(
                self.pipeline.proof['inputs']['stage_inputs_hashes'][1:]
            )
        )
        self._assert_rejected(certificate, 'stage_inputs_hashes')

    def test_tampered_stage_proof_digest_is_rejected(self):
        certificate = self._with_inputs(
            stage_proof_digests=['0' * 64] + list(
                self.pipeline.proof['inputs']['stage_proof_digests'][1:]
            )
        )
        self._assert_rejected(certificate, 'stage_proof_digests')

    def test_tampered_dag_digest_is_rejected(self):
        certificate = replace(self.pipeline, expression_dag_digest='0' * 64)
        self._assert_rejected(certificate, 'expression DAG digest')

    def test_tampered_box_digest_is_rejected(self):
        certificate = replace(self.pipeline, box_digest='0' * 64)
        self._assert_rejected(certificate, 'box digest')

    def test_tampered_jacobian_digest_is_rejected(self):
        certificate = replace(self.pipeline, jacobian_digest='0' * 64)
        self._assert_rejected(certificate, 'Jacobian digest')

    def test_tampered_external_hypotheses_are_rejected(self):
        certificate = replace(
            self.pipeline, external_hypotheses=('invented_hypothesis',)
        )
        self._assert_rejected(certificate, 'external_hypotheses')

    def test_tampered_checked_facts_are_rejected(self):
        certificate = replace(self.pipeline, checked_facts=())
        self._assert_rejected(certificate, 'checked_facts')

    def test_tampered_excluded_claims_are_rejected(self):
        certificate = replace(self.pipeline, excluded_claims=())
        self._assert_rejected(certificate, 'excluded_claims')

    def test_tampered_conclusion_is_rejected(self):
        certificate = replace(self.pipeline, conclusion='everything_is_proven')
        self._assert_rejected(certificate, 'conclusion')

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.pipeline, inputs_hash='0' * 64)
        self._assert_rejected(certificate, 'inputs hash')

    def test_incompatible_checker_version_is_rejected(self):
        certificate = replace(self.pipeline, checker_version='0.0.0')
        self._assert_rejected(certificate, 'checker version')

    def test_wrong_pipeline_claim_is_rejected(self):
        certificate = replace(self.pipeline, claim='pipeline.other.v1')
        self._assert_rejected(
            certificate, 'claim has no trusted-base checker'
        )

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_end_to_end_pipeline_proof(
            self.pipeline, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))

    def test_tampered_solver_box_is_rejected(self):
        stages = list(self.pipeline.stage_certificates)
        solver = stages[2]
        proof = copy.deepcopy(solver.proof)
        proof['inputs']['box'][0] = [1.0, 3.0]
        stages[2] = replace(
            solver,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        certificate = self._with_rebuilt_stages(stages)
        self._assert_rejected(certificate, 'box differs')

    def test_tampered_contract_base_link_is_rejected(self):
        stages = list(self.pipeline.stage_certificates)
        contract = stages[3]
        stages[3] = replace(contract, base_inputs_hash='0' * 64)
        certificate = self._with_rebuilt_stages(stages)
        self._assert_rejected(certificate, 'base_inputs_hash')


class RegressionBaselineAuditTests(unittest.TestCase):
    def setUp(self):
        reference_format = ip.ReferenceFormat(4, 4)
        self.division_reports = (
            ip.compare_cython_point_endpoints(
                ip.Stage5RegressionCase(reference_format, 3, 4)
            ),
            ip.compare_cython_point_endpoints(
                ip.Stage5RegressionCase(reference_format, 3, 16)
            ),
        )
        self.addition_report = ip.compare_cython_point_addition(
            ip.Stage5RegressionCase(reference_format, 1, 16),
            ip.Stage5RegressionCase(reference_format, 1, 16),
        )
        self.certificate = ip.regression_baseline_certificate(
            (*self.division_reports, self.addition_report)
        )

    def rebuild_with_inputs(self, inputs):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs'] = inputs
        return replace(
            self.certificate, proof=proof, inputs_hash=ip.canonical_digest(inputs)
        )

    def test_baseline_certificate_is_accepted(self):
        report = self.certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds, report.errors)
        self.assertTrue(self.certificate.is_certified)

    def test_spec_is_exported_and_excludes_conformance(self):
        spec = ip.regression_baseline_spec_facts()
        self.assertIn(ip.REGRESSION_BASELINE_CLAIM, ip.trusted_base_claims())
        self.assertNotIn('conformance', ip.REGRESSION_BASELINE_CLAIM)
        self.assertNotIn('verified', ip.REGRESSION_BASELINE_CLAIM)
        for non_claim in (
            'cython_conformance', 'compiled_binary64_conformance',
            'machine_checked_kernel', 'full_binary64_coverage',
        ):
            self.assertIn(non_claim, spec['excluded_claims'])

    def test_rehashed_reference_endpoint_tampering_is_rejected(self):
        inputs = copy.deepcopy(self.certificate.proof['inputs'])
        inputs['observations'][0]['reference_up'] = '1'
        certificate = self.rebuild_with_inputs(inputs)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertTrue(
            any('reference endpoints' in error for error in report.errors),
            report.errors,
        )

    def test_rehashed_kernel_endpoint_tampering_is_rejected(self):
        inputs = copy.deepcopy(self.certificate.proof['inputs'])
        inputs['observations'][0]['kernel_up'] = '1'
        certificate = self.rebuild_with_inputs(inputs)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertTrue(
            any('enclosure' in error for error in report.errors), report.errors
        )

    def test_unsupported_operation_is_rejected(self):
        inputs = copy.deepcopy(self.certificate.proof['inputs'])
        inputs['observations'][0]['operation'] = 'multiplication'
        certificate = self.rebuild_with_inputs(inputs)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertTrue(
            any('unsupported operation' in error for error in report.errors),
            report.errors,
        )

    def test_rehashed_grid_flag_tampering_is_rejected(self):
        for tampered_flag in (None, 1):
            with self.subTest(tampered_flag=tampered_flag):
                inputs = copy.deepcopy(self.certificate.proof['inputs'])
                if tampered_flag is None:
                    del inputs['observations'][0]['is_on_quantum_grid']
                else:
                    inputs['observations'][0]['is_on_quantum_grid'] = tampered_flag
                certificate = self.rebuild_with_inputs(inputs)
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertTrue(
                    any('grid flag is not a boolean' in error for error in report.errors),
                    report.errors,
                )

    def test_non_claim_tampering_is_rejected(self):
        inputs = copy.deepcopy(self.certificate.proof['inputs'])
        inputs['oracle_non_claims'] = []
        certificate = self.rebuild_with_inputs(inputs)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertTrue(
            any('non-claims' in error for error in report.errors), report.errors
        )

    def test_non_report_inputs_are_rejected_by_the_builder(self):
        with self.assertRaises(ValueError):
            ip.regression_baseline_certificate([object()])


if __name__ == '__main__':
    unittest.main()
