"""Tests for the finite-family hull monotonicity core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def hull_monotonicity_payload():
    """Return two nested finite families of proper rational boxes."""
    return {
        'inner_boxes': [[['-1', '0']], [['1', '2']]],
        'outer_boxes': [[['-2', '1']], [['0', '3']]],
        'inner_hull': [['-1', '2']],
        'outer_hull': [['-2', '3']],
        'inner_family_nonempty': True,
        'families_same_cardinality': True,
        'member_inclusion_recomputed': True,
        'inner_hull_recomputed': True,
        'outer_hull_recomputed': True,
        'hull_inclusion_recomputed': True,
        'hull_inclusion': True,
    }


def hull_monotonicity_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.family_hull_monotonicity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else hull_monotonicity_payload()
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
        claim=ip.FAMILY_HULL_MONOTONICITY_CLAIM,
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


class FamilyHullMonotonicityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.FAMILY_HULL_MONOTONICITY_CLAIM,
            ip.family_hull_monotonicity_spec_facts,
            ip.family_hull_monotonicity_facts,
            ip.check_family_hull_monotonicity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.FAMILY_HULL_MONOTONICITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.family_hull_monotonicity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'family_hull_monotonicity')
        for excluded in (
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'division_support',
            'integer_power_support',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class FamilyHullMonotonicityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = hull_monotonicity_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_family_hull_monotonicity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_zero_dimensional_families_are_accepted(self):
        payload = hull_monotonicity_payload()
        payload['inner_boxes'] = [[], []]
        payload['outer_boxes'] = [[], []]
        payload['inner_hull'] = []
        payload['outer_hull'] = []
        report = ip.check_certificate_by_trusted_base(
            hull_monotonicity_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_empty_family_is_rejected(self):
        payload = hull_monotonicity_payload()
        payload['inner_boxes'] = []
        payload['outer_boxes'] = []
        report = ip.check_certificate_by_trusted_base(
            hull_monotonicity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('must be nonempty', ' '.join(report.errors))

    def test_different_cardinalities_are_rejected(self):
        payload = hull_monotonicity_payload()
        payload['outer_boxes'] = [payload['outer_boxes'][0]]
        report = ip.check_certificate_by_trusted_base(
            hull_monotonicity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('same cardinality', ' '.join(report.errors))

    def test_wrong_inner_hull_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inner_hull', [['-1', '1']]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inner hull does not match', ' '.join(report.errors))

    def test_wrong_outer_hull_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('outer_hull', [['-1', '3']]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('outer hull does not match', ' '.join(report.errors))

    def test_member_boxes_that_do_not_satisfy_inclusion_are_rejected(self):
        payload = hull_monotonicity_payload()
        payload['outer_boxes'][0] = [['0', '1']]
        report = ip.check_certificate_by_trusted_base(
            hull_monotonicity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(
            'member inclusion flag does not match', ' '.join(report.errors)
        )

    def test_false_hull_inclusion_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('hull_inclusion', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'hull inclusion flag does not match', ' '.join(report.errors)
        )

    def test_false_contract_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('hull_inclusion_recomputed', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'does not match the family-hull contract', ' '.join(report.errors)
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.family_hull_monotonicity_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
