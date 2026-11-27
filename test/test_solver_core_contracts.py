"""Tests for Stage 6 solver cores proved in Lean and rechecked in Python."""

import copy
from dataclasses import replace
import unittest

import intvalpy as ip


def solver_core_inputs(claim, payload):
    """Attach the declared contract fields to a rational-core payload."""
    specification = ip.solver_core_contract_facts(claim)
    if specification is None:
        raise ValueError('unknown solver core claim')
    inputs = dict(payload)
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return inputs


def solver_core_certificate(claim, payload):
    """Build a well-formed certificate for a rational solver-core payload."""
    inputs = solver_core_inputs(claim, payload)
    return ip.Certificate(
        claim=claim,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recompute_core_certificate(certificate, mutate):
    """Return a certificate whose hash matches mutated inputs."""
    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


def preconditioning_payload():
    """Return the 2x2 half-contraction used as the positive witness."""
    return {
        'matrix': [['1/2', '0'], ['0', '1/2']],
        'positive_vector': ['1', '1'],
        'radius': '1/2',
        'bounded_vector': ['1/2', '-1/2'],
        'weighted_contraction': True,
    }


def krawczyk_iteration_payload():
    """Return a nonnegative box map whose image and next image are nested."""
    return {
        'matrix': [['0', '1/2'], ['1/4', '0']],
        'box_lower': ['-1', '-2'],
        'box_upper': ['1', '2'],
        'box_ordered': True,
        'image_in_box': True,
        'iteration_stable': True,
    }


class SolverCoreContractExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        exported = (
            ip.PRECONDITIONING_CORE_CLAIM,
            ip.KRAWCZYK_ITERATION_CORE_CLAIM,
            ip.SOLVER_CONTRACT_CORE_CLAIMS,
            ip.preconditioning_core_spec_facts,
            ip.krawczyk_iteration_core_spec_facts,
            ip.solver_core_contract_facts,
            ip.check_preconditioning_core_proof,
            ip.check_krawczyk_iteration_core_proof,
        )
        self.assertTrue(all(item is not None for item in exported))

    def test_core_claims_are_distinct_from_external_theorem_contracts(self):
        self.assertEqual(
            ip.SOLVER_CONTRACT_CORE_CLAIMS,
            (ip.PRECONDITIONING_CORE_CLAIM, ip.KRAWCZYK_ITERATION_CORE_CLAIM),
        )
        for claim in ip.SOLVER_CONTRACT_CORE_CLAIMS:
            with self.subTest(claim=claim):
                self.assertNotIn(claim, ip.SOLVER_THEOREM_CLAIMS)
                self.assertNotIn('verified', claim)

    def test_core_facts_declare_no_external_hypotheses(self):
        for claim in ip.SOLVER_CONTRACT_CORE_CLAIMS:
            with self.subTest(claim=claim):
                facts = ip.solver_core_contract_facts(claim)
                self.assertEqual(facts['external_hypotheses'], ())
                self.assertTrue(facts['checked_facts'])
                self.assertIn(
                    'compiled_kernel_verification', facts['excluded_claims']
                )
        self.assertIsNone(ip.solver_core_contract_facts('solver.core.unknown.v1'))


class PreconditioningCoreContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = solver_core_certificate(
            ip.PRECONDITIONING_CORE_CLAIM, preconditioning_payload()
        )

    def test_valid_collatz_witness_yields_conclusion(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_negative_matrix_entry_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['matrix'].__setitem__(0, ['-1/2', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('matrix is not nonnegative', ' '.join(report.errors))

    def test_violated_weighted_bound_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(radius='1/4')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('Collatz bound fails', ' '.join(report.errors))

    def test_point_outside_the_weighted_box_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(bounded_vector=['2', '-2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('weighted contraction fails', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(conclusion='fixed_point_existence'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('solver core contract', ' '.join(report.errors))

    def test_changed_inputs_without_hash_update_are_rejected(self):
        certificate = replace(
            self.certificate,
            proof={
                'inputs': dict(
                    self.certificate.proof['inputs'], radius='1/4'
                )
            },
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))


class KrawczykIterationCoreContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = solver_core_certificate(
            ip.KRAWCZYK_ITERATION_CORE_CLAIM, krawczyk_iteration_payload()
        )

    def test_nested_box_image_yields_iteration_stability(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_unordered_box_endpoints_are_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(box_lower=['2', '-2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('box endpoints are not ordered', ' '.join(report.errors))

    def test_image_outside_the_box_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(box_upper=['-1/4', '-1/4']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('image inclusion fails', ' '.join(report.errors))

    def test_missing_stability_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(iteration_stable=False)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('iteration_stable is not true', ' '.join(report.errors))

    def test_fixed_point_existence_is_not_implied(self):
        facts = ip.solver_core_contract_facts(ip.KRAWCZYK_ITERATION_CORE_CLAIM)
        self.assertIn('fixed_point_existence', facts['excluded_claims'])
        self.assertNotIn('fixed_point_existence', facts['checked_facts'])

    def test_unknown_claim_has_no_trusted_base_dispatch(self):
        certificate = replace(self.certificate, claim='solver.core.unknown.v1')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
