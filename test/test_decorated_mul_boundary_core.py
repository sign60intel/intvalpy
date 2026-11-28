"""Tests for the Stage 2 decorated multiplication boundary core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'left_state_decoded',
    'right_state_decoded',
    'empty_absorbing_holds',
    'nai_absorbing_holds',
    'ill_decoration_holds',
    'decoration_min_rule_holds',
    'product_result_matches',
    'decorated_mul_boundary_policy_holds',
)


def finite(endpoints, decoration):
    """Encode a finite rational decorated interval."""
    return {
        'kind': 'finite',
        'endpoints': list(endpoints),
        'decoration': decoration,
    }


def empty():
    """Encode the canonical empty state."""
    return {'kind': 'empty', 'decoration': 'TRV'}


def nai():
    """Encode the canonical NaI state."""
    return {'kind': 'nai', 'decoration': 'ILL'}


PAYLOADS = {
    'finite_product': (
        finite(['1', '2'], 'DAC'),
        finite(['3', '4'], 'COM'),
        finite(['3', '8'], 'DAC'),
    ),
    'finite_min_rule': (
        finite(['-2', '1'], 'DEF'),
        finite(['0', '3'], 'TRV'),
        finite(['-6', '3'], 'TRV'),
    ),
    'empty_left': (empty(), finite(['1', '2'], 'COM'), empty()),
    'empty_right': (finite(['1', '2'], 'TRV'), empty(), empty()),
    'empty_empty': (empty(), empty(), empty()),
    'nai_left': (nai(), finite(['1', '2'], 'COM'), nai()),
    'nai_right': (finite(['1', '2'], 'COM'), nai(), nai()),
    'ill_finite': (
        finite(['1', '2'], 'ILL'),
        finite(['3', '4'], 'COM'),
        nai(),
    ),
    'ill_beats_empty': (empty(), finite(['3', '4'], 'ILL'), nai()),
}


def witness_payload(kind='finite_product'):
    """Return a decorated multiplication case and its exact result."""
    left, right, result = PAYLOADS[kind]
    return copy.deepcopy(
        {'left': left, 'right': right, 'result': result}
    )


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.decorated_mul_boundary_policy_spec_facts()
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
        claim=ip.DECORATED_MUL_BOUNDARY_POLICY_CLAIM,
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


class DecoratedMulBoundaryExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.DECORATED_MUL_BOUNDARY_POLICY_CLAIM,
            ip.decorated_mul_boundary_policy_spec_facts,
            ip.decorated_mul_boundary_policy_facts,
            ip.check_decorated_mul_boundary_policy_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.DECORATED_MUL_BOUNDARY_POLICY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.decorated_mul_boundary_policy_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'decorated_mul_boundary_policy'
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'full_decorated_kernel_support',
            'decorated_non_multiplication_operations',
            'exception_flag_execution',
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


class DecoratedMulBoundaryContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_all_boundary_cases_are_accepted(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_decorated_mul_boundary_policy_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_every_boundary_flag(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.decorated_mul_boundary_policy_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertTrue(facts[field], (kind, field))
                self.assertEqual(
                    facts['recomputed_result'], facts['result_state']
                )

    def test_empty_decoration_is_canonical(self):
        payload = witness_payload('empty_left')
        payload['left'] = {'kind': 'empty', 'decoration': 'COM'}
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_nai_decoration_is_canonical(self):
        payload = witness_payload('nai_left')
        payload['left'] = {'kind': 'nai', 'decoration': 'TRV'}
        report = ip.check_certificate_by_trusted_base(
            witness_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_unknown_decoration_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs['right'].__setitem__('decoration', 'BAD'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_wrong_result_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'result', finite(['3', '9'], 'DAC')
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('product_result_matches', ' '.join(report.errors))

    def test_wrong_minimum_decoration_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'result', finite(['3', '8'], 'COM')
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('decoration_min_rule_holds', ' '.join(report.errors))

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
                    f'{field} does not match the decorated boundary contract',
                    ' '.join(report.errors),
                )

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('decoration_min_rule_holds'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'decoration_min_rule_holds does not match the decorated boundary '
            'contract',
            ' '.join(report.errors),
        )

    def test_malformed_finite_endpoint_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs['right'].__setitem__(
                'endpoints', ['not-rational', '4']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.DECORATED_MUL_BOUNDARY_POLICY_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'decorated product inputs must be a dictionary',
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
            claim='kernel.decorated_mul_boundary_policy_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
