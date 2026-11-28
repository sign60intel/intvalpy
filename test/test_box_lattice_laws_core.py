"""Tests for the finite-box lattice laws core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def box_lattice_payload():
    """Return rational boxes with their endpointwise meet and join."""
    meet_box = [['1', '2'], ['0', '1']]
    join_box = [['-1', '4'], ['-2', '3']]
    return {
        'left_box': [['-1', '2'], ['0', '3']],
        'right_box': [['1', '4'], ['-2', '1']],
        'lower_box': copy.deepcopy(meet_box),
        'upper_box': copy.deepcopy(join_box),
        'meet_box': meet_box,
        'join_box': join_box,
        'boxes_same_dimension': True,
        'meet_endpoints_recomputed': True,
        'join_endpoints_recomputed': True,
        'meet_below_left_recomputed': True,
        'meet_below_right_recomputed': True,
        'lower_below_meet_recomputed': True,
        'left_below_join_recomputed': True,
        'right_below_join_recomputed': True,
        'join_below_upper_recomputed': True,
    }


def box_lattice_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.box_lattice_laws_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else box_lattice_payload())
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
        claim=ip.BOX_LATTICE_LAWS_CLAIM,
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


class BoxLatticeLawsExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.BOX_LATTICE_LAWS_CLAIM,
            ip.box_lattice_laws_spec_facts,
            ip.box_lattice_laws_facts,
            ip.check_box_lattice_laws_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.BOX_LATTICE_LAWS_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.box_lattice_laws_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'box_lattice_laws')
        for excluded in (
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'division_support',
            'integer_power_support',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class BoxLatticeLawsContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = box_lattice_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_box_lattice_laws_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_zero_dimensional_boxes_are_accepted(self):
        payload = box_lattice_payload()
        for field in (
            'left_box',
            'right_box',
            'lower_box',
            'upper_box',
            'meet_box',
            'join_box',
        ):
            payload[field] = []
        report = ip.check_certificate_by_trusted_base(
            box_lattice_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_improper_endpoint_pairs_are_accepted(self):
        payload = box_lattice_payload()
        payload['left_box'] = [['3', '1']]
        payload['right_box'] = [['2', '4']]
        payload['meet_box'] = [['3', '1']]
        payload['join_box'] = [['2', '4']]
        payload['lower_box'] = [['3', '1']]
        payload['upper_box'] = [['2', '4']]
        report = ip.check_certificate_by_trusted_base(
            box_lattice_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_degenerate_fractional_endpoints_are_accepted(self):
        payload = box_lattice_payload()
        payload['left_box'] = [['1/2', '1/2'], ['-3/2', '2']]
        payload['right_box'] = [['1/2', '3/2'], ['1/2', '1/2']]
        payload['meet_box'] = [['1/2', '1/2'], ['1/2', '1/2']]
        payload['join_box'] = [['1/2', '3/2'], ['-3/2', '2']]
        payload['lower_box'] = copy.deepcopy(payload['meet_box'])
        payload['upper_box'] = copy.deepcopy(payload['join_box'])
        report = ip.check_certificate_by_trusted_base(
            box_lattice_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_wrong_meet_box_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('meet_box', [['0', '2'], ['0', '1']]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('meet_box does not match', ' '.join(report.errors))

    def test_wrong_join_box_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('join_box', [['-1', '2'], ['-2', '3']]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('join_box does not match', ' '.join(report.errors))

    def test_false_meet_lower_bound_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'meet_below_left_recomputed', False
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'does not match the box lattice contract', ' '.join(report.errors)
        )

    def test_false_join_upper_bound_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'join_below_upper_recomputed', False
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'does not match the box lattice contract', ' '.join(report.errors)
        )

    def test_false_remaining_inclusion_flags_are_rejected(self):
        for field in (
            'meet_below_right_recomputed',
            'lower_below_meet_recomputed',
            'left_below_join_recomputed',
            'right_below_join_recomputed',
        ):
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the box lattice contract',
                    ' '.join(report.errors),
                )

    def test_different_dimensions_are_rejected(self):
        payload = box_lattice_payload()
        payload['right_box'] = [['1', '4']]
        report = ip.check_certificate_by_trusted_base(
            box_lattice_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong dimension', ' '.join(report.errors))

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.box_lattice_laws_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
