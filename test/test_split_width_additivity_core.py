"""Tests for the split width additivity core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def split_width_payload():
    """Return a parent box, its split and the three endpoint widths."""
    parent_box = [['-3/2', '5/2'], ['0', '4']]
    lower_box = [['-3/2', '1/4'], ['0', '4']]
    upper_box = [['1/4', '5/2'], ['0', '4']]
    return {
        'parent_box': parent_box,
        'coordinate': 0,
        'cut': '1/4',
        'lower_box': lower_box,
        'upper_box': upper_box,
        'lower_width': '7/4',
        'upper_width': '9/4',
        'parent_width': '4',
        'box_proper': True,
        'coordinate_in_range': True,
        'cut_within_coordinate': True,
        'lower_box_recomputed': True,
        'upper_box_recomputed': True,
        'lower_width_recomputed': True,
        'upper_width_recomputed': True,
        'parent_width_recomputed': True,
        'width_additivity_recomputed': True,
    }


def split_width_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.split_width_additivity_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else split_width_payload())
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
        claim=ip.SPLIT_WIDTH_ADDITIVITY_CLAIM,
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


class SplitWidthAdditivityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SPLIT_WIDTH_ADDITIVITY_CLAIM,
            ip.split_width_additivity_spec_facts,
            ip.split_width_additivity_facts,
            ip.check_split_width_additivity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.SPLIT_WIDTH_ADDITIVITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.split_width_additivity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'split_width_additivity')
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


class SplitWidthAdditivityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = split_width_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_split_width_additivity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_endpoint_cuts_are_accepted(self):
        for cut, lower, upper, lower_width, upper_width in (
            (
                '-3/2',
                [['-3/2', '-3/2'], ['0', '4']],
                [['-3/2', '5/2'], ['0', '4']],
                '0',
                '4',
            ),
            (
                '5/2',
                [['-3/2', '5/2'], ['0', '4']],
                [['5/2', '5/2'], ['0', '4']],
                '4',
                '0',
            ),
        ):
            with self.subTest(cut=cut):
                payload = split_width_payload()
                payload['cut'] = cut
                payload['lower_box'] = lower
                payload['upper_box'] = upper
                payload['lower_width'] = lower_width
                payload['upper_width'] = upper_width
                report = ip.check_certificate_by_trusted_base(
                    split_width_certificate(payload)
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)

    def test_degenerate_fractional_parent_is_accepted(self):
        payload = split_width_payload()
        payload['parent_box'] = [['1/2', '1/2'], ['-3/2', '2']]
        payload['coordinate'] = 1
        payload['cut'] = '0'
        payload['lower_box'] = [['1/2', '1/2'], ['-3/2', '0']]
        payload['upper_box'] = [['1/2', '1/2'], ['0', '2']]
        payload['lower_width'] = '3/2'
        payload['upper_width'] = '2'
        payload['parent_width'] = '7/2'
        report = ip.check_certificate_by_trusted_base(
            split_width_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_out_of_range_coordinate_is_rejected(self):
        payload = split_width_payload()
        payload['coordinate'] = 2
        report = ip.check_certificate_by_trusted_base(
            split_width_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('split coordinate is outside', ' '.join(report.errors))

    def test_out_of_range_cut_is_rejected(self):
        payload = split_width_payload()
        payload['cut'] = '3'
        payload['lower_box'] = [['-3/2', '3'], ['0', '4']]
        payload['upper_box'] = [['3', '5/2'], ['0', '4']]
        report = ip.check_certificate_by_trusted_base(
            split_width_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('split cut is outside', ' '.join(report.errors))

    def test_improper_parent_is_rejected(self):
        payload = split_width_payload()
        payload['parent_box'] = [['3', '1']]
        payload['coordinate'] = 0
        payload['cut'] = '2'
        payload['lower_box'] = [['3', '2']]
        payload['upper_box'] = [['2', '1']]
        report = ip.check_certificate_by_trusted_base(
            split_width_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('parent box is not proper', ' '.join(report.errors))

    def test_wrong_lower_box_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'lower_box', [['-3/2', '0'], ['0', '4']]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('lower_box does not match', ' '.join(report.errors))

    def test_wrong_upper_box_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'upper_box', [['1/4', '3'], ['0', '4']]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('upper_box does not match', ' '.join(report.errors))

    def test_wrong_lower_width_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('lower_width', '2'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('lower width does not match', ' '.join(report.errors))

    def test_wrong_upper_width_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('upper_width', '2'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('upper width does not match', ' '.join(report.errors))

    def test_wrong_parent_width_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('parent_width', '3'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('parent width does not match', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.split_width_additivity_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the split width contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='solver.core.split_width_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
