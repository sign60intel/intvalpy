"""Tests for the crossing-touching zero-divisor witness core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


ORIENTATION_FIELDS = (
    'left_crossing_improper_holds',
    'left_proper_touching_zero_holds',
    'right_crossing_improper_holds',
    'right_proper_touching_zero_holds',
)

CHECKED_FACTS = (
    'orientation_holds',
    'left_nonzero_holds',
    'right_nonzero_holds',
    'product_zero_holds',
    'product_matches',
    'zero_divisor_holds',
)

PAYLOADS = {
    'crossing_left_touch_right_up': (
        ['3', '-2'], ['0', '4'], ['0', '0'], True, False, False, True
    ),
    'crossing_left_touch_right_down': (
        ['3', '-2'], ['-4', '0'], ['0', '0'], True, False, False, True
    ),
    'touch_left_up_crossing_right': (
        ['0', '4'], ['3', '-2'], ['0', '0'], False, True, True, False
    ),
    'touch_left_down_crossing_right': (
        ['-4', '0'], ['3', '-2'], ['0', '0'], False, True, True, False
    ),
    'fractional_crossing_left': (
        ['5/2', '-3/2'], ['0', '7/2'], ['0', '0'], True, False, False, True
    ),
    'fractional_touch_left': (
        ['-7/2', '0'], ['5/2', '-3/2'], ['0', '0'], False, True, True, False
    ),
}


def witness_payload(kind='crossing_left_touch_right_up'):
    """Return a crossing-touching pair and its exact zero product."""
    left, right, product, left_cross, left_touch, right_cross, right_touch = (
        PAYLOADS[kind]
    )
    payload = {
        'left': list(left),
        'right': list(right),
        'product': list(product),
        'left_crossing_improper_holds': left_cross,
        'left_proper_touching_zero_holds': left_touch,
        'right_crossing_improper_holds': right_cross,
        'right_proper_touching_zero_holds': right_touch,
    }
    for field in CHECKED_FACTS:
        payload[field] = True
    return payload


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.improper_crossing_touching_zero_divisor_spec_facts()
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
        claim=ip.IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM,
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


class ImproperCrossingTouchingExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM,
            ip.improper_crossing_touching_zero_divisor_spec_facts,
            ip.improper_crossing_touching_zero_divisor_facts,
            ip.check_improper_crossing_touching_zero_divisor_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM
        self.assertNotIn('verified', claim)
        specification = (
            ip.improper_crossing_touching_zero_divisor_spec_facts()
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'improper_crossing_touching_zero_divisor',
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


class ImproperCrossingTouchingContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_all_witness_orientations_are_accepted(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_improper_crossing_touching_zero_divisor_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_orientations_and_product(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.improper_crossing_touching_zero_divisor_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                self.assertEqual(
                    facts['recomputed_product'], facts['product']
                )
                self.assertTrue(facts['product_zero_holds'])
                for field in ORIENTATION_FIELDS + CHECKED_FACTS:
                    self.assertIs(
                        certificate.proof['inputs'][field], facts[field]
                    )

    def test_crossing_times_proper_crossing_is_rejected(self):
        payload = witness_payload()
        payload['right'] = ['-2', '4']
        payload['right_crossing_improper_holds'] = False
        payload['right_proper_touching_zero_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('orientation_holds', ' '.join(report.errors))

    def test_two_crossing_improper_factors_are_rejected(self):
        payload = witness_payload()
        payload['right'] = ['4', '-2']
        payload['right_crossing_improper_holds'] = True
        payload['right_proper_touching_zero_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('orientation_holds', ' '.join(report.errors))

    def test_two_proper_touching_factors_are_rejected(self):
        payload = witness_payload()
        payload['left'] = ['0', '5']
        payload['left_crossing_improper_holds'] = False
        payload['left_proper_touching_zero_holds'] = True
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('orientation_holds', ' '.join(report.errors))

    def test_wrong_product_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('product', ['0', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('product_matches', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in CHECKED_FACTS:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(
                        field, False
                    ),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    f'{field} does not match the improper crossing touching '
                    'zero-divisor contract',
                    ' '.join(report.errors),
                )

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('product_zero_holds'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'product_zero_holds does not match the improper crossing touching '
            'zero-divisor contract',
            ' '.join(report.errors),
        )

    def test_wrong_orientation_flag_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'left_crossing_improper_holds', False
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'left_crossing_improper_holds does not match the recomputed '
            'crossing-touching orientation',
            ' '.join(report.errors),
        )

    def test_malformed_endpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs['right'].__setitem__(
                0, 'not-rational'
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'improper crossing touching zero-divisor inputs must be a '
            'dictionary',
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
            claim='kernel.improper_crossing_touching_zero_divisor_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
