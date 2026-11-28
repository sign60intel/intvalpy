"""Tests for the WP-2 unrestricted Kaucher zero-divisor iff core."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


CHECKED_FACTS = (
    'left_decoded',
    'right_decoded',
    'product_decoded',
    'lower_endpoint_equation_holds',
    'upper_endpoint_equation_holds',
    'endpoint_classification_holds',
    'product_matches_recomputed',
    'kaucher_zero_divisor_iff_holds',
    'left_nonzero',
    'right_nonzero',
)


PAYLOADS = {
    'improper_crossing': (
        ['1', '-1'], ['-1', '1'], ['0', '0']
    ),
    'improper_touching': (
        ['1', '-1'], ['0', '2'], ['0', '0']
    ),
    'improper_both': (
        ['1', '-1'], ['1', '-1'], ['1', '-1']
    ),
    'proper_nonzero_product': (
        ['1', '2'], ['3', '4'], ['3', '8']
    ),
    'proper_crossing_nonzero_product': (
        ['-1', '2'], ['-3', '4'], ['-6', '8']
    ),
    'trivial_zero_left': (
        ['0', '0'], ['1', '2'], ['0', '0']
    ),
    'trivial_zero_both': (
        ['0', '0'], ['0', '0'], ['0', '0']
    ),
}


def witness_payload(kind='improper_crossing'):
    """Return a rational endpoint pair triple for one classification case."""
    left, right, product = PAYLOADS[kind]
    return copy.deepcopy(
        {
            'left': list(left),
            'right': list(right),
            'product': list(product),
        }
    )


def witness_certificate(payload=None):
    """Attach contract fields and recomputed facts, then hash the inputs."""
    specification = ip.kaucher_zero_divisor_iff_spec_facts()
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
    facts = ip.kaucher_zero_divisor_iff_facts(inputs)
    for field in CHECKED_FACTS:
        inputs[field] = facts[field]
    return ip.Certificate(
        claim=ip.KAUCHER_ZERO_DIVISOR_IFF_CLAIM,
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


class KaucherZeroDivisorIffExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.KAUCHER_ZERO_DIVISOR_IFF_CLAIM,
            ip.kaucher_zero_divisor_iff_spec_facts,
            ip.kaucher_zero_divisor_iff_facts,
            ip.check_kaucher_zero_divisor_iff_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.KAUCHER_ZERO_DIVISOR_IFF_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.kaucher_zero_divisor_iff_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(specification['theorem_name'], 'kaucher_zero_divisor_iff')
        excluded = specification['excluded_claims']
        for non_claim in (
            'division_support',
            'full_division_support',
            'full_inverse_support',
            'semantic_sign_taxonomy',
            'unbounded_zero_divisor_results',
            'integer_power_support',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'compiled_binary64_conformance',
        ):
            self.assertIn(non_claim, excluded)


class KaucherZeroDivisorIffContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_both_directions_of_the_iff_are_accepted(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds, report.errors)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_kaucher_zero_divisor_iff_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_all_fourteen_values(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.kaucher_zero_divisor_iff_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                for field in CHECKED_FACTS:
                    self.assertIsInstance(facts[field], bool)
                    self.assertEqual(
                        certificate.proof['inputs'][field], facts[field]
                    )
                self.assertTrue(facts['kaucher_zero_divisor_iff_holds'])
                self.assertTrue(facts['product_matches_recomputed'])

    def test_nonzero_product_has_false_endpoint_classification(self):
        certificate = witness_certificate(
            witness_payload('proper_nonzero_product')
        )
        facts = ip.kaucher_zero_divisor_iff_facts(
            certificate.proof['inputs']
        )
        self.assertFalse(facts['lower_endpoint_equation_holds'])
        self.assertFalse(facts['endpoint_classification_holds'])
        self.assertTrue(facts['kaucher_zero_divisor_iff_holds'])

    def test_zero_product_has_true_endpoint_classification(self):
        certificate = witness_certificate(
            witness_payload('improper_crossing')
        )
        facts = ip.kaucher_zero_divisor_iff_facts(
            certificate.proof['inputs']
        )
        self.assertTrue(facts['lower_endpoint_equation_holds'])
        self.assertTrue(facts['upper_endpoint_equation_holds'])
        self.assertTrue(facts['endpoint_classification_holds'])
        self.assertTrue(facts['left_nonzero'])
        self.assertTrue(facts['right_nonzero'])

    def test_zero_operand_nonzero_facts_are_false(self):
        certificate = witness_certificate(
            witness_payload('trivial_zero_left')
        )
        facts = ip.kaucher_zero_divisor_iff_facts(
            certificate.proof['inputs']
        )
        self.assertFalse(facts['left_nonzero'])
        self.assertTrue(facts['right_nonzero'])
        self.assertTrue(facts['kaucher_zero_divisor_iff_holds'])

    def test_product_substitution_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('product', ['1', '1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'product_matches_recomputed does not match',
            ' '.join(report.errors),
        )

    def test_substituted_product_with_recomputed_facts_is_rejected(self):
        payload = witness_payload()
        payload['product'] = ['7', '7']
        certificate = witness_certificate(payload)
        inputs = certificate.proof['inputs']
        self.assertFalse(
            ip.kaucher_zero_divisor_iff_facts(inputs)[
                'product_matches_recomputed'
            ]
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'product_matches_recomputed must be true',
            ' '.join(report.errors),
        )

    def test_false_endpoint_equation_fact_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'lower_endpoint_equation_holds', False
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'lower_endpoint_equation_holds does not match',
            ' '.join(report.errors),
        )

    def test_false_nonzero_fact_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('left_nonzero', False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('left_nonzero does not match', ' '.join(report.errors))

    def test_false_iff_fact_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__(
                'kaucher_zero_divisor_iff_holds', False
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'kaucher_zero_divisor_iff_holds does not match',
            ' '.join(report.errors),
        )

    def test_malformed_endpoint_shapes_are_rejected(self):
        malformed = (
            ['0'],
            ['0', '0', '0'],
            '0',
            {'lower': '0', 'upper': '0'},
            ['x', '0'],
            None,
        )
        for field in ('left', 'right', 'product'):
            for value in malformed:
                with self.subTest(field=field, value=value):
                    certificate = recompute_certificate(
                        self.certificate,
                        lambda inputs, field=field, value=value: (
                            inputs.__setitem__(field, value)
                        ),
                    )
                    report = ip.check_certificate_by_trusted_base(certificate)
                    self.assertFalse(report.is_valid)
                    self.assertIn('wrong shape', ' '.join(report.errors))

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('right_decoded'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'right_decoded does not match', ' '.join(report.errors)
        )

    def test_declared_flags_cannot_change_classification(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('is_certified', True),
                inputs.__setitem__('declared_conformant', True),
                inputs.__setitem__('left_nonzero', False),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('left_nonzero does not match', ' '.join(report.errors))

    def test_non_dictionary_inputs_are_rejected(self):
        inputs = 'not-a-dict'
        certificate = ip.Certificate(
            claim=ip.KAUCHER_ZERO_DIVISOR_IFF_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'Kaucher zero-divisor inputs must be a dictionary',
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
            claim='kernel.kaucher_zero_divisor_iff_other.v1',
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
