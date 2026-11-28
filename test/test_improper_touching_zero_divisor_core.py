"""Tests for the Stage 2 improper touching-zero zero-divisor witness core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


PAYLOADS = {
    'improper_left_positive': (
        ['3', '0'], ['-2', '4'], ['0', '0'], True, False, False, True
    ),
    'improper_left_negative': (
        ['0', '-3'], ['-2', '4'], ['0', '0'], True, False, False, True
    ),
    'improper_right_positive': (
        ['-2', '4'], ['3', '0'], ['0', '0'], False, True, True, False
    ),
    'improper_right_negative': (
        ['-2', '4'], ['0', '-3'], ['0', '0'], False, True, True, False
    ),
}


def witness_payload(kind='improper_left_positive'):
    """Return a touching-zero/zero-containing pair with its exact product."""
    left, right, product, left_touch, left_proper, right_touch, right_proper = (
        PAYLOADS[kind]
    )
    return {
        'left': list(left),
        'right': list(right),
        'product': list(product),
        'left_improper_touching_holds': left_touch,
        'left_proper_contains_zero_holds': left_proper,
        'right_improper_touching_holds': right_touch,
        'right_proper_contains_zero_holds': right_proper,
        'orientation_holds': True,
        'left_nonzero_holds': True,
        'right_nonzero_holds': True,
        'product_zero_holds': True,
        'product_matches': True,
        'zero_divisor_holds': True,
    }


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.improper_touching_zero_divisor_spec_facts()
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
        claim=ip.IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM,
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


class ImproperTouchingZeroDivisorExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM,
            ip.improper_touching_zero_divisor_spec_facts,
            ip.improper_touching_zero_divisor_facts,
            ip.check_improper_touching_zero_divisor_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.improper_touching_zero_divisor_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'improper_touching_zero_zero_divisor',
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'full_zero_divisor_characterization',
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


class ImproperTouchingZeroDivisorContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_all_touching_orientations_are_accepted(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_improper_touching_zero_divisor_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_orientation_and_zero_product(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.improper_touching_zero_divisor_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                self.assertEqual(facts['recomputed_product'], (0, 0))
                self.assertTrue(facts['orientation_holds'])
                self.assertTrue(facts['left_nonzero_holds'])
                self.assertTrue(facts['right_nonzero_holds'])
                self.assertTrue(facts['product_zero_holds'])
                self.assertTrue(facts['product_matches'])
                self.assertTrue(facts['zero_divisor_holds'])

    def test_wrong_product_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('product', ['1', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('product_matches', ' '.join(report.errors))

    def test_wrong_descriptive_orientation_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'left_improper_touching_holds', False
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'left_improper_touching_holds does not match the recomputed '
            'touching orientation',
            ' '.join(report.errors),
        )

    def test_crossing_improper_factor_is_not_in_witness_class(self):
        payload = witness_payload()
        payload.update(
            {
                'left': ['3', '-2'],
                'right': ['-4', '1'],
                'left_improper_touching_holds': False,
                'right_proper_contains_zero_holds': True,
            }
        )
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('orientation_holds', ' '.join(report.errors))

    def test_proper_factor_not_containing_zero_is_rejected(self):
        payload = witness_payload()
        payload['right'] = ['1', '2']
        payload['product'] = ['3', '0']
        payload['right_proper_contains_zero_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('orientation_holds', ' '.join(report.errors))

    def test_two_improper_touching_factors_are_rejected(self):
        payload = witness_payload()
        payload.update(
            {
                'right': ['0', '-3'],
                'product': ['0', '-9'],
                'right_improper_touching_holds': True,
                'right_proper_contains_zero_holds': False,
            }
        )
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('orientation_holds', ' '.join(report.errors))

    def test_zero_interval_factor_is_rejected(self):
        payload = witness_payload()
        payload['right'] = ['0', '0']
        payload['right_proper_contains_zero_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('right_nonzero_holds', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.improper_touching_zero_divisor_spec_facts()[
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
                    'does not match the improper touching zero-divisor '
                    'contract',
                    ' '.join(report.errors),
                )

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('orientation_holds'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'orientation_holds does not match the improper touching '
            'zero-divisor contract',
            ' '.join(report.errors),
        )

    def test_malformed_endpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('right', ['not-rational', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'improper touching zero-divisor inputs must be a dictionary',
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
            claim='kernel.improper_touching_zero_zero_divisor_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
