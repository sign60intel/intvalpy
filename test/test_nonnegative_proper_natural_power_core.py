"""Tests for the Stage 2 nonnegative proper natural-power core."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import intvalpy as ip


PAYLOADS = {
    'zero_exponent': (['0', '2'], 0, ['1', '1']),
    'positive_base': (['1', '3'], 4, ['1', '81']),
    'fractional_endpoints': (['1/2', '3/2'], 3, ['1/8', '27/8']),
    'degenerate_endpoint': (['2', '2'], 5, ['32', '32']),
    'zero_base': (['0', '0'], 3, ['0', '0']),
}


CHECKED_FACTS = (
    'base_nonnegative_proper_holds',
    'exponent_in_range_holds',
    'result_nonnegative_proper_holds',
    'lower_endpoint_power_holds',
    'upper_endpoint_power_holds',
    'power_result_matches',
    'natural_power_holds',
)


def witness_payload(kind='positive_base'):
    """Return a nonnegative proper base, exponent and exact power result."""
    base, exponent, result = PAYLOADS[kind]
    return {'base': list(base), 'exponent': exponent, 'result': list(result)}


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.nonnegative_proper_natural_power_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else witness_payload()
    )
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'max_exponent': specification['max_exponent'],
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    for field in CHECKED_FACTS:
        inputs[field] = True
    return ip.Certificate(
        claim=ip.NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM,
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


class NonnegativeProperNaturalPowerExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM,
            ip.nonnegative_proper_natural_power_spec_facts,
            ip.nonnegative_proper_natural_power_facts,
            ip.check_nonnegative_proper_natural_power_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.nonnegative_proper_natural_power_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'krNatPow_nonnegative_proper'
        )
        self.assertEqual(specification['max_exponent'], 32)
        excluded = specification['excluded_claims']
        for non_claim in (
            'full_integer_power_support',
            'negative_integer_power_support',
            'zero_crossing_base_power_support',
            'improper_base_power_support',
            'unbounded_exponent_certificates',
            'division_support',
            'integer_power_support',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            if non_claim == 'integer_power_support':
                self.assertNotIn(non_claim, excluded)
            else:
                self.assertIn(non_claim, excluded)


class NonnegativeProperNaturalPowerContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_all_power_cases_are_accepted(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_nonnegative_proper_natural_power_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_exact_power_and_endpoints(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.nonnegative_proper_natural_power_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                self.assertTrue(facts['base_nonnegative_proper_holds'])
                self.assertTrue(facts['result_nonnegative_proper_holds'])
                self.assertTrue(facts['lower_endpoint_power_holds'])
                self.assertTrue(facts['upper_endpoint_power_holds'])
                self.assertTrue(facts['power_result_matches'])
                self.assertTrue(facts['natural_power_holds'])
                self.assertEqual(
                    facts['recomputed_power'],
                    tuple(
                        map(
                            Fraction,
                            certificate.proof['inputs']['result'],
                        )
                    ),
                )

    def test_wrong_result_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('result', ['1', '82']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('power_result_matches', ' '.join(report.errors))

    def test_negative_exponent_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('exponent', -1),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('bounded nonnegative integer', ' '.join(report.errors))

    def test_exponent_above_bound_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('exponent', 33),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('bounded nonnegative integer', ' '.join(report.errors))

    def test_crossing_base_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('base', ['-1', '2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('base_nonnegative_proper_holds', ' '.join(report.errors))

    def test_improper_base_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('base', ['3', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('base_nonnegative_proper_holds', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in CHECKED_FACTS:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    f'{field} does not match the natural-power contract',
                    ' '.join(report.errors),
                )

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('natural_power_holds'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'natural_power_holds does not match the natural-power contract',
            ' '.join(report.errors),
        )

    def test_wrong_declared_max_exponent_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('max_exponent', 31),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'max_exponent does not match the solver core contract',
            ' '.join(report.errors),
        )

    def test_malformed_endpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'base', ['not-rational', '1']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'natural power inputs must be a dictionary',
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
            claim='kernel.nonnegative_proper_natural_power_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
