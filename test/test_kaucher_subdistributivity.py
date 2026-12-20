"""Tests for the Kaucher subdistributivity core (book §1.4/§2)."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def subdistributivity_payload():
    return {
        'a': [2, 5],
        'x': [1, 3],
        'y': [-1, 2],
        'a_proper': True,
        'a_nonnegative': True,
        'lower_formula_holds': True,
        'upper_formula_holds': True,
        'subdistributive_holds': True,
    }


def subdistributivity_certificate(payload=None):
    specification = ip.kaucher_subdistributivity_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else subdistributivity_payload()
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
        claim=ip.KAUCHER_SUBDISTRIBUTIVITY_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class SubdistributivityExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KAUCHER_SUBDISTRIBUTIVITY_CLAIM,
            ip.kaucher_subdistributivity_spec_facts,
            ip.kaucher_subdistributivity_facts,
            ip.check_kaucher_subdistributivity_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        specification = ip.kaucher_subdistributivity_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'subdistributivity_nonpositive_left',
            'subdistributivity_straddling_left',
            'binary64_interval_arithmetic',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_dist_properties_proposition(self):
        self.assertEqual(
            ip.claim_book_references(ip.KAUCHER_SUBDISTRIBUTIVITY_CLAIM),
            ('1.9.3',),
        )


class SubdistributivityFacts(unittest.TestCase):
    def test_recomputes_the_witness(self):
        facts = ip.kaucher_subdistributivity_facts(subdistributivity_payload())
        self.assertEqual(facts['errors'], ())
        for field in ip.kaucher_subdistributivity_spec_facts()['checked_facts']:
            self.assertTrue(facts[field], field)

    def test_negative_a_is_flagged(self):
        payload = subdistributivity_payload()
        payload['a'] = [-5, -2]
        facts = ip.kaucher_subdistributivity_facts(payload)
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['a_nonnegative'])

    def test_inconsistent_dimensions_are_rejected(self):
        payload = subdistributivity_payload()
        payload['x'] = [1]
        facts = ip.kaucher_subdistributivity_facts(payload)
        self.assertIn('wrong shape', ' '.join(facts['errors']))


class SubdistributivityContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = subdistributivity_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_kaucher_subdistributivity_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_flag_is_rejected(self):
        payload = subdistributivity_payload()
        payload['subdistributive_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            subdistributivity_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('subdistributive_holds', ' '.join(report.errors))

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.kaucher_subdistributivity_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
