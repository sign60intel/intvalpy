"""Tests for the two-member family hull join core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def hull_join_payload():
    """Return two rational boxes, their componentwise hull and endpointwise join."""
    left_box = [['-1', '2'], ['0', '3']]
    right_box = [['-3', '1'], ['1', '4']]
    return {
        'left_box': left_box,
        'right_box': right_box,
        'family_hull': [['-3', '2'], ['0', '4']],
        'join_box': [['-3', '2'], ['0', '4']],
        'boxes_same_dimension': True,
        'family_hull_recomputed': True,
        'join_box_recomputed': True,
        'hull_equals_join_recomputed': True,
    }


def hull_join_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.family_hull_join_of_two_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else hull_join_payload())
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
        claim=ip.FAMILY_HULL_JOIN_OF_TWO_CLAIM,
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


class FamilyHullJoinOfTwoExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.FAMILY_HULL_JOIN_OF_TWO_CLAIM,
            ip.family_hull_join_of_two_spec_facts,
            ip.family_hull_join_of_two_facts,
            ip.check_family_hull_join_of_two_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.FAMILY_HULL_JOIN_OF_TWO_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.family_hull_join_of_two_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'family_hull_join_of_two')
        for excluded in (
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'division_support',
            'integer_power_support',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class FamilyHullJoinOfTwoContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = hull_join_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_family_hull_join_of_two_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_swapped_members_are_accepted(self):
        payload = hull_join_payload()
        payload['left_box'], payload['right_box'] = (
            payload['right_box'],
            payload['left_box'],
        )
        report = ip.check_certificate_by_trusted_base(
            hull_join_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_improper_boxes_are_accepted_as_endpoint_identity(self):
        payload = hull_join_payload()
        payload['left_box'] = [['3', '1']]
        payload['right_box'] = [['2', '0']]
        payload['family_hull'] = [['2', '1']]
        payload['join_box'] = [['2', '1']]
        report = ip.check_certificate_by_trusted_base(
            hull_join_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_zero_dimensional_boxes_are_accepted(self):
        payload = {
            'left_box': [],
            'right_box': [],
            'family_hull': [],
            'join_box': [],
            'boxes_same_dimension': True,
            'family_hull_recomputed': True,
            'join_box_recomputed': True,
            'hull_equals_join_recomputed': True,
        }
        report = ip.check_certificate_by_trusted_base(
            hull_join_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_different_dimensions_are_rejected(self):
        payload = hull_join_payload()
        payload['right_box'] = [['-3', '1']]
        report = ip.check_certificate_by_trusted_base(
            hull_join_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('different dimensions', ' '.join(report.errors))

    def test_changed_left_box_with_stale_hull_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'left_box', [['-1', '3'], ['0', '3']]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('family_hull does not match', ' '.join(report.errors))

    def test_changed_right_box_with_stale_hull_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'right_box', [['-4', '1'], ['1', '4']]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('family_hull does not match', ' '.join(report.errors))

    def test_wrong_family_hull_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'family_hull', [['-2', '2'], ['0', '4']]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('family_hull does not match', ' '.join(report.errors))

    def test_wrong_join_box_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'join_box', [['-3', '2'], ['1', '4']]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('join_box does not match', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.family_hull_join_of_two_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the hull-join contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.family_hull_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
