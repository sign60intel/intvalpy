"""Tests for the family-hull refinement monotonicity core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def refinement_monotonicity_payload():
    """Return a coarse box refined into two sub-boxes with an assignment."""
    return {
        'coarse_boxes': [[['0', '4']]],
        'fine_boxes': [[['0', '1']], [['1', '4']]],
        'assignment': [0, 0],
        'refinement_holds': True,
    }


def refinement_monotonicity_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.family_hull_refinement_monotonicity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else refinement_monotonicity_payload()
    )
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return ip.Certificate(
        claim=ip.FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class FamilyHullRefinementMonotonicityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM,
            ip.family_hull_refinement_monotonicity_spec_facts,
            ip.check_family_hull_refinement_monotonicity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.family_hull_refinement_monotonicity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'family_hull_refinement_monotonicity'
        )
        for excluded in (
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'sequential_subdivision_guarantee',
            'division_support',
            'integer_power_support',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class FamilyHullRefinementMonotonicityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = refinement_monotonicity_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_family_hull_refinement_monotonicity_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_strict_shrink_is_accepted(self):
        payload = refinement_monotonicity_payload()
        payload['coarse_boxes'] = [[['0', '4']]]
        payload['fine_boxes'] = [[['1', '3']]]
        payload['assignment'] = [0]
        report = ip.check_certificate_by_trusted_base(
            refinement_monotonicity_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_uncovered_fine_box_is_rejected(self):
        payload = refinement_monotonicity_payload()
        payload['fine_boxes'] = [[['0', '5']]]
        payload['assignment'] = [0]
        report = ip.check_certificate_by_trusted_base(
            refinement_monotonicity_certificate(payload)
        )
        self.assertFalse(report.claim_holds)
        self.assertIn('refinement inclusion fails', ' '.join(report.errors))

    def test_assignment_out_of_range_is_rejected(self):
        payload = refinement_monotonicity_payload()
        payload['fine_boxes'] = [[['1', '3']]]
        payload['assignment'] = [1]
        report = ip.check_certificate_by_trusted_base(
            refinement_monotonicity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('out of range', ' '.join(report.errors))

    def test_non_integer_assignment_is_rejected(self):
        for assignment in ([True], ['0'], [0.0], [None]):
            with self.subTest(assignment=assignment):
                payload = refinement_monotonicity_payload()
                payload['assignment'] = assignment
                report = ip.check_certificate_by_trusted_base(
                    refinement_monotonicity_certificate(payload)
                )
                self.assertFalse(report.is_valid)

    def test_false_refinement_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('refinement_holds', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'refinement hull flag is not true', ' '.join(report.errors)
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.family_hull_refinement_monotonicity_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
