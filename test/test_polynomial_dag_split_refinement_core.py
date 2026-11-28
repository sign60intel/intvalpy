"""Tests for the polynomial DAG split refinement enclosure core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def split_refinement_payload():
    """Return a proper rational point enclosure after one coordinate split."""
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
        'parent_box': [['-1', '1']],
        'coordinate': 0,
        'cut': '0',
        'point': ['0'],
        'lower_box': [['-1', '0']],
        'upper_box': [['0', '1']],
        'parent_box_proper': True,
        'cut_in_parent_coordinate': True,
        'point_in_parent': True,
        'point_in_split_recomputed': True,
        'lower_box_proper': True,
        'upper_box_proper': True,
        'constant_intervals_proper': True,
        'dag_uses_only_polynomial_operations': True,
        'point_value_recomputed': True,
        'lower_value_recomputed': True,
        'upper_value_recomputed': True,
        'hull_recomputed': True,
        'enclosure_recomputed': True,
        'point_value': ['-2', '-2'],
        'lower_value': ['-3', '0'],
        'upper_value': ['-4', '-1'],
        'hull_value': ['-4', '0'],
        'enclosure_preserved': True,
    }


def split_refinement_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.split_refinement_enclosure_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else split_refinement_payload())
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
        claim=ip.SPLIT_REFINEMENT_ENCLOSURE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_split_certificate(certificate, mutate):
    """Return a certificate whose hash matches explicitly mutated inputs."""
    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class SplitRefinementEnclosureExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SPLIT_REFINEMENT_ENCLOSURE_CLAIM,
            ip.split_refinement_enclosure_spec_facts,
            ip.split_refinement_enclosure_facts,
            ip.check_split_refinement_enclosure_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.SPLIT_REFINEMENT_ENCLOSURE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.split_refinement_enclosure_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'split_refinement_polynomial_dag_enclosure',
        )
        for excluded in (
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'division_support',
            'integer_power_support',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])


class SplitRefinementEnclosureContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = split_refinement_certificate()

    def test_valid_case_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_split_refinement_enclosure_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_hull_value_is_rejected(self):
        certificate = recompute_split_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('hull_value', ['-3', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('hull_value does not match', ' '.join(report.errors))

    def test_wrong_lower_value_is_rejected(self):
        certificate = recompute_split_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('lower_value', ['-2', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('lower_value does not match', ' '.join(report.errors))

    def test_false_enclosure_flag_is_rejected(self):
        certificate = recompute_split_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('enclosure_preserved', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('enclosure flag does not match', ' '.join(report.errors))

    def test_false_contract_flag_is_rejected(self):
        certificate = recompute_split_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('enclosure_recomputed', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'does not match the split refinement contract', ' '.join(report.errors)
        )

    def test_point_outside_parent_is_rejected(self):
        payload = split_refinement_payload()
        payload['point'] = ['2']
        report = ip.check_certificate_by_trusted_base(
            split_refinement_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('point is outside parent box coordinate 0', ' '.join(report.errors))

    def test_cut_outside_parent_is_rejected(self):
        payload = split_refinement_payload()
        payload['cut'] = '2'
        report = ip.check_certificate_by_trusted_base(
            split_refinement_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('split cut is outside the parent coordinate', ' '.join(report.errors))

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='expression.polynomial_dag_split_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
