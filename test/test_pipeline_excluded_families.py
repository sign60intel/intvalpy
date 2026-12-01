"""Tests for WP-L4-1 slice 30: legacy solver families stay out of the pipeline.

The pipeline chain covers inclusion, centered form, Krawczyk existence and
the theorem contract. LP/floating-point-LP hulls, the LP/FE solver and the
legacy PSS/PPS implementation are explicitly excluded scope: their outputs
cannot serve as pipeline stages even when individually produced without
error.
"""

import unittest
from dataclasses import replace

import intvalpy as ip
import intvalpy.kernel.proof_carrying as pc


def sqrt_expression_and_box():
    x_coordinate, = ip.interval_variables('x_coordinate')
    return x_coordinate ** 2 - 2, (ip.Interval(1, 2),)


def scalar_residual(bounds):
    return bounds[0] ** 2 - 2


def scalar_jacobian(bounds):
    return 2 * bounds[0]


def resplice(pipeline, stages):
    stage_inputs_hashes = tuple(stage.inputs_hash for stage in stages)
    stage_proof_digests = tuple(pc.canonical_digest(stage.proof) for stage in stages)
    inputs = dict(pipeline.proof['inputs'])
    inputs['stage_inputs_hashes'] = list(stage_inputs_hashes)
    inputs['stage_proof_digests'] = list(stage_proof_digests)
    return replace(
        pipeline,
        stage_certificates=tuple(stages),
        proof={'inputs': inputs},
        inputs_hash=pc.canonical_digest(inputs),
    )


class PipelineExcludedFamiliesTest(unittest.TestCase):
    def test_excluded_claims_name_the_legacy_solver_families(self):
        spec = ip.end_to_end_pipeline_spec_facts()
        for token in (
            'lp_solver_verification',
            'correctness_of_lp_fe_solver',
            'correctness_of_the_legacy_pss_pps_implementation',
        ):
            self.assertIn(token, spec['excluded_claims'])
        self.assertNotIn('verified', ' '.join(spec['excluded_claims']))

    def test_hansen_sengupta_witness_cannot_be_a_pipeline_stage(self):
        expression, box = sqrt_expression_and_box()
        pipeline = ip.end_to_end_pipeline_certificate(expression, box)
        stages = pipeline.stage_certificates
        witness = ip.hansen_sengupta_certificate(
            scalar_residual, scalar_jacobian, box
        )
        # The witness carries no claim and its own checker rejects it.
        self.assertFalse(witness.claim)
        self.assertFalse(witness.check().is_valid)
        spliced = resplice(pipeline, (stages[0], stages[1], witness, stages[3]))
        report = spliced.check()
        self.assertFalse(report.is_valid)
        self.assertIn('stage 2 claim does not match', ' '.join(report.errors))

    def test_rohn_lp_cell_cannot_be_a_pipeline_stage(self):
        expression, box = sqrt_expression_and_box()
        pipeline = ip.end_to_end_pipeline_certificate(expression, box)
        stages = pipeline.stage_certificates
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        cell = ip.rohn_cell_certificate(matrix, rhs, (1,))
        self.assertTrue(cell.check().is_valid)
        # The cell is decided by its own checker, but its claim is foreign
        # to the pipeline and its floating-point LP enclosure is not proof.
        self.assertNotIn(cell.claim, spec_claims())
        spliced = resplice(pipeline, (cell, stages[1], stages[2], stages[3]))
        report = spliced.check()
        self.assertFalse(report.is_valid)
        self.assertIn('stage 0 claim does not match', ' '.join(report.errors))

    def test_plain_legacy_vectors_have_no_claim_and_cannot_enter_dispatch(self):
        # PSS/PPS document plain interval vectors as their return type
        # ("Returns an optimal interval vector"); such outputs carry no
        # claim/proof term and the trusted base rejects them outright.
        legacy_vector = ip.asinterval([ip.Interval(1, 2)])
        self.assertIsNone(getattr(legacy_vector, 'claim', None))
        self.assertIsNone(getattr(legacy_vector, 'proof', None))
        report = pc.check_certificate_by_trusted_base(legacy_vector)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'claim has no trusted-base checker', ' '.join(report.errors)
        )


def spec_claims():
    return tuple(ip.end_to_end_pipeline_spec_facts()['stage_claims'])


if __name__ == '__main__':
    unittest.main()
