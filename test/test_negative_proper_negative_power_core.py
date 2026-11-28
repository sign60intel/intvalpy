"""Tests for the Stage 2 negative-proper bounded negative-power core."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


PAYLOADS = {
    'first_negative': (['-4', '-2'], -1, ['-1/2', '-1/4'], ['-1/2', '-1/4']),
    'even_magnitude': (['-4', '-2'], -2, ['-1/2', '-1/4'], ['1/16', '1/4']),
    'odd_magnitude': (['-2', '-1'], -3, ['-1', '-1/2'], ['-1', '-1/8']),
    'fractional_base': (
        ['-3/2', '-1/2'], -2, ['-2', '-2/3'], ['4/9', '4']
    ),
    'degenerate_base': (
        ['-1', '-1'], -4, ['-1', '-1'], ['1', '1']
    ),
    'max_magnitude': (
        ['-2', '-1'], -32, ['-1', '-1/2'], ['1/4294967296', '1']
    ),
}


CHECKED_FACTS = (
    'base_strictly_negative_proper_holds',
    'exponent_in_range_holds',
    'reciprocal_matches',
    'result_sign_matches_parity_holds',
    'lower_endpoint_power_holds',
    'upper_endpoint_power_holds',
    'negative_power_result_matches',
    'negative_proper_negative_power_holds',
)


def witness_payload(kind='odd_magnitude'):
    """Return a negative-base negative-power case with exact endpoints."""
    base, exponent, reciprocal, result = PAYLOADS[kind]
    return {
        'base': list(base),
        'reciprocal': list(reciprocal),
        'result': list(result),
        'exponent': exponent,
    }


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.negative_proper_negative_power_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else witness_payload()
    )
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'max_exponent_magnitude': specification[
                'max_exponent_magnitude'
            ],
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    for field in CHECKED_FACTS:
        inputs[field] = True
    return ip.Certificate(
        claim=ip.NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM,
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


class NegativeProperNegativePowerExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM,
            ip.negative_proper_negative_power_spec_facts,
            ip.negative_proper_negative_power_facts,
            ip.check_negative_proper_negative_power_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.negative_proper_negative_power_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'negative_proper_negative_power'
        )
        self.assertEqual(specification['max_exponent_magnitude'], 32)
        excluded = specification['excluded_claims']
        for non_claim in (
            'full_integer_power_support',
            'natural_power_support',
            'positive_base_power_support',
            'zero_crossing_base_power_support',
            'improper_base_power_support',
            'unbounded_exponent_certificates',
            'division_support',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            self.assertIn(non_claim, excluded)
        self.assertNotIn('integer_power_support', excluded)


class NegativeProperNegativePowerContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_all_negative_power_cases_are_accepted(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_negative_proper_negative_power_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_reciprocal_power_and_endpoints(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.negative_proper_negative_power_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                self.assertTrue(facts['base_strictly_negative_proper_holds'])
                self.assertTrue(facts['exponent_in_range_holds'])
                self.assertTrue(facts['reciprocal_matches'])
                self.assertTrue(facts['result_sign_matches_parity_holds'])
                self.assertTrue(facts['lower_endpoint_power_holds'])
                self.assertTrue(facts['upper_endpoint_power_holds'])
                self.assertTrue(facts['negative_power_result_matches'])
                self.assertTrue(facts['negative_proper_negative_power_holds'])
                self.assertEqual(
                    facts['exponent_even'],
                    certificate.proof['inputs']['exponent'] % 2 == 0,
                )
                self.assertEqual(
                    facts['recomputed_power'],
                    tuple(
                        map(
                            Fraction,
                            certificate.proof['inputs']['result'],
                        )
                    ),
                )

    def test_wrong_reciprocal_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'reciprocal', ['-1', '-1']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('reciprocal_matches', ' '.join(report.errors))

    def test_wrong_result_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('result', ['-1', '-1/4']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('negative_power_result_matches', ' '.join(report.errors))

    def test_zero_exponent_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('exponent', 0),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('bounded negative integer', ' '.join(report.errors))

    def test_positive_exponent_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('exponent', 3),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('bounded negative integer', ' '.join(report.errors))

    def test_exponent_below_bound_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('exponent', -33),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('bounded negative integer', ' '.join(report.errors))

    def test_positive_base_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('base', ['1', '2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'base_strictly_negative_proper_holds', ' '.join(report.errors)
        )

    def test_crossing_base_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('base', ['-2', '3']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('not strictly zero-free', ' '.join(report.errors))

    def test_improper_base_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('base', ['-1', '-3']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'base_strictly_negative_proper_holds', ' '.join(report.errors)
        )

    def test_wrong_result_sign_for_even_magnitude_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.update(
                {'exponent': -2, 'result': ['-1/4', '-1/16']}
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'result_sign_matches_parity_holds', ' '.join(report.errors)
        )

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
                    f'{field} does not match the negative-base negative-power '
                    'contract',
                    ' '.join(report.errors),
                )

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('reciprocal_matches'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'reciprocal_matches does not match the negative-base '
            'negative-power contract',
            ' '.join(report.errors),
        )

    def test_wrong_declared_maximum_magnitude_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('max_exponent_magnitude', 31),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'max_exponent_magnitude does not match the solver core contract',
            ' '.join(report.errors),
        )

    def test_malformed_endpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'result', ['not-rational', '-1']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'negative proper negative power inputs must be a dictionary',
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
            claim='kernel.negative_proper_negative_power_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
