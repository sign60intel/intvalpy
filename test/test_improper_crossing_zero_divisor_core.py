"""Tests for the Stage 2 improper crossing zero-divisor witness core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def witness_payload(orientation='improper_left'):
    """Return a crossing improper/proper pair with its exact zero product."""
    if orientation == 'improper_right':
        left = ['-5', '2']
        right = ['3', '-1']
        flags = {
            'left_improper_crossing_holds': False,
            'left_proper_crossing_holds': True,
            'right_improper_crossing_holds': True,
            'right_proper_crossing_holds': False,
        }
    else:
        left = ['3', '-2']
        right = ['-4', '1']
        flags = {
            'left_improper_crossing_holds': True,
            'left_proper_crossing_holds': False,
            'right_improper_crossing_holds': False,
            'right_proper_crossing_holds': True,
        }
    return {
        'left': left,
        'right': right,
        'product': ['0', '0'],
        **flags,
        'orientation_holds': True,
        'left_nonzero_holds': True,
        'right_nonzero_holds': True,
        'product_zero_holds': True,
        'product_matches': True,
        'zero_divisor_holds': True,
    }


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.improper_crossing_zero_divisor_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else witness_payload()
    )
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'orientation_fields': list(specification['orientation_fields']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return ip.Certificate(
        claim=ip.IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM,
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


class ImproperCrossingZeroDivisorExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM,
            ip.improper_crossing_zero_divisor_spec_facts,
            ip.improper_crossing_zero_divisor_facts,
            ip.check_improper_crossing_zero_divisor_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.improper_crossing_zero_divisor_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'improper_crossing_zero_divisor'
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'full_improper_zero_divisor_characterization',
            'division_support',
            'integer_power_support',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            self.assertIn(non_claim, excluded)
        self.assertNotIn('improper_zero_divisors', excluded)


class ImproperCrossingZeroDivisorContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_both_orientations_are_accepted_by_the_trusted_base(self):
        for orientation in ('improper_left', 'improper_right'):
            with self.subTest(orientation=orientation):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(orientation))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_improper_crossing_zero_divisor_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_product_zero_and_nonzero_factors_are_recomputed(self):
        facts = ip.improper_crossing_zero_divisor_facts(
            self.certificate.proof['inputs']
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['recomputed_product'], (0, 0))
        self.assertTrue(facts['product_zero_holds'])
        self.assertTrue(facts['left_nonzero_holds'])
        self.assertTrue(facts['right_nonzero_holds'])
        self.assertTrue(facts['zero_divisor_holds'])

    def test_wrong_product_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('product', ['1', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('product_matches', ' '.join(report.errors))

    def test_touching_improper_factor_is_rejected(self):
        payload = witness_payload()
        payload['left'] = ['3', '0']
        payload.update(
            {
                'left_improper_crossing_holds': False,
                'orientation_holds': False,
                'product_zero_holds': False,
                'zero_divisor_holds': False,
            }
        )
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('orientation_holds', ' '.join(report.errors))

    def test_two_proper_crossing_factors_are_rejected(self):
        payload = witness_payload()
        payload['left'] = ['-2', '4']
        payload.update(
            {
                'left_improper_crossing_holds': False,
                'left_proper_crossing_holds': True,
                'orientation_holds': False,
                'product_zero_holds': False,
                'zero_divisor_holds': False,
            }
        )
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('orientation_holds', ' '.join(report.errors))

    def test_two_improper_crossing_factors_are_rejected(self):
        payload = witness_payload()
        payload['right'] = ['3', '-1']
        payload.update(
            {
                'right_improper_crossing_holds': True,
                'right_proper_crossing_holds': False,
                'orientation_holds': False,
                'product_zero_holds': False,
                'zero_divisor_holds': False,
            }
        )
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('orientation_holds', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.improper_crossing_zero_divisor_spec_facts()[
            'checked_facts'
        ]:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the improper zero-divisor contract',
                    ' '.join(report.errors),
                )

    def test_malformed_endpoint_is_rejected(self):
        payload = witness_payload()
        payload['right'] = ['not-rational', '1']
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'improper zero-divisor inputs must be a dictionary',
            ' '.join(report.errors),
        )

    def test_stale_inputs_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale-hash')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_other_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.improper_crossing_zero_divisor_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
