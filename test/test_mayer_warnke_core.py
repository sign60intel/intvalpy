"""Tests for the Mayer-Warnke Lean core (book theorem 7.4.1)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def mayer_payload():
    return {
        'matrix': [[['1/2', '1']]],
        'rhs': [['0', '0']],
        'box': [['0', '2']],
        'point_matrix': [['3/4']],
        'point_rhs': ['0'],
        'inverse': [['4']],
        'point': ['1'],
        'witness': ['0'],
        'solution': ['0'],
        'source_data_proper': True,
        'formal_solution': True,
        'point_membership': True,
        'point_map_in_box': True,
        'left_inverse': True,
        'witness_solves': True,
        'solution_solves': True,
        'unique_solution': True,
        'solution_member': True,
    }


def mayer_certificate(payload=None):
    specification = ip.mayer_warnke_spec_facts()
    inputs = copy.deepcopy(payload if payload is not None else mayer_payload())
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
        claim=ip.MAYER_WARNKE_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class MayerWarnkeExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.MAYER_WARNKE_CORE_CLAIM,
            ip.mayer_warnke_spec_facts,
            ip.mayer_warnke_facts,
            ip.check_mayer_warnke_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.MAYER_WARNKE_CORE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.mayer_warnke_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertIn(
            'brouwer_fixed_point_theorem',
            specification['excluded_claims'],
        )

    def test_the_slice_backs_the_7_4_1_index_position(self):
        self.assertEqual(
            ip.claim_book_references(ip.MAYER_WARNKE_CORE_CLAIM),
            ('7.4.1',),
        )


class MayerWarnkeFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.mayer_warnke_facts(mayer_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.mayer_warnke_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_broken_formal_solution_is_reported(self):
        payload = mayer_payload()
        payload['box'] = [['1', '2']]
        facts = ip.mayer_warnke_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['formal_solution'])

    def test_point_outside_the_box_is_reported(self):
        payload = mayer_payload()
        payload['point'] = ['3']
        facts = ip.mayer_warnke_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['point_map_in_box'])

    def test_wrong_inverse_breaks_uniqueness(self):
        payload = mayer_payload()
        payload['inverse'] = [['1']]
        facts = ip.mayer_warnke_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['left_inverse'])
        self.assertFalse(facts['unique_solution'])

    def test_non_solution_is_reported(self):
        payload = mayer_payload()
        payload['solution'] = ['3']
        facts = ip.mayer_warnke_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['solution_solves'])
        self.assertFalse(facts['solution_member'])

    def test_dimension_mismatch_is_rejected(self):
        payload = mayer_payload()
        payload['point'] = ['1', '1']
        facts = ip.mayer_warnke_facts(payload)
        self.assertIn('dimensions', ' '.join(facts['errors']))


class MayerWarnkeContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = mayer_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_mayer_warnke_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = mayer_payload()
        payload['solution_member'] = False
        report = ip.check_certificate_by_trusted_base(mayer_certificate(payload))
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)


if __name__ == '__main__':
    unittest.main()
