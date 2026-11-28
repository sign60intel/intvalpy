"""Tests for the promoted split boxes subset parent helper."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def split_subset_payload():
    """Return a parent box, an interior cut and both recomputed halves."""
    return {
        'box': [['0', '2'], ['-1', '3']],
        'coordinate': 0,
        'cut': '1',
        'lower_half': [['0', '1'], ['-1', '3']],
        'upper_half': [['1', '2'], ['-1', '3']],
        'coordinate_valid': True,
        'cut_in_range': True,
        'lower_half_recomputed': True,
        'upper_half_recomputed': True,
        'lower_subset_parent_recomputed': True,
        'upper_subset_parent_recomputed': True,
    }


def split_subset_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.split_boxes_subset_parent_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else split_subset_payload()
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
        claim=ip.SPLIT_BOXES_SUBSET_PARENT_CLAIM,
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


class SplitBoxesSubsetParentExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SPLIT_BOXES_SUBSET_PARENT_CLAIM,
            ip.split_boxes_subset_parent_spec_facts,
            ip.split_boxes_subset_parent_facts,
            ip.check_split_boxes_subset_parent_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.SPLIT_BOXES_SUBSET_PARENT_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.split_boxes_subset_parent_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'split_boxes_subset_parent'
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


class SplitBoxesSubsetParentContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = split_subset_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_split_boxes_subset_parent_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_endpoint_cuts_are_accepted(self):
        for cut, lower_half, upper_half in (
            ('0', [['0', '0'], ['-1', '3']], [['0', '2'], ['-1', '3']]),
            ('2', [['0', '2'], ['-1', '3']], [['2', '2'], ['-1', '3']]),
        ):
            with self.subTest(cut=cut):
                payload = split_subset_payload()
                payload['cut'] = cut
                payload['lower_half'] = lower_half
                payload['upper_half'] = upper_half
                report = ip.check_certificate_by_trusted_base(
                    split_subset_certificate(payload)
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)

    def test_fractional_cut_and_endpoints_are_accepted(self):
        payload = split_subset_payload()
        payload['box'] = [['-3/2', '1/2']]
        payload['coordinate'] = 0
        payload['cut'] = '-1/2'
        payload['lower_half'] = [['-3/2', '-1/2']]
        payload['upper_half'] = [['-1/2', '1/2']]
        report = ip.check_certificate_by_trusted_base(
            split_subset_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_empty_box_is_rejected(self):
        payload = split_subset_payload()
        payload['box'] = []
        report = ip.check_certificate_by_trusted_base(
            split_subset_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('box must be nonempty', ' '.join(report.errors))

    def test_invalid_coordinate_is_rejected(self):
        for coordinate in (-1, 2, True, '0'):
            with self.subTest(coordinate=coordinate):
                payload = split_subset_payload()
                payload['coordinate'] = coordinate
                report = ip.check_certificate_by_trusted_base(
                    split_subset_certificate(payload)
                )
                self.assertFalse(report.is_valid)
                self.assertIn('coordinate', ' '.join(report.errors))

    def test_cut_outside_coordinate_is_rejected(self):
        payload = split_subset_payload()
        payload['cut'] = '3'
        report = ip.check_certificate_by_trusted_base(
            split_subset_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('cut is not inside', ' '.join(report.errors))

    def test_malformed_cut_is_rejected(self):
        payload = split_subset_payload()
        payload['cut'] = 'not-rational'
        report = ip.check_certificate_by_trusted_base(
            split_subset_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('cut is not a rational number', ' '.join(report.errors))

    def test_wrong_lower_half_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'lower_half', [['0', '0'], ['-1', '3']]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('lower_half_recomputed', ' '.join(report.errors))

    def test_wrong_upper_half_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'upper_half', [['2', '2'], ['-1', '3']]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('upper_half_recomputed', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.split_boxes_subset_parent_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the split subset contract',
                    ' '.join(report.errors),
                )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.SPLIT_BOXES_SUBSET_PARENT_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'split subset inputs must be a dictionary', ' '.join(report.errors)
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.split_subset_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
