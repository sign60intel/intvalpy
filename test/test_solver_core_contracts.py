"""Tests for Stage 6 solver cores proved in Lean and rechecked in Python."""

import copy
from dataclasses import replace
from fractions import Fraction
import unittest

import numpy as np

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


def oettli_united_payload():
    """Return rational interval data satisfying the united residual bound."""
    return {
        'center_matrix': [['1', '0'], ['0', '1']],
        'radius_matrix': [['1/2', '0'], ['0', '1/2']],
        'rhs_center': ['1', '1'],
        'rhs_radius': ['1/2', '1/2'],
        'point': ['1/2', '1/2'],
        'solution_set_kind': 'united',
        'tolerance': '0',
        'residual_bound_holds': True,
    }


def orthant_elimination_payload():
    """Return a one-step zero-row contradiction from opposite pivot signs."""
    return {
        'upper_coefficients': ['1', '0'],
        'upper_bound': '-1',
        'lower_coefficients': ['-1', '0'],
        'lower_bound': '0',
        'pivot_index': 0,
        'derived_coefficients': ['0', '0'],
        'derived_bound': '-1',
        'contradiction_reached': True,
    }


def elimination_trace_payload():
    """Return a two-step trace whose final row is a zero-row contradiction."""
    return {
        'initial_constraints': [
            {'coefficients': ['1', '0'], 'bound': '-1'},
            {'coefficients': ['-1', '1'], 'bound': '0'},
            {'coefficients': ['0', '-1'], 'bound': '-1'},
        ],
        'elimination_trace': [
            {
                'variable': 0,
                'operations': [{'upper': 0, 'lower': 1}, {'carry': 2}],
            },
            {
                'variable': 1,
                'operations': [{'upper': 0, 'lower': 1}],
            },
        ],
        'contradiction_index': 0,
        'trace_contradiction_reached': True,
    }


def subdivision_hull_payload():
    """Return two rational cells, their hull and an interior split of cell one."""
    return {
        'cell_boxes': [
            [['-1', '1'], ['0', '2']],
            [['-1/2', '3/2'], ['-1', '1/2']],
        ],
        'selected_cell': 1,
        'split_coordinate': 0,
        'split_cut': '1/2',
        'family_hull': [['-1', '3/2'], ['-1', '2']],
        'lower_half': [['-1/2', '1/2'], ['-1', '1/2']],
        'upper_half': [['1/2', '3/2'], ['-1', '1/2']],
        'union_hull_inclusion_holds': True,
        'split_subset_holds': True,
        'split_boxes_ordered': True,
    }


def formal_ae_residual_payload():
    """Return an exact formal system whose four columns exercise the four tags."""
    return {
        'characteristic_matrix_endpoints': [
            [['1', '1'], ['0', '0'], ['0', '0'], ['0', '0']],
            [['0', '0'], ['0', '2'], ['0', '0'], ['0', '0']],
            [['0', '0'], ['1', '-1'], ['0', '0'], ['0', '0']],
            [['0', '0'], ['0', '0'], ['0', '1'], ['0', '0']],
            [['0', '0'], ['0', '0'], ['0', '0'], ['0', '4']],
        ],
        'rhs_endpoints': [
            ['1', '1'],
            ['0', '6'],
            ['2', '-2'],
            ['0', '0'],
            ['-4', '8'],
        ],
        'formal_solution_endpoints': [
            ['1', '1'],
            ['2', '3'],
            ['0', '0'],
            ['-1', '2'],
        ],
        'product_endpoints': [
            ['1', '1'],
            ['0', '6'],
            ['2', '-2'],
            ['0', '0'],
            ['-4', '8'],
        ],
        'residual_endpoints': [
            ['0', '0'],
            ['0', '0'],
            ['0', '0'],
            ['0', '0'],
            ['0', '0'],
        ],
        'tolerance': '0',
        'formal_solution_is_proper': True,
        'column_tags': ['(i)', '(ii)', '(iii)', '(iv)'],
        'column_maximality_holds': [True, True, True, True],
        'zero_residual_holds': True,
        'row_formal_holds': True,
        'column_tag_soundness_holds': True,
    }


def bridge_case_core_payload(case_kind='binary'):
    """Return one exact recorded case whose observed endpoints enclose exact ones."""
    if case_kind == 'binary':
        return {
            'protocol': ip.BRIDGE_CASE_CORE_PROTOCOL,
            'case_kind': 'binary',
            'arithmetic_kind': 'IR',
            'operation_tag': 'add',
            'left_endpoints': ['1', '2'],
            'right_endpoints': ['3', '4'],
            'observed_endpoints': ['3', '7'],
            'exact_endpoints': ['4', '6'],
            'tolerance': '0',
            'observed_endpoints_ordered': True,
            'exact_endpoints_match_rule': True,
            'enclosure_holds': True,
        }
    return {
        'protocol': ip.BRIDGE_CASE_CORE_PROTOCOL,
        'case_kind': 'elementary_function',
        'arithmetic_kind': '',
        'operation_tag': 'sqrt',
        'argument': '4',
        'observed_endpoints': ['0', '4'],
        'exact_endpoints': ['0', '4'],
        'order': 16,
        'dyadic_exponent': 0,
        'tolerance': '0',
        'observed_endpoints_ordered': True,
        'exact_endpoints_match_rule': True,
        'enclosure_holds': True,
    }


