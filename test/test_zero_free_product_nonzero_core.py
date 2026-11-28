"""Tests for the complementary zero-divisor core: zero-free product nonzero."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


PAYLOADS = {
    'proper_positive': (['1', '2'], ['3', '4'], ['3', '8']),
    'improper_positive': (['4', '1'], ['5', '2'], ['20', '2']),
    'improper_negative': (['-1', '-4'], ['-2', '-5'], ['20', '2']),
}


def witness_payload(kind='proper_positive'):
    """Return a zero-free pair with its exact nonzero Kaucher product."""
    left, right, product = PAYLOADS[kind]
    return {
        'left': list(left),
        'right': list(right),
        'product': list(product),
        'left_zero_free_holds': True,
        'right_zero_free_holds': True,
        'product_recomputed': True,
        'product_nonzero_holds': True,
        'zero_divisor_absent_holds': True,
    }


def witness_certificate(payload=None):
    """Attach the public contract fields and hash the proof inputs."""
    specification = ip.zero_free_product_nonzero_spec_facts()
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
    return ip.Certificate(
        claim=ip.ZERO_FREE_PRODUCT_NONZERO_CLAIM,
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


class ZeroFreeProductNonzeroExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.ZERO_FREE_PRODUCT_NONZERO_CLAIM,
            ip.zero_free_product_nonzero_spec_facts,
            ip.zero_free_product_nonzero_facts,
            ip.check_zero_free_product_nonzero_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_and_spec_stay_inside_the_rational_boundary(self):
        claim = ip.ZERO_FREE_PRODUCT_NONZERO_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.zero_free_product_nonzero_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertEqual(
            specification['theorem_name'], 'zero_free_product_nonzero'
        )
        excluded = specification['excluded_claims']
        for non_claim in (
            'full_zero_divisor_characterization',
            'division_support',
            'integer_power_support',
            'point_value_enclosure',
            'dag_evaluation_enclosure',
            'solution_set_enclosure',
            'optimal_or_sharp_enclosure',
            'global_range_optimality',
            'IEEE_754_rounding',
            'compiled_binary64_conformance',
        ):
            self.assertIn(non_claim, excluded)


class ZeroFreeProductNonzeroContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = witness_certificate()

    def test_zero_free_orders_are_accepted_by_the_trusted_base(self):
        for kind in PAYLOADS:
            with self.subTest(kind=kind):
                report = ip.check_certificate_by_trusted_base(
                    witness_certificate(witness_payload(kind))
                )
                self.assertTrue(report.is_valid, report.errors)
                self.assertTrue(report.claim_holds)
                self.assertEqual(report.errors, ())

    def test_direct_checker_matches_the_trusted_base(self):
        direct = ip.check_zero_free_product_nonzero_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_facts_recompute_both_predicates_and_the_product(self):
        for kind, (_, _, product) in PAYLOADS.items():
            with self.subTest(kind=kind):
                certificate = witness_certificate(witness_payload(kind))
                facts = ip.zero_free_product_nonzero_facts(
                    certificate.proof['inputs']
                )
                self.assertEqual(facts['errors'], ())
                self.assertEqual(facts['recomputed_product'], tuple(map(int, product)))
                self.assertTrue(facts['left_zero_free_holds'])
                self.assertTrue(facts['right_zero_free_holds'])
                self.assertTrue(facts['product_recomputed'])
                self.assertTrue(facts['product_nonzero_holds'])
                self.assertTrue(facts['zero_divisor_absent_holds'])

    def test_wrong_product_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.__setitem__('product', ['0', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('product_recomputed', ' '.join(report.errors))

    def test_touching_zero_factor_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('left', ['0', '2']),
                inputs.__setitem__('product', ['0', '8']),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('left_zero_free_holds', ' '.join(report.errors))

    def test_crossing_zero_factor_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: (
                inputs.__setitem__('left', ['-1', '2']),
                inputs.__setitem__('product', ['-4', '-12']),
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('left_zero_free_holds', ' '.join(report.errors))

    def test_false_contract_flags_are_rejected(self):
        for field in ip.zero_free_product_nonzero_spec_facts()['checked_facts']:
            with self.subTest(field=field):
                certificate = recompute_certificate(
                    self.certificate,
                    lambda inputs, field=field: inputs.__setitem__(field, False),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.is_valid)
                self.assertIn(
                    'does not match the zero-free product contract',
                    ' '.join(report.errors),
                )

    def test_missing_contract_field_is_rejected(self):
        certificate = recompute_certificate(
            self.certificate,
            lambda inputs: inputs.pop('product_nonzero_holds'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'product_nonzero_holds does not match the zero-free product contract',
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
            claim=ip.ZERO_FREE_PRODUCT_NONZERO_CLAIM,
            proof={'inputs': inputs},
            checker_version=ip.CERTIFICATE_CHECKER_VERSION,
            inputs_hash=ip.canonical_digest(inputs),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'zero-free product inputs must be a dictionary',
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
            claim='kernel.zero_free_product_nonzero_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
