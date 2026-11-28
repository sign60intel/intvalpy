"""Tests for the WP-2 true zero-interval division core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'operand_decoded',
    'result_decoded',
    'operand_rational_holds',
    'result_is_zero_interval',
    'division_by_zero_law_holds',
    'zero_divided_law_holds',
    'result_matches_recomputed',
    'true_zero_interval_division_holds',
)


PAYLOADS = {
    'point_zero': (['0', '0'], ['0', '0']),
    'positive': (['2', '4'], ['0', '0']),
    'negative': (['-4', '-2'], ['0', '0']),
    'proper_crossing': (['-3', '5'], ['0', '0']),
    'improper': (['4', '2'], ['0', '0']),
    'improper_zero_endpoint': (['0', '-3'], ['0', '0']),
}


def witness_payload(kind='point_zero'):
    """Return a rational operand and its exact zero-interval result."""
    operand, result = PAYLOADS[kind]
    return copy.deepcopy({'operand': list(operand), 'result': list(result)})


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.true_zero_interval_division_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else witness_payload()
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
    for field in CHECKED_FACTS:
        inputs[field] = True
    return ip.Certificate(
        claim=ip.TRUE_ZERO_INTERVAL_DIVISION_CLAIM,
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


class TrueZeroIntervalDivisionExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.TRUE_ZERO_INTERVAL_DIVISION_CLAIM,
            ip.true_zero_interval_division_spec_facts,
            ip.true_zero_interval_division_facts,
            ip.check_true_zero_interval_division_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.TRUE_ZERO_INTERVAL_DIVISION_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.true_zero_interval_division_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'true_zero_interval_division_laws',
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'division_support',
            'full_division_support',
            'division_by_zero_enclosure',
            'decorated_zero_division',
            'IEEE_754_division_conformance',
            'IEEE_1788_division_conformance',
            'NaN_infinity_enclosure',
            'integer_power_support',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            self.assertIn(non_claim, excluded)


class TrueZeroIntervalDivisionContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_all_endpoint_orientations_are_accepted(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_true_zero_interval_division_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_every_endpoint_law(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.true_zero_interval_division_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertTrue(facts[field], (kind, field))
                self.assertEqual(facts['result'], facts['recomputed_result'])

    def test_nonzero_result_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('result', ['1', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('result_is_zero_interval', ' '.join(report.errors))

    def test_endpoint_result_is_not_an_algebraic_zero_result(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('result', ['0', '1']),
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__('declared_conformant', True),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('result_is_zero_interval', ' '.join(report.errors))

    def test_malformed_operand_shapes_are_rejected(self):
        malformed = (
            ['0'],
            ['0', '0', '0'],
            '0',
            {'lower': '0', 'upper': '0'},
            ['x', '0'],
            None,
        )
        for operand in malformed:
            with self.subTest(operand=operand):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, operand=operand: inputs.__setitem__(
                        'operand', operand
                    ),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn('wrong shape', ' '.join(report.errors))

    def test_malformed_result_shape_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('result', {'kind': 'nai'}),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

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
                    f'{field} does not match the true zero-division contract',
                    ' '.join(report.errors),
                )

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('zero_divided_law_holds'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'zero_divided_law_holds does not match the true zero-division '
            'contract',
            ' '.join(report.errors),
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.TRUE_ZERO_INTERVAL_DIVISION_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'true zero-interval division inputs must be a dictionary',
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
            claim='kernel.true_zero_interval_division_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))

    def test_other_checker_version_is_rejected(self):
        certificate = replace(
            self.certificate,
            checker_version=ip.CERTIFICATE_CHECKER_VERSION + '-other',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
