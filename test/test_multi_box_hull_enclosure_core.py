"""Tests for the polynomial DAG family-hull enclosure core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def multi_box_hull_payload():
    """Return a proper rational point enclosure in a two-box family hull."""
    dag = {
        'kind': 'binary',
        'operation': 'multiplication',
        'left': {
            'kind': 'binary',
            'operation': 'addition',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': ['1', '1']},
        },
        'right': {
            'kind': 'binary',
            'operation': 'subtraction',
            'left': {'kind': 'variable', 'index': 0},
            'right': {'kind': 'constant', 'endpoints': ['2', '2']},
        },
    }
    return {
        'dag': dag,
        'boxes': [[['-1', '0']], [['1', '2']]],
        'point': ['0'],
        'member_index': 0,
        'family_hull': [['-1', '2']],
        'boxes_proper': True,
        'family_hull_proper': True,
        'point_in_family_recomputed': True,
        'member_box_proper': True,
        'point_in_member_recomputed': True,
        'constant_intervals_proper': True,
        'dag_uses_only_polynomial_operations': True,
        'point_value_recomputed': True,
        'member_value_recomputed': True,
        'hull_value_recomputed': True,
        'member_value_in_hull_recomputed': True,
        'enclosure_recomputed': True,
        'point_value': ['-2', '-2'],
        'member_value': ['-3', '0'],
        'hull_value': ['-9', '0'],
        'member_value_in_hull': True,
        'enclosure_preserved': True,
    }


def multi_box_hull_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.multi_box_hull_enclosure_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else multi_box_hull_payload()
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
        claim=ip.MULTI_BOX_HULL_ENCLOSURE_CLAIM,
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


class MultiBoxHullEnclosureExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.MULTI_BOX_HULL_ENCLOSURE_CLAIM,
            ip.multi_box_hull_enclosure_spec_facts,
            ip.multi_box_hull_enclosure_facts,
            ip.check_multi_box_hull_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.MULTI_BOX_HULL_ENCLOSURE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.multi_box_hull_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'rational_polynomial_dag_family_hull_enclosure',
        )
        for excluded in (
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'division_support',
            'integer_power_support',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class MultiBoxHullEnclosureContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = multi_box_hull_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_multi_box_hull_enclosure_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_zero_dimensional_constant_dag_is_accepted(self):
        payload = multi_box_hull_payload()
        payload['dag'] = {'kind': 'constant', 'endpoints': ['3', '5']}
        payload['boxes'] = [[], []]
        payload['point'] = []
        payload['family_hull'] = []
        payload['point_value'] = ['3', '5']
        payload['member_value'] = ['3', '5']
        payload['hull_value'] = ['3', '5']
        report = ip.check_certificate_by_trusted_base(
            multi_box_hull_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_zero_dimensional_variable_dag_is_rejected(self):
        payload = multi_box_hull_payload()
        payload['dag'] = {'kind': 'variable', 'index': 0}
        payload['boxes'] = [[], []]
        payload['point'] = []
        payload['family_hull'] = []
        report = ip.check_certificate_by_trusted_base(
            multi_box_hull_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_family_hull_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('family_hull', [['-1', '1']]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('family hull does not match', ' '.join(report.errors))

    def test_wrong_member_value_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('member_value', ['-2', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('member_value does not match', ' '.join(report.errors))

    def test_false_enclosure_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('enclosure_preserved', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('enclosure flag does not match', ' '.join(report.errors))

    def test_false_contract_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('enclosure_recomputed', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'does not match the family-hull contract', ' '.join(report.errors)
        )

    def test_point_outside_selected_box_is_rejected(self):
        payload = multi_box_hull_payload()
        payload['point'] = ['3']
        report = ip.check_certificate_by_trusted_base(
            multi_box_hull_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(
            'point is outside the selected family box', ' '.join(report.errors)
        )

    def test_empty_family_is_rejected(self):
        payload = multi_box_hull_payload()
        payload['boxes'] = []
        payload['member_index'] = 0
        report = ip.check_certificate_by_trusted_base(
            multi_box_hull_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('box family must be nonempty', ' '.join(report.errors))

    def test_member_index_out_of_range_is_rejected(self):
        payload = multi_box_hull_payload()
        payload['member_index'] = 2
        report = ip.check_certificate_by_trusted_base(
            multi_box_hull_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(
            'family member index is outside', ' '.join(report.errors)
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='expression.polynomial_dag_family_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