def bridge_case_core_certificate(payload):
    """Attach the bridge-case core contract fields and hash them into a certificate."""
    specification = ip.bridge_case_core_spec_facts()
    inputs = dict(payload)
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'batch_theorem_name': specification['batch_theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return ip.Certificate(
        claim=ip.BRIDGE_CASE_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def bridge_case_batch_core_payload(second_observed=None):
    """Return two exact rational cases bundled as one core batch payload."""
    function_payload = bridge_case_core_payload('elementary_function')
    if second_observed is not None:
        function_payload['observed_endpoints'] = list(second_observed)
        function_payload['enclosure_holds'] = False
    return {
        'protocol': ip.BRIDGE_CASE_CORE_PROTOCOL,
        'cases': [bridge_case_core_payload(), function_payload],
        'case_count': 2,
        'all_cases_hold': second_observed is None,
        'tolerance': '0',
    }


def bridge_case_batch_core_certificate(payload):
    """Attach the bridge-case contract fields to a finite batch payload."""
    specification = ip.bridge_case_core_spec_facts()
    inputs = dict(payload)
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'batch_theorem_name': specification['batch_theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return ip.Certificate(
        claim=ip.BRIDGE_CASE_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def recorded_kernel_bridge_certificate(case_kind='binary', observed=None):
    """Return a recorded-observation fixture without invoking compiled arithmetic."""
    if case_kind == 'binary':
        case = {
            'case_kind': 'binary',
            'arithmetic_kind': 'IR',
            'operation': 'add',
            'left_endpoints': ['1', '2'],
            'right_endpoints': ['3', '4'],
            'observed_endpoints': list(observed or ['3', '7']),
            'exact_endpoints': ['4', '6'],
        }
    else:
        case = {
            'case_kind': 'elementary_function',
            'function': 'sqrt',
            'argument': '4',
            'observed_endpoints': list(observed or ['0', '4']),
            'exact_endpoints': ['0', '4'],
            'order': 16,
            'dyadic_exponent': 0,
        }
    inputs = {
        'build': {'protocol_version': ip.KERNEL_BRIDGE_PROTOCOL_VERSION},
        'cases': [case],
    }
    return ip.ProofCarryingKernelBridgeCertificate(
        claim=ip.KERNEL_BRIDGE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
        all_cases_conform=False,
        conforming_case_count=0,
    )


def recorded_kernel_bridge_batch_certificate(function_observed=None):
    """Return two recorded cases bundled in one source certificate fixture."""
    binary_case = {
        'case_kind': 'binary',
        'arithmetic_kind': 'IR',
        'operation': 'add',
        'left_endpoints': ['1', '2'],
        'right_endpoints': ['3', '4'],
        'observed_endpoints': ['3', '7'],
        'exact_endpoints': ['4', '6'],
    }
    function_case = {
        'case_kind': 'elementary_function',
        'function': 'sqrt',
        'argument': '4',
        'observed_endpoints': list(function_observed or ['0', '4']),
        'exact_endpoints': ['0', '4'],
        'order': 16,
        'dyadic_exponent': 0,
    }
    inputs = {
        'build': {'protocol_version': ip.KERNEL_BRIDGE_PROTOCOL_VERSION},
        'cases': [binary_case, function_case],
    }
    return ip.ProofCarryingKernelBridgeCertificate(
        claim=ip.KERNEL_BRIDGE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
        all_cases_conform=True,
        conforming_case_count=2,
    )


class SolverCoreContractExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        exported = (
            ip.PRECONDITIONING_CORE_CLAIM,
            ip.PRECONDITIONING_ITERATE_CORE_CLAIM,
            ip.KRAWCZYK_ITERATION_CORE_CLAIM,
            ip.KRAWCZYK_NSTEP_CORE_CLAIM,
            ip.AFFINE_NSTEP_CORE_CLAIM,
            ip.OETTLI_CORE_CLAIM,
            ip.OETTLI_BATCH_CORE_CLAIM,
            ip.ORTHANT_ELIMINATION_CORE_CLAIM,
            ip.FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
            ip.ELIMINATION_TRACE_CORE_CLAIM,
            ip.SUBDIVISION_HULL_CORE_CLAIM,
            ip.FORMAL_AE_CORE_CLAIM,
            ip.BRIDGE_CASE_CORE_CLAIM,
            ip.BRIDGE_CASE_CORE_PROTOCOL,
            ip.SOLVER_CONTRACT_CORE_CLAIMS,
            ip.preconditioning_core_spec_facts,
            ip.preconditioning_iterate_core_spec_facts,
            ip.krawczyk_iteration_core_spec_facts,
            ip.krawczyk_nstep_core_spec_facts,
            ip.affine_nstep_core_spec_facts,
            ip.oettli_core_spec_facts,
            ip.oettli_batch_core_spec_facts,
            ip.orthant_elimination_core_spec_facts,
            ip.fourier_motzkin_step_soundness_core_spec_facts,
            ip.elimination_trace_core_spec_facts,
            ip.subdivision_hull_core_spec_facts,
            ip.formal_ae_core_spec_facts,
            ip.bridge_case_core_spec_facts,
            ip.solver_core_contract_facts,
            ip.check_preconditioning_core_proof,
            ip.check_preconditioning_iterate_core_proof,
            ip.check_krawczyk_iteration_core_proof,
            ip.check_krawczyk_nstep_core_proof,
            ip.check_affine_nstep_core_proof,
            ip.check_oettli_core_proof,
            ip.check_oettli_batch_core_proof,
            ip.check_orthant_elimination_core_proof,
            ip.check_fourier_motzkin_step_soundness_core_proof,
            ip.check_elimination_trace_core_proof,
            ip.check_subdivision_hull_core_proof,
            ip.check_formal_ae_core_proof,
            ip.check_bridge_case_core_proof,
            ip.formal_ae_core_inputs_from_formal_ae,
            ip.proof_carrying_formal_ae_core_certificate,
            ip.check_formal_ae_core_bridge,
            ip.oettli_core_inputs_from_membership,
            ip.proof_carrying_oettli_core_from_membership,
            ip.check_oettli_core_from_membership,
            ip.oettli_core_inputs_from_cell_point,
            ip.proof_carrying_oettli_core_from_cell_point,
            ip.check_oettli_core_from_cell_point,
            ip.bridge_case_core_inputs_from_kernel_bridge,
            ip.proof_carrying_bridge_case_core_from_kernel_bridge,
            ip.check_bridge_case_core_from_kernel_bridge,
            ip.bridge_case_core_inputs_from_kernel_bridge_batch,
            ip.proof_carrying_bridge_case_core_batch_from_kernel_bridge,
            ip.check_bridge_case_core_batch_from_kernel_bridge,
        )
        self.assertTrue(all(item is not None for item in exported))

    def test_core_claims_are_distinct_from_external_theorem_contracts(self):
        self.assertEqual(
            ip.SOLVER_CONTRACT_CORE_CLAIMS,
            (
                ip.PRECONDITIONING_CORE_CLAIM,
                ip.PRECONDITIONING_ITERATE_CORE_CLAIM,
                ip.KRAWCZYK_ITERATION_CORE_CLAIM,
                ip.KRAWCZYK_NSTEP_CORE_CLAIM,
                ip.AFFINE_NSTEP_CORE_CLAIM,
                ip.OETTLI_CORE_CLAIM,
                ip.OETTLI_BATCH_CORE_CLAIM,
                ip.ORTHANT_ELIMINATION_CORE_CLAIM,
                ip.FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
                ip.ELIMINATION_TRACE_CORE_CLAIM,
                ip.OETTLI_ORTHANT_CORE_CLAIM,
                ip.SUBDIVISION_HULL_CORE_CLAIM,
                ip.FORMAL_AE_CORE_CLAIM,
            ),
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


class OettliUnitedCoreContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = solver_core_certificate(
            ip.OETTLI_CORE_CLAIM, oettli_united_payload()
        )

    def test_satisfied_residual_bound_yields_core_conclusion(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_violated_residual_bound_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(rhs_radius=['0', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('united residual bound fails', ' '.join(report.errors))

    def test_negative_matrix_radius_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['radius_matrix'].__setitem__(0, ['-1/2', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('matrix radii must be nonnegative', ' '.join(report.errors))

    def test_nonzero_tolerance_is_outside_the_core(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(tolerance='1/10')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('requires zero tolerance', ' '.join(report.errors))

    def test_non_united_kind_is_outside_the_core(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(solution_set_kind='tolerance'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('only the united solution set', ' '.join(report.errors))

    def test_false_residual_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(residual_bound_holds=False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('residual bound flag is not true', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(conclusion='full_oettli_equivalence'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('solver core contract', ' '.join(report.errors))

    def test_changed_inputs_without_hash_update_are_rejected(self):
        certificate = replace(
            self.certificate,
            proof={
                'inputs': dict(
                    self.certificate.proof['inputs'], rhs_radius=['0', '0']
                )
            },
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_full_equivalence_is_not_claimed(self):
        facts = ip.solver_core_contract_facts(ip.OETTLI_CORE_CLAIM)
        self.assertIn('full_oettli_equivalence', facts['excluded_claims'])
        self.assertNotIn('full_oettli_equivalence', facts['checked_facts'])


class OrthantEliminationCoreContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = solver_core_certificate(
            ip.ORTHANT_ELIMINATION_CORE_CLAIM, orthant_elimination_payload()
        )

    def test_zero_row_contradiction_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_nonpositive_upper_pivot_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(upper_coefficients=['0', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('upper pivot coefficient is not positive', ' '.join(report.errors))

    def test_nonnegative_lower_pivot_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(lower_coefficients=['0', '0']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('lower pivot coefficient is not negative', ' '.join(report.errors))

    def test_wrong_derived_row_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(derived_coefficients=['0', '1/2']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('derived coefficients do not match', ' '.join(report.errors))

    def test_wrong_derived_bound_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(derived_bound='1')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('derived bound does not match', ' '.join(report.errors))

    def test_nonzero_derived_row_is_outside_the_core(self):
        def mutate(inputs):
            inputs.update(
                upper_coefficients=['1', '1'],
                derived_coefficients=['0', '1'],
            )

        certificate = recompute_core_certificate(self.certificate, mutate)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('derived row is not zero', ' '.join(report.errors))

    def test_nonnegative_derived_bound_is_outside_the_core(self):
        def mutate(inputs):
            inputs.update(upper_bound='1', derived_bound='1')

        certificate = recompute_core_certificate(self.certificate, mutate)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('derived bound is not negative', ' '.join(report.errors))

    def test_false_contradiction_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(contradiction_reached=False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('contradiction flag is not true', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(
                conclusion='complete_orthant_enumeration'
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('solver core contract', ' '.join(report.errors))

    def test_complete_enumeration_is_not_claimed(self):
        facts = ip.solver_core_contract_facts(ip.ORTHANT_ELIMINATION_CORE_CLAIM)
        self.assertIn('complete_orthant_enumeration', facts['excluded_claims'])
        self.assertNotIn('complete_orthant_enumeration', facts['checked_facts'])


class EliminationTraceCoreContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = solver_core_certificate(
            ip.ELIMINATION_TRACE_CORE_CLAIM, elimination_trace_payload()
        )

    def test_valid_two_step_contradiction_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_carry_with_nonzero_pivot_coefficient_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['elimination_trace'][0]['operations'][1].update(
                carry=0
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('carried constraint does not eliminate', ' '.join(report.errors))

    def test_wrong_combine_sign_order_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['elimination_trace'][1]['operations'][0].update(
                upper=1, lower=0
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('wrong signs', ' '.join(report.errors))

    def test_out_of_range_step_index_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['elimination_trace'][0]['operations'][0].update(
                lower=9
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('constraint index is invalid', ' '.join(report.errors))

    def test_out_of_range_contradiction_index_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(contradiction_index=5)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('contradiction index is out of range', ' '.join(report.errors))

    def test_selected_non_contradiction_row_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(elimination_trace=[]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('not a zero-row contradiction', ' '.join(report.errors))

    def test_false_trace_contradiction_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(trace_contradiction_reached=False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('trace contradiction flag is not true', ' '.join(report.errors))

    def test_malformed_initial_constraints_are_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(initial_constraints=[])
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('initial constraints must be nonempty', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(
                conclusion='complete_orthant_enumeration'
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('solver core contract', ' '.join(report.errors))

    def test_changed_inputs_without_hash_update_are_rejected(self):
        certificate = replace(
            self.certificate,
            proof={
                'inputs': dict(
                    self.certificate.proof['inputs'], contradiction_index=5
                )
            },
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_complete_enumeration_is_not_claimed(self):
        facts = ip.solver_core_contract_facts(ip.ELIMINATION_TRACE_CORE_CLAIM)
        self.assertIn('complete_orthant_enumeration', facts['excluded_claims'])
        self.assertNotIn('complete_orthant_enumeration', facts['checked_facts'])


class SubdivisionHullCoreContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = solver_core_certificate(
            ip.SUBDIVISION_HULL_CORE_CLAIM, subdivision_hull_payload()
        )

    def test_exact_hull_and_interior_split_are_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_wrong_hull_endpoint_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['family_hull'][0].__setitem__(1, '1'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'declared family hull does not match', ' '.join(report.errors)
        )

    def test_unordered_cell_box_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['cell_boxes'][0].__setitem__(0, ['1', '-1']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('cell boxes must be ordered', ' '.join(report.errors))

    def test_inconsistent_cell_dimensions_are_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['cell_boxes'].__setitem__(1, [['-1/2', '3/2']]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('cell boxes have inconsistent dimensions', ' '.join(report.errors))

    def test_out_of_range_selected_cell_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(selected_cell=5)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('selected cell index is out of range', ' '.join(report.errors))

    def test_out_of_range_split_coordinate_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(split_coordinate=2)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('split coordinate is out of range', ' '.join(report.errors))

    def test_cut_outside_the_parent_box_is_rejected(self):
        def mutate(inputs):
            inputs.update(
                split_cut='-1',
                lower_half=[['-1/2', '-1'], ['-1', '1/2']],
                upper_half=[['-1', '3/2'], ['-1', '1/2']],
            )

        certificate = recompute_core_certificate(self.certificate, mutate)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('split cut is outside the parent box', ' '.join(report.errors))

    def test_false_union_hull_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(union_hull_inclusion_holds=False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('union hull inclusion flag does not match', ' '.join(report.errors))

    def test_false_split_subset_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(split_subset_holds=False)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('split subset flag does not match', ' '.join(report.errors))

    def test_false_split_order_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(split_boxes_ordered=False)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('split box order flag does not match', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(
                conclusion='full_subdivision_hull_guarantee'
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('solver core contract', ' '.join(report.errors))

    def test_changed_inputs_without_hash_update_are_rejected(self):
        certificate = replace(
            self.certificate,
            proof={
                'inputs': dict(
                    self.certificate.proof['inputs'],
                    family_hull=[['-1', '1'], ['-1', '2']],
                )
            },
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_full_hull_guarantee_is_not_claimed(self):
        facts = ip.solver_core_contract_facts(ip.SUBDIVISION_HULL_CORE_CLAIM)
        for non_claim in (
            'full_subdivision_hull_guarantee',
            'solution_set_soundness_of_cells',
            'pss_pps_width_optimality',
            'convergence_rate',
        ):
            self.assertIn(non_claim, facts['excluded_claims'])
            self.assertNotIn(non_claim, facts['checked_facts'])


class FormalAECoreContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = solver_core_certificate(
            ip.FORMAL_AE_CORE_CLAIM, formal_ae_residual_payload()
        )

    def test_exact_residual_and_all_four_tags_are_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_wrong_product_endpoint_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['product_endpoints'][1].__setitem__(1, '7'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'product endpoints do not match', ' '.join(report.errors)
        )

    def test_wrong_residual_endpoint_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['residual_endpoints'][0].__setitem__(0, '1/2'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'residual endpoints do not match', ' '.join(report.errors)
        )

    def test_nonzero_tolerance_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(tolerance='1/2')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('requires zero tolerance', ' '.join(report.errors))

    def test_improper_formal_solution_is_rejected(self):
        def mutate(inputs):
            inputs['formal_solution_endpoints'][0] = ['2', '1']
            inputs['formal_solution_is_proper'] = False

        certificate = recompute_core_certificate(self.certificate, mutate)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('formal solution is not proper', ' '.join(report.errors))

    def test_wrong_column_tag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs['column_tags'].__setitem__(0, '(ii)')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('column tags do not match', ' '.join(report.errors))

    def test_false_column_maximality_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs['column_maximality_holds'].__setitem__(0, False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn(
            'column maximality flags do not match', ' '.join(report.errors)
        )

    def test_false_zero_residual_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(zero_residual_holds=False)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('zero residual flag does not match', ' '.join(report.errors))

    def test_false_row_formal_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate, lambda inputs: inputs.update(row_formal_holds=False)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('row formal flag does not match', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = recompute_core_certificate(
            self.certificate,
            lambda inputs: inputs.update(
                conclusion='formal_ae_solution_set_inclusion'
            ),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('solver core contract', ' '.join(report.errors))

    def test_changed_inputs_without_hash_update_are_rejected(self):
        certificate = replace(
            self.certificate,
            proof={
                'inputs': dict(
                    self.certificate.proof['inputs'],
                    rhs_endpoints=[['2', '2'], ['0', '6'], ['2', '-2'], ['0', '0'], ['-4', '8']],
                )
            },
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_solution_set_guarantees_are_not_claimed(self):
        facts = ip.solver_core_contract_facts(ip.FORMAL_AE_CORE_CLAIM)
        for non_claim in (
            'ae_solution_set_inclusion',
            'maximal_inner_estimate_of_solution_set',
            'shary_theorem_11_2_2',
            'shary_theorem_11_4_2',
            'coefficient_and_rhs_quantifier_semantics',
        ):
            self.assertIn(non_claim, facts['excluded_claims'])
            self.assertNotIn(non_claim, facts['checked_facts'])


def _interval_from_pair(pair):
    """Build a Kaucher interval from exact rational endpoint text."""
    lower, upper = (Fraction(item) for item in pair)
    return ip.Interval(float(lower), float(upper), sortQ=False)


def _matrix_from_pairs(rows):
    """Build a Kaucher matrix from rows of exact rational endpoint pairs."""
    return ip.asinterval(np.array(
        [[_interval_from_pair(pair) for pair in row] for row in rows],
        dtype=object,
    ))


def _vector_from_pairs(pairs):
    """Build a Kaucher vector from exact rational endpoint pairs."""
    return ip.asinterval(np.array(
        [_interval_from_pair(pair) for pair in pairs], dtype=object
    ))


def four_tag_formal_ae_base():
    """Return a maximality proof whose characteristic columns realize all tags."""
    characteristic = [
        [('1', '1'), ('0', '0'), ('0', '0'), ('0', '0')],
        [('0', '0'), ('0', '2'), ('0', '0'), ('0', '0')],
        [('0', '0'), ('1', '-1'), ('0', '0'), ('0', '0')],
        [('0', '0'), ('0', '0'), ('0', '1'), ('0', '0')],
        [('0', '0'), ('0', '0'), ('0', '0'), ('0', '4')],
    ]
    characteristic_rhs = [
        ('1', '1'), ('0', '6'), ('2', '-2'), ('0', '0'), ('-4', '8')
    ]
    solution = [('1', '1'), ('2', '3'), ('0', '0'), ('-1', '2')]
    dual = lambda pair: (pair[1], pair[0])
    distribution = ip.ae_distribution_from_matrix_quantifiers(
        tuple(tuple('exists' for _ in row) for row in characteristic),
        tuple('forall' for _ in characteristic_rhs),
    )
    base = ip.proof_carrying_formal_ae_maximality_certificate(
        _matrix_from_pairs([[dual(pair) for pair in row] for row in characteristic]),
        _vector_from_pairs([dual(pair) for pair in characteristic_rhs]),
        [list(pair) for pair in solution],
        distribution=distribution,
    )
    self_check = base.check()
    if not self_check.is_valid or not self_check.claim_holds:
        raise AssertionError('the bridge fixture must be a certified maximality proof')
    return base


def scalar_formal_ae_base(solution=('1/3', '1')):
    """Return a scalar maximality proof with an optionally wrong solution."""
    matrix = ip.asinterval(np.array([[ip.Interval(2, 3)]], dtype=object))
    rhs = ip.asinterval(np.array([ip.Interval(1, 2)], dtype=object))
    return ip.proof_carrying_formal_ae_maximality_certificate(
        matrix, rhs, [list(solution)]
    )


def untagged_formal_ae_base():
    """Return an exact inner proof whose sole characteristic column has no tag."""
    distribution = ip.ae_distribution_from_matrix_quantifiers(
        (('exists',),), ('forall',)
    )
    return ip.proof_carrying_formal_ae_inner_certificate(
        _matrix_from_pairs([[('-1', '1')]]),
        _vector_from_pairs([('0', '0')]),
        [['0', '0']],
        distribution=distribution,
    )


class FormalAECoreBridgeContracts(unittest.TestCase):
    def setUp(self):
        self.base = four_tag_formal_ae_base()

    def test_four_tags_bridge_to_a_holding_core_certificate(self):
        core = ip.proof_carrying_formal_ae_core_certificate(self.base)
        self.assertEqual(core.claim, ip.FORMAL_AE_CORE_CLAIM)
        report = ip.check_certificate_by_trusted_base(core)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())
        inputs = core.proof['inputs']
        self.assertEqual(inputs['column_tags'], ['(i)', '(ii)', '(iii)', '(iv)'])
        self.assertEqual(inputs['column_maximality_holds'], [True, True, True, True])
        self.assertTrue(inputs['zero_residual_holds'])
        self.assertTrue(inputs['row_formal_holds'])
        self.assertTrue(inputs['column_tag_soundness_holds'])

    def test_bridge_checker_matches_the_trusted_base_decision(self):
        report = ip.check_formal_ae_core_bridge(self.base)
        core = ip.proof_carrying_formal_ae_core_certificate(self.base)
        self.assertEqual(report, ip.check_certificate_by_trusted_base(core))
        self.assertTrue(report)

    def test_declared_source_flags_are_not_trusted(self):
        forged = replace(
            self.base,
            is_maximal=False,
            column_conditions=(None, None, None, None),
        )
        self.assertEqual(
            ip.formal_ae_core_inputs_from_formal_ae(forged),
            ip.formal_ae_core_inputs_from_formal_ae(self.base),
        )
        self.assertTrue(ip.check_formal_ae_core_bridge(forged).claim_holds)
        self.assertFalse(forged.is_certified)

    def test_nonzero_residual_gives_a_non_holding_core_claim(self):
        base = scalar_formal_ae_base(('1/3', '2/3'))
        report = ip.check_formal_ae_core_bridge(base)
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        inputs = ip.formal_ae_core_inputs_from_formal_ae(base)
        self.assertFalse(inputs['zero_residual_holds'])
        self.assertFalse(inputs['row_formal_holds'])

    def test_untagged_inner_proof_does_not_hold_as_core_claim(self):
        base = untagged_formal_ae_base()
        self.assertTrue(base.check().claim_holds)
        report = ip.check_formal_ae_core_bridge(base)
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertEqual(
            ip.formal_ae_core_inputs_from_formal_ae(base)['column_tags'], [None]
        )

    def test_bridge_rejects_a_non_formal_ae_certificate(self):
        core = ip.proof_carrying_formal_ae_core_certificate(self.base)
        with self.assertRaisesRegex(ValueError, 'not a formal AE proof'):
            ip.formal_ae_core_inputs_from_formal_ae(core)

    def test_bridge_rejects_a_stale_source_hash(self):
        proof = copy.deepcopy(self.base.proof)
        proof['inputs']['formal_solution_endpoints'][0] = ['2', '2']
        stale = replace(self.base, proof=proof)
        with self.assertRaisesRegex(ValueError, 'inputs hash'):
            ip.formal_ae_core_inputs_from_formal_ae(stale)

    def test_bridge_rejects_malformed_source_inputs(self):
        proof = copy.deepcopy(self.base.proof)
        proof['inputs']['a_quantifier_matrix'][0][0] = 'maybe'
        malformed = replace(
            self.base,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        with self.assertRaisesRegex(ValueError, 'quantifier data'):
            ip.formal_ae_core_inputs_from_formal_ae(malformed)

    def test_bridge_does_not_promote_theorem_guarantees(self):
        inputs = ip.formal_ae_core_inputs_from_formal_ae(self.base)
        self.assertEqual(inputs['theorem_name'], 'formal_ae_inner_maximality_core')
        self.assertEqual(
            inputs['conclusion'],
            'zero_residual_formal_equation_and_algebraic_column_tags',
        )
        for excluded in (
            'ae_solution_set_inclusion',
            'maximal_inner_estimate_of_solution_set',
            'coefficient_and_rhs_quantifier_semantics',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, inputs['excluded_claims'])
        self.assertNotIn(ip.FORMAL_AE_MAXIMALITY_CLAIM, str(inputs))


def scalar_united_system():
    """Return the scalar interval system shared by the Oettli bridge fixtures."""
    matrix = ip.asinterval(np.array([[ip.Interval(2, 3)]], dtype=object))
    rhs = ip.asinterval(np.array([ip.Interval(1, 2)], dtype=object))
    return matrix, rhs


def united_membership_base(point=(0.5,)):
    """Return an Oettli membership proof for a scalar united-solution point."""
    matrix, rhs = scalar_united_system()
    return ip.oettli_membership_certificate(matrix, rhs, list(point))


def united_cell_base(sign_pattern=(1,)):
    """Return an orthant cell proof for a scalar united-solution system."""
    matrix, rhs = scalar_united_system()
    return ip.rohn_cell_certificate(matrix, rhs, sign_pattern)


class OettliCoreBridgeContracts(unittest.TestCase):
    def setUp(self):
        self.membership = united_membership_base()
        self.cell = united_cell_base()

    def test_membership_bridge_recomputes_exact_rational_core_payload(self):
        core = ip.proof_carrying_oettli_core_from_membership(self.membership)
        self.assertEqual(core.claim, ip.OETTLI_CORE_CLAIM)
        report = ip.check_certificate_by_trusted_base(core)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        inputs = core.proof['inputs']
        self.assertEqual(inputs['center_matrix'], [['5/2']])
        self.assertEqual(inputs['radius_matrix'], [['1/2']])
        self.assertEqual(inputs['rhs_center'], ['3/2'])
        self.assertEqual(inputs['rhs_radius'], ['1/2'])
        self.assertEqual(inputs['point'], ['1/2'])
        self.assertEqual(inputs['solution_set_kind'], 'united')
        self.assertEqual(inputs['tolerance'], '0')
        self.assertTrue(inputs['residual_bound_holds'])

    def test_membership_bridge_checker_matches_the_trusted_base_decision(self):
        report = ip.check_oettli_core_from_membership(self.membership)
        core = ip.proof_carrying_oettli_core_from_membership(self.membership)
        self.assertEqual(report, ip.check_certificate_by_trusted_base(core))
        self.assertTrue(report)

    def test_membership_bridge_ignores_declared_member_flag(self):
        forged = replace(
            self.membership,
            is_member=False,
            left_side=np.array([-1.0]),
            right_side=np.array([0.0]),
        )
        self.assertEqual(
            ip.oettli_core_inputs_from_membership(forged),
            ip.oettli_core_inputs_from_membership(self.membership),
        )
        self.assertTrue(ip.check_oettli_core_from_membership(forged).claim_holds)
        self.assertFalse(forged.is_member)

    def test_outside_point_gives_a_non_holding_core_claim(self):
        base = united_membership_base((2.0,))
        core = ip.proof_carrying_oettli_core_from_membership(base)
        envelope = ip.check_certificate(core, ip.OETTLI_CORE_CLAIM)
        self.assertTrue(envelope.is_valid, envelope.errors)
        report = ip.check_oettli_core_from_membership(base)
        self.assertFalse(report.is_valid)
        self.assertFalse(report.claim_holds)
        self.assertIn('united residual bound fails at row 0', report.errors)
        self.assertFalse(
            ip.oettli_core_inputs_from_membership(base)['residual_bound_holds']
        )

    def test_membership_bridge_rejects_a_non_united_source(self):
        matrix, rhs = scalar_united_system()
        controlled = ip.oettli_membership_certificate(
            matrix, rhs, [0.5], ip.CONTROLLED_SOLUTION_SET
        )
        with self.assertRaisesRegex(ValueError, 'requires the united solution set'):
            ip.oettli_core_inputs_from_membership(controlled)

    def test_cell_point_bridge_to_a_holding_core_certificate(self):
        core = ip.proof_carrying_oettli_core_from_cell_point(self.cell)
        report = ip.check_certificate_by_trusted_base(core)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        inputs = core.proof['inputs']
        self.assertEqual(inputs['solution_set_kind'], 'united')
        self.assertEqual(inputs['tolerance'], '0')
        self.assertTrue(inputs['residual_bound_holds'])
        self.assertEqual(
            report, ip.check_oettli_core_from_cell_point(self.cell)
        )

    def test_cell_point_bridge_ignores_declared_cell_flags(self):
        forged = replace(
            self.cell,
            is_feasible=False,
            is_decided=False,
            enclosure=[[0.0, 0.0]],
        )
        self.assertEqual(
            ip.oettli_core_inputs_from_cell_point(forged),
            ip.oettli_core_inputs_from_cell_point(self.cell),
        )
        self.assertTrue(ip.check_oettli_core_from_cell_point(forged).claim_holds)
        self.assertFalse(forged.is_feasible)

    def test_cell_point_bridge_rejects_infeasible_and_unknown_witnesses(self):
        infeasible = united_cell_base((-1,))
        with self.assertRaisesRegex(ValueError, 'not a rational point'):
            ip.oettli_core_inputs_from_cell_point(infeasible)
        unknown = copy.deepcopy(self.cell)
        unknown.proof['witness'] = {'kind': 'unknown'}
        with self.assertRaisesRegex(ValueError, 'not a rational point'):
            ip.oettli_core_inputs_from_cell_point(unknown)

    def test_bridges_reject_wrong_claims_stale_hash_and_malformed_inputs(self):
        with self.assertRaisesRegex(ValueError, 'not a united Oettli membership proof'):
            ip.oettli_core_inputs_from_membership(self.cell)
        with self.assertRaisesRegex(ValueError, 'not an orthant cell proof'):
            ip.oettli_core_inputs_from_cell_point(self.membership)

        stale_proof = copy.deepcopy(self.membership.proof)
        stale_proof['inputs']['point'][0] = 9.0
        stale = replace(self.membership, proof=stale_proof)
        with self.assertRaisesRegex(ValueError, 'inputs hash'):
            ip.oettli_core_inputs_from_membership(stale)

        malformed_proof = copy.deepcopy(self.membership.proof)
        malformed_proof['inputs']['center_matrix'][0][0] = 'maybe'
        malformed = replace(
            self.membership,
            proof=malformed_proof,
            inputs_hash=ip.canonical_digest(malformed_proof['inputs']),
        )
        with self.assertRaisesRegex(ValueError, 'finite rational'):
            ip.oettli_core_inputs_from_membership(malformed)

    def test_bridges_do_not_promote_theorem_guarantees(self):
        inputs = ip.oettli_core_inputs_from_membership(self.membership)
        self.assertEqual(inputs['theorem_name'], 'oettli_united_residual_necessary')
        self.assertEqual(
            inputs['conclusion'],
            'united_residual_inequality_holds_for_every_row',
        )
        for excluded in (
            'full_oettli_equivalence',
            'perturbed_system_witness_constructed',
            'lp_solver_verification',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, inputs['excluded_claims'])
        self.assertNotIn(ip.OETTLI_THEOREM_CLAIM, str(inputs))


class BridgeCaseCoreContracts(unittest.TestCase):
    def setUp(self):
        self.binary = bridge_case_core_certificate(bridge_case_core_payload())
        self.function = bridge_case_core_certificate(
            bridge_case_core_payload('elementary_function')
        )

    def test_recorded_binary_case_enclosure_is_recomputed(self):
        report = ip.check_certificate_by_trusted_base(self.binary)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_recorded_function_case_enclosure_is_recomputed(self):
        report = ip.check_certificate_by_trusted_base(self.function)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_false_enclosure_flag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.binary, lambda inputs: inputs.update(enclosure_holds=False)
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('enclosure flag does not match', ' '.join(report.errors))

    def test_wrong_operation_tag_is_rejected(self):
        certificate = recompute_core_certificate(
            self.binary, lambda inputs: inputs.update(operation_tag='div')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn(
            'exact endpoint match flag does not match', ' '.join(report.errors)
        )

    def test_unknown_case_kind_is_rejected(self):
        certificate = recompute_core_certificate(
            self.binary, lambda inputs: inputs.update(case_kind='compiled')
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('unknown bridge case kind', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = recompute_core_certificate(
            self.binary,
            lambda inputs: inputs.update(excluded_claims=['verified_compiled_kernel']),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('core contract', ' '.join(report.errors))

    def test_spec_declares_no_external_hypotheses(self):
        spec = ip.bridge_case_core_spec_facts()
        self.assertEqual(spec['external_hypotheses'], ())
        self.assertIn('bridge_case_rational_enclosure_core', spec['theorem_name'])
        self.assertEqual(
            spec['batch_theorem_name'],
            'bridge_case_rational_enclosure_batch_core',
        )
        for excluded in (
            'IEEE_754_rounding',
            'Cython_extension_conformance',
            'compiled_binary64_conformance',
            'observed_endpoints_produced_by_the_declared_binary',
        ):
            self.assertIn(excluded, spec['excluded_claims'])

    def test_valid_batch_of_two_cases_is_accepted(self):
        certificate = bridge_case_batch_core_certificate(
            bridge_case_batch_core_payload()
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_batch_with_one_outside_observation_does_not_hold(self):
        payload = bridge_case_batch_core_payload(second_observed=['0', '3'])
        certificate = bridge_case_batch_core_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_batch_all_cases_flag_mismatch_is_rejected(self):
        certificate = recompute_core_certificate(
            bridge_case_batch_core_certificate(bridge_case_batch_core_payload()),
            lambda inputs: inputs.update(all_cases_hold=False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('all-cases flag does not match', ' '.join(report.errors))

    def test_batch_case_count_mismatch_is_rejected(self):
        certificate = recompute_core_certificate(
            bridge_case_batch_core_certificate(bridge_case_batch_core_payload()),
            lambda inputs: inputs.update(case_count=3),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('case count does not match', ' '.join(report.errors))

    def test_empty_batch_is_rejected(self):
        payload = bridge_case_batch_core_payload()
        payload['cases'] = []
        payload['case_count'] = 0
        certificate = bridge_case_batch_core_certificate(payload)
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('nonempty list', ' '.join(report.errors))

    def test_batch_facts_are_declared(self):
        spec = ip.bridge_case_core_spec_facts()
        self.assertEqual(
            spec['batch_theorem_name'],
            'bridge_case_rational_enclosure_batch_core',
        )
        self.assertIn('bridge_case_batch_recomputed', spec['checked_facts'])
        self.assertIn('all_cases_hold_flag_recomputed', spec['checked_facts'])


class BridgeCaseCoreBridgeContracts(unittest.TestCase):
    def setUp(self):
        self.binary_source = recorded_kernel_bridge_certificate()
        self.function_source = recorded_kernel_bridge_certificate('elementary_function')

    def test_binary_case_bridge_recomputes_rational_core_payload(self):
        inputs = ip.bridge_case_core_inputs_from_kernel_bridge(self.binary_source)
        core = ip.proof_carrying_bridge_case_core_from_kernel_bridge(
            self.binary_source
        )
        self.assertEqual(core.claim, ip.BRIDGE_CASE_CORE_CLAIM)
        self.assertEqual(inputs['protocol'], ip.BRIDGE_CASE_CORE_PROTOCOL)
        self.assertEqual(inputs['operation_tag'], 'add')
        self.assertEqual(inputs['left_endpoints'], ['1', '2'])
        self.assertEqual(inputs['right_endpoints'], ['3', '4'])
        self.assertEqual(inputs['observed_endpoints'], ['3', '7'])
        self.assertEqual(inputs['exact_endpoints'], ['4', '6'])
        self.assertTrue(inputs['observed_endpoints_ordered'])
        self.assertTrue(inputs['exact_endpoints_match_rule'])
        self.assertTrue(inputs['enclosure_holds'])
        report = ip.check_certificate_by_trusted_base(core)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(
            report,
            ip.check_bridge_case_core_from_kernel_bridge(self.binary_source),
        )

    def test_function_case_bridge_recomputes_rational_core_payload(self):
        inputs = ip.bridge_case_core_inputs_from_kernel_bridge(
            self.function_source
        )
        self.assertEqual(inputs['operation_tag'], 'sqrt')
        self.assertEqual(inputs['arithmetic_kind'], '')
        self.assertEqual(inputs['argument'], '4')
        self.assertEqual(inputs['order'], 16)
        self.assertEqual(inputs['dyadic_exponent'], 0)
        self.assertTrue(ip.check_bridge_case_core_from_kernel_bridge(
            self.function_source
        ).claim_holds)

    def test_source_declared_flags_are_ignored(self):
        forged = replace(
            self.binary_source,
            all_cases_conform=True,
            conforming_case_count=1,
        )
        self.assertEqual(
            ip.bridge_case_core_inputs_from_kernel_bridge(forged),
            ip.bridge_case_core_inputs_from_kernel_bridge(self.binary_source),
        )
        self.assertTrue(
            ip.check_bridge_case_core_from_kernel_bridge(forged).claim_holds
        )
        self.assertTrue(forged.all_cases_conform)

    def test_outside_observation_does_not_hold_as_core_claim(self):
        source = recorded_kernel_bridge_certificate(observed=['3', '5'])
        inputs = ip.bridge_case_core_inputs_from_kernel_bridge(source)
        self.assertFalse(inputs['enclosure_holds'])
        report = ip.check_bridge_case_core_from_kernel_bridge(source)
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)

    def test_function_bridge_recomputes_enclosure_not_source_conforms(self):
        source = recorded_kernel_bridge_certificate(
            'elementary_function', observed=['0', '3']
        )
        source_case = source.proof['inputs']['cases'][0]
        self.assertTrue(ip.kernel_bridge_case_facts(source_case)['conforms'])
        inputs = ip.bridge_case_core_inputs_from_kernel_bridge(source)
        self.assertFalse(inputs['enclosure_holds'])
        report = ip.check_bridge_case_core_from_kernel_bridge(source)
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)

    def test_bridge_rejects_wrong_claim_stale_hash_and_bad_protocol(self):
        with self.assertRaisesRegex(ValueError, 'not a kernel bridge proof'):
            ip.bridge_case_core_inputs_from_kernel_bridge(
                bridge_case_core_certificate(bridge_case_core_payload())
            )
        stale_proof = copy.deepcopy(self.binary_source.proof)
        stale_proof['inputs']['cases'][0]['observed_endpoints'] = ['2', '8']
        stale = replace(self.binary_source, proof=stale_proof)
        with self.assertRaisesRegex(ValueError, 'inputs hash'):
            ip.bridge_case_core_inputs_from_kernel_bridge(stale)

        bad_protocol = copy.deepcopy(self.binary_source.proof)
        bad_protocol['inputs']['build']['protocol_version'] = '0.0.0'
        protected = replace(
            self.binary_source,
            proof=bad_protocol,
            inputs_hash=ip.canonical_digest(bad_protocol['inputs']),
        )
        with self.assertRaisesRegex(ValueError, 'protocol version'):
            ip.bridge_case_core_inputs_from_kernel_bridge(protected)

    def test_bridge_rejects_invalid_case_index_and_malformed_case(self):
        with self.assertRaisesRegex(ValueError, 'out of range'):
            ip.bridge_case_core_inputs_from_kernel_bridge(
                self.binary_source, case_index=1
            )
        malformed_proof = copy.deepcopy(self.binary_source.proof)
        malformed_proof['inputs']['cases'][0]['left_endpoints'] = 'not-a-pair'
        malformed = replace(
            self.binary_source,
            proof=malformed_proof,
            inputs_hash=ip.canonical_digest(malformed_proof['inputs']),
        )
        with self.assertRaisesRegex(ValueError, 'left endpoints have the wrong shape'):
            ip.bridge_case_core_inputs_from_kernel_bridge(malformed)

    def test_bridge_does_not_promote_compiled_kernel_claims(self):
        inputs = ip.bridge_case_core_inputs_from_kernel_bridge(self.binary_source)
        self.assertEqual(inputs['theorem_name'], 'bridge_case_rational_enclosure_core')
        self.assertEqual(
            inputs['batch_theorem_name'],
            'bridge_case_rational_enclosure_batch_core',
        )
        self.assertEqual(
            inputs['conclusion'],
            'recorded_rational_case_endpoints_enclose_the_recomputed_exact_endpoints',
        )
        self.assertNotIn(ip.KERNEL_BRIDGE_CLAIM, str(inputs))
        self.assertNotIn('verified', ip.BRIDGE_CASE_CORE_CLAIM)
        self.assertNotIn('verified', inputs['theorem_name'])
        self.assertNotIn('verified', inputs['batch_theorem_name'])
        for excluded in (
            'compiled_binary64_conformance',
            'Cython_extension_conformance',
            'compiler_flags_conformance',
            'observed_endpoints_produced_by_the_declared_binary',
        ):
            self.assertIn(excluded, inputs['excluded_claims'])

    def test_batch_bridge_recomputes_all_recorded_cases(self):
        source = recorded_kernel_bridge_batch_certificate()
        inputs = ip.bridge_case_core_inputs_from_kernel_bridge_batch(source)
        core = ip.proof_carrying_bridge_case_core_batch_from_kernel_bridge(source)
        self.assertEqual(core.claim, ip.BRIDGE_CASE_CORE_CLAIM)
        self.assertEqual(inputs['case_count'], 2)
        self.assertEqual(
            [case['operation_tag'] for case in inputs['cases']],
            ['add', 'sqrt'],
        )
        self.assertTrue(inputs['all_cases_hold'])
        report = ip.check_certificate_by_trusted_base(core)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(
            report,
            ip.check_bridge_case_core_batch_from_kernel_bridge(source),
        )

    def test_batch_bridge_ignores_source_conformance_flags(self):
        source = recorded_kernel_bridge_batch_certificate()
        forged = replace(
            source,
            all_cases_conform=False,
            conforming_case_count=0,
        )
        self.assertEqual(
            ip.bridge_case_core_inputs_from_kernel_bridge_batch(forged),
            ip.bridge_case_core_inputs_from_kernel_bridge_batch(source),
        )
        self.assertTrue(
            ip.check_bridge_case_core_batch_from_kernel_bridge(forged).claim_holds
        )

    def test_batch_bridge_keeps_outside_observation_non_holding(self):
        source = recorded_kernel_bridge_batch_certificate(
            function_observed=['0', '3']
        )
        inputs = ip.bridge_case_core_inputs_from_kernel_bridge_batch(source)
        self.assertFalse(inputs['all_cases_hold'])
        report = ip.check_bridge_case_core_batch_from_kernel_bridge(source)
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)

    def test_batch_bridge_rejects_wrong_claim_and_stale_hash(self):
        with self.assertRaisesRegex(ValueError, 'not a kernel bridge proof'):
            ip.bridge_case_core_inputs_from_kernel_bridge_batch(
                bridge_case_batch_core_certificate(
                    bridge_case_batch_core_payload()
                )
            )
        stale_proof = copy.deepcopy(
            recorded_kernel_bridge_batch_certificate().proof
        )
        stale_proof['inputs']['cases'][0]['observed_endpoints'] = ['2', '8']
        stale = replace(
            recorded_kernel_bridge_batch_certificate(), proof=stale_proof
        )
        with self.assertRaisesRegex(ValueError, 'inputs hash'):
            ip.bridge_case_core_inputs_from_kernel_bridge_batch(stale)


if __name__ == '__main__':
    unittest.main()
