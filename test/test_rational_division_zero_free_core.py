"""Tests for the Stage 2 zero-free rational division core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def division_payload(denominators='positive'):
    """Return nested proper zero-free denominators and their exact divisions."""
    if denominators == 'negative':
        inner_right = ['-3', '-2']
        outer_right = ['-4', '-1']
        inner_division = ['-1', '0']
        outer_division = ['-3', '1']
    elif denominators == 'fractional':
        inner_right = ['1/2', '3/4']
        outer_right = ['1/3', '1']
        inner_division = ['0', '4']
        outer_division = ['-3', '9']
    else:
        inner_right = ['2', '3']
        outer_right = ['1', '4']
        inner_division = ['0', '1']
        outer_division = ['-1', '3']
    return {
        'inner_left': ['0', '2'],
        'outer_left': ['-1', '3'],
        'inner_right': inner_right,
        'outer_right': outer_right,
        'inner_division': inner_division,
        'outer_division': outer_division,
        'inner_left_proper_holds': True,
        'outer_left_proper_holds': True,
        'inner_right_proper_holds': True,
        'outer_right_proper_holds': True,
        'inner_right_zero_free_holds': True,
        'outer_right_zero_free_holds': True,
        'left_inclusion_holds': True,
        'right_inclusion_holds': True,
        'inner_division_recomputed': True,
        'outer_division_recomputed': True,
        'reciprocal_inclusion_holds': True,
        'division_inclusion_recomputed': True,
    }


def division_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.rational_division_zero_free_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else division_payload()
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
        claim=ip.RATIONAL_DIVISION_ZERO_FREE_CLAIM,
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


class RationalDivisionZeroFreeExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.RATIONAL_DIVISION_ZERO_FREE_CLAIM,
            ip.rational_division_zero_free_spec_facts,
            ip.rational_division_zero_free_facts,
            ip.check_rational_division_zero_free_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.RATIONAL_DIVISION_ZERO_FREE_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.rational_division_zero_free_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'included_krDiv_zero_free')
        excluded = specification['excluded_claims']
        for non_claim in (
            'division_by_zero_enclosure',
            'improper_denominator_division',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            self.assertIn(non_claim, excluded)
        self.assertNotIn('division_support', excluded)


class RationalDivisionZeroFreeContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = division_certificate()

    def test_valid_chain_is_accepted_by_the_trusted_base(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_rational_division_zero_free_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_negative_and_fractional_denominators_are_accepted(self):
        for denominators in ('negative', 'fractional'):
            with self.subTest(denominators=denominators):
                report = ip.check_certificate_by_trusted_base(
                    division_certificate(division_payload(denominators))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)

    def test_denominator_touching_zero_is_rejected(self):
        payload = division_payload()
        payload['inner_right'] = ['0', '3']
        payload['outer_right'] = ['0', '4']
        report = ip.check_certificate_by_trusted_base(
            division_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('not zero-free', ' '.join(report.errors))

    def test_denominator_crossing_zero_is_rejected(self):
        payload = division_payload()
        payload['inner_right'] = ['-1', '1']
        report = ip.check_certificate_by_trusted_base(
            division_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('not zero-free', ' '.join(report.errors))

    def test_improper_denominator_is_rejected(self):
        payload = division_payload()
        payload['inner_right'] = ['3', '1']
        report = ip.check_certificate_by_trusted_base(
            division_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('inner_right_proper_holds', ' '.join(report.errors))

    def test_missing_right_inclusion_is_rejected(self):
        payload = division_payload()
        payload['outer_right'] = ['3', '4']
        report = ip.check_certificate_by_trusted_base(
            division_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('right_inclusion_holds', ' '.join(report.errors))

    def test_wrong_division_endpoints_are_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('inner_division', ['0', '2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inner_division_recomputed', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.rational_division_zero_free_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the zero-free division contract',
                    ' '.join(report.errors),
                )

    def test_malformed_endpoint_is_rejected(self):
        payload = division_payload()
        payload['inner_right'] = ['not-rational', '3']
        report = ip.check_certificate_by_trusted_base(
            division_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.RATIONAL_DIVISION_ZERO_FREE_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'zero-free division inputs must be a dictionary',
            ' '.join(report.errors),
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate, claim='kernel.rational_division_other.v1'
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
