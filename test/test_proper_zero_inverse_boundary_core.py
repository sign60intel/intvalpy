"""Tests for the WP-2 proper zero-inverse boundary core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'operand_state_decoded',
    'result_state_decoded',
    'operand_finite_holds',
    'operand_proper_holds',
    'decoration_not_ill_holds',
    'point_zero_law_holds',
    'zero_divisor_law_holds',
    'zero_free_law_holds',
    'result_matches_recomputed',
    'proper_zero_inverse_boundary_holds',
)


def finite(endpoints, decoration):
    """Encode a finite rational decorated interval."""
    return {
        'kind': 'finite',
        'endpoints': list(endpoints),
        'decoration': decoration,
    }


def none():
    """Encode the explicit model-level unsupported Option state."""
    return {'kind': 'none'}


def nai():
    """Encode the canonical NaI state."""
    return {'kind': 'nai', 'decoration': 'ILL'}


PAYLOADS = {
    'point_zero': (
        finite(['0', '0'], 'COM'),
        nai(),
    ),
    'nondegenerate_zero_divisor': (
        finite(['-1', '4'], 'DAC'),
        none(),
    ),
    'zero_free_positive': (
        finite(['2', '4'], 'DEF'),
        finite(['1/2', '1/4'], 'DEF'),
    ),
    'zero_free_negative': (
        finite(['-4', '-2'], 'TRV'),
        finite(['-1/4', '-1/2'], 'TRV'),
    ),
}


def witness_payload(kind='point_zero'):
    """Return a proper zero-inverse boundary case and its exact result."""
    operand, result = PAYLOADS[kind]
    return copy.deepcopy({'operand': operand, 'result': result})


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.proper_zero_inverse_boundary_spec_facts()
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
        claim=ip.PROPER_ZERO_INVERSE_BOUNDARY_CLAIM,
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


class ProperZeroInverseBoundaryExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.PROPER_ZERO_INVERSE_BOUNDARY_CLAIM,
            ip.proper_zero_inverse_boundary_spec_facts,
            ip.proper_zero_inverse_boundary_facts,
            ip.check_proper_zero_inverse_boundary_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.PROPER_ZERO_INVERSE_BOUNDARY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.proper_zero_inverse_boundary_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'],
            'proper_zero_inverse_boundary_laws',
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'division_support',
            'full_division_support',
            'full_inverse_support',
            'inverse_by_zero_enclosure',
            'zero_containing_inverse',
            'nondegenerate_zero_divisor_inverse',
            'unbounded_inverse_results',
            'improper_zero_divisor_inverse',
            'IEEE_1788_inverse_conformance',
            'integer_power_support',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            self.assertIn(non_claim, excluded)


class ProperZeroInverseBoundaryContracts(unittest.TestCase):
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
        direct = ip.check_proper_zero_inverse_boundary_proof(
            self.certificate
        )
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_every_boundary_flag(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.proper_zero_inverse_boundary_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertTrue(facts[field], (kind, field))
                self.assertEqual(
                    facts['recomputed_state'], facts['result_state']
                )

    def test_point_zero_never_gets_an_endpoint_result(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'result', finite(['1', '1'], 'TRV')
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('point_zero_law_holds', ' '.join(report.errors))

    def test_point_zero_cannot_be_replaced_by_none(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('result', none()),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('point_zero_law_holds', ' '.join(report.errors))

    def test_point_zero_cannot_be_replaced_by_empty(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'result', {'kind': 'empty', 'decoration': 'TRV'}
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('point_zero_law_holds', ' '.join(report.errors))

    def test_zero_divisor_cannot_be_replaced_by_endpoints(self):
        certificate = recompute_certificate(
            witness_certificate(
                witness_payload('nondegenerate_zero_divisor')
            ),
            lambda inputs: inputs.__setitem__(
                'result', finite(['-1', '2'], 'DAC')
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('zero_divisor_law_holds', ' '.join(report.errors))

    def test_zero_divisor_cannot_be_replaced_by_nai(self):
        certificate = recompute_certificate(
            witness_certificate(
                witness_payload('nondegenerate_zero_divisor')
            ),
            lambda inputs: inputs.__setitem__('result', nai()),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('zero_divisor_law_holds', ' '.join(report.errors))

    def test_none_cannot_be_replaced_by_empty(self):
        certificate = recompute_certificate(
            witness_certificate(
                witness_payload('nondegenerate_zero_divisor')
            ),
            lambda inputs: inputs.__setitem__(
                'result', {'kind': 'empty', 'decoration': 'TRV'}
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('zero_divisor_law_holds', ' '.join(report.errors))

    def test_malformed_none_is_rejected(self):
        certificate = recompute_certificate(
            witness_certificate(
                witness_payload('nondegenerate_zero_divisor')
            ),
            lambda inputs: inputs.__setitem__(
                'result', {'kind': 'none', 'decoration': 'DAC'}
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('wrong shape', ' '.join(report.errors))

    def test_zero_free_requires_inv_not_reciprocal_endpoints(self):
        certificate = recompute_certificate(
            witness_certificate(witness_payload('zero_free_positive')),
            lambda inputs: inputs.__setitem__(
                'result', finite(['1/4', '1/2'], 'DEF')
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('zero_free_law_holds', ' '.join(report.errors))

    def test_zero_free_decoration_is_preserved(self):
        certificate = recompute_certificate(
            witness_certificate(witness_payload('zero_free_positive')),
            lambda inputs: inputs['result'].__setitem__(
                'decoration', 'DAC'
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('zero_free_law_holds', ' '.join(report.errors))

    def test_improper_zero_free_operand_is_rejected(self):
        certificate = recompute_certificate(
            witness_certificate(witness_payload('zero_free_positive')),
            lambda inputs: inputs['operand'].__setitem__(
                'endpoints', ['4', '2']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('operand_proper_holds', ' '.join(report.errors))

    def test_improper_zero_divisor_operand_is_rejected(self):
        certificate = recompute_certificate(
            witness_certificate(
                witness_payload('nondegenerate_zero_divisor')
            ),
            lambda inputs: inputs['operand'].__setitem__(
                'endpoints', ['4', '-1']
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('operand_proper_holds', ' '.join(report.errors))

    def test_ill_decoration_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs['operand'].__setitem__(
                'decoration', 'ILL'
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('decoration_not_ill_holds', ' '.join(report.errors))

    def test_empty_operand_is_out_of_scope(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'operand', {'kind': 'empty', 'decoration': 'TRV'}
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('operand_finite_holds', ' '.join(report.errors))

    def test_nai_operand_is_out_of_scope(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('operand', nai()),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('operand_finite_holds', ' '.join(report.errors))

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
                    f'{field} does not match the proper zero-inverse '
                    'contract',
                    ' '.join(report.errors),
                )

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('point_zero_law_holds'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'point_zero_law_holds does not match the proper zero-inverse '
            'contract',
            ' '.join(report.errors),
        )

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.PROPER_ZERO_INVERSE_BOUNDARY_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'proper zero-inverse inputs must be a dictionary',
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
            claim='kernel.proper_zero_inverse_boundary_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
