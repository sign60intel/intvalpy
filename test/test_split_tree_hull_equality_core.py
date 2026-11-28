"""Tests for the split tree hull equality core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def split_tree_payload():
    """Return a valid two-level split tree and its root box."""
    tree = {
        'kind': 'node',
        'coordinate': 0,
        'cut': '1/4',
        'left': {
            'kind': 'leaf',
            'box': [['-3/2', '1/4'], ['0', '4']],
        },
        'right': {
            'kind': 'node',
            'coordinate': 1,
            'cut': '2',
            'left': {
                'kind': 'leaf',
                'box': [['1/4', '5/2'], ['0', '2']],
            },
            'right': {
                'kind': 'leaf',
                'box': [['1/4', '5/2'], ['2', '4']],
            },
        },
    }
    return {
        'root_box': [['-3/2', '5/2'], ['0', '4']],
        'tree': tree,
        'tree_hull': [['-3/2', '5/2'], ['0', '4']],
        'root_box_proper': True,
        'tree_valid': True,
        'tree_hull_recomputed': True,
        'hull_equals_root_recomputed': True,
    }


def split_tree_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.split_tree_hull_equality_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else split_tree_payload())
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
        claim=ip.SPLIT_TREE_HULL_EQUALITY_CLAIM,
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


class SplitTreeHullEqualityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.SPLIT_TREE_HULL_EQUALITY_CLAIM,
            ip.split_tree_hull_equality_spec_facts,
            ip.split_tree_hull_equality_facts,
            ip.check_split_tree_hull_equality_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.SPLIT_TREE_HULL_EQUALITY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.split_tree_hull_equality_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'split_tree_hull_equality')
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


class SplitTreeHullEqualityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = split_tree_certificate()

    def test_valid_nested_tree_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_split_tree_hull_equality_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_leaf_only_tree_is_accepted(self):
        payload = split_tree_payload()
        payload['tree'] = {
            'kind': 'leaf',
            'box': [['-3/2', '5/2'], ['0', '4']],
        }
        report = ip.check_certificate_by_trusted_base(
            split_tree_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_zero_dimensional_root_is_accepted(self):
        payload = {
            'root_box': [],
            'tree': {'kind': 'leaf', 'box': []},
            'tree_hull': [],
            'root_box_proper': True,
            'tree_valid': True,
            'tree_hull_recomputed': True,
            'hull_equals_root_recomputed': True,
        }
        report = ip.check_certificate_by_trusted_base(
            split_tree_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_endpoint_cut_is_accepted(self):
        payload = split_tree_payload()
        payload['tree'] = {
            'kind': 'node',
            'coordinate': 0,
            'cut': '-3/2',
            'left': {'kind': 'leaf', 'box': [['-3/2', '-3/2'], ['0', '4']]},
            'right': {
                'kind': 'leaf',
                'box': [['-3/2', '5/2'], ['0', '4']],
            },
        }
        report = ip.check_certificate_by_trusted_base(
            split_tree_certificate(payload)
        )
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_out_of_range_coordinate_is_rejected(self):
        payload = split_tree_payload()
        payload['tree']['coordinate'] = 2
        report = ip.check_certificate_by_trusted_base(
            split_tree_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('split coordinate is outside', ' '.join(report.errors))

    def test_out_of_range_cut_is_rejected(self):
        payload = split_tree_payload()
        payload['tree']['cut'] = '5'
        report = ip.check_certificate_by_trusted_base(
            split_tree_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('split cut is outside', ' '.join(report.errors))

    def test_wrong_leaf_box_is_rejected(self):
        payload = split_tree_payload()
        payload['tree']['left']['box'] = [['-3/2', '0'], ['0', '4']]
        report = ip.check_certificate_by_trusted_base(
            split_tree_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn(
            'leaf box does not match its expected parent', ' '.join(report.errors)
        )

    def test_unknown_node_kind_is_rejected(self):
        payload = split_tree_payload()
        payload['tree']['kind'] = 'branch'
        report = ip.check_certificate_by_trusted_base(
            split_tree_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('unknown node kind', ' '.join(report.errors))

    def test_improper_root_is_rejected(self):
        payload = split_tree_payload()
        payload['root_box'] = [['3', '1']]
        payload['tree'] = {'kind': 'leaf', 'box': [['3', '1']]}
        payload['tree_hull'] = [['3', '1']]
        report = ip.check_certificate_by_trusted_base(
            split_tree_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_wrong_tree_hull_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'tree_hull', [['-3/2', '5/2'], ['0', '2']]
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('tree hull does not match', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.split_tree_hull_equality_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the split tree contract',
                    ' '.join(report.errors),
                )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='solver.core.split_tree_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
