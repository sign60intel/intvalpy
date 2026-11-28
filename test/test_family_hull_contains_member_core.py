"""Tests for the promoted family-hull member containment helper."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def hull_member_payload():
    """Return a nonempty rational box family, a member and its hull."""
    return {
        'boxes': [
            [['0', '2']],
            [['1', '3']],
            [['-1', '1']],
        ],
        'member_index': 1,
        'member': [['1', '3']],
        'family_hull': [['-1', '3']],
        'family_nonempty': True,
        'boxes_same_dimension': True,
        'member_index_valid': True,
        'member_recomputed': True,
        'family_hull_recomputed': True,
        'member_subset_hull_recomputed': True,
    }


def hull_member_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.family_hull_contains_member_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else hull_member_payload()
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
        claim=ip.FAMILY_HULL_CONTAINS_MEMBER_CLAIM,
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


class FamilyHullContainsMemberExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.FAMILY_HULL_CONTAINS_MEMBER_CLAIM,
            ip.family_hull_contains_member_spec_facts,
            ip.family_hull_contains_member_facts,
            ip.check_family_hull_contains_member_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.FAMILY_HULL_CONTAINS_MEMBER_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.family_hull_contains_member_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'family_hull_contains_member'
        )
        for excluded in (
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class FamilyHullContainsMemberContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = hull_member_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_family_hull_contains_member_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_zero_dimensional_boxes_are_accepted(self):
        payload = hull_member_payload()
        payload['boxes'] = [[], []]
        payload['member_index'] = 1
        payload['member'] = []
        payload['family_hull'] = []
        report = ip.check_certificate_by_trusted_base(
            hull_member_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_fractional_endpoints_are_accepted(self):
        payload = hull_member_payload()
        payload['boxes'] = [
            [['-3/2', '1/2']],
            [['-1', '3/2']],
        ]
        payload['member_index'] = 1
        payload['member'] = [['-1', '3/2']]
        payload['family_hull'] = [['-3/2', '3/2']]
        report = ip.check_certificate_by_trusted_base(
            hull_member_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_empty_family_is_rejected(self):
        payload = hull_member_payload()
        payload['boxes'] = []
        report = ip.check_certificate_by_trusted_base(
            hull_member_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('nonempty family', ' '.join(report.errors))

    def test_invalid_member_index_is_rejected(self):
        for member_index in (-1, 3, True, '1'):
            with self.subTest(member_index=member_index):
                payload = hull_member_payload()
                payload['member_index'] = member_index
                report = ip.check_certificate_by_trusted_base(
                    hull_member_certificate(payload)
                )
                self.assertFalse(report.is_valid)
                self.assertIn('member_index', ' '.join(report.errors))

    def test_wrong_member_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('member', [['0', '2']]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('member_recomputed', ' '.join(report.errors))

    def test_wrong_family_hull_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('family_hull', [['0', '3']]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('family_hull_recomputed', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.family_hull_contains_member_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the family hull member contract',
                    ' '.join(report.errors),
                )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.FAMILY_HULL_CONTAINS_MEMBER_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'family hull membership inputs must be a dictionary',
            ' '.join(report.errors),
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.family_hull_member_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
