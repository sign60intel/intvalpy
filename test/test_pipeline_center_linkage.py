"""Tests for WP-L4-1 slice 29: pipeline center linkage.

The pipeline checker links DAG, box and Jacobian across stages. This module
pins the fourth link from the WP-L4-4 plan: the form center and the solver
center must denote the same point. A foreign (but individually valid) form
stage with a different center is rejected even with fully recomputed
metadata. A stale checker version in any stage is rejected through the
stage checker.
"""

import copy
import unittest
from dataclasses import replace
from fractions import Fraction

import intvalpy as ip
import intvalpy.kernel.proof_carrying as pc


def sqrt_pipeline():
    x_coordinate, = ip.interval_variables('x_coordinate')
    expression = x_coordinate ** 2 - 2
    box = (ip.Interval(1, 2),)
    return expression, box, ip.end_to_end_pipeline_certificate(expression, box)


def resplice(pipeline, stages):
    """Rebuild pipeline metadata around replacement stages."""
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


class PipelineCenterLinkageTest(unittest.TestCase):
    def test_honest_centers_match_and_digest_is_canonical(self):
        _, _, pipeline = sqrt_pipeline()
        stages = pipeline.stage_certificates
        form_center = [float(Fraction(item)) for item in stages[1].proof['inputs']['center']]
        solver_center = [float(Fraction(str(item))) for item in stages[2].proof['inputs']['center']]
        self.assertEqual(form_center, solver_center)
        self.assertEqual(
            pipeline.center_digest,
            pc.canonical_digest([repr(value) for value in form_center]),
        )
        self.assertEqual(
            pipeline.proof['inputs']['center_digest'], pipeline.center_digest
        )

    def test_foreign_center_stage_is_rejected(self):
        expression, box, pipeline = sqrt_pipeline()
        stages = pipeline.stage_certificates
        foreign_form = ip.centered_form_certificate(expression, box, center=[1.1])
        self.assertTrue(foreign_form.check().is_valid)
        spliced = resplice(pipeline, (stages[0], foreign_form, stages[2], stages[3]))
        report = spliced.check()
        self.assertFalse(report.is_valid)
        self.assertIn('center differs', ' '.join(report.errors))

    def test_tampered_center_digest_is_rejected(self):
        _, _, pipeline = sqrt_pipeline()
        tampered = replace(pipeline, center_digest='0' * 64)
        report = tampered.check()
        self.assertFalse(report.is_valid)
        self.assertIn('center digest does not match', ' '.join(report.errors))

    def test_stale_stage_checker_version_is_rejected(self):
        _, _, pipeline = sqrt_pipeline()
        stages = pipeline.stage_certificates
        stale = replace(stages[1], checker_version='0.0.0')
        spliced = resplice(pipeline, (stages[0], stale, stages[2], stages[3]))
        report = spliced.check()
        self.assertFalse(report.is_valid)
        self.assertIn('stage 1 checker rejected its proof', ' '.join(report.errors))

    def test_solver_on_another_box_is_rejected(self):
        from intvalpy.nonlinear.existence_certificates import (
            expression_jacobian,
            expression_residual,
            krawczyk_certificate,
        )

        expression, _, pipeline = sqrt_pipeline()
        stages = pipeline.stage_certificates
        # A solver proof that holds on its own box, but that box (and its
        # midpoint center) differs from the pipeline box.
        other_box = (ip.Interval(0.5, 2),)
        foreign_solver = krawczyk_certificate(
            expression_residual(expression),
            expression_jacobian(expression),
            other_box,
        )
        self.assertTrue(foreign_solver.check().is_valid)
        foreign_contract = ip.build_theorem_contract(foreign_solver)
        spliced = resplice(
            pipeline, (stages[0], stages[1], foreign_solver, foreign_contract)
        )
        report = spliced.check()
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
