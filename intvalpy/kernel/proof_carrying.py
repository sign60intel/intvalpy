"""Small independent checker for proof-carrying certificates.

The checker deliberately imports only the Python standard library. Solvers and
business-logic modules produce proof terms; they never decide whether a
certificate is accepted. Every fact that ``PreconditioningCertificate`` claims
is recomputed here from the proof term. Public proof-carrying certificates reach
these checkers only through the module-level trusted-base registry, so changing
a solver-side ``is_certified`` field cannot influence acceptance.

The preconditioning proof records a positive-vector bound for the nonnegative
matrix ``C = |I - Λ·mid A| + |Λ|·rad A`` (condition (7.38) of §7.5) together
with the data needed to re-enumerate vertex solutions. For ``v > 0`` and
``C v <= r v`` the bound ``ρ(C) <= r`` is an external analytic fact; the
rational inequality itself is checked here. Inclusion flags require enabled
vertex-witness checks and never follow from the spectral bound alone.
"""

from dataclasses import dataclass
from fractions import Fraction
from functools import wraps
import math
from hashlib import sha256
from itertools import product
import json
from math import ceil, factorial, floor, isfinite
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Sequence, Tuple


__all__ = [
    'CERTIFICATE_CHECKER_VERSION',
    'PRECONDITIONING_CLAIM',
    'EXISTENCE_UNIQUENESS_CLAIM',
    'PRECONDITIONING_THEOREM_CLAIM',
    'EXISTENCE_THEOREM_CLAIM',
    'OETTLI_THEOREM_CLAIM',
    'ORTHANT_CELL_THEOREM_CLAIM',
    'CELL_ENUMERATION_THEOREM_CLAIM',
    'SUBDIVISION_BOUNDS_THEOREM_CLAIM',
    'ROHN_THEOREM_CLAIM',
    'JANSSON_THEOREM_CLAIM',
    'SUBDIVISION_THEOREM_CLAIM',
    'FORMAL_AE_INNER_THEOREM_CLAIM',
    'FORMAL_AE_MAXIMALITY_THEOREM_CLAIM',
    'SOLVER_THEOREM_CLAIMS',
    'PRECONDITIONING_CORE_CLAIM',
    'PRECONDITIONING_ITERATE_CORE_CLAIM',
    'KRAWCZYK_ITERATION_CORE_CLAIM',
    'KRAWCZYK_NSTEP_CORE_CLAIM',
    'AFFINE_NSTEP_CORE_CLAIM',
    'OETTLI_CORE_CLAIM',
    'OETTLI_BATCH_CORE_CLAIM',
    'ORTHANT_ELIMINATION_CORE_CLAIM',
    'FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM',
    'ELIMINATION_TRACE_CORE_CLAIM',
    'SUBDIVISION_HULL_CORE_CLAIM',
    'FORMAL_AE_CORE_CLAIM',
    'SOLVER_CONTRACT_CORE_CLAIMS',
    'preconditioning_core_spec_facts',
    'preconditioning_iterate_core_spec_facts',
    'krawczyk_iteration_core_spec_facts',
    'krawczyk_nstep_core_spec_facts',
    'affine_nstep_core_spec_facts',
    'oettli_core_spec_facts',
    'oettli_batch_core_spec_facts',
    'orthant_elimination_core_spec_facts',
    'fourier_motzkin_step_soundness_core_spec_facts',
    'elimination_trace_core_spec_facts',
    'subdivision_hull_core_spec_facts',
    'formal_ae_core_spec_facts',
    'solver_core_contract_facts',
    'check_preconditioning_core_proof',
    'check_preconditioning_iterate_core_proof',
    'check_krawczyk_iteration_core_proof',
    'check_krawczyk_nstep_core_proof',
    'check_affine_nstep_core_proof',
    'check_oettli_core_proof',
    'check_oettli_batch_core_proof',
    'check_orthant_elimination_core_proof',
    'check_fourier_motzkin_step_soundness_core_proof',
    'check_elimination_trace_core_proof',
    'check_subdivision_hull_core_proof',
    'check_formal_ae_core_proof',
    'OETTLI_MEMBERSHIP_CLAIM',
    'ORTHANT_CELL_CLAIM',
    'CELL_ENUMERATION_CLAIM',
    'SUBDIVISION_BOUNDS_CLAIM',
    'ROHN_CELL_CLAIM',
    'JANSSON_GUARANTEE_CLAIM',
    'SUBDIVISION_GUARANTEE_CLAIM',
    'FORMAL_AE_INNER_CLAIM',
    'FORMAL_AE_MAXIMALITY_CLAIM',
    'FORMAL_AE_CLAIMS',
    'EXPRESSION_INCLUSION_CLAIM',
    'EXPRESSION_CENTERED_FORM_CLAIM',
    'EXPRESSION_WIDENED_CENTERED_FORM_CLAIM',
    'EXPRESSION_SLOPE_FORM_CLAIM',
    'EXPRESSION_BICENTRIC_FORM_CLAIM',
    'EXPRESSION_FORM_CLAIMS',
    'EXPRESSION_POLYNOMIAL_CORE_CLAIM',
    'expression_polynomial_core_spec_facts',
    'expression_polynomial_core_facts',
    'check_expression_polynomial_core_proof',
    'INTERVAL_SUBDISTRIBUTIVITY_CLAIM',
    'interval_subdistributivity_spec_facts',
    'interval_subdistributivity_core_facts',
    'check_interval_subdistributivity_proof',
    'POLYNOMIAL_DAG_WIDTH_CLAIM',
    'polynomial_dag_width_spec_facts',
    'polynomial_dag_width_facts',
    'check_polynomial_dag_width_proof',
    'SPLIT_REFINEMENT_ENCLOSURE_CLAIM',
    'split_refinement_enclosure_spec_facts',
    'split_refinement_enclosure_facts',
    'check_split_refinement_enclosure_proof',
    'MULTI_BOX_HULL_ENCLOSURE_CLAIM',
    'multi_box_hull_enclosure_spec_facts',
    'multi_box_hull_enclosure_facts',
    'check_multi_box_hull_enclosure_proof',
    'INTERVAL_WIDTH_ADDITIVITY_CLAIM',
    'interval_width_additivity_spec_facts',
    'interval_width_additivity_facts',
    'check_interval_width_additivity_proof',
    'FAMILY_HULL_MONOTONICITY_CLAIM',
    'FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM',
    'family_hull_monotonicity_spec_facts',
    'family_hull_monotonicity_facts',
    'check_family_hull_monotonicity_proof',
    'family_hull_refinement_monotonicity_spec_facts',
    'check_family_hull_refinement_monotonicity_proof',
    'BOX_LATTICE_LAWS_CLAIM',
    'box_lattice_laws_spec_facts',
    'box_lattice_laws_facts',
    'check_box_lattice_laws_proof',
    'POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM',
    'polynomial_dag_point_evaluation_spec_facts',
    'polynomial_dag_point_evaluation_facts',
    'check_polynomial_dag_point_evaluation_proof',
    'SPLIT_HULL_EQUALITY_CLAIM',
    'split_hull_equality_spec_facts',
    'split_hull_equality_facts',
    'check_split_hull_equality_proof',
    'SPLIT_WIDTH_ADDITIVITY_CLAIM',
    'split_width_additivity_spec_facts',
    'split_width_additivity_facts',
    'check_split_width_additivity_proof',
    'FAMILY_HULL_JOIN_OF_TWO_CLAIM',
    'family_hull_join_of_two_spec_facts',
    'family_hull_join_of_two_facts',
    'check_family_hull_join_of_two_proof',
    'SPLIT_TREE_HULL_EQUALITY_CLAIM',
    'split_tree_hull_equality_spec_facts',
    'split_tree_hull_equality_facts',
    'check_split_tree_hull_equality_proof',
    'INTERVAL_INCLUSION_ORDER_LAWS_CLAIM',
    'interval_inclusion_order_laws_spec_facts',
    'interval_inclusion_order_laws_facts',
    'check_interval_inclusion_order_laws_proof',
    'INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM',
    'interval_lattice_associativity_spec_facts',
    'interval_lattice_associativity_facts',
    'check_interval_lattice_associativity_proof',
    'INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM',
    'interval_lattice_distributivity_spec_facts',
    'interval_lattice_distributivity_facts',
    'check_interval_lattice_distributivity_proof',
    'INTERVAL_LATTICE_DUALITY_CLAIM',
    'interval_lattice_duality_spec_facts',
    'interval_lattice_duality_facts',
    'check_interval_lattice_duality_proof',
    'INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM',
    'interval_subdistributivity_right_spec_facts',
    'interval_subdistributivity_right_facts',
    'check_interval_subdistributivity_right_proof',
    'INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM',
    'interval_width_negation_subtraction_spec_facts',
    'interval_width_negation_subtraction_facts',
    'check_interval_width_negation_subtraction_proof',
    'INTERVAL_WIDTH_MONO_CLAIM',
    'interval_width_mono_spec_facts',
    'interval_width_mono_facts',
    'check_interval_width_mono_proof',
    'ADD_PROPER_CLAIM',
    'add_proper_spec_facts',
    'add_proper_facts',
    'check_add_proper_proof',
    'FAMILY_HULL_CONTAINS_MEMBER_CLAIM',
    'family_hull_contains_member_spec_facts',
    'family_hull_contains_member_facts',
    'check_family_hull_contains_member_proof',
    'SPLIT_BOXES_SUBSET_PARENT_CLAIM',
    'split_boxes_subset_parent_spec_facts',
    'split_boxes_subset_parent_facts',
    'check_split_boxes_subset_parent_proof',
    'INCLUDED_TRANSITIVE_CLAIM',
    'included_transitive_spec_facts',
    'included_transitive_facts',
    'check_included_transitive_proof',
    'RATIONAL_DIVISION_ZERO_FREE_CLAIM',
    'rational_division_zero_free_spec_facts',
    'rational_division_zero_free_facts',
    'check_rational_division_zero_free_proof',
    'IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM',
    'improper_crossing_zero_divisor_spec_facts',
    'improper_crossing_zero_divisor_facts',
    'check_improper_crossing_zero_divisor_proof',
    'ZERO_FREE_PRODUCT_NONZERO_CLAIM',
    'zero_free_product_nonzero_spec_facts',
    'zero_free_product_nonzero_facts',
    'check_zero_free_product_nonzero_proof',
    'IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM',
    'improper_touching_zero_divisor_spec_facts',
    'improper_touching_zero_divisor_facts',
    'check_improper_touching_zero_divisor_proof',
    'IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM',
    'improper_crossing_touching_zero_divisor_spec_facts',
    'improper_crossing_touching_zero_divisor_facts',
    'check_improper_crossing_touching_zero_divisor_proof',
    'DECORATED_ADD_BOUNDARY_POLICY_CLAIM',
    'decorated_add_boundary_policy_spec_facts',
    'decorated_add_boundary_policy_facts',
    'check_decorated_add_boundary_policy_proof',
    'NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM',
    'nonnegative_proper_natural_power_spec_facts',
    'nonnegative_proper_natural_power_facts',
    'check_nonnegative_proper_natural_power_proof',
    'POSITIVE_PROPER_NEGATIVE_POWER_CLAIM',
    'positive_proper_negative_power_spec_facts',
    'positive_proper_negative_power_facts',
    'check_positive_proper_negative_power_proof',
    'NEGATIVE_PROPER_NATURAL_POWER_CLAIM',
    'negative_proper_natural_power_spec_facts',
    'negative_proper_natural_power_facts',
    'check_negative_proper_natural_power_proof',
    'ZERO_FREE_IMPROPER_DIVISION_CLAIM',
    'zero_free_improper_division_spec_facts',
    'zero_free_improper_division_facts',
    'check_zero_free_improper_division_proof',
    'NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM',
    'negative_proper_negative_power_spec_facts',
    'negative_proper_negative_power_facts',
    'check_negative_proper_negative_power_proof',
    'PROPER_ZERO_DIVISOR_BOUNDARY_CLAIM',
    'proper_zero_divisor_boundary_spec_facts',
    'proper_zero_divisor_boundary_facts',
    'check_proper_zero_divisor_boundary_proof',
    'PROPER_ZERO_INVERSE_BOUNDARY_CLAIM',
    'proper_zero_inverse_boundary_spec_facts',
    'proper_zero_inverse_boundary_facts',
    'check_proper_zero_inverse_boundary_proof',
    'TRUE_ZERO_INTERVAL_DIVISION_CLAIM',
    'true_zero_interval_division_spec_facts',
    'true_zero_interval_division_facts',
    'check_true_zero_interval_division_proof',
    'KAUCHER_ZERO_DIVISOR_IFF_CLAIM',
    'kaucher_zero_divisor_iff_spec_facts',
    'kaucher_zero_divisor_iff_facts',
    'check_kaucher_zero_divisor_iff_proof',
    'BINARY64_POSITIVE_NORMAL_DECODE_CLAIM',
    'binary64_positive_normal_decode_spec_facts',
    'binary64_positive_normal_decode_facts',
    'check_binary64_positive_normal_decode_proof',
    'BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM',
    'binary64_normal_outward_rounding_spec_facts',
    'binary64_normal_outward_rounding_facts',
    'check_binary64_normal_outward_rounding_proof',
    'BINARY64_POSITIVE_NORMAL_ADDITION_CLAIM',
    'binary64_positive_normal_addition_spec_facts',
    'binary64_positive_normal_addition_facts',
    'check_binary64_positive_normal_addition_proof',
    'BINARY64_NEGATIVE_NORMAL_ADDITION_CLAIM',
    'binary64_negative_normal_addition_spec_facts',
    'binary64_negative_normal_addition_facts',
    'check_binary64_negative_normal_addition_proof',
    'BINARY64_POSITIVE_NORMAL_SUBTRACTION_CLAIM',
    'binary64_positive_normal_subtraction_spec_facts',
    'binary64_positive_normal_subtraction_facts',
    'check_binary64_positive_normal_subtraction_proof',
    'BINARY64_NEGATIVE_NORMAL_SUBTRACTION_CLAIM',
    'binary64_negative_normal_subtraction_spec_facts',
    'binary64_negative_normal_subtraction_facts',
    'check_binary64_negative_normal_subtraction_proof',
    'BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM',
    'binary64_negative_normal_subtraction_positive_spec_facts',
    'binary64_negative_normal_subtraction_positive_facts',
    'check_binary64_negative_normal_subtraction_positive_proof',
    'BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM',
    'binary64_negative_normal_multiplication_spec_facts',
    'binary64_negative_normal_multiplication_facts',
    'check_binary64_negative_normal_multiplication_proof',
    'BINARY64_NEGATIVE_NORMAL_DIVISION_CLAIM',
    'binary64_negative_normal_division_spec_facts',
    'binary64_negative_normal_division_facts',
    'check_binary64_negative_normal_division_proof',
    'BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_CLAIM',
    'binary64_negative_normal_zero_difference_spec_facts',
    'binary64_negative_normal_zero_difference_facts',
    'check_binary64_negative_normal_zero_difference_proof',
    'BINARY64_MIXED_SIGN_ADDITION_POSITIVE_CLAIM',
    'binary64_mixed_sign_addition_positive_spec_facts',
    'binary64_mixed_sign_addition_positive_facts',
    'check_binary64_mixed_sign_addition_positive_proof',
    'BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM',
    'binary64_mixed_sign_addition_nonpositive_spec_facts',
    'binary64_mixed_sign_addition_nonpositive_facts',
    'check_binary64_mixed_sign_addition_nonpositive_proof',
    'BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM',
    'binary64_positive_normal_multiplication_spec_facts',
    'binary64_positive_normal_multiplication_facts',
    'check_binary64_positive_normal_multiplication_proof',
    'BINARY64_POSITIVE_NORMAL_DIVISION_CLAIM',
    'binary64_positive_normal_division_spec_facts',
    'binary64_positive_normal_division_facts',
    'check_binary64_positive_normal_division_proof',
    'BINARY64_ZERO_SUBNORMAL_CLAIM',
    'binary64_zero_subnormal_spec_facts',
    'binary64_zero_subnormal_facts',
    'check_binary64_zero_subnormal_proof',
    'BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM',
    'binary64_out_of_range_boundary_spec_facts',
    'binary64_out_of_range_boundary_facts',
    'check_binary64_out_of_range_boundary_proof',
    'BINARY64_INFINITY_NAN_EXCLUSION_CLAIM',
    'binary64_infinity_nan_exclusion_spec_facts',
    'binary64_infinity_nan_exclusion_facts',
    'check_binary64_infinity_nan_exclusion_proof',
    'BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM',
    'binary64_checker_fenv_independence_spec_facts',
    'binary64_checker_fenv_independence_facts',
    'check_binary64_checker_fenv_independence_proof',
    'DECORATED_MUL_BOUNDARY_POLICY_CLAIM',
    'decorated_mul_boundary_policy_spec_facts',
    'decorated_mul_boundary_policy_facts',
    'check_decorated_mul_boundary_policy_proof',
    'RATIONAL_MIDPOINT_BISECTION_CLAIM',
    'rational_midpoint_bisection_spec_facts',
    'rational_midpoint_bisection_facts',
    'check_rational_midpoint_bisection_proof',
    'END_TO_END_PIPELINE_CLAIM',
    'REGRESSION_BASELINE_CLAIM',
    'KERNEL_ARITHMETIC_CLAIM',
    'KERNEL_INCLUSION_CLAIM',
    'KERNEL_ARITHMETIC_CLAIMS',
    'KERNEL_KAUCHER_LAW_CLAIM',
    'KERNEL_ZERO_DIVISOR_CLAIM',
    'KERNEL_LATTICE_LAW_CLAIM',
    'KERNEL_KAUCHER_ALGEBRA_CLAIMS',
    'KERNEL_OUTWARD_FUNCTION_CLAIM',
    'SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM',
    'sqrt_rational_witness_enclosure_spec_facts',
    'sqrt_rational_witness_enclosure_facts',
    'check_sqrt_rational_witness_enclosure_proof',
    'SQRT_OUTWARD_ROUNDING_CLAIM',
    'sqrt_outward_rounding_spec_facts',
    'sqrt_outward_rounding_facts',
    'check_sqrt_outward_rounding_proof',
    'EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM',
    'EXP_OUTWARD_ROUNDING_CLAIM',
    'exp_rational_witness_enclosure_spec_facts',
    'exp_rational_witness_enclosure_facts',
    'exp_outward_rounding_spec_facts',
    'exp_outward_rounding_facts',
    'check_exp_rational_witness_enclosure_proof',
    'check_exp_outward_rounding_proof',
    'LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM',
    'LOG_OUTWARD_ROUNDING_CLAIM',
    'log_artanh_tail_witness_enclosure_spec_facts',
    'log_artanh_tail_witness_enclosure_facts',
    'log_outward_rounding_spec_facts',
    'log_outward_rounding_facts',
    'check_log_artanh_tail_witness_enclosure_proof',
    'check_log_outward_rounding_proof',
    'COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM',
    'cos_rational_witness_enclosure_spec_facts',
    'cos_rational_witness_enclosure_facts',
    'check_cos_rational_witness_enclosure_proof',
    'COS_OUTWARD_ROUNDING_CLAIM',
    'cos_outward_rounding_spec_facts',
    'cos_outward_rounding_facts',
    'check_cos_outward_rounding_proof',
    'SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM',
    'sin_rational_witness_enclosure_spec_facts',
    'sin_rational_witness_enclosure_facts',
    'check_sin_rational_witness_enclosure_proof',
    'SIN_OUTWARD_ROUNDING_CLAIM',
    'sin_outward_rounding_spec_facts',
    'sin_outward_rounding_facts',
    'check_sin_outward_rounding_proof',
    'SIN_COS_PERIOD_REDUCTION_CLAIM',
    'sin_cos_period_reduction_spec_facts',
    'sin_cos_period_reduction_facts',
    'check_sin_cos_period_reduction_proof',
    'SIN_COS_SYMMETRY_REDUCTION_CLAIM',
    'sin_cos_symmetry_reduction_spec_facts',
    'sin_cos_symmetry_reduction_facts',
    'check_sin_cos_symmetry_reduction_proof',
    'SIN_COS_PRIMARY_ENCLOSURE_CLAIM',
    'sin_cos_primary_enclosure_spec_facts',
    'sin_cos_primary_enclosure_facts',
    'check_sin_cos_primary_enclosure_proof',
    'SIN_COS_FULL_OUTWARD_ENCLOSURE_CLAIM',
    'sin_cos_full_outward_enclosure_spec_facts',
    'sin_cos_full_outward_enclosure_facts',
    'check_sin_cos_full_outward_enclosure_proof',
    'SIN_COS_MONOTONE_RING_CLAIM',
    'sin_cos_monotone_ring_spec_facts',
    'sin_cos_monotone_ring_facts',
    'check_sin_cos_monotone_ring_proof',
    'SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM',
    'sin_cos_tight_full_outward_enclosure_spec_facts',
    'sin_cos_tight_full_outward_enclosure_facts',
    'check_sin_cos_tight_full_outward_enclosure_proof',
    'EXP_FULL_OUTWARD_ENCLOSURE_CLAIM',
    'exp_full_outward_enclosure_spec_facts',
    'exp_full_outward_enclosure_facts',
    'check_exp_full_outward_enclosure_proof',
    'LOG_FULL_OUTWARD_ENCLOSURE_CLAIM',
    'log_full_outward_enclosure_spec_facts',
    'log_full_outward_enclosure_facts',
    'check_log_full_outward_enclosure_proof',
    'SQRT_FULL_OUTWARD_ENCLOSURE_CLAIM',
    'sqrt_full_outward_enclosure_spec_facts',
    'sqrt_full_outward_enclosure_facts',
    'check_sqrt_full_outward_enclosure_proof',
    'KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM',
    'stage5_extracted_endpoint_order_spec_facts',
    'stage5_extracted_endpoint_order_facts',
    'check_stage5_extracted_endpoint_order_proof',
    'KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM',
    'STAGE5_NATIVE_BUILD_PIN',
    'Stage5NativeAttestation',
    'stage5_exported_endpoint_order_spec_facts',
    'stage5_exported_endpoint_order_facts',
    'check_stage5_exported_endpoint_order_proof',
    'KERNEL_STAGE5_BRIDGE_ROLE_CLAIM',
    'stage5_bridge_role_spec_facts',
    'stage5_bridge_role_facts',
    'check_stage5_bridge_role_proof',
    'KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM',
    'stage5_wire_serialization_spec_facts',
    'stage5_wire_serialization_facts',
    'check_stage5_wire_serialization_proof',
    'KERNEL_RATIONAL_WITNESS_ROLE_CLAIM',
    'rational_witness_role_spec_facts',
    'rational_witness_role_facts',
    'check_rational_witness_role_proof',
    'KERNEL_OUTWARD_ARITHMETIC_CLAIM',
    'KERNEL_ROUNDING_CONTEXT_CLAIM',
    'KERNEL_STAGE5_REFERENCE_CLAIM',
    'KERNEL_BRIDGE_CLAIM',
    'KERNEL_BRIDGE_PROTOCOL_VERSION',
    'BRIDGE_CASE_CORE_CLAIM',
    'BRIDGE_CASE_CORE_PROTOCOL',
    'CERTIFICATE_CHECK_TOLERANCE',
    'Certificate',
    'CertificateCheck',
    'canonical_digest',
    'check_certificate',
    'check_preconditioning_proof',
    'check_existence_proof',
    'solver_theorem_contract_facts',
    'check_solver_theorem_contract_proof',
    'check_oettli_proof',
    'check_rohn_cell_proof',
    'check_jansson_guarantee_proof',
    'check_subdivision_proof',
    'formal_ae_proof_facts',
    'check_formal_ae_proof',
    'check_expression_inclusion_proof',
    'expression_form_spec_facts',
    'expression_form_proof_facts',
    'check_expression_form_proof',
    'end_to_end_pipeline_spec_facts',
    'check_end_to_end_pipeline_proof',
    'trusted_base_claims',
    'trusted_base_checkers',
    'trusted_base_boundary_facts',
    'check_certificate_by_trusted_base',
    'check_kernel_arithmetic_proof',
    'kaucher_identity_proof_facts',
    'kaucher_zero_divisor_proof_facts',
    'kaucher_lattice_proof_facts',
    'check_kernel_kaucher_algebra_proof',
    'outward_function_bounds',
    'outward_function_proof_facts',
    'check_outward_function_proof',
    'directed_rounding_value',
    'stage5_reference_proof_facts',
    'check_stage5_reference_proof',
    'outward_arithmetic_proof_facts',
    'check_outward_arithmetic_proof',
    'rounding_context_proof_facts',
    'check_rounding_context_proof',
    'kernel_bridge_case_facts',
    'check_kernel_bridge_proof',
    'bridge_case_core_spec_facts',
    'check_bridge_case_core_proof',
]


CERTIFICATE_CHECKER_VERSION = '1.0.0'
PRECONDITIONING_CLAIM = 'preconditioning.section_7_5_applicability.v1'
EXISTENCE_UNIQUENESS_CLAIM = 'existence.krawczyk_uniqueness.v1'
PRECONDITIONING_THEOREM_CLAIM = 'solver.theorem.preconditioning_section_7_5.v1'
EXISTENCE_THEOREM_CLAIM = 'solver.theorem.krawczyk_uniqueness.v1'
OETTLI_THEOREM_CLAIM = 'solver.theorem.oettli_membership.v1'
ORTHANT_CELL_THEOREM_CLAIM = (
    'solver.theorem.oettli_section_9_1_cell_feasibility.v1'
)
CELL_ENUMERATION_THEOREM_CLAIM = 'solver.theorem.checked_cell_prefix.v1'
SUBDIVISION_BOUNDS_THEOREM_CLAIM = 'solver.theorem.pss_pps_bounds_guarantee.v1'
FORMAL_AE_INNER_THEOREM_CLAIM = 'solver.theorem.formal_ae_inner.v1'
FORMAL_AE_MAXIMALITY_THEOREM_CLAIM = 'solver.theorem.formal_ae_maximality.v1'

# Historical public aliases.  The claim strings above follow the book and
# describe only what the checker recomputes; these names are kept so that
# existing callers continue to resolve to the same trusted-base entries.
ROHN_THEOREM_CLAIM = ORTHANT_CELL_THEOREM_CLAIM
JANSSON_THEOREM_CLAIM = CELL_ENUMERATION_THEOREM_CLAIM
SUBDIVISION_THEOREM_CLAIM = SUBDIVISION_BOUNDS_THEOREM_CLAIM

SOLVER_THEOREM_CLAIMS = (
    PRECONDITIONING_THEOREM_CLAIM,
    EXISTENCE_THEOREM_CLAIM,
    OETTLI_THEOREM_CLAIM,
    ORTHANT_CELL_THEOREM_CLAIM,
    CELL_ENUMERATION_THEOREM_CLAIM,
    SUBDIVISION_BOUNDS_THEOREM_CLAIM,
    FORMAL_AE_INNER_THEOREM_CLAIM,
    FORMAL_AE_MAXIMALITY_THEOREM_CLAIM,
)
PRECONDITIONING_CORE_CLAIM = 'solver.core.preconditioning_weighted.v1'
PRECONDITIONING_ITERATE_CORE_CLAIM = (
    'solver.core.preconditioning_weighted_iterate.v1'
)
KRAWCZYK_ITERATION_CORE_CLAIM = 'solver.core.krawczyk_iteration.v1'
KRAWCZYK_NSTEP_CORE_CLAIM = 'solver.core.krawczyk_iteration_nsteps.v1'
AFFINE_NSTEP_CORE_CLAIM = 'solver.core.affine_iteration_nsteps.v1'
OETTLI_CORE_CLAIM = 'solver.core.oettli_united_residual.v1'
OETTLI_BATCH_CORE_CLAIM = 'solver.core.oettli_united_residual_batch.v1'
ORTHANT_ELIMINATION_CORE_CLAIM = (
    'solver.core.orthant_elimination_contradiction.v1'
)
FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM = (
    'solver.core.fourier_motzkin_step_sound.v1'
)
ELIMINATION_TRACE_CORE_CLAIM = (
    'solver.core.elimination_trace_contradiction.v1'
)
SUBDIVISION_HULL_CORE_CLAIM = 'solver.core.subdivision_hull_inclusion.v1'
FORMAL_AE_CORE_CLAIM = 'solver.core.formal_ae_residual_columns.v1'
SOLVER_CONTRACT_CORE_CLAIMS = (
    PRECONDITIONING_CORE_CLAIM,
    PRECONDITIONING_ITERATE_CORE_CLAIM,
    KRAWCZYK_ITERATION_CORE_CLAIM,
    KRAWCZYK_NSTEP_CORE_CLAIM,
    AFFINE_NSTEP_CORE_CLAIM,
    OETTLI_CORE_CLAIM,
    OETTLI_BATCH_CORE_CLAIM,
    ORTHANT_ELIMINATION_CORE_CLAIM,
    FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
    ELIMINATION_TRACE_CORE_CLAIM,
    SUBDIVISION_HULL_CORE_CLAIM,
    FORMAL_AE_CORE_CLAIM,
)
OETTLI_MEMBERSHIP_CLAIM = 'oettli.membership.v1'
ORTHANT_CELL_CLAIM = 'oettli.section_9_1_orthant_cell_feasibility.v1'
CELL_ENUMERATION_CLAIM = 'enumeration.checked_cell_prefix.v1'
SUBDIVISION_BOUNDS_CLAIM = 'subdivision.pss_pps_bounds_guarantee.v1'
ROHN_CELL_CLAIM = ORTHANT_CELL_CLAIM
JANSSON_GUARANTEE_CLAIM = CELL_ENUMERATION_CLAIM
SUBDIVISION_GUARANTEE_CLAIM = SUBDIVISION_BOUNDS_CLAIM
FORMAL_AE_INNER_CLAIM = 'formal_ae.inner_estimate.v1'
FORMAL_AE_MAXIMALITY_CLAIM = 'formal_ae.inner_maximality.v1'
FORMAL_AE_CLAIMS = (FORMAL_AE_INNER_CLAIM, FORMAL_AE_MAXIMALITY_CLAIM)
EXPRESSION_INCLUSION_CLAIM = 'expression.dag_inclusion_pair.v1'
EXPRESSION_CENTERED_FORM_CLAIM = 'expression.centered_form_evaluation.v1'
EXPRESSION_WIDENED_CENTERED_FORM_CLAIM = 'expression.widened_centered_form.v1'
EXPRESSION_SLOPE_FORM_CLAIM = EXPRESSION_WIDENED_CENTERED_FORM_CLAIM
EXPRESSION_BICENTRIC_FORM_CLAIM = 'expression.bicentric_form_evaluation.v1'
EXPRESSION_FORM_CLAIMS = (
    EXPRESSION_CENTERED_FORM_CLAIM,
    EXPRESSION_SLOPE_FORM_CLAIM,
    EXPRESSION_BICENTRIC_FORM_CLAIM,
)
EXPRESSION_POLYNOMIAL_CORE_CLAIM = (
    'expression.rational_polynomial_dag_inclusion.v1'
)
INTERVAL_SUBDISTRIBUTIVITY_CLAIM = (
    'kernel.interval_subdistributivity_proper.v1'
)
POLYNOMIAL_DAG_WIDTH_CLAIM = (
    'expression.polynomial_dag_width_monotonicity.v1'
)
SPLIT_REFINEMENT_ENCLOSURE_CLAIM = (
    'expression.polynomial_dag_split_refinement_enclosure.v1'
)
MULTI_BOX_HULL_ENCLOSURE_CLAIM = (
    'expression.polynomial_dag_family_hull_enclosure.v1'
)
INTERVAL_WIDTH_ADDITIVITY_CLAIM = (
    'kernel.interval_width_additivity.v1'
)
FAMILY_HULL_MONOTONICITY_CLAIM = (
    'kernel.family_hull_monotonicity.v1'
)
FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM = (
    'kernel.family_hull_refinement_monotonicity.v1'
)
FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM = (
    'kernel.family_hull_refinement_monotonicity.v1'
)
BOX_LATTICE_LAWS_CLAIM = (
    'kernel.box_lattice_laws.v1'
)
POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM = (
    'expression.polynomial_dag_point_evaluation_exact.v1'
)
SPLIT_HULL_EQUALITY_CLAIM = (
    'solver.core.split_hull_equality.v1'
)
SPLIT_WIDTH_ADDITIVITY_CLAIM = (
    'solver.core.split_width_additivity.v1'
)
FAMILY_HULL_JOIN_OF_TWO_CLAIM = (
    'kernel.family_hull_join_of_two.v1'
)
SPLIT_TREE_HULL_EQUALITY_CLAIM = (
    'solver.core.split_tree_hull_equality.v1'
)
INTERVAL_INCLUSION_ORDER_LAWS_CLAIM = (
    'kernel.interval_inclusion_order_laws.v1'
)
INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM = (
    'kernel.interval_lattice_associativity.v1'
)
INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM = (
    'kernel.interval_lattice_distributivity.v1'
)
INTERVAL_LATTICE_DUALITY_CLAIM = (
    'kernel.interval_lattice_duality.v1'
)
INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM = (
    'kernel.interval_subdistributivity_right.v1'
)
INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM = (
    'kernel.interval_width_negation_subtraction.v1'
)
RATIONAL_MIDPOINT_BISECTION_CLAIM = (
    'kernel.rational_midpoint_bisection_identity.v1'
)
INTERVAL_WIDTH_MONO_CLAIM = (
    'kernel.interval_width_mono.v1'
)
ADD_PROPER_CLAIM = (
    'kernel.add_proper.v1'
)
FAMILY_HULL_CONTAINS_MEMBER_CLAIM = (
    'kernel.family_hull_contains_member.v1'
)
SPLIT_BOXES_SUBSET_PARENT_CLAIM = (
    'kernel.split_boxes_subset_parent.v1'
)
INCLUDED_TRANSITIVE_CLAIM = (
    'kernel.included_transitive.v1'
)
RATIONAL_DIVISION_ZERO_FREE_CLAIM = (
    'kernel.rational_division_zero_free.v1'
)
IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM = (
    'kernel.improper_crossing_zero_divisor.v1'
)
ZERO_FREE_PRODUCT_NONZERO_CLAIM = (
    'kernel.zero_free_product_nonzero.v1'
)
IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM = (
    'kernel.improper_touching_zero_zero_divisor.v1'
)
IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM = (
    'kernel.improper_crossing_touching_zero_divisor.v1'
)
DECORATED_ADD_BOUNDARY_POLICY_CLAIM = (
    'kernel.decorated_add_boundary_policy.v1'
)
NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM = (
    'kernel.nonnegative_proper_natural_power.v1'
)
POSITIVE_PROPER_NEGATIVE_POWER_CLAIM = (
    'kernel.positive_proper_negative_power.v1'
)
NEGATIVE_PROPER_NATURAL_POWER_CLAIM = (
    'kernel.negative_proper_natural_power.v1'
)
ZERO_FREE_IMPROPER_DIVISION_CLAIM = (
    'kernel.zero_free_improper_division.v1'
)
NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM = (
    'kernel.negative_proper_negative_power.v1'
)
PROPER_ZERO_DIVISOR_BOUNDARY_CLAIM = (
    'kernel.proper_zero_divisor_boundary.v1'
)
PROPER_ZERO_INVERSE_BOUNDARY_CLAIM = (
    'kernel.proper_zero_inverse_boundary.v1'
)
TRUE_ZERO_INTERVAL_DIVISION_CLAIM = (
    'kernel.true_zero_interval_division.v1'
)
KAUCHER_ZERO_DIVISOR_IFF_CLAIM = (
    'kernel.kaucher_zero_divisor_iff.v1'
)
BINARY64_POSITIVE_NORMAL_DECODE_CLAIM = (
    'kernel.binary64_positive_normal_decode.v1'
)
BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM = (
    'kernel.binary64_normal_outward_rounding.v1'
)
BINARY64_POSITIVE_NORMAL_ADDITION_CLAIM = (
    'kernel.binary64_positive_normal_addition.v1'
)
BINARY64_NEGATIVE_NORMAL_ADDITION_CLAIM = (
    'kernel.binary64_negative_normal_addition.v1'
)
BINARY64_POSITIVE_NORMAL_SUBTRACTION_CLAIM = (
    'kernel.binary64_positive_normal_subtraction.v1'
)
BINARY64_NEGATIVE_NORMAL_SUBTRACTION_CLAIM = (
    'kernel.binary64_negative_normal_subtraction.v1'
)
BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM = (
    'kernel.binary64_negative_normal_subtraction_positive.v1'
)
BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM = (
    'kernel.binary64_negative_normal_multiplication.v1'
)
BINARY64_NEGATIVE_NORMAL_DIVISION_CLAIM = (
    'kernel.binary64_negative_normal_division.v1'
)
BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_CLAIM = (
    'kernel.binary64_negative_normal_zero_difference.v1'
)
BINARY64_MIXED_SIGN_ADDITION_POSITIVE_CLAIM = (
    'kernel.binary64_mixed_sign_addition_positive.v1'
)
BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM = (
    'kernel.binary64_mixed_sign_addition_nonpositive.v1'
)
BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM = (
    'kernel.binary64_positive_normal_multiplication.v1'
)
BINARY64_POSITIVE_NORMAL_DIVISION_CLAIM = (
    'kernel.binary64_positive_normal_division.v1'
)
BINARY64_ZERO_SUBNORMAL_CLAIM = (
    'kernel.binary64_zero_subnormal.v1'
)
BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM = (
    'kernel.binary64_out_of_range_boundary.v1'
)
BINARY64_INFINITY_NAN_EXCLUSION_CLAIM = (
    'kernel.binary64_infinity_nan_exclusion.v1'
)
BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM = (
    'kernel.binary64_checker_fenv_independence.v1'
)
DECORATED_MUL_BOUNDARY_POLICY_CLAIM = (
    'kernel.decorated_mul_boundary_policy.v1'
)
END_TO_END_PIPELINE_CLAIM = 'pipeline.expression_solver_contract.v1'
REGRESSION_BASELINE_CLAIM = 'oracle.regression_baseline_audit.v1'
KERNEL_ARITHMETIC_CLAIM = 'kernel.operation_endpoint.v1'
KERNEL_INCLUSION_CLAIM = 'kernel.inclusion_isotone.v1'
KERNEL_ARITHMETIC_CLAIMS = (KERNEL_ARITHMETIC_CLAIM, KERNEL_INCLUSION_CLAIM)
KERNEL_KAUCHER_LAW_CLAIM = 'kernel.kaucher_identity_law.v1'
KERNEL_ZERO_DIVISOR_CLAIM = 'kernel.kaucher_zero_divisor.v1'
KERNEL_LATTICE_LAW_CLAIM = 'kernel.kaucher_lattice_law.v1'
KERNEL_KAUCHER_ALGEBRA_CLAIMS = (
    KERNEL_KAUCHER_LAW_CLAIM,
    KERNEL_ZERO_DIVISOR_CLAIM,
    KERNEL_LATTICE_LAW_CLAIM,
)
KERNEL_OUTWARD_FUNCTION_CLAIM = 'kernel.outward_rounding_elementary.v1'
SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM = (
    'kernel.sqrt_rational_witness_enclosure.v1'
)
SQRT_OUTWARD_ROUNDING_CLAIM = (
    'kernel.sqrt_outward_rounding.v1'
)
EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM = (
    'kernel.exp_rational_witness_enclosure.v1'
)
EXP_OUTWARD_ROUNDING_CLAIM = (
    'kernel.exp_outward_rounding.v1'
)
LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM = (
    'kernel.log_artanh_tail_rational_witness_enclosure.v1'
)
LOG_OUTWARD_ROUNDING_CLAIM = (
    'kernel.log_outward_rounding.v1'
)
COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM = (
    'kernel.cos_rational_witness_enclosure.v1'
)
COS_OUTWARD_ROUNDING_CLAIM = (
    'kernel.cos_outward_rounding.v1'
)
SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM = (
    'kernel.sin_rational_witness_enclosure.v1'
)
SIN_OUTWARD_ROUNDING_CLAIM = (
    'kernel.sin_outward_rounding.v1'
)
SIN_COS_PERIOD_REDUCTION_CLAIM = (
    'kernel.sin_cos_period_reduction.v1'
)
SIN_COS_SYMMETRY_REDUCTION_CLAIM = (
    'kernel.sin_cos_symmetry_reduction.v1'
)
SIN_COS_PRIMARY_ENCLOSURE_CLAIM = (
    'kernel.sin_cos_primary_enclosure.v1'
)
SIN_COS_FULL_OUTWARD_ENCLOSURE_CLAIM = (
    'kernel.sin_cos_full_outward_enclosure.v1'
)
SIN_COS_MONOTONE_RING_CLAIM = (
    'kernel.sin_cos_monotone_ring.v1'
)
SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM = (
    'kernel.sin_cos_tight_full_outward_enclosure.v1'
)
EXP_FULL_OUTWARD_ENCLOSURE_CLAIM = (
    'kernel.exp_full_outward_enclosure.v1'
)
LOG_FULL_OUTWARD_ENCLOSURE_CLAIM = (
    'kernel.log_full_outward_enclosure.v1'
)
SQRT_FULL_OUTWARD_ENCLOSURE_CLAIM = (
    'kernel.sqrt_full_outward_enclosure.v1'
)
KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM = (
    'kernel.stage5_extracted_endpoint_order.v1'
)
KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM = (
    'kernel.stage5_exported_endpoint_order.v1'
)
KERNEL_STAGE5_BRIDGE_ROLE_CLAIM = 'kernel.stage5_bridge_role.v1'
KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM = (
    'kernel.stage5_wire_serialization.v1'
)
KERNEL_RATIONAL_WITNESS_ROLE_CLAIM = 'kernel.rational_witness_role.v1'
KERNEL_OUTWARD_ARITHMETIC_CLAIM = 'kernel.outward_rounding_arithmetic.v1'
KERNEL_ROUNDING_CONTEXT_CLAIM = 'kernel.rounding_context_restoration.v1'
KERNEL_STAGE5_REFERENCE_CLAIM = 'kernel.stage5_reference_rounding.v1'
KERNEL_BRIDGE_CLAIM = 'kernel.cython_conformance_bridge.v1'
BRIDGE_CASE_CORE_CLAIM = 'kernel.bridge_case_rational_enclosure.v1'
BRIDGE_CASE_CORE_PROTOCOL = 'bridge_case_rational_enclosure.v1'
KERNEL_BRIDGE_PROTOCOL_VERSION = '1.0.0'
CERTIFICATE_CHECK_TOLERANCE = 1e-12

_PRECONDITIONING_STRATEGIES = frozenset(
    ('inverse_midpoint', 'diagonal_dev', 'identity', 'custom')
)


@dataclass(frozen=True)
class Certificate:
    """A claim joined to its proof and to the checker that validates it."""

    claim: str
    proof: Any
    checker_version: str
    inputs_hash: str


@dataclass(frozen=True)
class CertificateCheck:
    """Result of an independent certificate check."""

    is_valid: bool
    errors: Tuple[str, ...] = ()
    claim_holds: bool = True

    def __bool__(self) -> bool:
        return self.is_valid and self.claim_holds


def _plain(value: Any) -> Any:
    """Reduce array-like inputs to JSON-compatible Python values."""
    if isinstance(value, bool) or value is None or isinstance(value, (str, int)):
        return value
    if isinstance(value, float):
        return value
    if hasattr(value, 'tolist'):
        return _plain(value.tolist())
    if hasattr(value, 'item'):
        return _plain(value.item())
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    raise TypeError(f'cannot canonicalize {type(value).__name__}')


def canonical_digest(value: Any) -> str:
    """Return a stable SHA-256 digest of a canonical JSON representation."""
    encoded = json.dumps(
        _plain(value),
        sort_keys=True,
        separators=(',', ':'),
        allow_nan=False,
    )
    return sha256(encoded.encode('utf-8')).hexdigest()


def _finite_number(value: Any) -> Optional[float]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    return number if isfinite(number) else None


def _matrix(value: Any, rows: Optional[int] = None, columns: Optional[int] = None):
    """Validate a finite rectangular matrix and return it as plain floats."""
    if not isinstance(value, (list, tuple)) and hasattr(value, 'tolist'):
        value = value.tolist()
    if not isinstance(value, (list, tuple)) or not value:
        return None
    result = []
    for row in value:
        if not isinstance(row, (list, tuple)) or len(row) != len(value[0]):
            return None
        parsed_row = [_finite_number(item) for item in row]
        if any(item is None for item in parsed_row):
            return None
        result.append([float(item) for item in parsed_row])
    if rows is not None and len(result) != rows:
        return None
    if columns is not None and len(result[0]) != columns:
        return None
    return result


def _vector(value: Any, length: Optional[int] = None) -> Optional[List[float]]:
    if not isinstance(value, (list, tuple)) and hasattr(value, 'tolist'):
        value = value.tolist()
    if not isinstance(value, (list, tuple)) or not value:
        return None
    parsed = [_finite_number(item) for item in value]
    if any(item is None for item in parsed):
        return None
    if length is not None and len(parsed) != length:
        return None
    return [float(item) for item in parsed]


def _matrix_product(matrix: Sequence[Sequence[float]], vector: Sequence[float]) -> List[float]:
    return [
        sum(row[index] * vector[index] for index in range(len(vector)))
        for row in matrix
    ]


def _solve_point_system(
    matrix: Sequence[Sequence[float]],
    right_hand_side: Sequence[float],
) -> Optional[List[float]]:
    """Solve a small point system with partial pivoting; return None if singular."""
    dimension = len(right_hand_side)
    augmented = [
        [float(item) for item in matrix[row]] + [float(right_hand_side[row])]
        for row in range(dimension)
    ]
    for column in range(dimension):
        scale = max(abs(augmented[row][column]) for row in range(column, dimension))
        if scale == 0.0:
            return None
        pivot_row = max(
            range(column, dimension),
            key=lambda row: abs(augmented[row][column]),
        )
        if abs(augmented[pivot_row][column]) <= 1e-14 * scale:
            return None
        augmented[column], augmented[pivot_row] = augmented[pivot_row], augmented[column]
        pivot = augmented[column][column]
        for row in range(column + 1, dimension):
            factor = augmented[row][column] / pivot
            if factor == 0.0:
                continue
            for index in range(column, dimension + 1):
                augmented[row][index] -= factor * augmented[column][index]
    solution = [0.0] * dimension
    for row in range(dimension - 1, -1, -1):
        residual = augmented[row][dimension] - sum(
            augmented[row][column] * solution[column]
            for column in range(row + 1, dimension)
        )
        solution[row] = residual / augmented[row][row]
    if any(not isfinite(value) for value in solution):
        return None
    return solution


def _vertex_solutions(inputs: Dict[str, Any]) -> List[List[float]]:
    center = inputs['center']
    radius = inputs['radius']
    rhs_center = inputs['rhs_center']
    rhs_radius = inputs['rhs_radius']
    dimension = len(center)
    solutions = []
    for matrix_signs in product((-1.0, 1.0), repeat=dimension * dimension):
        point_matrix = [
            [
                center[row][column]
                + matrix_signs[row * dimension + column] * radius[row][column]
                for column in range(dimension)
            ]
            for row in range(dimension)
        ]
        for rhs_signs in product((-1.0, 1.0), repeat=dimension):
            point_rhs = [
                rhs_center[row] + rhs_signs[row] * rhs_radius[row]
                for row in range(dimension)
            ]
            solution = _solve_point_system(point_matrix, point_rhs)
            if solution is not None:
                solutions.append(solution)
    return solutions


def _is_united_solution(
    center: Sequence[Sequence[float]],
    radius: Sequence[Sequence[float]],
    rhs_center: Sequence[float],
    rhs_radius: Sequence[float],
    point: Sequence[float],
    tolerance: float,
) -> bool:
    absolute_point = [abs(value) for value in point]
    for row in range(len(center)):
        left = abs(
            sum(center[row][column] * point[column] for column in range(len(point)))
            - rhs_center[row]
        )
        right = (
            sum(radius[row][column] * absolute_point[column] for column in range(len(point)))
            + rhs_radius[row]
        )
        if left > right + tolerance:
            return False
    return True


def _witness_counts(
    source: Dict[str, Any],
    target: Dict[str, Any],
    tolerance: float,
) -> Tuple[int, int]:
    solutions = _vertex_solutions(source)
    failures = sum(
        not _is_united_solution(
            target['center'],
            target['radius'],
            target['rhs_center'],
            target['rhs_radius'],
            point,
            tolerance,
        )
        for point in solutions
    )
    return len(solutions), int(failures)


def _same_numbers(expected: Sequence[float], actual: Any) -> bool:
    parsed = _vector(actual, len(expected))
    if parsed is None:
        return False
    tolerance = CERTIFICATE_CHECK_TOLERANCE
    return all(
        abs(left - right) <= tolerance * (1.0 + abs(left))
        for left, right in zip(expected, parsed)
    )


def _same_matrices(expected: Sequence[Sequence[float]], actual: Any) -> bool:
    parsed = _matrix(actual, len(expected), len(expected[0]))
    if parsed is None:
        return False
    tolerance = CERTIFICATE_CHECK_TOLERANCE
    return all(
        abs(left - right) <= tolerance * (1.0 + abs(left))
        for expected_row, actual_row in zip(expected, parsed)
        for left, right in zip(expected_row, actual_row)
    )


def check_certificate(
    certificate: Certificate,
    expected_claim: str,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Check the generic envelope shared by all proof-carrying certificates."""
    errors: List[str] = []
    if getattr(certificate, 'claim', None) != expected_claim:
        errors.append('claim does not match the expected claim')
    if getattr(certificate, 'checker_version', None) != CERTIFICATE_CHECKER_VERSION:
        errors.append('checker version is incompatible')
    proof = getattr(certificate, 'proof', None)
    if not isinstance(proof, dict):
        errors.append('proof must be a dictionary')
        return CertificateCheck(False, tuple(errors), False)
    if 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    try:
        digest = canonical_digest(proof['inputs'])
    except (TypeError, ValueError):
        errors.append('proof inputs cannot be canonicalized')
        return CertificateCheck(False, tuple(errors), False)
    if getattr(certificate, 'inputs_hash', None) != digest:
        errors.append('inputs hash does not match the proof inputs')
    if expected_inputs_hash is not None and getattr(
        certificate, 'inputs_hash', None
    ) != expected_inputs_hash:
        errors.append('inputs hash does not match the expected inputs')
    return CertificateCheck(not errors, tuple(errors))


def _exact_collatz_triple(proof, center, radius, preconditioner, dimension,
                          errors):
    """Recompute the exact (condition, witness, bound) triple.

    Shared by the §7.5 proof checker and the solver-theorem k-step linkage:
    both must derive the identical rational triple from the same base proof.
    Appends errors and returns None when the base inputs are not exact.
    """
    bound = _fraction(proof['spectral_radius_bound'])
    center_exact = [[_fraction(value) for value in row] for row in center]
    radius_exact = [[_fraction(value) for value in row] for row in radius]
    preconditioner_exact = [
        [_fraction(value) for value in row] for row in preconditioner
    ]
    positive_witness = _rational_vector(proof['positive_witness_vector'], dimension)
    if bound is None or bound < 0:
        errors.append('spectral radius bound must be finite and nonnegative')
    if any(item is None for row in center_exact for item in row):
        errors.append('center matrix is not rational')
    if any(item is None for row in radius_exact for item in row):
        errors.append('radius matrix is not rational')
    if any(item is None for row in preconditioner_exact for item in row):
        errors.append('preconditioner is not rational')
    if positive_witness is None or any(value <= 0 for value in positive_witness):
        errors.append('positive witness must be a positive finite vector')
    if errors:
        return None
    assert bound is not None and positive_witness is not None
    condition_exact = [
        [
            abs(
                (Fraction(1) if row == column else Fraction(0))
                - sum(
                    preconditioner_exact[row][index]
                    * center_exact[index][column]
                    for index in range(dimension)
                )
            )
            + sum(
                abs(preconditioner_exact[row][index])
                * radius_exact[index][column]
                for index in range(dimension)
            )
            for column in range(dimension)
        ]
        for row in range(dimension)
    ]
    return condition_exact, positive_witness, bound


def check_preconditioning_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute every claimed preconditioning fact from the proof term."""
    envelope = check_certificate(
        certificate, PRECONDITIONING_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    required = (
        'preconditioner',
        'condition_matrix',
        'spectral_radius_bound',
        'positive_witness_vector',
        'is_diagonal',
        'witness_checks_enabled',
        'inclusion_witnesses',
        'inclusion_failures',
        'reverse_witnesses',
        'reverse_failures',
    )
    for key in required:
        if key not in proof:
            errors.append(f'proof is missing {key}')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    inputs = proof['inputs']
    center = _matrix(inputs.get('center'))
    radius = _matrix(inputs.get('radius'))
    rhs_center = _vector(inputs.get('rhs_center'))
    rhs_radius = _vector(inputs.get('rhs_radius'))
    if center is None or len(center) != len(center[0]):
        errors.append('inputs must contain a square center matrix')
    if radius is None or center is None or _matrix(radius, len(center), len(center)) is None:
        errors.append('inputs radius must match the center matrix')
    if rhs_center is None or center is None or len(rhs_center) != len(center):
        errors.append('inputs right-hand side center has the wrong dimension')
    if rhs_radius is None or center is None or len(rhs_radius) != len(center):
        errors.append('inputs right-hand side radius has the wrong dimension')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert center is not None and radius is not None
    assert rhs_center is not None and rhs_radius is not None
    if any(value < 0.0 for row in radius for value in row):
        errors.append('matrix radii must be nonnegative')
    if any(value < 0.0 for value in rhs_radius):
        errors.append('right-hand side radii must be nonnegative')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    dimension = len(center)
    preconditioner = _matrix(proof['preconditioner'], dimension, dimension)
    if preconditioner is None:
        errors.append('proof preconditioner has the wrong shape or nonfinite entries')
        if errors:
            return CertificateCheck(False, tuple(errors), False)
    assert preconditioner is not None

    transformed_center = [
        [
            sum(preconditioner[row][index] * center[index][column]
                for index in range(dimension))
            for column in range(dimension)
        ]
        for row in range(dimension)
    ]
    transformed_radius = [
        [
            sum(abs(preconditioner[row][index]) * radius[index][column]
                for index in range(dimension))
            for column in range(dimension)
        ]
        for row in range(dimension)
    ]
    transformed_rhs_center = _matrix_product(preconditioner, rhs_center)
    transformed_rhs_radius = [
        sum(abs(preconditioner[row][index]) * rhs_radius[index]
            for index in range(dimension))
        for row in range(dimension)
    ]
    condition = [
        [
            abs((1.0 if row == column else 0.0) - transformed_center[row][column])
            + transformed_radius[row][column]
            for column in range(dimension)
        ]
        for row in range(dimension)
    ]
    if not _same_matrices(condition, proof['condition_matrix']):
        errors.append('condition matrix does not match the proof inputs')
    if not _same_matrices(preconditioner, getattr(certificate, 'preconditioner', None)):
        errors.append('certificate preconditioner does not match the proof')
    if not _same_matrices(condition, getattr(certificate, 'condition_matrix', None)):
        errors.append('certificate condition matrix does not match the proof')

    triple = _exact_collatz_triple(
        proof, center, radius, preconditioner, dimension, errors
    )
    certificate_bound = _fraction(
        getattr(certificate, 'spectral_radius_bound', None)
    )
    if triple is None:
        if certificate_bound is None or certificate_bound != _fraction(
            proof['spectral_radius_bound']
        ):
            errors.append('certificate spectral bound does not match the proof')
        return CertificateCheck(False, tuple(errors), False)
    condition_exact, positive_witness, bound = triple
    if certificate_bound is None or certificate_bound != bound:
        errors.append('certificate spectral bound does not match the proof')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert bound is not None and positive_witness is not None

    products = [
        sum(
            condition_exact[row][column] * positive_witness[column]
            for column in range(dimension)
        )
        for row in range(dimension)
    ]
    for row in range(dimension):
        if products[row] > bound * positive_witness[row]:
            errors.append('positive witness does not prove the spectral bound')

    recomputed_diagonal = all(
        preconditioner[row][column] == 0.0
        for row in range(dimension)
        for column in range(dimension)
        if row != column
    )
    if bool(proof['is_diagonal']) != recomputed_diagonal:
        errors.append('diagonal flag does not match the preconditioner')
    if bool(getattr(certificate, 'is_diagonal', None)) != recomputed_diagonal:
        errors.append('certificate diagonal flag does not match the proof')
    recomputed_applicable = bound < 1.0
    if bool(getattr(certificate, 'is_applicable', None)) != recomputed_applicable:
        errors.append('applicability flag does not match the spectral bound')

    strategy = getattr(certificate, 'strategy', None)
    if strategy not in _PRECONDITIONING_STRATEGIES:
        errors.append('unknown preconditioning strategy')

    witness_checks_enabled = bool(proof['witness_checks_enabled'])
    if bool(getattr(certificate, 'witness_checks_enabled', None)) != witness_checks_enabled:
        errors.append('witness flag does not match the proof')
    if witness_checks_enabled:
        target = {
            'center': transformed_center,
            'radius': transformed_radius,
            'rhs_center': transformed_rhs_center,
            'rhs_radius': transformed_rhs_radius,
        }
        inclusion_counts = _witness_counts(inputs, target, CERTIFICATE_CHECK_TOLERANCE)
        reverse_counts = (
            _witness_counts(target, inputs, CERTIFICATE_CHECK_TOLERANCE)
            if recomputed_diagonal else (0, 0)
        )
    else:
        inclusion_counts = (0, 0)
        reverse_counts = (0, 0)

    fields = (
        ('inclusion_witnesses', inclusion_counts[0]),
        ('inclusion_failures', inclusion_counts[1]),
        ('reverse_witnesses', reverse_counts[0]),
        ('reverse_failures', reverse_counts[1]),
    )
    for field, expected in fields:
        if proof[field] != expected:
            errors.append(f'proof {field} does not match recomputation')
        if getattr(certificate, field, None) != expected:
            errors.append(f'certificate {field} does not match recomputation')

    recomputed_inclusion = bool(
        witness_checks_enabled
        and inclusion_counts[0] > 0
        and inclusion_counts[1] == 0
    )
    if bool(getattr(certificate, 'is_inclusion_verified', None)) != recomputed_inclusion:
        errors.append('inclusion flag does not match witness checks')
    recomputed_preservation = bool(
        recomputed_diagonal
        and witness_checks_enabled
        and reverse_counts[0] > 0
        and reverse_counts[1] == 0
    )
    if bool(getattr(certificate, 'preserves_solution_set', None)) != recomputed_preservation:
        errors.append('solution-set preservation flag does not match witness checks')

    claim_holds = recomputed_applicable
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _fraction(value: Any) -> Optional[Fraction]:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, str):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError):
            return None
    number = _finite_number(value)
    return None if number is None else Fraction(number)


def _fraction_interval(value: Any) -> Optional[Tuple[Fraction, Fraction]]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        return None
    lower = _fraction(value[0])
    upper = _fraction(value[1])
    if lower is None or upper is None or lower > upper:
        return None
    return lower, upper


def _fraction_interval_vector(value: Any) -> Optional[List[Tuple[Fraction, Fraction]]]:
    if not isinstance(value, (list, tuple)) or not value:
        return None
    result = [_fraction_interval(item) for item in value]
    if any(item is None for item in result):
        return None
    return list(result)


def _fraction_interval_matrix(value: Any) -> Optional[List[List[Tuple[Fraction, Fraction]]]]:
    if not isinstance(value, (list, tuple)) or not value:
        return None
    width = len(value[0]) if isinstance(value[0], (list, tuple)) else 0
    if width == 0:
        return None
    result = []
    for row in value:
        if not isinstance(row, (list, tuple)) or len(row) != width:
            return None
        parsed_row = [_fraction_interval(item) for item in row]
        if any(item is None for item in parsed_row):
            return None
        result.append(list(parsed_row))
    return result


def _fraction_point_matrix(value: Any) -> Optional[List[List[Fraction]]]:
    parsed = _matrix(value)
    if parsed is None:
        return None
    return [[Fraction(item) for item in row] for row in parsed]


def _nonsingular(matrix: Sequence[Sequence[Fraction]]) -> bool:
    """Decide nonsingularity exactly over the rationals."""
    dimension = len(matrix)
    rows = [list(row) for row in matrix]
    for column in range(dimension):
        pivot_row = next(
            (row for row in range(column, dimension) if rows[row][column] != 0),
            None,
        )
        if pivot_row is None:
            return False
        rows[column], rows[pivot_row] = rows[pivot_row], rows[column]
        pivot = rows[column][column]
        for row in range(column + 1, dimension):
            factor = rows[row][column] / pivot
            if factor == 0:
                continue
            for index in range(column, dimension):
                rows[row][index] -= factor * rows[column][index]
    return True


def _interval_add(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    return left[0] + right[0], left[1] + right[1]


def _interval_sub(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    return left[0] - right[1], left[1] - right[0]


def _interval_mul(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return min(products), max(products)


def _interval_scale(
    scalar: Fraction,
    interval: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    if scalar >= 0:
        return scalar * interval[0], scalar * interval[1]
    return scalar * interval[1], scalar * interval[0]


def _interval_sum(
    intervals: Sequence[Tuple[Fraction, Fraction]],
) -> Tuple[Fraction, Fraction]:
    result = (Fraction(0), Fraction(0))
    for interval in intervals:
        result = _interval_add(result, interval)
    return result


def _interval_contains(
    outer: Tuple[Fraction, Fraction],
    inner: Tuple[Fraction, Fraction],
) -> bool:
    return outer[0] <= inner[0] and inner[1] <= outer[1]


def _interval_strictly_inside(
    inner: Tuple[Fraction, Fraction],
    outer: Tuple[Fraction, Fraction],
) -> bool:
    return outer[0] < inner[0] and inner[1] < outer[1]


def check_existence_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Krawczyk image with exact rational interval arithmetic."""
    envelope = check_certificate(
        certificate, EXISTENCE_UNIQUENESS_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    required = ('inputs', 'operator_enclosure')
    for key in required:
        if key not in proof:
            errors.append(f'proof is missing {key}')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    inputs = proof['inputs']
    box = _fraction_interval_vector(inputs.get('box'))
    jacobian_box = _fraction_interval_matrix(inputs.get('jacobian_box'))
    residual_center = _fraction_interval_vector(inputs.get('residual_center'))
    center_values = _vector(inputs.get('center'))
    preconditioner = _fraction_point_matrix(inputs.get('preconditioner'))
    operator = _fraction_interval_vector(proof['operator_enclosure'])

    if box is None or not box:
        errors.append('proof box must be a nonempty interval vector')
    if center_values is None or box is not None and len(center_values) != len(box):
        errors.append('proof center has the wrong dimension')
    if residual_center is None or box is not None and len(residual_center) != len(box):
        errors.append('residual center has the wrong dimension')
    if operator is None or box is not None and len(operator) != len(box):
        errors.append('operator enclosure has the wrong dimension')
    if preconditioner is None or box is not None and (
        len(preconditioner) != len(box)
        or any(len(row) != len(box) for row in preconditioner)
    ):
        errors.append('preconditioner has the wrong shape')
    if jacobian_box is None or box is not None and (
        len(jacobian_box) != len(box)
        or any(len(row) != len(box) for row in jacobian_box)
    ):
        errors.append('Jacobian enclosure has the wrong shape')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert box is not None and center_values is not None
    assert residual_center is not None and operator is not None
    assert preconditioner is not None and jacobian_box is not None

    centers = [_fraction(value) for value in center_values]
    if any(value is None for value in centers):
        errors.append('proof center must contain finite numbers')
        return CertificateCheck(False, tuple(errors), False)
    assert all(value is not None for value in centers)
    center_points = [Fraction(value) for value in centers if value is not None]

    for index, point in enumerate(center_points):
        if not _interval_contains(box[index], (point, point)):
            errors.append('proof center lies outside the box')
            break
    if not _nonsingular(preconditioner):
        errors.append('preconditioner is singular')

    dimension = len(box)
    width_matrix = []
    for row in range(dimension):
        width_row = []
        for column in range(dimension):
            products = []
            for index in range(dimension):
                scalar = -preconditioner[row][index]
                products.append(_interval_scale(scalar, jacobian_box[index][column]))
            identity = (Fraction(1), Fraction(1)) if row == column else (Fraction(0), Fraction(0))
            width_row.append(_interval_add(identity, _interval_sum(products)))
        width_matrix.append(width_row)

    box_offsets = [
        _interval_sub(box[index], (center_points[index], center_points[index]))
        for index in range(dimension)
    ]
    preconditioned_residual = []
    for row in range(dimension):
        terms = [
            _interval_scale(preconditioner[row][column], residual_center[column])
            for column in range(dimension)
        ]
        preconditioned_residual.append(_interval_sum(terms))

    recomputed_operator = []
    for row in range(dimension):
        correction_terms = [
            _interval_mul(width_matrix[row][column], box_offsets[column])
            for column in range(dimension)
        ]
        value = _interval_add(
            (center_points[row], center_points[row]),
            _interval_sub(
                (Fraction(0), Fraction(0)), preconditioned_residual[row]
            ),
        )
        recomputed_operator.append(_interval_add(value, _interval_sum(correction_terms)))

    for index in range(dimension):
        if not _interval_contains(operator[index], recomputed_operator[index]):
            errors.append('operator enclosure does not contain the recomputed Krawczyk image')
            break

    claim_holds = all(
        _interval_strictly_inside(operator[index], box[index])
        for index in range(dimension)
    ) and _nonsingular(preconditioner)
    if bool(getattr(certificate, 'has_solution', None)) != claim_holds:
        errors.append('has_solution flag does not match the checked claim')
    if bool(getattr(certificate, 'is_unique', None)) != claim_holds:
        errors.append('is_unique flag does not match the checked claim')

    return CertificateCheck(not errors, tuple(errors), claim_holds)


def solver_theorem_contract_facts(claim: str) -> Optional[Dict[str, Any]]:
    """Return the fixed theorem contract for a solver theorem claim."""
    specification = _SOLVER_THEOREM_SPECS.get(claim)
    if specification is None:
        return None
    return {
        key: value
        for key, value in specification.items()
        if key != 'base_checker'
    }


def check_solver_theorem_contract_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Check that a theorem contract is justified by its base proof term."""
    claim = getattr(certificate, 'claim', None)
    if claim not in _SOLVER_THEOREM_SPECS:
        envelope = check_certificate(certificate, claim, expected_inputs_hash)
        errors = list(envelope.errors)
        if 'claim does not match the expected claim' not in errors:
            errors.append('unknown solver theorem claim')
        return CertificateCheck(False, tuple(errors), False)
    envelope = check_certificate(certificate, claim, expected_inputs_hash)
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    specification = _SOLVER_THEOREM_SPECS[claim]
    proof = certificate.proof
    if not isinstance(proof, dict) or 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    inputs = proof['inputs']
    if not isinstance(inputs, dict):
        errors.append('proof inputs must be a dictionary')
        return CertificateCheck(False, tuple(errors), False)

    theorem_fields = (
        'theorem_name',
        'base_claim',
        'external_hypotheses',
        'checked_facts',
        'excluded_claims',
        'conclusion',
    )
    bound_fields = (
        'base_inputs_hash',
        'base_checker_version',
        'base_proof_digest',
    )
    for field in theorem_fields + bound_fields:
        if field not in inputs:
            errors.append(f'proof inputs are missing {field}')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    list_fields = ('external_hypotheses', 'checked_facts', 'excluded_claims')
    for field in theorem_fields:
        expected = specification[field]
        declared = inputs[field]
        if field in list_fields:
            if not isinstance(declared, (list, tuple)) or tuple(declared) != expected:
                errors.append(f'{field} does not match the theorem contract')
        elif declared != expected:
            errors.append(f'{field} does not match the theorem contract')
        certificate_value = getattr(certificate, field, None)
        if field in list_fields:
            if (
                not isinstance(certificate_value, (list, tuple))
                or tuple(certificate_value) != expected
            ):
                errors.append(f'certificate {field} does not match the theorem contract')
        elif certificate_value != expected:
            errors.append(f'certificate {field} does not match the theorem contract')

    for field in bound_fields:
        declared = inputs[field]
        certificate_value = getattr(certificate, field, None)
        if not isinstance(declared, str) or not declared:
            errors.append(f'{field} must be a nonempty string')
        elif declared != certificate_value:
            errors.append(f'{field} does not match the certificate field')
        if not isinstance(certificate_value, str) or not certificate_value:
            errors.append(f'certificate {field} must be a nonempty string')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    base_certificate = getattr(certificate, 'base_certificate', None)
    if base_certificate is None:
        errors.append('theorem contract has no base certificate')
        return CertificateCheck(False, tuple(errors), False)
    if getattr(base_certificate, 'claim', None) != inputs['base_claim']:
        errors.append('base certificate claim does not match the theorem contract')
    if getattr(base_certificate, 'inputs_hash', None) != inputs['base_inputs_hash']:
        errors.append('base certificate hash does not match the theorem contract')
    if (
        getattr(base_certificate, 'checker_version', None)
        != inputs['base_checker_version']
    ):
        errors.append('base checker version does not match the theorem contract')
    if inputs['base_checker_version'] != CERTIFICATE_CHECKER_VERSION:
        errors.append('base checker version is incompatible')
    try:
        base_proof_digest = canonical_digest(getattr(base_certificate, 'proof', None))
    except (TypeError, ValueError):
        errors.append('base certificate proof cannot be canonicalized')
        base_proof_digest = None
    if base_proof_digest != inputs['base_proof_digest']:
        errors.append('base proof digest does not match the theorem contract')

    base_report = specification['base_checker'](
        base_certificate, expected_inputs_hash=inputs['base_inputs_hash']
    )
    errors.extend(f'base proof: {item}' for item in base_report.errors)
    claim_holds = base_report.is_valid and base_report.claim_holds
    if claim == PRECONDITIONING_THEOREM_CLAIM:
        linkage_holds = _verify_preconditioning_kstep_linkage(
            inputs, base_certificate, errors
        )
        claim_holds = claim_holds and linkage_holds
    if claim == EXISTENCE_THEOREM_CLAIM:
        if base_report.is_valid and base_report.claim_holds:
            linkage_holds = _verify_krawczyk_affine_linkage(
                inputs, base_certificate, errors
            )
            claim_holds = claim_holds and linkage_holds
        # Иначе гипотезы аффинной леммы нет (нет строгого самовложения):
        # linkage неприменим, контракт остаётся валидным, но неконклюзивным.
    if claim == OETTLI_THEOREM_CLAIM:
        if base_report.is_valid and base_report.claim_holds:
            linkage_holds = _verify_oettli_batch_linkage(
                inputs, base_certificate, errors
            )
            claim_holds = claim_holds and linkage_holds
        # Иначе batch-гипотезы нет: linkage неприменим, контракт остаётся
        # валидным, но неконклюзивным.
    if claim == ORTHANT_CELL_THEOREM_CLAIM:
        if base_report.is_valid and base_report.claim_holds:
            linkage_holds = _verify_rohn_fm_step_linkage(
                inputs, base_certificate, errors
            )
            claim_holds = claim_holds and linkage_holds
        # Иначе гипотезы леммы нет (нет point-witness и нет комбинации):
        # linkage неприменим, контракт остаётся валидным, но неконклюзивным.
    if claim == SUBDIVISION_BOUNDS_THEOREM_CLAIM:
        if base_report.is_valid and base_report.claim_holds:
            linkage_holds = _verify_subdivision_history_linkage(
                inputs, base_certificate, errors
            )
            claim_holds = claim_holds and linkage_holds
        # Иначе history-гипотезы нет (база не принята): linkage неприменим,
        # контракт остаётся валидным, но неконклюзивным.
    if claim in (FORMAL_AE_INNER_THEOREM_CLAIM, FORMAL_AE_MAXIMALITY_THEOREM_CLAIM):
        if base_report.is_valid and base_report.claim_holds:
            linkage_holds = _verify_formal_ae_core_linkage(
                inputs, base_certificate, errors
            )
            claim_holds = claim_holds and linkage_holds
        # Иначе core-гипотезы нет (база не принята): linkage неприменим,
        # контракт остаётся валидным, но неконклюзивным.
    if claim == CELL_ENUMERATION_THEOREM_CLAIM:
        if base_report.is_valid and base_report.claim_holds:
            linkage_holds = _verify_jansson_batch_linkage(
                inputs, base_certificate, errors
            )
            claim_holds = claim_holds and linkage_holds
        # Иначе batch-гипотезы нет (база не принята): linkage неприменим,
        # контракт остаётся валидным, но неконклюзивным.
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _verify_preconditioning_kstep_linkage(inputs, base_certificate, errors):
    """Verify the k-step contraction linkage of a §7.5 theorem contract.

    Re-derives the exact (condition, witness, bound) triple from the base
    proof through ``_exact_collatz_triple`` and checks the declared
    (bounded vector, step count) instance with
    ``collatz_kstep_contraction_bound``. Spectral-radius, applicability and
    solution-set conclusions remain external hypotheses of the contract.
    A zero spectral bound has no positive Collatz radius, so the linkage
    is skipped then: the machine-checked lemma requires ``0 < r``.
    """
    if inputs.get('k_step_linkage') is not True:
        errors.append('k-step linkage flag is not true')
        return False
    base_proof = getattr(base_certificate, 'proof', None)
    base_inputs = (
        base_proof.get('inputs') if isinstance(base_proof, dict) else None
    )
    if not isinstance(base_inputs, dict):
        errors.append('k-step linkage has no base proof inputs')
        return False
    center = _matrix(base_inputs.get('center'))
    radius = _matrix(base_inputs.get('radius'))
    dimension = len(center) if center is not None else 0
    preconditioner = (
        _matrix(base_proof.get('preconditioner'), dimension, dimension)
        if center is not None
        else None
    )
    if (
        center is None
        or radius is None
        or preconditioner is None
        or dimension == 0
    ):
        errors.append('k-step linkage base inputs are not finite')
        return False
    triple = _exact_collatz_triple(
        base_proof, center, radius, preconditioner, dimension, errors
    )
    if triple is None:
        return False
    condition_exact, positive_witness, bound = triple
    if bound is None or bound <= 0:
        return True
    bounded_raw = inputs.get('k_step_bounded_vector')
    steps_raw = inputs.get('k_step_count')
    if type(steps_raw) is not int or steps_raw < 0:
        errors.append('k-step linkage count is not a nonnegative int')
        return False
    ok, _image, linkage_errors = collatz_kstep_contraction_bound(
        condition_exact,
        positive_witness,
        bound,
        bounded_raw,
        steps_raw,
    )
    errors.extend(linkage_errors)
    return bool(ok) and not linkage_errors


def _first_combined_elimination_step(constraints, trace, dimension):
    """Replay a trace until the first combined operation.

    Returns ``(upper, lower, variable, derived)`` with exact rational rows,
    or ``None`` when the trace performs no combination (empty trace, carries
    only, or an initial contradiction). Mirrors
    ``_replay_elimination_trace`` step-for-step.
    """
    current = [(list(row), bound) for row, bound in constraints]
    if not isinstance(trace, (list, tuple)) or len(trace) > dimension:
        return None
    for step in trace:
        if not isinstance(step, dict):
            return None
        variable = step.get('variable')
        operations = step.get('operations')
        if not isinstance(variable, int) or isinstance(variable, bool):
            return None
        if not 0 <= variable < dimension:
            return None
        if not isinstance(operations, (list, tuple)):
            return None
        following = []
        for operation in operations:
            if not isinstance(operation, dict):
                return None
            carried = operation.get('carry')
            if carried is not None:
                if not isinstance(carried, int) or isinstance(carried, bool):
                    return None
                if not 0 <= carried < len(current):
                    return None
                row = current[carried]
                if row[0][variable] != 0:
                    return None
                following.append((list(row[0]), row[1]))
                continue
            upper_index = operation.get('upper')
            lower_index = operation.get('lower')
            if not all(
                isinstance(index, int) and not isinstance(index, bool)
                and 0 <= index < len(current)
                for index in (upper_index, lower_index)
            ):
                return None
            upper_row = current[upper_index]
            lower_row = current[lower_index]
            combined = _eliminated_row(upper_row, lower_row, variable)
            if combined is None:
                return None
            return upper_row, lower_row, variable, combined
        current = following
    return None


def _verify_subdivision_history_linkage(inputs, base_certificate, errors):
    """Verify the exact nesting of a PSS/PPS history chain, when present.

    Re-checks every consecutive pair of the base history bounds through the
    registered refinement helper as singleton families. Histories that rely
    on the tolerance slack (legal per the base spec, e.g. PPS runs) skip the
    linkage silently: the base tolerance check governs those, and the
    contract stays valid. Applies only when the base proof is accepted.
    """
    if inputs.get('history_nesting_linkage') is not True:
        errors.append('history nesting linkage flag is not true')
        return False
    base_proof = getattr(base_certificate, 'proof', None)
    base_inputs = (
        base_proof.get('inputs') if isinstance(base_proof, dict) else None
    )
    if not isinstance(base_inputs, dict):
        errors.append('history nesting linkage has no base proof inputs')
        return False
    history = base_inputs.get('history_bounds')
    if not isinstance(history, (list, tuple)) or not history:
        errors.append('history nesting linkage has no history bounds')
        return False
    for previous, current in zip(history, history[1:]):
        ok, _final, _pair_errors = subdivision_refinement_hull_bound(
            [previous], [current], [0]
        )
        if not ok:
            return True
    return True


def _verify_rohn_fm_step_linkage(inputs, base_certificate, errors):
    """Verify the first elimination step of a Rohn infeasible witness.

    Re-derives the first combined Fourier--Motzkin step from the base proof
    and checks it through the registered step-soundness checker. Applies
    only to infeasible witnesses with a combined operation; point witnesses
    and combination-free traces skip silently. Full-trace soundness,
    extremal hull and enumeration completeness remain external.
    """
    if inputs.get('fm_step_linkage') is not True:
        errors.append('fm step linkage flag is not true')
        return False
    base_proof = getattr(base_certificate, 'proof', None)
    if not isinstance(base_proof, dict):
        errors.append('fm step linkage has no base proof')
        return False
    base_inputs = base_proof.get('inputs')
    witness = base_proof.get('witness')
    if not isinstance(base_inputs, dict) or not isinstance(witness, dict):
        errors.append('fm step linkage has no base proof inputs')
        return False
    if witness.get('kind') != 'infeasible':
        return True
    center = _rational_matrix(base_inputs.get('center_matrix'))
    radius = _rational_matrix(base_inputs.get('radius_matrix'))
    rhs_center = _rational_vector(base_inputs.get('rhs_center'))
    rhs_radius = _rational_vector(base_inputs.get('rhs_radius'))
    raw_pattern = _rational_vector(base_inputs.get('sign_pattern'))
    if (
        center is None or radius is None or rhs_center is None
        or rhs_radius is None or raw_pattern is None
    ):
        errors.append('fm step linkage base inputs are not finite')
        return False
    dimension = len(center)
    sign_pattern = [int(value) for value in raw_pattern]
    constraints = _exact_orthant_constraints(
        center, radius, rhs_center, rhs_radius, sign_pattern,
        base_inputs.get('solution_set_kind'),
    )
    first = _first_combined_elimination_step(
        constraints, witness.get('trace'), dimension
    )
    if first is None:
        return True
    upper_row, lower_row, variable, combined = first
    specification = _FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_SPEC
    step_inputs = {
        'theorem_name': specification['theorem_name'],
        'external_hypotheses': list(specification['external_hypotheses']),
        'checked_facts': list(specification['checked_facts']),
        'excluded_claims': list(specification['excluded_claims']),
        'conclusion': specification['conclusion'],
        'upper_coefficients': [str(value) for value in upper_row[0]],
        'lower_coefficients': [str(value) for value in lower_row[0]],
        'upper_bound': str(upper_row[1]),
        'lower_bound': str(lower_row[1]),
        'derived_coefficients': [str(value) for value in combined[0]],
        'derived_bound': str(combined[1]),
        'pivot_index': variable,
        'step_soundness_holds': True,
    }
    step_certificate = Certificate(
        claim=FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
        proof={'inputs': step_inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(step_inputs),
    )
    report = check_fourier_motzkin_step_soundness_core_proof(
        step_certificate
    )
    errors.extend(report.errors)
    return bool(report) and not report.errors


def _verify_jansson_batch_linkage(inputs, base_certificate, errors):
    """Verify the feasible witness points of a checked-cell prefix in batch.

    Collects the point witnesses of all feasible cells from the base proof
    and re-checks their Oettli residual inequalities through
    ``oettli_batch_residual_bound``. Cell systems coincide by base
    verification (system hash), so the first feasible cell supplies the
    system. Prefixes without feasible point cells skip silently.
    Characterization and sign-pattern coverage remain external hypotheses.
    """
    if inputs.get('cell_points_batch_linkage') is not True:
        errors.append('cell points batch linkage flag is not true')
        return False
    base_proof = getattr(base_certificate, 'proof', None)
    base_inputs = (
        base_proof.get('inputs') if isinstance(base_proof, dict) else None
    )
    if not isinstance(base_inputs, dict):
        errors.append('cell points batch linkage has no base proof inputs')
        return False
    documents = base_inputs.get('cell_certificates')
    if not isinstance(documents, (list, tuple)):
        errors.append('cell points batch linkage has no cell certificates')
        return False
    system = None
    points = []
    for document in documents:
        if not isinstance(document, dict):
            errors.append('cell points batch linkage found no cell document')
            return False
        cell_proof = document.get('proof')
        if not isinstance(cell_proof, dict):
            errors.append('cell points batch linkage found no cell proof')
            return False
        cell_inputs = cell_proof.get('inputs')
        witness = cell_proof.get('witness')
        if not isinstance(cell_inputs, dict) or not isinstance(witness, dict):
            errors.append('cell points batch linkage found no cell inputs')
            return False
        if witness.get('kind') != 'point':
            continue
        point = witness.get('point')
        if not isinstance(point, (list, tuple)):
            errors.append('cell points batch linkage found no point witness')
            return False
        if system is None:
            system = (
                cell_inputs.get('center_matrix'),
                cell_inputs.get('radius_matrix'),
                cell_inputs.get('rhs_center'),
                cell_inputs.get('rhs_radius'),
            )
        points.append(list(point))
    if not points:
        return True
    assert system is not None
    ok, _per_point, linkage_errors = oettli_batch_residual_bound(
        system[0], system[1], system[2], system[3], points, '0'
    )
    errors.extend(linkage_errors)
    return bool(ok) and not linkage_errors


def _verify_formal_ae_core_linkage(inputs, base_certificate, errors):
    """Verify the base facts through the registered formal AE core checker.

    Builds an in-memory core certificate from ``formal_ae_proof_facts`` and
    runs the registered ``check_formal_ae_core_proof`` on it, binding the
    base inline column classifier to the core implementation. Applies only
    when the base proof is accepted with zero residual tolerance. Success is
    the absence of sub-checker errors; maximality flags belong to the
    contract conclusion, not to this recomputation.
    """
    if inputs.get('formal_ae_core_linkage') is not True:
        errors.append('formal ae core linkage flag is not true')
        return False
    base_proof = getattr(base_certificate, 'proof', None)
    base_inputs = (
        base_proof.get('inputs') if isinstance(base_proof, dict) else None
    )
    if not isinstance(base_inputs, dict):
        errors.append('formal ae core linkage has no base proof inputs')
        return False
    facts = formal_ae_proof_facts(base_inputs)
    if facts.get('errors'):
        errors.append('formal ae core linkage found no base facts')
        return False
    if facts.get('tolerance') != 0:
        return True
    characteristic = facts.get('characteristic_matrix')
    characteristic_rhs = facts.get('characteristic_rhs')
    solution = facts.get('solution')
    products = facts.get('products')
    conditions = facts.get('column_conditions')
    if (
        not isinstance(characteristic, (list, tuple)) or not characteristic
        or not isinstance(characteristic_rhs, (list, tuple))
        or not isinstance(solution, (list, tuple))
        or not isinstance(products, (list, tuple))
        or not isinstance(conditions, (list, tuple))
    ):
        errors.append('formal ae core linkage found no base facts')
        return False
    dimension = len(solution)
    columns = len(conditions)
    if (
        dimension == 0
        or any(len(row) != columns for row in characteristic)
        or len(characteristic_rhs) != len(characteristic)
        or len(products) != len(characteristic)
    ):
        errors.append('formal ae core linkage dimensions are inconsistent')
        return False

    def _pair_str(pair):
        return [str(pair[0]), str(pair[1])]

    step_inputs = {
        'theorem_name': _FORMAL_AE_CORE_SPEC['theorem_name'],
        'external_hypotheses': list(_FORMAL_AE_CORE_SPEC['external_hypotheses']),
        'checked_facts': list(_FORMAL_AE_CORE_SPEC['checked_facts']),
        'excluded_claims': list(_FORMAL_AE_CORE_SPEC['excluded_claims']),
        'conclusion': _FORMAL_AE_CORE_SPEC['conclusion'],
        'characteristic_matrix_endpoints': [
            [_pair_str(entry) for entry in row] for row in characteristic
        ],
        'rhs_endpoints': [_pair_str(pair) for pair in characteristic_rhs],
        'formal_solution_endpoints': [_pair_str(pair) for pair in solution],
        'product_endpoints': [_pair_str(pair) for pair in products],
        'residual_endpoints': [
            [
                str(abs(products[row][0] - characteristic_rhs[row][0])),
                str(abs(products[row][1] - characteristic_rhs[row][1])),
            ]
            for row in range(len(characteristic))
        ],
        'tolerance': '0',
        'column_tags': list(conditions),
        'column_maximality_holds': [item is not None for item in conditions],
        'zero_residual_holds': bool(facts.get('is_formal_solution')),
        'row_formal_holds': all(
            products[row] == characteristic_rhs[row]
            for row in range(len(characteristic))
        ),
        'formal_solution_is_proper': bool(facts.get('is_proper')),
        'column_tag_soundness_holds': all(item is not None for item in conditions),
    }
    step_certificate = Certificate(
        claim=FORMAL_AE_CORE_CLAIM,
        proof={'inputs': step_inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(step_inputs),
    )
    report = check_formal_ae_core_proof(step_certificate)
    errors.extend(str(item) for item in report.errors)
    return not report.errors


def _verify_oettli_batch_linkage(inputs, base_certificate, errors):
    """Verify the singleton batch linkage of an Oettli membership contract.

    Re-checks the base contract's candidate point through
    ``oettli_batch_residual_bound`` on the base exact data. Runs only when
    the base proof is accepted: without the recomputed inequality there is
    no batch hypothesis to link. Oettli characterization and serialized
    system data remain external hypotheses of the contract.
    """
    if inputs.get('oettli_batch_linkage') is not True:
        errors.append('oettli batch linkage flag is not true')
        return False
    base_proof = getattr(base_certificate, 'proof', None)
    base_inputs = (
        base_proof.get('inputs') if isinstance(base_proof, dict) else None
    )
    if not isinstance(base_inputs, dict):
        errors.append('oettli batch linkage has no base proof inputs')
        return False
    point_raw = base_inputs.get('point')
    if not isinstance(point_raw, (list, tuple)):
        errors.append('oettli batch linkage point is not a vector')
        return False
    ok, _per_point, linkage_errors = oettli_batch_residual_bound(
        base_inputs.get('center_matrix'),
        base_inputs.get('radius_matrix'),
        base_inputs.get('rhs_center'),
        base_inputs.get('rhs_radius'),
        [list(point_raw)],
        base_inputs.get('tolerance'),
    )
    errors.extend(linkage_errors)
    return bool(ok) and not linkage_errors


def _verify_krawczyk_affine_linkage(inputs, base_certificate, errors):
    """Verify the affine nesting linkage of a Krawczyk uniqueness contract.

    Re-derives the canonical instance from the base proof — translation
    ``t = center + midpoint(residual)``, zero matrix, base box — and checks
    the declared translation against it exactly before running
    ``affine_nstep_nesting_bound``. Fixed-point existence, convergence
    rates and true Jacobian enclosure remain external hypotheses of the
    contract.
    """
    if inputs.get('affine_linkage') is not True:
        errors.append('affine linkage flag is not true')
        return False
    base_proof = getattr(base_certificate, 'proof', None)
    base_inputs = (
        base_proof.get('inputs') if isinstance(base_proof, dict) else None
    )
    if not isinstance(base_inputs, dict):
        errors.append('affine linkage has no base proof inputs')
        return False
    center_raw = base_inputs.get('center')
    residual_raw = base_inputs.get('residual_center')
    box_raw = base_inputs.get('box')
    if not isinstance(center_raw, (list, tuple)) \
            or not isinstance(residual_raw, (list, tuple)):
        errors.append('affine linkage base inputs are not vectors')
        return False
    pairs = _fraction_interval_vector(box_raw)
    residual_pairs = _fraction_interval_vector(residual_raw)
    if pairs is None or residual_pairs is None:
        errors.append('affine linkage base boxes are not rational intervals')
        return False
    dimension = len(pairs)
    if len(center_raw) != dimension or len(residual_pairs) != dimension:
        errors.append('affine linkage base dimensions are inconsistent')
        return False
    center = [_fraction(value) for value in center_raw]
    if any(value is None for value in center):
        errors.append('affine linkage center is not finite')
        return False
    assert all(value is not None for value in center)
    expected_translation = [
        center[index]
        + (residual_pairs[index][0] + residual_pairs[index][1]) / 2
        for index in range(dimension)
    ]
    declared = _parse_rational_vector(inputs.get('affine_translation'))
    if declared is None or len(declared) != dimension:
        errors.append('affine linkage translation is not a rational vector')
        return False
    for index in range(dimension):
        if declared[index] != expected_translation[index]:
            errors.append(
                'affine linkage translation does not match the base proof'
            )
            return False
    steps_raw = inputs.get('affine_step_count')
    if type(steps_raw) is not int or steps_raw < 0:
        errors.append('affine linkage step count is not a nonnegative int')
        return False
    zeros = [[Fraction(0)] * dimension for _ in range(dimension)]
    lower = [pair[0] for pair in pairs]
    upper = [pair[1] for pair in pairs]
    ok, _final, linkage_errors = affine_nstep_nesting_bound(
        zeros, expected_translation, lower, upper, steps_raw
    )
    errors.extend(linkage_errors)
    return bool(ok) and not linkage_errors


_PRECONDITIONING_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'preconditioning_weighted_core',
    'external_hypotheses': (),
    'checked_facts': (
        'nonnegative_matrix_recomputed',
        'collatz_vector_bound_recomputed',
        'weighted_endpoint_bounds_recomputed',
    ),
    'excluded_claims': (
        'collatz_wielandt_spectral_theorem',
        'preconditioner_applicability',
        'solution_set_preservation',
        'compiled_kernel_verification',
    ),
    'conclusion': 'bounded_vector_maps_into_scaled_box',
}

_PRECONDITIONING_ITERATE_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'preconditioning_weighted_iterate',
    'external_hypotheses': (),
    'checked_facts': (
        'nonnegative_matrix_recomputed',
        'collatz_vector_bound_recomputed',
        'k_step_image_recomputed',
        'k_step_contraction_bound_recomputed',
    ),
    'excluded_claims': (
        'collatz_wielandt_spectral_theorem',
        'gelfand_spectral_radius_formula',
        'preconditioner_applicability',
        'solution_set_preservation',
        'compiled_kernel_verification',
    ),
    'conclusion': 'k_step_image_maps_into_scaled_box',
}

_AFFINE_NSTEP_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'affine_iteration_nsteps',
    'external_hypotheses': (),
    'checked_facts': (
        'nonnegative_matrix_recomputed',
        'box_order_recomputed',
        'affine_n_step_nesting_recomputed',
        'nesting_chain_flag_recomputed',
    ),
    'excluded_claims': (
        'fixed_point_existence',
        'global_uniqueness_outside_the_box',
        'true_jacobian_enclosure',
        'iteration_convergence_rate',
        'krawczyk_operator_instantiation',
        'compiled_kernel_verification',
    ),
    'conclusion': 'affine_iterate_chain_nests_stepwise',
}

_KRAWCZYK_NSTEP_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'krawczyk_iteration_nsteps',
    'external_hypotheses': (),
    'checked_facts': (
        'nonnegative_matrix_recomputed',
        'box_order_recomputed',
        'n_step_nesting_recomputed',
        'nesting_chain_flag_recomputed',
    ),
    'excluded_claims': (
        'fixed_point_existence',
        'global_uniqueness_outside_the_box',
        'true_jacobian_enclosure',
        'iteration_convergence_rate',
        'compiled_kernel_verification',
    ),
    'conclusion': 'iterate_chain_nests_stepwise',
}

_KRAWCZYK_ITERATION_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'krawczyk_iteration_core',
    'external_hypotheses': (),
    'checked_facts': (
        'nonnegative_matrix_recomputed',
        'box_order_recomputed',
        'image_inclusion_recomputed',
        'iteration_stability_recomputed',
    ),
    'excluded_claims': (
        'fixed_point_existence',
        'global_uniqueness_outside_the_box',
        'true_jacobian_enclosure',
        'compiled_kernel_verification',
    ),
    'conclusion': 'monotone_enclosure_iteration_refines_itself',
}

_OETTLI_BATCH_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'oettli_united_residual_batch',
    'external_hypotheses': (),
    'checked_facts': (
        'nonnegative_radii_recomputed',
        'batch_points_recomputed',
        'per_point_residuals_recomputed',
        'batch_residual_flag_recomputed',
    ),
    'excluded_claims': (
        'full_oettli_equivalence',
        'perturbed_system_witness_constructed',
        'lp_solver_verification',
        'nonzero_tolerance_membership',
        'candidate_enumeration_completeness',
        'compiled_kernel_verification',
    ),
    'conclusion': 'batch_residual_inequality_holds_for_every_point',
}

_OETTLI_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'oettli_united_residual_necessary',
    'external_hypotheses': (),
    'checked_facts': (
        'nonnegative_radii_recomputed',
        'united_kind_with_zero_tolerance_recomputed',
        'residual_recomputed_from_rational_inputs',
        'weighted_radius_recomputed',
        'residual_bound_flag_recomputed',
    ),
    'excluded_claims': (
        'full_oettli_equivalence',
        'perturbed_system_witness_constructed',
        'lp_solver_verification',
        'nonzero_tolerance_membership',
        'compiled_kernel_verification',
    ),
    'conclusion': 'united_residual_inequality_holds_for_every_row',
}

_FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'fourier_motzkin_elimination_step_sound',
    'external_hypotheses': (),
    'checked_facts': (
        'pivot_signs_recomputed',
        'eliminated_row_recomputed',
        'eliminated_bound_recomputed',
        'step_soundness_flag_recomputed',
    ),
    'excluded_claims': (
        'multi_step_elimination_trace_soundness',
        'complete_orthant_enumeration',
        'full_subdivision_hull_guarantee',
        'jansson_graph_guarantee',
        'lp_solver_verification',
        'compiled_kernel_verification',
    ),
    'conclusion': 'elimination_step_preserves_satisfying_points',
}

_ORTHANT_ELIMINATION_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'fourier_motzkin_one_step_contradiction_excludes_point',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_constraint_shapes_recomputed',
        'elimination_signs_recomputed',
        'derived_constraint_recomputed',
        'zero_row_negative_bound_recomputed',
        'contradiction_flag_recomputed',
    ),
    'excluded_claims': (
        'complete_orthant_enumeration',
        'multi_step_elimination_trace_verification',
        'full_subdivision_hull_guarantee',
        'jansson_graph_guarantee',
        'compiled_kernel_verification',
    ),
    'conclusion': 'one_step_contradiction_excludes_common_solution',
}

_ELIMINATION_TRACE_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'elimination_trace_contradiction_excludes_point',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_initial_constraints_recomputed',
        'elimination_operations_recomputed',
        'final_contradiction_row_recomputed',
        'trace_contradiction_flag_recomputed',
    ),
    'excluded_claims': (
        'complete_orthant_enumeration',
        'full_subdivision_hull_guarantee',
        'jansson_graph_guarantee',
        'lp_solver_verification',
        'compiled_kernel_verification',
    ),
    'conclusion': 'trace_contradiction_excludes_initial_satisfying_point',
}

_SUBDIVISION_HULL_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'subdivision_hull_inclusion_core',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_cell_boxes_recomputed',
        'componentwise_family_hull_recomputed',
        'cell_union_hull_inclusion_recomputed',
        'interior_split_subset_recomputed',
        'split_box_order_recomputed',
    ),
    'excluded_claims': (
        'full_subdivision_hull_guarantee',
        'solution_set_soundness_of_cells',
        'pss_pps_width_optimality',
        'convergence_rate',
        'jansson_graph_guarantee',
        'compiled_kernel_verification',
    ),
    'conclusion': 'cell_union_included_in_hull_and_split_preserves_inclusion',
}


_FORMAL_AE_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'formal_ae_inner_maximality_core',
    'external_hypotheses': (),
    'checked_facts': (
        'characteristic_matrix_and_rhs_recomputed',
        'kaucher_product_endpoints_recomputed',
        'zero_residual_iff_row_formal_equation_checked',
        'formal_solution_properness_checked',
        'column_tags_recomputed',
        'column_maximality_flags_recomputed',
    ),
    'excluded_claims': (
        'ae_solution_set_inclusion',
        'maximal_inner_estimate_of_solution_set',
        'shary_theorem_11_2_2',
        'shary_theorem_11_4_2',
        'coefficient_and_rhs_quantifier_semantics',
        'nonzero_residual_tolerance',
        'lp_solver_verification',
        'jansson_graph_guarantee',
        'compiled_kernel_verification',
    ),
    'conclusion': 'zero_residual_formal_equation_and_algebraic_column_tags',
}


_BRIDGE_CASE_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'bridge_case_rational_enclosure_core',
    'batch_theorem_name': 'bridge_case_rational_enclosure_batch_core',
    'external_hypotheses': (),
    'checked_facts': (
        'bridge_case_tag_recomputed',
        'rational_endpoint_shapes_recomputed',
        'exact_endpoints_recomputed_from_rational_rule',
        'declared_exact_endpoints_match_recomputed',
        'observed_endpoints_finite_and_ordered',
        'rational_enclosure_recomputed',
        'enclosure_flag_recomputed',
        'bridge_case_batch_recomputed',
        'all_cases_hold_flag_recomputed',
    ),
    'excluded_claims': (
        'verified_compiled_kernel',
        'IEEE_754_rounding',
        'Cython_extension_conformance',
        'compiled_binary64_conformance',
        'extracted_c_binary_conformance',
        'compiled_fenv_conformance',
        'verified_libm_conformance',
        'compiler_flags_conformance',
        'observed_endpoints_produced_by_the_declared_binary',
        'machine_checked_series_remainders',
        'global_argument_reduction',
        'full_binary64_coverage',
    ),
    'conclusion': (
        'recorded_rational_case_endpoints_enclose_the_recomputed_exact_endpoints'
    ),
}


def preconditioning_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the machine-checked preconditioning core."""
    return dict(_PRECONDITIONING_CORE_SPEC)


def preconditioning_iterate_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the machine-checked k-step contraction core."""
    return dict(_PRECONDITIONING_ITERATE_CORE_SPEC)


def affine_nstep_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the machine-checked affine nesting core."""
    return dict(_AFFINE_NSTEP_CORE_SPEC)


def krawczyk_nstep_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the machine-checked n-step nesting core."""
    return dict(_KRAWCZYK_NSTEP_CORE_SPEC)


def krawczyk_iteration_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the machine-checked Krawczyk iteration core."""
    return dict(_KRAWCZYK_ITERATION_CORE_SPEC)


def oettli_batch_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the machine-checked Oettli batch core."""
    return dict(_OETTLI_BATCH_CORE_SPEC)


def oettli_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the machine-checked Oettli core."""
    return dict(_OETTLI_CORE_SPEC)


def fourier_motzkin_step_soundness_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the machine-checked FM step-soundness core."""
    return dict(_FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_SPEC)


def orthant_elimination_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the orthant elimination contradiction core."""
    return dict(_ORTHANT_ELIMINATION_CORE_SPEC)


def elimination_trace_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the multi-step elimination trace core."""
    return dict(_ELIMINATION_TRACE_CORE_SPEC)


def subdivision_hull_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the subdivision hull inclusion core."""
    return dict(_SUBDIVISION_HULL_CORE_SPEC)


def formal_ae_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the formal AE residual/column core."""
    return dict(_FORMAL_AE_CORE_SPEC)


def bridge_case_core_spec_facts() -> Dict[str, Any]:
    """Return the public spec of the recorded bridge-case enclosure core."""
    return dict(_BRIDGE_CASE_CORE_SPEC)


def solver_core_contract_facts(claim: str) -> Optional[Dict[str, Any]]:
    """Return the public spec of a machine-checked solver core contract."""
    specifications = {
        PRECONDITIONING_CORE_CLAIM: _PRECONDITIONING_CORE_SPEC,
        PRECONDITIONING_ITERATE_CORE_CLAIM: _PRECONDITIONING_ITERATE_CORE_SPEC,
        KRAWCZYK_ITERATION_CORE_CLAIM: _KRAWCZYK_ITERATION_CORE_SPEC,
        KRAWCZYK_NSTEP_CORE_CLAIM: _KRAWCZYK_NSTEP_CORE_SPEC,
        AFFINE_NSTEP_CORE_CLAIM: _AFFINE_NSTEP_CORE_SPEC,
        OETTLI_CORE_CLAIM: _OETTLI_CORE_SPEC,
        OETTLI_BATCH_CORE_CLAIM: _OETTLI_BATCH_CORE_SPEC,
        ORTHANT_ELIMINATION_CORE_CLAIM: _ORTHANT_ELIMINATION_CORE_SPEC,
        FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM: (
            _FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_SPEC
        ),
        ELIMINATION_TRACE_CORE_CLAIM: _ELIMINATION_TRACE_CORE_SPEC,
        SUBDIVISION_HULL_CORE_CLAIM: _SUBDIVISION_HULL_CORE_SPEC,
        FORMAL_AE_CORE_CLAIM: _FORMAL_AE_CORE_SPEC,
    }
    specification = specifications.get(claim)
    return dict(specification) if specification is not None else None


def _parse_rational_matrix(value: Any) -> Optional[List[List[Fraction]]]:
    if not isinstance(value, list):
        return None
    matrix: List[List[Fraction]] = []
    for row in value:
        if not isinstance(row, list):
            return None
        parsed_row = [_fraction(item) for item in row]
        if any(item is None for item in parsed_row):
            return None
        matrix.append([item for item in parsed_row if item is not None])
    return matrix


def _parse_rational_vector(value: Any) -> Optional[List[Fraction]]:
    if not isinstance(value, list):
        return None
    parsed = [_fraction(item) for item in value]
    if any(item is None for item in parsed):
        return None
    return [item for item in parsed if item is not None]


def _check_declared_core_contract_fields(
    inputs: Dict[str, Any], specification: Dict[str, Any], errors: List[str]
) -> None:
    for field, expected in specification.items():
        declared = inputs.get(field)
        if isinstance(expected, tuple):
            if (
                not isinstance(declared, (list, tuple))
                or tuple(declared) != expected
            ):
                errors.append(f'{field} does not match the solver core contract')
        elif declared != expected:
            errors.append(f'{field} does not match the solver core contract')


def check_preconditioning_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the rational Collatz-bound contraction core."""
    envelope = check_certificate(
        certificate, PRECONDITIONING_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _PRECONDITIONING_CORE_SPEC, errors
    )

    matrix = _parse_rational_matrix(inputs.get('matrix'))
    vector = _parse_rational_vector(inputs.get('positive_vector'))
    bounded = _parse_rational_vector(inputs.get('bounded_vector'))
    radius = _fraction(inputs.get('radius'))
    if matrix is None or vector is None or bounded is None or radius is None:
        errors.append('the solver core inputs are not finite rationals')
        return CertificateCheck(False, tuple(errors), False)
    size = len(matrix)
    if (
        size == 0
        or len(vector) != size
        or len(bounded) != size
        or any(len(row) != size for row in matrix)
    ):
        errors.append('the solver core dimensions are inconsistent')
        return CertificateCheck(False, tuple(errors), False)
    if radius < 0:
        errors.append('the Collatz radius is negative')
    if any(value <= 0 for value in vector):
        errors.append('the Collatz vector is not positive')
    if any(value < 0 for row in matrix for value in row):
        errors.append('the core matrix is not nonnegative')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    for index in range(size):
        weighted = sum(
            matrix[index][column] * vector[column] for column in range(size)
        )
        image = sum(
            matrix[index][column] * bounded[column] for column in range(size)
        )
        limit = radius * vector[index]
        if weighted > limit:
            errors.append(f'Collatz bound fails at index {index}')
        if image < -limit or image > limit:
            errors.append(f'weighted contraction fails at index {index}')
    if inputs.get('weighted_contraction') is not True:
        errors.append('weighted contraction flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def check_preconditioning_iterate_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the rational k-step Collatz contraction core.

    This is the certificate checker for
    ``SolverContractCore.preconditioning_weighted_iterate``. It proves no
    spectral-radius, Collatz-Wielandt, Gelfand, preconditioner applicability
    or solution-set claim; those remain excluded.
    """
    envelope = check_certificate(
        certificate, PRECONDITIONING_ITERATE_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _PRECONDITIONING_ITERATE_CORE_SPEC, errors
    )
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    ok, _image, kstep_errors = collatz_kstep_contraction_bound(
        inputs.get('matrix'),
        inputs.get('positive_vector'),
        inputs.get('radius'),
        inputs.get('bounded_vector'),
        inputs.get('steps'),
    )
    errors.extend(kstep_errors)
    if errors:
        return CertificateCheck(False, tuple(errors), ok)
    if inputs.get('k_step_contraction') is not True:
        errors.append('k-step contraction flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def collatz_kstep_contraction_bound(matrix: Any, positive_vector: Any,
                                   radius: Any, bounded_vector: Any,
                                   steps: Any) -> Tuple[bool, Optional[Tuple[Fraction, ...]], Tuple[str, ...]]:
    """Recompute the rational k-step Collatz contraction bound.

    This is the executable counterpart of
    ``SolverContractCore.preconditioning_weighted_iterate``: given a
    nonnegative rational matrix ``C``, a positive rational vector ``v``, a
    positive rational radius ``r``, a vector ``x`` with ``|x| <= v`` and an
    exact step count ``k >= 0``, it recomputes ``C^k * x`` and checks
    ``|image_i| <= r^k * v_i`` for every ``i``.

    It proves no spectral-radius, Collatz-Wielandt, preconditioner
    applicability or solution-set claim; those remain external hypotheses of
    ``solver.theorem.preconditioning_section_7_5.v1``. It is a pure helper
    (not a new claim/checker ID) used by the WP-L4-1 slice tests.
    """
    errors: List[str] = []
    if type(matrix) is not list or type(positive_vector) is not list \
            or type(bounded_vector) is not list:
        return False, None, ('the k-step inputs are not plain lists',)
    if type(steps) is not int or steps < 0:
        return False, None, ('the k-step count is not a nonnegative int',)
    parsed_matrix = _parse_rational_matrix(matrix)
    parsed_vector = _parse_rational_vector(positive_vector)
    parsed_bounded = _parse_rational_vector(bounded_vector)
    parsed_radius = _fraction(radius)
    if parsed_matrix is None or parsed_vector is None \
            or parsed_bounded is None or parsed_radius is None:
        return False, None, ('the k-step inputs are not finite rationals',)
    size = len(parsed_matrix)
    if (
        size == 0
        or len(parsed_vector) != size
        or len(parsed_bounded) != size
        or any(len(row) != size for row in parsed_matrix)
    ):
        return False, None, ('the k-step dimensions are inconsistent',)
    if parsed_radius <= 0:
        errors.append('the k-step radius is not positive')
    if any(value <= 0 for value in parsed_vector):
        errors.append('the k-step vector is not positive')
    if any(value < 0 for row in parsed_matrix for value in row):
        errors.append('the k-step matrix is not nonnegative')
    if errors:
        return False, None, tuple(errors)
    for index in range(size):
        weighted = sum(
            parsed_matrix[index][column] * parsed_vector[column]
            for column in range(size)
        )
        if weighted > parsed_radius * parsed_vector[index]:
            errors.append(f'Collatz bound fails at index {index}')
    if errors:
        return False, None, tuple(errors)
    current = list(parsed_bounded)
    for _ in range(steps):
        current = [
            sum(parsed_matrix[index][column] * current[column]
                for column in range(size))
            for index in range(size)
        ]
    scale = parsed_radius ** steps
    for index in range(size):
        limit = scale * parsed_vector[index]
        if current[index] < -limit or current[index] > limit:
            errors.append(f'k-step contraction fails at index {index}')
    if errors:
        return False, None, tuple(errors)
    return True, tuple(current), ()


def affine_nstep_nesting_bound(matrix_M: Any, translation_t: Any,
                             box_lower: Any, box_upper: Any,
                             steps: Any) -> Tuple[bool, Optional[Tuple[Tuple[Fraction, ...], Tuple[Fraction, ...]]], Tuple[str, ...]]:
    """Recompute the rational n-step nesting chain of an affine box map.

    This is the executable counterpart of
    ``SolverContractCore.affine_iteration_nsteps``: given a nonnegative
    rational matrix ``M``, a rational translation ``t``, an ordered rational
    box and an exact step count ``k >= 0``, it recomputes the iterates
    ``A^0 X ... A^k X`` of ``A(X) = t + M*X`` and checks every consecutive
    nesting ``A^(i+1) X ⊆ A^i X`` componentwise.

    The linear ``applyBox`` cores do not cover this case: substituting an
    affine operator into the linear lemma would be unsound. This helper
    proves no fixed-point existence, convergence rate, true Jacobian
    enclosure or compiled execution; those remain excluded. It is a pure
    helper (not a new claim/checker ID) used by the WP-L4-1 slice 6 tests.
    """
    errors: List[str] = []
    if type(matrix_M) is not list or type(translation_t) is not list \
            or type(box_lower) is not list or type(box_upper) is not list:
        return False, None, ('the affine n-step inputs are not plain lists',)
    if type(steps) is not int or steps < 0:
        return False, None, ('the affine n-step count is not a nonnegative int',)
    parsed_matrix = _parse_rational_matrix(matrix_M)
    parsed_translation = _parse_rational_vector(translation_t)
    parsed_lower = _parse_rational_vector(box_lower)
    parsed_upper = _parse_rational_vector(box_upper)
    if parsed_matrix is None or parsed_translation is None \
            or parsed_lower is None or parsed_upper is None:
        return False, None, ('the affine n-step inputs are not finite rationals',)
    size = len(parsed_matrix)
    if (
        size == 0
        or len(parsed_translation) != size
        or len(parsed_lower) != size
        or len(parsed_upper) != size
        or any(len(row) != size for row in parsed_matrix)
    ):
        return False, None, ('the affine n-step dimensions are inconsistent',)
    if any(value < 0 for row in parsed_matrix for value in row):
        return False, None, ('the affine n-step matrix is not nonnegative',)
    if any(parsed_lower[index] > parsed_upper[index] for index in range(size)):
        return False, None, ('the affine n-step box endpoints are not ordered',)
    lower = list(parsed_lower)
    upper = list(parsed_upper)
    for _step in range(steps):
        image_lower = [
            parsed_translation[index] + sum(
                parsed_matrix[index][column] * lower[column]
                for column in range(size))
            for index in range(size)
        ]
        image_upper = [
            parsed_translation[index] + sum(
                parsed_matrix[index][column] * upper[column]
                for column in range(size))
            for index in range(size)
        ]
        for index in range(size):
            if lower[index] > image_lower[index]:
                errors.append(
                    f'affine n-step nesting fails at step {_step} index {index} (lower)'
                )
            if image_upper[index] > upper[index]:
                errors.append(
                    f'affine n-step nesting fails at step {_step} index {index} (upper)'
                )
        if errors:
            return False, None, tuple(errors)
        lower, upper = image_lower, image_upper
    return True, (tuple(lower), tuple(upper)), ()


def krawczyk_nstep_nesting_bound(matrix: Any, box_lower: Any, box_upper: Any,
                               steps: Any) -> Tuple[bool, Optional[Tuple[Tuple[Fraction, ...], Tuple[Fraction, ...]]], Tuple[str, ...]]:
    """Recompute the rational n-step nesting chain of a nonnegative box map.

    This is the executable counterpart of
    ``SolverContractCore.krawczyk_iteration_nsteps``: given a nonnegative
    rational matrix ``C``, an ordered rational box and an exact step count
    ``k >= 0``, it recomputes the iterates ``F^0 X ... F^k X`` and checks
    every consecutive nesting ``F^(i+1) X ⊆ F^i X`` componentwise.

    It proves no fixed-point existence, convergence rate, true Jacobian
    enclosure or compiled execution; those remain excluded. It is a pure
    helper (not a new claim/checker ID) used by the WP-L4-1 slice 4 tests.
    """
    errors: List[str] = []
    if type(matrix) is not list or type(box_lower) is not list \
            or type(box_upper) is not list:
        return False, None, ('the n-step inputs are not plain lists',)
    if type(steps) is not int or steps < 0:
        return False, None, ('the n-step count is not a nonnegative int',)
    parsed_matrix = _parse_rational_matrix(matrix)
    parsed_lower = _parse_rational_vector(box_lower)
    parsed_upper = _parse_rational_vector(box_upper)
    if parsed_matrix is None or parsed_lower is None or parsed_upper is None:
        return False, None, ('the n-step inputs are not finite rationals',)
    size = len(parsed_matrix)
    if (
        size == 0
        or len(parsed_lower) != size
        or len(parsed_upper) != size
        or any(len(row) != size for row in parsed_matrix)
    ):
        return False, None, ('the n-step dimensions are inconsistent',)
    if any(value < 0 for row in parsed_matrix for value in row):
        return False, None, ('the n-step matrix is not nonnegative',)
    if any(parsed_lower[index] > parsed_upper[index] for index in range(size)):
        return False, None, ('the n-step box endpoints are not ordered',)
    lower = list(parsed_lower)
    upper = list(parsed_upper)
    for _step in range(steps):
        image_lower = [
            sum(parsed_matrix[index][column] * lower[column]
                for column in range(size))
            for index in range(size)
        ]
        image_upper = [
            sum(parsed_matrix[index][column] * upper[column]
                for column in range(size))
            for index in range(size)
        ]
        for index in range(size):
            if lower[index] > image_lower[index]:
                errors.append(
                    f'n-step nesting fails at step {_step} index {index} (lower)'
                )
            if image_upper[index] > upper[index]:
                errors.append(
                    f'n-step nesting fails at step {_step} index {index} (upper)'
                )
        if errors:
            return False, None, tuple(errors)
        lower, upper = image_lower, image_upper
    return True, (tuple(lower), tuple(upper)), ()


def check_krawczyk_iteration_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the rational monotone-box iteration core."""
    envelope = check_certificate(
        certificate, KRAWCZYK_ITERATION_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _KRAWCZYK_ITERATION_CORE_SPEC, errors
    )

    matrix = _parse_rational_matrix(inputs.get('matrix'))
    lower = _parse_rational_vector(inputs.get('box_lower'))
    upper = _parse_rational_vector(inputs.get('box_upper'))
    if matrix is None or lower is None or upper is None:
        errors.append('the solver core inputs are not finite rationals')
        return CertificateCheck(False, tuple(errors), False)
    size = len(matrix)
    if (
        size == 0
        or len(lower) != size
        or len(upper) != size
        or any(len(row) != size for row in matrix)
    ):
        errors.append('the solver core dimensions are inconsistent')
        return CertificateCheck(False, tuple(errors), False)
    if any(value < 0 for row in matrix for value in row):
        errors.append('the core matrix is not nonnegative')
    if any(lower[index] > upper[index] for index in range(size)):
        errors.append('the box endpoints are not ordered')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    image_lower = [
        sum(matrix[index][column] * lower[column] for column in range(size))
        for index in range(size)
    ]
    image_upper = [
        sum(matrix[index][column] * upper[column] for column in range(size))
        for index in range(size)
    ]
    second_lower = [
        sum(matrix[index][column] * image_lower[column] for column in range(size))
        for index in range(size)
    ]
    second_upper = [
        sum(matrix[index][column] * image_upper[column] for column in range(size))
        for index in range(size)
    ]
    for index in range(size):
        if lower[index] > image_lower[index] or image_upper[index] > upper[index]:
            errors.append(f'image inclusion fails at index {index}')
        if (
            image_lower[index] > second_lower[index]
            or second_upper[index] > image_upper[index]
        ):
            errors.append(f'iteration stability fails at index {index}')
    for flag in ('box_ordered', 'image_in_box', 'iteration_stable'):
        if inputs.get(flag) is not True:
            errors.append(f'{flag} is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def check_krawczyk_nstep_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the rational n-step nesting chain core.

    This is the certificate checker for
    ``SolverContractCore.krawczyk_iteration_nsteps``. It proves no
    fixed-point existence, convergence rate, true Jacobian enclosure or
    compiled execution; those remain excluded.
    """
    envelope = check_certificate(
        certificate, KRAWCZYK_NSTEP_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _KRAWCZYK_NSTEP_CORE_SPEC, errors
    )
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    ok, _final, chain_errors = krawczyk_nstep_nesting_bound(
        inputs.get('matrix'),
        inputs.get('box_lower'),
        inputs.get('box_upper'),
        inputs.get('steps'),
    )
    errors.extend(chain_errors)
    if errors:
        return CertificateCheck(False, tuple(errors), ok)
    if inputs.get('n_step_nesting') is not True:
        errors.append('n-step nesting flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def check_affine_nstep_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the rational affine n-step nesting chain core.

    This is the certificate checker for
    ``SolverContractCore.affine_iteration_nsteps``. It covers affine maps
    ``t + M*X`` with nonnegative ``M``, which the linear ``applyBox`` cores
    do not. It proves no fixed-point existence, convergence rate, true
    Jacobian enclosure, Krawczyk operator instantiation or compiled
    execution; those remain excluded.
    """
    envelope = check_certificate(
        certificate, AFFINE_NSTEP_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _AFFINE_NSTEP_CORE_SPEC, errors
    )
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    ok, _final, chain_errors = affine_nstep_nesting_bound(
        inputs.get('matrix'),
        inputs.get('translation'),
        inputs.get('box_lower'),
        inputs.get('box_upper'),
        inputs.get('steps'),
    )
    errors.extend(chain_errors)
    if errors:
        return CertificateCheck(False, tuple(errors), ok)
    if inputs.get('n_step_nesting') is not True:
        errors.append('n-step nesting flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def _check_one_oettli_batch_point(center, radius, rhs_center, rhs_radius,
                                  point, size, index, errors):
    """Recompute one Oettli residual bound; append row errors, return holds."""
    holds = True
    for row in range(size):
        residual = abs(
            sum(
                center[row][column] * point[column] for column in range(size)
            )
            - rhs_center[row]
        )
        weighted_radius = sum(
            radius[row][column] * abs(point[column]) for column in range(size)
        )
        if residual > weighted_radius + rhs_radius[row]:
            errors.append(
                f'batch residual bound fails at point {index} row {row}'
            )
            holds = False
    return holds


def oettli_batch_residual_bound(center_matrix: Any, radius_matrix: Any,
                                rhs_center: Any, rhs_radius: Any,
                                points: Any, tolerance: Any) -> Tuple[bool, Optional[Tuple[bool, ...]], Tuple[str, ...]]:
    """Recompute the Oettli residual bound for every candidate point.

    This is the executable counterpart of
    ``OettliCore.oettli_united_residual_batch`` restricted to the
    directly checkable conclusion: given the center system, radii,
    right-hand side, a list of candidate points and an exact zero tolerance,
    it reports per-point whether the united residual inequality holds on
    every row.

    It constructs no perturbed system, proves no Oettli converse, verifies
    no LP solver and allows no nonzero tolerance; those remain excluded.
    It is a pure helper (not a new claim/checker ID) used by the WP-L4-1
    slice 9 tests.
    """
    errors: List[str] = []
    if type(center_matrix) is not list or type(radius_matrix) is not list \
            or type(rhs_center) is not list or type(rhs_radius) is not list \
            or type(points) is not list:
        return False, None, ('the batch inputs are not plain lists',)
    parsed_tolerance = _fraction(tolerance)
    if parsed_tolerance is None:
        return False, None, ('the batch tolerance is not finite',)
    if parsed_tolerance != 0:
        return False, None, ('the batch core requires zero tolerance',)
    center = _parse_rational_matrix(center_matrix)
    radius = _parse_rational_matrix(radius_matrix)
    parsed_rhs_center = _parse_rational_vector(rhs_center)
    parsed_rhs_radius = _parse_rational_vector(rhs_radius)
    if any(value is None for value in (
        center, radius, parsed_rhs_center, parsed_rhs_radius
    )):
        return False, None, ('the batch inputs are not finite rationals',)
    assert center is not None and radius is not None
    assert parsed_rhs_center is not None and parsed_rhs_radius is not None
    size = len(center)
    if (
        size == 0
        or len(radius) != size
        or len(parsed_rhs_center) != size
        or len(parsed_rhs_radius) != size
        or any(len(row) != size for row in center + radius)
    ):
        return False, None, ('the batch dimensions are inconsistent',)
    if any(value < 0 for row in radius for value in row):
        return False, None, ('batch matrix radii must be nonnegative',)
    if any(value < 0 for value in parsed_rhs_radius):
        return False, None, ('batch right-hand side radii must be nonnegative',)
    if not points:
        return False, None, ('the batch has no candidate points',)
    results = []
    for index, raw_point in enumerate(points):
        if type(raw_point) is not list:
            errors.append(f'batch point {index} is not a plain list')
            return False, None, tuple(errors)
        point = _parse_rational_vector(raw_point)
        if point is None or len(point) != size:
            errors.append(f'batch point {index} is not a finite vector')
            return False, None, tuple(errors)
        results.append(
            _check_one_oettli_batch_point(
                center, radius, parsed_rhs_center, parsed_rhs_radius,
                point, size, index, errors,
            )
        )
    if errors:
        return False, None, tuple(errors)
    return True, tuple(results), ()


def check_oettli_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the rational necessary condition for united Oettli membership."""
    envelope = check_certificate(
        certificate, OETTLI_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(inputs, _OETTLI_CORE_SPEC, errors)

    center = _parse_rational_matrix(inputs.get('center_matrix'))
    radius = _parse_rational_matrix(inputs.get('radius_matrix'))
    rhs_center = _parse_rational_vector(inputs.get('rhs_center'))
    rhs_radius = _parse_rational_vector(inputs.get('rhs_radius'))
    point = _parse_rational_vector(inputs.get('point'))
    tolerance = _fraction(inputs.get('tolerance'))
    if any(value is None for value in (
        center, radius, rhs_center, rhs_radius, point, tolerance
    )):
        errors.append('the solver core inputs are not finite rationals')
        return CertificateCheck(False, tuple(errors), False)
    size = len(center)
    if (
        size == 0
        or len(radius) != size
        or len(rhs_center) != size
        or len(rhs_radius) != size
        or len(point) != size
        or any(len(row) != size for row in center + radius)
    ):
        errors.append('the solver core dimensions are inconsistent')
        return CertificateCheck(False, tuple(errors), False)
    if inputs.get('solution_set_kind') != 'united':
        errors.append('the Oettli core covers only the united solution set')
    if tolerance is None or tolerance < 0:
        errors.append('tolerance must be finite and nonnegative')
    elif tolerance != 0:
        errors.append('the Oettli core requires zero tolerance')
    if any(value < 0 for row in radius for value in row):
        errors.append('matrix radii must be nonnegative')
    if any(value < 0 for value in rhs_radius):
        errors.append('right-hand side radii must be nonnegative')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    for row in range(size):
        residual = abs(
            sum(
                center[row][column] * point[column] for column in range(size)
            )
            - rhs_center[row]
        )
        weighted_radius = sum(
            radius[row][column] * abs(point[column]) for column in range(size)
        )
        if residual > weighted_radius + rhs_radius[row]:
            errors.append(f'united residual bound fails at row {row}')
    if inputs.get('residual_bound_holds') is not True:
        errors.append('residual bound flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def check_oettli_batch_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the rational Oettli batch residual core.

    This is the certificate checker for
    ``OettliCore.oettli_united_residual_batch``. It covers only the united
    solution set at zero tolerance. It constructs no perturbed system,
    proves no Oettli converse, says nothing about unlisted points, verifies
    no LP solver and allows no nonzero tolerance; those remain excluded.
    """
    envelope = check_certificate(
        certificate, OETTLI_BATCH_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _OETTLI_BATCH_CORE_SPEC, errors
    )
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if inputs.get('solution_set_kind') != 'united':
        errors.append('the batch core covers only the united solution set')
        return CertificateCheck(False, tuple(errors), False)

    ok, _per_point, batch_errors = oettli_batch_residual_bound(
        inputs.get('center_matrix'),
        inputs.get('radius_matrix'),
        inputs.get('rhs_center'),
        inputs.get('rhs_radius'),
        inputs.get('points'),
        inputs.get('tolerance'),
    )
    errors.extend(batch_errors)
    if errors:
        return CertificateCheck(False, tuple(errors), ok)
    if inputs.get('batch_residual_holds') is not True:
        errors.append('batch residual flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def check_orthant_elimination_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute one Fourier--Motzkin orthant-cell contradiction step."""
    envelope = check_certificate(
        certificate, ORTHANT_ELIMINATION_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _ORTHANT_ELIMINATION_CORE_SPEC, errors
    )

    upper = _parse_rational_vector(inputs.get('upper_coefficients'))
    lower = _parse_rational_vector(inputs.get('lower_coefficients'))
    derived = _parse_rational_vector(inputs.get('derived_coefficients'))
    upper_bound = _fraction(inputs.get('upper_bound'))
    lower_bound = _fraction(inputs.get('lower_bound'))
    derived_bound = _fraction(inputs.get('derived_bound'))
    pivot = inputs.get('pivot_index')
    if any(item is None for item in (
        upper, lower, derived, upper_bound, lower_bound, derived_bound
    )):
        errors.append('the solver core inputs are not finite rationals')
        return CertificateCheck(False, tuple(errors), False)
    if not upper or len(upper) != len(lower) or len(upper) != len(derived):
        errors.append('the solver core dimensions are inconsistent')
        return CertificateCheck(False, tuple(errors), False)
    if (
        not isinstance(pivot, int)
        or isinstance(pivot, bool)
        or not 0 <= pivot < len(upper)
    ):
        errors.append('pivot index is out of range')
        return CertificateCheck(False, tuple(errors), False)
    if upper[pivot] <= 0:
        errors.append('upper pivot coefficient is not positive')
    if lower[pivot] >= 0:
        errors.append('lower pivot coefficient is not negative')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    expected_derived = [
        upper[index] / upper[pivot] + lower[index] / (-lower[pivot])
        for index in range(len(upper))
    ]
    expected_bound = (
        upper_bound / upper[pivot] + lower_bound / (-lower[pivot])
    )
    if derived != expected_derived:
        errors.append('derived coefficients do not match the elimination step')
    if derived_bound != expected_bound:
        errors.append('derived bound does not match the elimination step')
    if any(value != 0 for value in derived):
        errors.append('derived row is not zero')
    if not derived_bound < 0:
        errors.append('derived bound is not negative')
    if inputs.get('contradiction_reached') is not True:
        errors.append('contradiction flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def check_fourier_motzkin_step_soundness_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute one Fourier--Motzkin elimination step for soundness.

    This is the certificate checker for
    ``OrthantEliminationCore.fourier_motzkin_elimination_step_sound``: it
    verifies the pivot signs and recomputes the eliminated row and bound
    exactly. It proves no multi-step trace soundness, completeness,
    enumeration, LP-solver or compiled claim; those remain excluded.
    """
    envelope = check_certificate(
        certificate, FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_SPEC, errors
    )
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    upper = _parse_rational_vector(inputs.get('upper_coefficients'))
    lower = _parse_rational_vector(inputs.get('lower_coefficients'))
    derived = _parse_rational_vector(inputs.get('derived_coefficients'))
    upper_bound = _fraction(inputs.get('upper_bound'))
    lower_bound = _fraction(inputs.get('lower_bound'))
    derived_bound = _fraction(inputs.get('derived_bound'))
    pivot = inputs.get('pivot_index')
    if any(item is None for item in (
        upper, lower, derived, upper_bound, lower_bound, derived_bound
    )):
        errors.append('the solver core inputs are not finite rationals')
        return CertificateCheck(False, tuple(errors), False)
    if not upper or len(upper) != len(lower) or len(upper) != len(derived):
        errors.append('the solver core dimensions are inconsistent')
        return CertificateCheck(False, tuple(errors), False)
    if (
        not isinstance(pivot, int)
        or isinstance(pivot, bool)
        or not 0 <= pivot < len(upper)
    ):
        errors.append('pivot index is out of range')
        return CertificateCheck(False, tuple(errors), False)
    if upper[pivot] <= 0:
        errors.append('upper pivot coefficient is not positive')
    if lower[pivot] >= 0:
        errors.append('lower pivot coefficient is not negative')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    expected_derived = [
        upper[index] / upper[pivot] + lower[index] / (-lower[pivot])
        for index in range(len(upper))
    ]
    expected_bound = (
        upper_bound / upper[pivot] + lower_bound / (-lower[pivot])
    )
    if derived != expected_derived:
        errors.append('derived coefficients do not match the elimination step')
    if derived_bound != expected_bound:
        errors.append('derived bound does not match the elimination step')
    if inputs.get('step_soundness_holds') is not True:
        errors.append('step soundness flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def _parse_linear_constraints(
    value: Any,
) -> Optional[List[Tuple[List[Fraction], Fraction]]]:
    if not isinstance(value, list) or not value:
        return None
    constraints: List[Tuple[List[Fraction], Fraction]] = []
    for item in value:
        if not isinstance(item, dict):
            return None
        coefficients = _parse_rational_vector(item.get('coefficients'))
        bound = _fraction(item.get('bound'))
        if coefficients is None or bound is None:
            return None
        constraints.append((coefficients, bound))
    dimension = len(constraints[0][0])
    if dimension == 0 or any(
        len(coefficients) != dimension for coefficients, _ in constraints
    ):
        return None
    return constraints


def check_elimination_trace_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute a multi-step Fourier--Motzkin contradiction certificate."""
    envelope = check_certificate(
        certificate, ELIMINATION_TRACE_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _ELIMINATION_TRACE_CORE_SPEC, errors
    )

    initial = _parse_linear_constraints(inputs.get('initial_constraints'))
    if initial is None:
        errors.append('initial constraints must be nonempty rational rows')
        return CertificateCheck(False, tuple(errors), False)
    dimension = len(initial[0][0])
    trace = inputs.get('elimination_trace')
    if not isinstance(trace, (list, tuple)):
        errors.append('elimination trace must be a sequence')
        return CertificateCheck(False, tuple(errors), False)
    try:
        remaining = _replay_elimination_trace(initial, trace, dimension)
    except (TypeError, ValueError) as error:
        errors.append(str(error))
        return CertificateCheck(False, tuple(errors), False)

    contradiction_index = inputs.get('contradiction_index')
    if (
        not isinstance(contradiction_index, int)
        or isinstance(contradiction_index, bool)
        or not 0 <= contradiction_index < len(remaining)
    ):
        errors.append('contradiction index is out of range')
        return CertificateCheck(False, tuple(errors), False)
    if not _is_contradiction(remaining[contradiction_index]):
        errors.append('selected trace row is not a zero-row contradiction')
    if inputs.get('trace_contradiction_reached') is not True:
        errors.append('trace contradiction flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def subdivision_refinement_hull_bound(coarse_boxes: Any, fine_boxes: Any,
                                      assignment: Any) -> Tuple[bool, Optional[Tuple[Tuple[Fraction, ...], Tuple[Fraction, ...]]], Tuple[str, ...]]:
    """Recompute the hull nesting of a subdivision refinement.

    This is the executable counterpart of
    ``FamilyHullMonotonicity.family_hull_refinement_monotonicity``: given a
    coarse box family, a fine box family and an assignment of every fine box
    to a containing coarse box, it checks every ``fine_j ⊆ coarse_{a(j)}``
    and verifies ``hull(fine) ⊆ hull(coarse)`` componentwise.

    It proves no solution-set soundness, PSS/PPS width optimality,
    convergence rate or compiled execution; those remain excluded. It is a
    pure helper (not a new claim/checker ID) used by the WP-L4-1 slice 14
    tests.
    """
    errors: List[str] = []
    if type(coarse_boxes) is not list or type(fine_boxes) is not list \
            or type(assignment) is not list:
        return False, None, ('the refinement inputs are not plain lists',)
    if not coarse_boxes or not fine_boxes:
        return False, None, ('the refinement families must be nonempty',)
    if len(assignment) != len(fine_boxes):
        return False, None, ('the assignment does not cover the fine family',)
    for index in assignment:
        if type(index) is not int:
            errors.append('the assignment indices are not exact ints')
            return False, None, tuple(errors)
    if any(index < 0 or index >= len(coarse_boxes) for index in assignment):
        return False, None, ('the assignment index is out of range',)
    parsed_coarse = [_fraction_interval_vector(box) for box in coarse_boxes]
    parsed_fine = [_fraction_interval_vector(box) for box in fine_boxes]
    if any(box is None for box in parsed_coarse + parsed_fine):
        return False, None, ('the refinement boxes are not ordered rationals',)
    coarse = [box for box in parsed_coarse if box is not None]
    fine = [box for box in parsed_fine if box is not None]
    dimension = len(coarse[0])
    if dimension == 0 or any(len(box) != dimension for box in coarse + fine):
        return False, None, ('the refinement dimensions are inconsistent',)
    for fine_index, coarse_index in enumerate(assignment):
        fine_box = fine[fine_index]
        coarse_box = coarse[coarse_index]
        for coordinate in range(dimension):
            if coarse_box[coordinate][0] > fine_box[coordinate][0] \
                    or fine_box[coordinate][1] > coarse_box[coordinate][1]:
                errors.append(
                    f'refinement inclusion fails at cell {fine_index} '
                    f'coordinate {coordinate}'
                )
    if errors:
        return False, None, tuple(errors)
    fine_lower = tuple(
        min(box[coordinate][0] for box in fine) for coordinate in range(dimension)
    )
    fine_upper = tuple(
        max(box[coordinate][1] for box in fine) for coordinate in range(dimension)
    )
    coarse_lower = tuple(
        min(box[coordinate][0] for box in coarse) for coordinate in range(dimension)
    )
    coarse_upper = tuple(
        max(box[coordinate][1] for box in coarse) for coordinate in range(dimension)
    )
    for coordinate in range(dimension):
        if coarse_lower[coordinate] > fine_lower[coordinate] \
                or fine_upper[coordinate] > coarse_upper[coordinate]:
            errors.append(
                f'refinement hull nesting fails at coordinate {coordinate}'
            )
    if errors:
        return False, None, tuple(errors)
    return True, (fine_lower, fine_upper), ()


def check_subdivision_hull_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute rational cell-hull inclusion and interior-split refinement.

    This checker verifies finite rational bounds only. It does not assert that
    cells enclose any solution set, that PSS/PPS widths are optimal, that a
    subdivision converges, or that compiled floating-point code conforms.
    """
    envelope = check_certificate(
        certificate, SUBDIVISION_HULL_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _SUBDIVISION_HULL_CORE_SPEC, errors
    )

    raw_boxes = inputs.get('cell_boxes')
    if not isinstance(raw_boxes, (list, tuple)) or not raw_boxes:
        errors.append('cell boxes must be a nonempty sequence of rational boxes')
        return CertificateCheck(False, tuple(errors), False)
    boxes = [_fraction_interval_vector(item) for item in raw_boxes]
    if any(item is None for item in boxes):
        errors.append('cell boxes must be ordered rational boxes')
        return CertificateCheck(False, tuple(errors), False)
    assert all(item is not None for item in boxes)
    rational_boxes = [item for item in boxes if item is not None]
    dimension = len(rational_boxes[0])
    if dimension == 0 or any(len(box) != dimension for box in rational_boxes):
        errors.append('cell boxes have inconsistent dimensions')
        return CertificateCheck(False, tuple(errors), False)

    declared_hull = _rational_bounds(inputs.get('family_hull'))
    declared_lower = _rational_bounds(inputs.get('lower_half'))
    declared_upper = _rational_bounds(inputs.get('upper_half'))
    if declared_hull is None or declared_lower is None or declared_upper is None:
        errors.append('declared hull and split boxes must be rational vectors')
        return CertificateCheck(False, tuple(errors), False)
    if any(len(bounds) != dimension for bounds in (
        declared_hull, declared_lower, declared_upper
    )):
        errors.append('declared bounds have the wrong dimension')
        return CertificateCheck(False, tuple(errors), False)

    selected = inputs.get('selected_cell')
    coordinate = inputs.get('split_coordinate')
    if (
        not isinstance(selected, int)
        or isinstance(selected, bool)
        or not 0 <= selected < len(rational_boxes)
    ):
        errors.append('selected cell index is out of range')
    if (
        not isinstance(coordinate, int)
        or isinstance(coordinate, bool)
        or not 0 <= coordinate < dimension
    ):
        errors.append('split coordinate is out of range')
    cut = _fraction(inputs.get('split_cut'))
    if cut is None:
        errors.append('split cut is not a finite rational')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert isinstance(selected, int) and isinstance(coordinate, int)
    assert cut is not None

    parent = rational_boxes[selected]
    if not parent[coordinate][0] <= cut <= parent[coordinate][1]:
        errors.append('split cut is outside the parent box')
    expected_hull = [
        (min(box[index][0] for box in rational_boxes),
          max(box[index][1] for box in rational_boxes))
        for index in range(dimension)
    ]
    expected_lower = [
        (parent[index][0], cut) if index == coordinate else parent[index]
        for index in range(dimension)
    ]
    expected_upper = [
        (cut, parent[index][1]) if index == coordinate else parent[index]
        for index in range(dimension)
    ]
    if declared_hull != expected_hull:
        errors.append('declared family hull does not match the componentwise hull')
    if declared_lower != expected_lower:
        errors.append('declared lower half does not match the split')
    if declared_upper != expected_upper:
        errors.append('declared upper half does not match the split')

    union_holds = all(
        declared_hull[index][0] <= box[index][0]
        and box[index][1] <= declared_hull[index][1]
        for box in rational_boxes
        for index in range(dimension)
    )
    lower_subset = all(
        parent[index][0] <= declared_lower[index][0]
        and declared_lower[index][1] <= parent[index][1]
        for index in range(dimension)
    )
    upper_subset = all(
        parent[index][0] <= declared_upper[index][0]
        and declared_upper[index][1] <= parent[index][1]
        for index in range(dimension)
    )
    split_subset_holds = lower_subset and upper_subset
    split_ordered = all(
        declared_lower[index][0] <= declared_lower[index][1]
        and declared_upper[index][0] <= declared_upper[index][1]
        for index in range(dimension)
    )
    if inputs.get('union_hull_inclusion_holds') is not union_holds:
        errors.append('union hull inclusion flag does not match the recomputed bounds')
    if inputs.get('split_subset_holds') is not split_subset_holds:
        errors.append('split subset flag does not match the recomputed bounds')
    if inputs.get('split_boxes_ordered') is not split_ordered:
        errors.append('split box order flag does not match the recomputed bounds')
    claim_holds = bool(
        not errors and union_holds and split_subset_holds and split_ordered
    )
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _fraction_point(value: Any) -> Optional[List[Fraction]]:
    parsed = _vector(value)
    if parsed is None:
        return None
    result = [_fraction(item) for item in parsed]
    if any(item is None for item in result):
        return None
    return [item for item in result if item is not None]


def check_oettli_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute Oettli residuals exactly from the proof inputs."""
    envelope = check_certificate(
        certificate, OETTLI_MEMBERSHIP_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if 'inputs' not in proof:
        return CertificateCheck(False, ('proof has no inputs',), False)
    inputs = proof['inputs']
    center = _matrix(inputs.get('center_matrix'))
    radius = _matrix(inputs.get('radius_matrix'))
    rhs_center = _vector(inputs.get('rhs_center'))
    rhs_radius = _vector(inputs.get('rhs_radius'))
    point = _vector(inputs.get('point'))
    kind = inputs.get('solution_set_kind')
    tolerance = _finite_number(inputs.get('tolerance'))

    valid_kinds = ('united', 'tolerance', 'controlled')
    if kind not in valid_kinds:
        errors.append('unknown solution set kind')
    if tolerance is None or tolerance < 0.0:
        errors.append('tolerance must be finite and nonnegative')
    elif tolerance != 0.0:
        errors.append('Oettli membership proof requires zero tolerance')
    if center is None or not center or len(center) != len(center[0]):
        errors.append('center matrix must be square and nonempty')
    dimension = len(center) if center is not None else 0
    if radius is None or center is not None and _matrix(radius, dimension, dimension) is None:
        errors.append('radius matrix must match the center matrix')
    if rhs_center is None or center is not None and len(rhs_center) != dimension:
        errors.append('right-hand side center has the wrong dimension')
    if rhs_radius is None or center is not None and len(rhs_radius) != dimension:
        errors.append('right-hand side radius has the wrong dimension')
    if point is None or center is not None and len(point) != dimension:
        errors.append('point has the wrong dimension')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert center is not None and radius is not None
    assert rhs_center is not None and rhs_radius is not None and point is not None
    assert tolerance is not None and kind in valid_kinds

    if any(value < 0.0 for row in radius for value in row):
        errors.append('matrix radii must be nonnegative')
    if any(value < 0.0 for value in rhs_radius):
        errors.append('right-hand side radii must be nonnegative')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    center_fraction = [[Fraction(value) for value in row] for row in center]
    radius_fraction = [[Fraction(value) for value in row] for row in radius]
    rhs_center_fraction = [Fraction(value) for value in rhs_center]
    rhs_radius_fraction = [Fraction(value) for value in rhs_radius]
    point_fraction = [Fraction(value) for value in point]
    absolute_point = [abs(value) for value in point_fraction]
    tolerance_fraction = Fraction(tolerance)

    left_side = []
    right_side = []
    for row in range(dimension):
        residual = abs(
            sum(
                center_fraction[row][column] * point_fraction[column]
                for column in range(dimension)
            )
            - rhs_center_fraction[row]
        )
        weighted_radius = sum(
            radius_fraction[row][column] * absolute_point[column]
            for column in range(dimension)
        )
        left_side.append(residual)
        if kind == 'united':
            right_side.append(weighted_radius + rhs_radius_fraction[row])
        elif kind == 'tolerance':
            right_side.append(rhs_radius_fraction[row] - weighted_radius)
        else:
            right_side.append(weighted_radius - rhs_radius_fraction[row])

    if 'left_side' in proof:
        claimed_left = _fraction_point(proof['left_side'])
        if claimed_left is None or len(claimed_left) != dimension:
            errors.append('proof left side has the wrong shape')
        else:
            comparison_slack = Fraction(1, 10 ** 9)
            for row in range(dimension):
                if abs(claimed_left[row] - left_side[row]) > comparison_slack * (
                    1 + abs(left_side[row])
                ):
                    errors.append('proof left side does not match recomputation')
                    break
    if 'right_side' in proof:
        claimed_right = _fraction_point(proof['right_side'])
        if claimed_right is None or len(claimed_right) != dimension:
            errors.append('proof right side has the wrong shape')
        else:
            comparison_slack = Fraction(1, 10 ** 9)
            for row in range(dimension):
                if abs(claimed_right[row] - right_side[row]) > comparison_slack * (
                    1 + abs(right_side[row])
                ):
                    errors.append('proof right side does not match recomputation')
                    break

    claim_holds = all(
        left_side[row] <= right_side[row] + tolerance_fraction
        for row in range(dimension)
    )
    if kind in ('tolerance', 'controlled'):
        claim_holds = claim_holds and all(
            right_side[row] >= -tolerance_fraction for row in range(dimension)
        )
    if bool(getattr(certificate, 'is_member', None)) != claim_holds:
        errors.append('membership flag does not match recomputation')

    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _rational_vector(value: Any, length: Optional[int] = None) -> Optional[List[Fraction]]:
    if not isinstance(value, (list, tuple)) or not value:
        return None
    parsed = [_fraction(item) for item in value]
    if any(item is None for item in parsed):
        return None
    result = [item for item in parsed if item is not None]
    if length is not None and len(result) != length:
        return None
    return result


def _rational_matrix(
    value: Any,
    rows: Optional[int] = None,
    columns: Optional[int] = None,
) -> Optional[List[List[Fraction]]]:
    if not isinstance(value, (list, tuple)) or not value:
        return None
    result = []
    for row in value:
        parsed = _rational_vector(row)
        if parsed is None or len(parsed) != len(value[0]):
            return None
        result.append(parsed)
    if rows is not None and len(result) != rows:
        return None
    if columns is not None and len(result[0]) != columns:
        return None
    return result


def _exact_orthant_constraints(
    center: Sequence[Sequence[Fraction]],
    radius: Sequence[Sequence[Fraction]],
    rhs_center: Sequence[Fraction],
    rhs_radius: Sequence[Fraction],
    sign_pattern: Sequence[int],
    solution_set_kind: str,
) -> List[Tuple[List[Fraction], Fraction]]:
    """Build Rohn orthant inequalities with exact rational coefficients."""
    dimension = len(center)
    constraints: List[Tuple[List[Fraction], Fraction]] = []
    for row in range(dimension):
        if solution_set_kind == 'united':
            upper = [
                center[row][column] - radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            upper_rhs = rhs_center[row] + rhs_radius[row]
            lower = [
                -center[row][column] - radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            lower_rhs = -rhs_center[row] + rhs_radius[row]
        elif solution_set_kind == 'tolerance':
            upper = [
                center[row][column] + radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            upper_rhs = rhs_center[row] + rhs_radius[row]
            lower = [
                -center[row][column] + radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            lower_rhs = -rhs_center[row] + rhs_radius[row]
        else:
            upper = [
                center[row][column] - radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            upper_rhs = rhs_center[row] - rhs_radius[row]
            lower = [
                -center[row][column] - radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            lower_rhs = -rhs_center[row] - rhs_radius[row]
        constraints.append((upper, upper_rhs))
        constraints.append((lower, lower_rhs))

    for column in range(dimension):
        sign_row = [Fraction(0) for _ in range(dimension)]
        sign_row[column] = -Fraction(sign_pattern[column])
        constraints.append((sign_row, Fraction(0)))
    return constraints


def _eliminated_row(
    upper: Tuple[List[Fraction], Fraction],
    lower: Tuple[List[Fraction], Fraction],
    variable: int,
) -> Optional[Tuple[List[Fraction], Fraction]]:
    upper_coefficient = upper[0][variable]
    lower_coefficient = lower[0][variable]
    if upper_coefficient <= 0 or lower_coefficient >= 0:
        return None
    coefficients = [
        upper[0][column] / upper_coefficient
        + lower[0][column] / (-lower_coefficient)
        for column in range(len(upper[0]))
    ]
    bound = upper[1] / upper_coefficient + lower[1] / (-lower_coefficient)
    return coefficients, bound


def _replay_elimination_trace(
    constraints: Sequence[Tuple[List[Fraction], Fraction]],
    trace: Any,
    dimension: int,
) -> List[Tuple[List[Fraction], Fraction]]:
    """Replay a Fourier--Motzkin trace and return the remaining inequalities."""
    if not isinstance(trace, (list, tuple)) or len(trace) > dimension:
        raise ValueError('elimination trace has the wrong length')
    current = [(list(row), bound) for row, bound in constraints]
    for step in trace:
        if not isinstance(step, dict):
            raise ValueError('elimination step is not a mapping')
        variable = step.get('variable')
        operations = step.get('operations')
        if not isinstance(variable, int) or isinstance(variable, bool):
            raise ValueError('elimination variable must be an integer')
        if variable < 0 or variable >= dimension:
            raise ValueError('elimination variable is out of range')
        if not isinstance(operations, (list, tuple)):
            raise ValueError('elimination operations must be a list')
        following: List[Tuple[List[Fraction], Fraction]] = []
        for operation in operations:
            if not isinstance(operation, dict):
                raise ValueError('elimination operation is not a mapping')
            carried = operation.get('carry')
            if carried is not None:
                if not isinstance(carried, int) or carried < 0 or carried >= len(current):
                    raise ValueError('carried constraint index is invalid')
                row = current[carried]
                if row[0][variable] != 0:
                    raise ValueError('carried constraint does not eliminate the variable')
                following.append((list(row[0]), row[1]))
                continue
            upper_index = operation.get('upper')
            lower_index = operation.get('lower')
            if not all(
                isinstance(index, int) and 0 <= index < len(current)
                for index in (upper_index, lower_index)
            ):
                raise ValueError('combined constraint index is invalid')
            combined = _eliminated_row(
                current[upper_index], current[lower_index], variable
            )
            if combined is None:
                raise ValueError('combined constraints have the wrong signs')
            following.append(combined)
        current = following
    return current


def _is_contradiction(row: Tuple[List[Fraction], Fraction]) -> bool:
    return all(coefficient == 0 for coefficient in row[0]) and row[1] < 0


def check_rohn_cell_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Check a rational feasibility witness for one Rohn orthant cell."""
    envelope = check_certificate(
        certificate, ROHN_CELL_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if 'inputs' not in proof or 'witness' not in proof:
        errors.append('proof must contain inputs and a witness')
        return CertificateCheck(False, tuple(errors), False)
    inputs = proof['inputs']
    center = _rational_matrix(inputs.get('center_matrix'))
    radius = _rational_matrix(inputs.get('radius_matrix'))
    rhs_center = _rational_vector(inputs.get('rhs_center'))
    rhs_radius = _rational_vector(inputs.get('rhs_radius'))
    raw_pattern = _rational_vector(inputs.get('sign_pattern'))
    kind = inputs.get('solution_set_kind')

    if kind not in ('united', 'tolerance', 'controlled'):
        errors.append('unknown solution set kind')
    if center is None or not center or len(center) != len(center[0]):
        errors.append('center matrix must be square and nonempty')
    dimension = len(center) if center is not None else 0
    if radius is None or center is not None and _rational_matrix(radius, dimension, dimension) is None:
        errors.append('radius matrix must match the center matrix')
    if rhs_center is None or center is not None and len(rhs_center) != dimension:
        errors.append('right-hand side center has the wrong dimension')
    if rhs_radius is None or center is not None and len(rhs_radius) != dimension:
        errors.append('right-hand side radius has the wrong dimension')
    if raw_pattern is None or len(raw_pattern) != dimension or any(
        value not in (-1, 1) for value in raw_pattern
    ):
        errors.append('sign pattern must contain only -1 and 1')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert center is not None and radius is not None
    assert rhs_center is not None and rhs_radius is not None and raw_pattern is not None
    assert kind in ('united', 'tolerance', 'controlled')

    if any(value < 0 for row in radius for value in row):
        errors.append('matrix radii must be nonnegative')
    if any(value < 0 for value in rhs_radius):
        errors.append('right-hand side radii must be nonnegative')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    sign_pattern = [int(value) for value in raw_pattern]
    constraints = _exact_orthant_constraints(
        center, radius, rhs_center, rhs_radius, sign_pattern, kind
    )
    witness = proof['witness']
    if not isinstance(witness, dict):
        errors.append('witness must be a mapping')
        return CertificateCheck(False, tuple(errors), False)
    witness_kind = witness.get('kind')

    is_feasible = False
    is_decided = False
    if witness_kind == 'point':
        point = _rational_vector(witness.get('point'), dimension)
        if point is None:
            errors.append('point witness has the wrong shape')
        elif any(
            sum(row[column] * point[column] for column in range(dimension)) > bound
            for row, bound in constraints
        ):
            errors.append('point witness violates the orthant constraints')
        else:
            is_feasible = True
            is_decided = True
    elif witness_kind == 'infeasible':
        try:
            remaining = _replay_elimination_trace(
                constraints, witness.get('trace'), dimension
            )
        except ValueError as error:
            errors.append(str(error))
        else:
            if not any(_is_contradiction(row) for row in remaining):
                errors.append('elimination trace has no contradiction')
            else:
                is_feasible = False
                is_decided = True
    else:
        errors.append('unknown witness kind')

    claim_holds = is_decided and bool(getattr(certificate, 'is_feasible', None)) is is_feasible
    claim_holds = claim_holds and bool(getattr(certificate, 'is_decided', None)) is True
    if not claim_holds and not errors:
        errors.append('cell decision flags do not match the witness')
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def check_jansson_guarantee_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Check processed orthant-cell witnesses without imposing an order.

    §9.2/§9.8 of the book give a sequential/final guarantee but do not fix an
    ``itertools.product`` enumeration order.  The checker therefore requires
    distinct sign patterns in range and rechecks every cell witness; it does
    not certify a book theorem about a canonical stop prefix.
    """
    envelope = check_certificate(
        certificate, JANSSON_GUARANTEE_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    inputs = proof['inputs']
    system_hash = inputs.get('system_hash')
    system_inputs = inputs.get('system_inputs')
    dimension = inputs.get('dimension')
    total_cells = inputs.get('total_cells')
    processed_cells = inputs.get('processed_cells')
    is_exhaustive = inputs.get('is_exhaustive')
    patterns = inputs.get('sign_patterns')
    cell_documents = inputs.get('cell_certificates')

    if not isinstance(system_hash, str) or len(system_hash) != 64:
        errors.append('system hash must be a SHA-256 digest')
    if not isinstance(system_inputs, dict):
        errors.append('system inputs must be a mapping')
    elif canonical_digest(system_inputs) != system_hash:
        errors.append('system hash does not match the serialized system')
    if not isinstance(dimension, int) or isinstance(dimension, bool) or dimension < 1:
        errors.append('dimension must be a positive integer')
    if not isinstance(total_cells, int) or isinstance(total_cells, bool) or total_cells < 1:
        errors.append('total cell count must be a positive integer')
    if not isinstance(processed_cells, int) or isinstance(processed_cells, bool) or processed_cells < 0:
        errors.append('processed cell count must be a nonnegative integer')
    if not isinstance(is_exhaustive, bool):
        errors.append('exhaustiveness flag must be boolean')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert isinstance(dimension, int) and isinstance(total_cells, int)
    assert isinstance(processed_cells, int) and isinstance(is_exhaustive, bool)

    if total_cells != 2 ** dimension:
        errors.append('total cell count does not equal 2^dimension')
    if processed_cells > total_cells:
        errors.append('processed cell count exceeds the total')
    if not isinstance(patterns, (list, tuple)) or len(patterns) != processed_cells:
        errors.append('sign pattern list has the wrong length')
        return CertificateCheck(False, tuple(errors), False)
    pattern_tuples = []
    for index, pattern in enumerate(patterns):
        if not isinstance(pattern, (list, tuple)) or len(pattern) != dimension:
            errors.append(f'sign pattern {index} has the wrong dimension')
            continue
        if any(value not in (-1, 1) for value in pattern):
            errors.append(f'sign pattern {index} is outside {(-1, 1)}')
            continue
        pattern_tuples.append(tuple(pattern))
    if len(pattern_tuples) != processed_cells or len(set(pattern_tuples)) != len(pattern_tuples):
        errors.append('processed sign patterns must be distinct and in range')
        return CertificateCheck(False, tuple(errors), False)
    if not isinstance(cell_documents, (list, tuple)) or len(cell_documents) != processed_cells:
        errors.append('cell certificate list has the wrong length')
        return CertificateCheck(False, tuple(errors), False)

    sequential_guarantee = True
    for index, document in enumerate(cell_documents):
        if not isinstance(document, dict):
            errors.append('cell certificate is not a mapping')
            continue
        pattern = pattern_tuples[index]
        claimed_pattern = document.get('sign_pattern')
        if list(claimed_pattern or ()) != list(pattern):
            errors.append('cell sign pattern does not match the checked cell')
        cell_proof = document.get('proof')
        cell_inputs = (
            cell_proof.get('inputs') if isinstance(cell_proof, dict) else None
        )
        if not isinstance(cell_inputs, dict):
            errors.append('cell proof has no inputs')
        else:
            cell_system_inputs = {
                key: value
                for key, value in cell_inputs.items()
                if key != 'sign_pattern'
            }
            if canonical_digest(cell_system_inputs) != system_hash:
                errors.append('cell belongs to a different interval system')
        view = SimpleNamespace(
            claim=document.get('claim', ''),
            proof=cell_proof,
            checker_version=document.get('checker_version', ''),
            inputs_hash=document.get('inputs_hash', ''),
            is_feasible=document.get('is_feasible'),
            is_decided=document.get('is_decided'),
        )
        report = check_rohn_cell_proof(view)
        if not report.is_valid or not report.claim_holds:
            sequential_guarantee = False
            errors.append(f'cell {index} has no valid witness')

    final_guarantee = (
        is_exhaustive and sequential_guarantee and processed_cells == total_cells
    )
    claim_holds = (
        bool(getattr(certificate, 'is_sequentially_guaranteed', None)) is sequential_guarantee
        and bool(getattr(certificate, 'is_finally_guaranteed', None)) is final_guarantee
        and int(getattr(certificate, 'processed_cells', -1)) == processed_cells
        and int(getattr(certificate, 'total_cells', -1)) == total_cells
    )
    if not claim_holds and not errors:
        errors.append('Jansson flags do not match the checked witnesses')
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _rational_bounds(value: Any) -> Optional[List[Tuple[Fraction, Fraction]]]:
    if not isinstance(value, (list, tuple)) or not value:
        return None
    bounds = []
    for pair in value:
        parsed = _rational_vector(pair, 2)
        if parsed is None:
            return None
        bounds.append((parsed[0], parsed[1]))
    return bounds


def _rational_subset(
    inner: Sequence[Tuple[Fraction, Fraction]],
    outer: Sequence[Tuple[Fraction, Fraction]],
    tolerance: Fraction,
) -> bool:
    if len(inner) != len(outer):
        return False
    return all(
        outer[index][0] - tolerance <= inner[index][0]
        and inner[index][1] <= outer[index][1] + tolerance
        for index in range(len(inner))
    )


def _rational_equal(
    left: Sequence[Tuple[Fraction, Fraction]],
    right: Sequence[Tuple[Fraction, Fraction]],
    tolerance: Fraction,
) -> bool:
    return _rational_subset(left, right, tolerance) and _rational_subset(
        right, left, tolerance
    )


def _project_bounds(
    constraints: Sequence[Tuple[List[Fraction], Fraction]],
    dimension: int,
    keep: int,
) -> Optional[Tuple[Optional[Fraction], Optional[Fraction]]]:
    """Project exact polyhedral constraints onto one coordinate."""
    current = [(list(row), bound) for row, bound in constraints]
    for variable in range(dimension):
        if variable == keep:
            continue
        carried = []
        uppers = []
        lowers = []
        for index, (row, _) in enumerate(current):
            coefficient = row[variable]
            if coefficient == 0:
                carried.append(index)
            elif coefficient > 0:
                uppers.append(index)
            else:
                lowers.append(index)
        following = [(list(current[index][0]), current[index][1]) for index in carried]
        for upper_index in uppers:
            for lower_index in lowers:
                combined = _eliminated_row(
                    current[upper_index], current[lower_index], variable
                )
                if combined is not None:
                    following.append(combined)
        current = following

    lower = None
    upper = None
    for row, bound in current:
        coefficient = row[keep]
        if coefficient > 0:
            candidate = bound / coefficient
            upper = candidate if upper is None else min(upper, candidate)
        elif coefficient < 0:
            candidate = bound / coefficient
            lower = candidate if lower is None else max(lower, candidate)
        elif bound < 0:
            return None
    return lower, upper


def _certified_cell_hull(
    enumeration_document: Any,
    dimension: int,
    component: Optional[int],
) -> Optional[List[Tuple[Fraction, Fraction]]]:
    """Recompute the solution hull from checked Rohn cell witnesses."""
    if not isinstance(enumeration_document, dict):
        return None
    proof = enumeration_document.get('proof')
    if not isinstance(proof, dict) or not isinstance(proof.get('inputs'), dict):
        return None
    inputs = proof['inputs']
    cell_documents = inputs.get('cell_certificates')
    if not isinstance(cell_documents, (list, tuple)):
        return None

    hull: List[Tuple[Fraction, Fraction]] = []
    for document in cell_documents:
        if not isinstance(document, dict) or document.get('is_feasible') is not True:
            continue
        cell_proof = document.get('proof')
        if not isinstance(cell_proof, dict):
            return None
        cell_inputs = cell_proof.get('inputs')
        if not isinstance(cell_inputs, dict):
            return None
        center = _rational_matrix(cell_inputs.get('center_matrix'))
        radius = _rational_matrix(cell_inputs.get('radius_matrix'))
        rhs_center = _rational_vector(cell_inputs.get('rhs_center'))
        rhs_radius = _rational_vector(cell_inputs.get('rhs_radius'))
        pattern = _rational_vector(cell_inputs.get('sign_pattern'))
        kind = cell_inputs.get('solution_set_kind')
        if (
            center is None
            or radius is None
            or rhs_center is None
            or rhs_radius is None
            or pattern is None
            or len(center) != dimension
            or len(radius) != dimension
            or len(rhs_center) != dimension
            or len(rhs_radius) != dimension
            or len(pattern) != dimension
            or any(value not in (-1, 1) for value in pattern)
            or kind not in ('united', 'tolerance', 'controlled')
        ):
            return None
        constraints = _exact_orthant_constraints(
            center,
            radius,
            rhs_center,
            rhs_radius,
            [int(value) for value in pattern],
            kind,
        )
        bounds = []
        for coordinate in range(dimension):
            projected = _project_bounds(constraints, dimension, coordinate)
            if projected is None or projected[0] is None or projected[1] is None:
                return None
            bounds.append((projected[0], projected[1]))
        if component is not None:
            bounds = [bounds[component]]
        hull.append(bounds)

    if not hull:
        return None
    coordinates = len(hull[0])
    if any(len(bounds) != coordinates for bounds in hull):
        return None
    return [
        (
            min(bounds[index][0] for bounds in hull),
            max(bounds[index][1] for bounds in hull),
        )
        for index in range(coordinates)
    ]


def check_subdivision_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute PSS/PPS sequential and final claims from exact bounds."""
    envelope = check_certificate(
        certificate, SUBDIVISION_GUARANTEE_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    inputs = proof['inputs']
    method = inputs.get('method')
    component = inputs.get('component')
    tolerance = _finite_number(inputs.get('tolerance'))
    optimality_tolerance = _finite_number(inputs.get('optimality_tolerance'))
    iteration_budget = inputs.get('iteration_budget')
    budgets = inputs.get('iteration_budgets')
    history = inputs.get('history_bounds')
    initial_bounds = _rational_bounds(inputs.get('initial_bounds'))
    enumeration_document = inputs.get('enumeration_certificate')

    if method not in ('PSS: solution subdivision', 'PPS: parameter subdivision'):
        errors.append('unknown subdivision method')
    if component is not None and (
        not isinstance(component, int) or isinstance(component, bool) or component < 0
    ):
        errors.append('component index must be null or a nonnegative integer')
    if tolerance is None or tolerance < 0.0:
        errors.append('tolerance must be finite and nonnegative')
    if optimality_tolerance is None or optimality_tolerance < 0.0:
        errors.append('optimality tolerance must be finite and nonnegative')
    if not isinstance(iteration_budget, int) or isinstance(iteration_budget, bool) or iteration_budget < 1:
        errors.append('iteration budget must be a positive integer')
    if not isinstance(budgets, (list, tuple)) or not budgets or any(
        not isinstance(value, int) or isinstance(value, bool) or value < 1
        for value in budgets
    ):
        errors.append('iteration budgets must be positive integers')
    if not isinstance(history, (list, tuple)) or not history:
        errors.append('history bounds must be nonempty')
    if initial_bounds is None:
        errors.append('initial bounds have the wrong shape')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert tolerance is not None and optimality_tolerance is not None

    history_bounds = [_rational_bounds(item) for item in history]
    if any(item is None for item in history_bounds):
        errors.append('history bounds have the wrong shape')
        return CertificateCheck(False, tuple(errors), False)
    assert all(item is not None for item in history_bounds)
    history_bounds = [item for item in history_bounds if item is not None]
    dimension = len(history_bounds[0])
    if dimension == 0 or any(len(item) != dimension for item in history_bounds):
        errors.append('history dimensions are inconsistent')
    if initial_bounds is not None and len(initial_bounds) != dimension:
        errors.append('initial bounds have the wrong dimension')
    if list(budgets) != sorted(set(budgets)) or budgets[-1] != iteration_budget:
        errors.append('iteration budgets are not a canonical increasing trace')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert initial_bounds is not None

    tolerance_fraction = Fraction(tolerance)
    optimality_fraction = Fraction(optimality_tolerance)
    is_finite = all(
        lower <= upper for bounds in history_bounds for lower, upper in bounds
    )
    is_monotone = all(
        _rational_subset(history_bounds[index], history_bounds[index - 1], tolerance_fraction)
        for index in range(1, len(history_bounds))
    )
    is_subset_of_initial = _rational_subset(
        history_bounds[-1], initial_bounds, tolerance_fraction
    )

    enumeration_view = SimpleNamespace(
        claim=(enumeration_document or {}).get('claim', '')
        if isinstance(enumeration_document, dict)
        else '',
        proof=(enumeration_document or {}).get('proof')
        if isinstance(enumeration_document, dict)
        else None,
        checker_version=(enumeration_document or {}).get('checker_version', '')
        if isinstance(enumeration_document, dict)
        else '',
        inputs_hash=(enumeration_document or {}).get('inputs_hash', '')
        if isinstance(enumeration_document, dict)
        else '',
        is_sequentially_guaranteed=(enumeration_document or {}).get(
            'is_sequentially_guaranteed'
        )
        if isinstance(enumeration_document, dict)
        else None,
        is_finally_guaranteed=(enumeration_document or {}).get('is_finally_guaranteed')
        if isinstance(enumeration_document, dict)
        else None,
        processed_cells=(enumeration_document or {}).get('processed_cells', -1)
        if isinstance(enumeration_document, dict)
        else -1,
        total_cells=(enumeration_document or {}).get('total_cells', -1)
        if isinstance(enumeration_document, dict)
        else -1,
    )
    enumeration_report = check_jansson_guarantee_proof(enumeration_view)
    enum_inputs = (
        enumeration_document.get('proof', {}).get('inputs')
        if isinstance(enumeration_document, dict)
        and isinstance(enumeration_document.get('proof'), dict)
        else None
    )
    enum_dimension = enum_inputs.get('dimension') if isinstance(enum_inputs, dict) else None
    if not isinstance(enum_dimension, int) or isinstance(enum_dimension, bool) or enum_dimension < 1:
        enum_dimension = None
    exact_hull = None
    if enumeration_report.is_valid and enumeration_report.claim_holds and enum_dimension:
        if component is not None and component >= enum_dimension:
            errors.append('component index is outside the certified solution hull')
        else:
            exact_hull = _certified_cell_hull(
                enumeration_document, enum_dimension, component
            )
    if exact_hull is not None and len(exact_hull) != dimension:
        errors.append('certified hull dimension does not match the subdivision output')
    if exact_hull is None:
        errors.append('no machine-checked solution hull is available')
        return CertificateCheck(False, tuple(errors), False)

    contains_witness = _rational_subset(
        exact_hull, history_bounds[-1], tolerance_fraction
    )
    sequential = bool(
        is_finite and is_monotone and is_subset_of_initial and contains_witness
    )
    hull_matches = _rational_equal(
        history_bounds[-1], exact_hull, optimality_fraction
    )
    final = bool(
        sequential
        and enumeration_report.is_valid
        and enumeration_report.claim_holds
        and hull_matches
    )

    max_width = max(
        upper - lower for lower, upper in history_bounds[-1]
    )
    expected_flags = {
        'is_finite': is_finite,
        'is_monotone': is_monotone,
        'is_subset_of_initial': is_subset_of_initial,
        'contains_witness_hull': contains_witness,
        'contains_reference_hull': hull_matches,
        'is_sequentially_guaranteed': sequential,
        'is_finally_guaranteed': final,
    }
    for flag, expected in expected_flags.items():
        if bool(getattr(certificate, flag, None)) is not expected:
            errors.append(f'{flag} does not match the recomputed guarantee')
    if getattr(certificate, 'method', None) != method:
        errors.append('method does not match the proof inputs')
    if getattr(certificate, 'component', None) != component:
        errors.append('component does not match the proof inputs')
    if int(getattr(certificate, 'iteration_budget', -1)) != iteration_budget:
        errors.append('iteration budget does not match the proof inputs')
    claimed_width = _finite_number(getattr(certificate, 'max_width', None))
    if claimed_width is None or abs(claimed_width - float(max_width)) > CERTIFICATE_CHECK_TOLERANCE:
        errors.append('max_width does not match the recomputed bounds')

    claim_holds = not errors
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _rational_kaucher_pair(value: Any) -> Optional[Tuple[Fraction, Fraction]]:
    if not isinstance(value, (list, tuple)):
        return None
    parsed = _rational_vector(value, 2)
    if parsed is None:
        return None
    return parsed[0], parsed[1]


def _rational_kaucher_matrix(
    value: Any,
    rows: Optional[int] = None,
    columns: Optional[int] = None,
) -> Optional[List[List[Tuple[Fraction, Fraction]]]]:
    if not isinstance(value, (list, tuple)) or not value:
        return None
    result = []
    for row in value:
        parsed = _rational_bounds(row)
        if parsed is None:
            return None
        result.append(parsed)
    if rows is not None and len(result) != rows:
        return None
    if columns is not None and any(len(row) != columns for row in result):
        return None
    return result


def _quantifier_vector(value: Any) -> Optional[Tuple[str, ...]]:
    if not isinstance(value, (list, tuple)) or not value:
        return None
    parsed = tuple(value)
    if any(item not in ('forall', 'exists') for item in parsed):
        return None
    return parsed


def _quantifier_matrix(value: Any) -> Optional[Tuple[Tuple[str, ...], ...]]:
    """Parse the definition 5.2.1 coefficient quantifier matrix."""
    if not isinstance(value, (list, tuple)) or not value:
        return None
    rows: List[Tuple[str, ...]] = []
    width = None
    for row in value:
        parsed = _quantifier_vector(row)
        if parsed is None:
            return None
        if width is None:
            width = len(parsed)
        elif len(parsed) != width:
            return None
        rows.append(parsed)
    return tuple(rows)


def _kaucher_dual(value: Tuple[Fraction, Fraction]) -> Tuple[Fraction, Fraction]:
    return value[1], value[0]


def _kaucher_add(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    return left[0] + right[0], left[1] + right[1]


def _kaucher_mul(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    """Exact rational Kaucher product, matching the Cython endpoint formula."""
    left_lower_positive = max(left[0], Fraction(0))
    left_upper_positive = max(left[1], Fraction(0))
    left_lower_negative = left_lower_positive - left[0]
    left_upper_negative = left_upper_positive - left[1]
    right_lower_positive = max(right[0], Fraction(0))
    right_upper_positive = max(right[1], Fraction(0))
    right_lower_negative = right_lower_positive - right[0]
    right_upper_negative = right_upper_positive - right[1]
    lower = max(
        left_lower_positive * right_lower_positive,
        left_upper_negative * right_upper_negative,
    ) - max(
        left_upper_positive * right_lower_negative,
        left_lower_negative * right_upper_positive,
    )
    upper = max(
        left_upper_positive * right_upper_positive,
        left_lower_negative * right_lower_negative,
    ) - max(
        left_lower_positive * right_upper_negative,
        left_upper_negative * right_lower_positive,
    )
    return lower, upper


def _rational_reciprocal_total(
    value: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    """Reciprocal endpoints under the total rational convention `1/0 = 0`."""
    lower = Fraction(0) if value[1] == 0 else Fraction(1) / value[1]
    upper = Fraction(0) if value[0] == 0 else Fraction(1) / value[0]
    return lower, upper


def _kaucher_zero_divisor_endpoint_equations(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[bool, bool]:
    """Recompute the two endpoint equalities from the Lean iff statement."""
    left_lower_positive = max(left[0], Fraction(0))
    left_upper_positive = max(left[1], Fraction(0))
    left_lower_negative = max(-left[0], Fraction(0))
    left_upper_negative = max(-left[1], Fraction(0))
    right_lower_positive = max(right[0], Fraction(0))
    right_upper_positive = max(right[1], Fraction(0))
    right_lower_negative = max(-right[0], Fraction(0))
    right_upper_negative = max(-right[1], Fraction(0))
    lower_left = max(
        left_lower_positive * right_lower_positive,
        left_upper_negative * right_upper_negative,
    )
    lower_right = max(
        left_upper_positive * right_lower_negative,
        left_lower_negative * right_upper_positive,
    )
    upper_left = max(
        left_upper_positive * right_upper_positive,
        left_lower_negative * right_lower_negative,
    )
    upper_right = max(
        left_lower_positive * right_upper_negative,
        left_upper_negative * right_lower_positive,
    )
    return lower_left == lower_right, upper_left == upper_right


def _kaucher_contains_zero(value: Tuple[Fraction, Fraction]) -> bool:
    return min(value) <= 0 <= max(value)


def _kaucher_zero_is_proper_subset(value: Tuple[Fraction, Fraction]) -> bool:
    """Whether ``[0,0] ⊂ value`` in the Kaucher inclusion order (1.59).

    The book uses ``⊂`` for proper set inclusion (§1 notation, line 571): for
    an improper interval the inclusion fails even when its endpoints straddle
    zero, and a zero endpoint is allowed when the other endpoint is nonzero.
    """
    lower, upper = value
    return lower <= 0 <= upper and (lower < 0 or upper > 0)


def _kaucher_is_proper_subset_of_zero(value: Tuple[Fraction, Fraction]) -> bool:
    """Whether ``value ⊂ [0,0]`` in the Kaucher inclusion order (1.59)."""
    lower, upper = value
    return lower >= 0 >= upper and (lower > 0 or upper < 0)


def _kaucher_chi(value: Tuple[Fraction, Fraction]) -> Fraction:
    if abs(value[0]) <= abs(value[1]):
        return value[0] / value[1]
    return value[1] / value[0]


def formal_ae_proof_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the exact facts behind a formal AE inner-estimate proof."""
    if not isinstance(inputs, dict):
        return {'errors': ['proof inputs must be a dictionary']}
    errors: List[str] = []
    matrix = _rational_kaucher_matrix(inputs.get('matrix_endpoints'))
    rhs = _rational_bounds(inputs.get('rhs_endpoints'))
    solution = _rational_bounds(inputs.get('formal_solution_endpoints'))
    a_quantifiers = _quantifier_vector(inputs.get('a_quantifiers'))
    declared_matrix = _quantifier_matrix(inputs.get('a_quantifier_matrix'))
    b_quantifiers = _quantifier_vector(inputs.get('b_quantifiers'))
    tolerance = _fraction(inputs.get('tolerance'))

    if matrix is None:
        errors.append('matrix endpoints have the wrong shape')
    if rhs is None:
        errors.append('right-hand-side endpoints have the wrong shape')
    if solution is None:
        errors.append('formal solution endpoints have the wrong shape')
    if (a_quantifiers is None and declared_matrix is None) or b_quantifiers is None:
        errors.append('quantifier data have the wrong shape')
    if tolerance is None or tolerance < 0:
        errors.append('tolerance must be finite and nonnegative')
    elif tolerance != 0:
        errors.append('formal AE inner estimate requires zero residual tolerance')
    if errors:
        return {'errors': tuple(errors)}

    assert matrix is not None and rhs is not None and solution is not None
    assert b_quantifiers is not None and tolerance is not None
    rows = len(matrix)
    columns = len(matrix[0])
    if any(len(row) != columns for row in matrix):
        errors.append('matrix rows have inconsistent widths')
    if len(rhs) != rows:
        errors.append('right-hand-side dimension does not match the matrix')
    if len(b_quantifiers) != rows:
        errors.append('right-hand-side quantifier count does not match the matrix')
    if declared_matrix is not None:
        if len(declared_matrix) != rows or any(
            len(row) != columns for row in declared_matrix
        ):
            errors.append('coefficient quantifier matrix does not match the matrix shape')
    elif len(a_quantifiers) != columns:
        errors.append('coefficient quantifier count does not match the matrix columns')
    if len(solution) != columns:
        errors.append('formal solution dimension does not match the matrix columns')
    if errors:
        return {'errors': tuple(errors)}

    if declared_matrix is not None:
        effective_matrix = declared_matrix
        coefficient_quantifier_form = 'matrix'
        dispersed_quantifiers: Tuple[str, ...] = ()
    else:
        assert a_quantifiers is not None
        effective_matrix = tuple(tuple(a_quantifiers) for _ in range(rows))
        coefficient_quantifier_form = 'column_vector'
        dispersed_quantifiers = a_quantifiers

    characteristic_matrix = [
        [
            _kaucher_dual(pair)
            if effective_matrix[row_index][column] == 'exists'
            else pair
            for column, pair in enumerate(row)
        ]
        for row_index, row in enumerate(matrix)
    ]
    characteristic_rhs = [
        _kaucher_dual(pair) if quantifier == 'forall' else pair
        for pair, quantifier in zip(rhs, b_quantifiers)
    ]
    products = []
    for row in range(rows):
        product = (Fraction(0), Fraction(0))
        for column in range(columns):
            product = _kaucher_add(
                product,
                _kaucher_mul(characteristic_matrix[row][column], solution[column]),
            )
        products.append(product)
    residual = max(
        max(
            abs(product[0] - characteristic_rhs[row][0]),
            abs(product[1] - characteristic_rhs[row][1]),
        )
        for row, product in enumerate(products)
    )
    solution_is_proper = all(lower <= upper for lower, upper in solution)
    is_formal_solution = bool(residual == 0)
    is_inner_estimate = bool(is_formal_solution and solution_is_proper)

    column_conditions: List[Optional[str]] = []
    zero_free_original = []
    for column in range(columns):
        characteristic_column = [
            characteristic_matrix[row][column] for row in range(rows)
        ]
        zero_free = any(
            not _kaucher_contains_zero(entry) for entry in characteristic_column
        )
        zero_proper_subset = any(
            _kaucher_zero_is_proper_subset(entry) for entry in characteristic_column
        )
        proper_subset_of_zero = any(
            _kaucher_is_proper_subset_of_zero(entry) for entry in characteristic_column
        )
        chi_values = [
            _kaucher_chi(entry)
            for entry in characteristic_column
            if _kaucher_zero_is_proper_subset(entry)
        ]
        solution_pair = solution[column]
        solution_chi = None
        if solution_is_proper and _kaucher_zero_is_proper_subset(solution_pair):
            solution_chi = _kaucher_chi(solution_pair)

        condition = None
        if zero_free:
            condition = '(i)'
        elif (
            solution_is_proper
            and not _kaucher_contains_zero(solution_pair)
            and zero_proper_subset
            and proper_subset_of_zero
        ):
            condition = '(ii)'
        elif (
            solution_is_proper
            and solution_pair[0] == 0
            and solution_pair[1] == 0
            and zero_proper_subset
        ):
            condition = '(iii)'
        elif (
            solution_is_proper
            and solution_chi is not None
            and zero_proper_subset
            and any(value >= solution_chi for value in chi_values)
        ):
            condition = '(iv)'
        column_conditions.append(condition)
        zero_free_original.append(
            any(
                not _kaucher_contains_zero(matrix[row][column])
                for row in range(rows)
            )
        )

    is_maximal = bool(
        is_inner_estimate and all(condition is not None for condition in column_conditions)
    )
    is_maximal_for_all_distributions = bool(
        is_inner_estimate and all(zero_free_original)
    )
    return {
        'errors': (),
        'matrix': matrix,
        'rhs': rhs,
        'solution': solution,
        'a_quantifiers': dispersed_quantifiers,
        'a_quantifier_matrix': effective_matrix,
        'coefficient_quantifier_form': coefficient_quantifier_form,
        'b_quantifiers': b_quantifiers,
        'tolerance': tolerance,
        'characteristic_matrix': characteristic_matrix,
        'characteristic_rhs': characteristic_rhs,
        'products': products,
        'max_abs_residual': residual,
        'is_formal_solution': is_formal_solution,
        'is_proper': solution_is_proper,
        'is_inner_estimate': is_inner_estimate,
        'inner_box': list(solution) if solution_is_proper else None,
        'column_conditions': tuple(column_conditions),
        'original_columns_zero_free': tuple(zero_free_original),
        'is_maximal': is_maximal,
        'is_maximal_for_all_distributions': is_maximal_for_all_distributions,
    }


def check_formal_ae_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute theorem 11.2.2/11.4.2 facts without trusting the solver."""
    claim = getattr(certificate, 'claim', None)
    if claim not in FORMAL_AE_CLAIMS:
        envelope = check_certificate(certificate, claim, expected_inputs_hash)
        errors = list(envelope.errors)
        if 'claim does not match the expected claim' not in errors:
            errors.append('unknown formal AE claim')
        return CertificateCheck(False, tuple(errors), False)
    envelope = check_certificate(certificate, claim, expected_inputs_hash)
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if not isinstance(proof, dict) or 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    facts = formal_ae_proof_facts(proof['inputs'])
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    if _rational_kaucher_matrix(
        getattr(certificate, 'characteristic_matrix', None)
    ) != facts['characteristic_matrix']:
        errors.append('characteristic matrix does not match the recomputed system')
    if _rational_bounds(
        getattr(certificate, 'characteristic_rhs', None)
    ) != facts['characteristic_rhs']:
        errors.append('characteristic right-hand side does not match the recomputed system')
    if _rational_bounds(
        getattr(certificate, 'formal_solution', None)
    ) != facts['solution']:
        errors.append('formal solution does not match the proof inputs')
    if tuple(getattr(certificate, 'a_quantifiers', ())) != facts['a_quantifiers']:
        errors.append('coefficient quantifiers do not match the proof inputs')
    if facts['coefficient_quantifier_form'] == 'matrix' and _quantifier_matrix(
        getattr(certificate, 'a_quantifier_matrix', None)
    ) != facts['a_quantifier_matrix']:
        errors.append('coefficient quantifier matrix does not match the proof inputs')
    if tuple(getattr(certificate, 'b_quantifiers', ())) != facts['b_quantifiers']:
        errors.append('right-hand-side quantifiers do not match the proof inputs')

    certificate_residual = _fraction(getattr(certificate, 'max_abs_residual', None))
    if certificate_residual is None or certificate_residual != facts['max_abs_residual']:
        errors.append('max_abs_residual does not match the exact residual')
    certificate_tolerance = _fraction(getattr(certificate, 'tolerance', None))
    if certificate_tolerance is None or certificate_tolerance != facts['tolerance']:
        errors.append('tolerance does not match the proof inputs')

    certificate_inner_box = _rational_bounds(getattr(certificate, 'inner_box', None))
    if facts['inner_box'] is None:
        if getattr(certificate, 'inner_box', None) is not None:
            errors.append('inner box must be absent for an improper formal solution')
    elif certificate_inner_box != facts['inner_box']:
        errors.append('inner box does not match the proper formal solution')

    certificate_conditions = getattr(certificate, 'column_conditions', None)
    if not isinstance(certificate_conditions, (list, tuple)) or tuple(
        certificate_conditions
    ) != facts['column_conditions']:
        errors.append('column conditions do not match the recomputed maximality test')

    expected_flags = {
        'is_formal_solution': facts['is_formal_solution'],
        'is_proper': facts['is_proper'],
        'is_inner_estimate': facts['is_inner_estimate'],
        'is_maximal': facts['is_maximal'],
        'is_maximal_for_all_distributions': facts[
            'is_maximal_for_all_distributions'
        ],
    }
    for flag, expected in expected_flags.items():
        if bool(getattr(certificate, flag, None)) is not expected:
            errors.append(f'{flag} does not match the recomputed proof')

    if claim == FORMAL_AE_INNER_CLAIM:
        claim_holds = bool(facts['is_inner_estimate'])
    else:
        claim_holds = bool(facts['is_inner_estimate'] and facts['is_maximal'])
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _formal_ae_core_column_tag(
    characteristic_matrix: Sequence[Tuple[Fraction, Fraction]],
    solution: Sequence[Tuple[Fraction, Fraction]],
    solution_is_proper: bool,
    column: int,
) -> Tuple[Optional[str], bool]:
    """Recompute the priority order of the four algebraic column conditions."""
    zero_free = any(
        not _kaucher_contains_zero(row[column]) for row in characteristic_matrix
    )
    if zero_free:
        return '(i)', True

    zero_proper_subset = any(
        _kaucher_zero_is_proper_subset(row[column])
        for row in characteristic_matrix
    )
    proper_subset_of_zero = any(
        _kaucher_is_proper_subset_of_zero(row[column])
        for row in characteristic_matrix
    )
    column_solution = solution[column]
    if (
        solution_is_proper
        and not _kaucher_contains_zero(column_solution)
        and zero_proper_subset
        and proper_subset_of_zero
    ):
        return '(ii)', True
    if (
        solution_is_proper
        and column_solution == (0, 0)
        and zero_proper_subset
    ):
        return '(iii)', True
    if (
        solution_is_proper
        and _kaucher_zero_is_proper_subset(column_solution)
        and zero_proper_subset
    ):
        solution_chi = _kaucher_chi(column_solution)
        if any(
            _kaucher_chi(row[column]) >= solution_chi
            for row in characteristic_matrix
            if _kaucher_zero_is_proper_subset(row[column])
        ):
            return '(iv)', True
    return None, False


def check_formal_ae_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean formal AE residual and column-classification core.

    The input matrix is already the characteristic matrix of an AE system. This
    checker proves no quantifier conversion, solution-set inclusion or maximal
    inner estimate; it only checks exact rational Kaucher equalities and the
    four algebraic column predicates classified in the Lean core.
    """
    envelope = check_certificate(
        certificate, FORMAL_AE_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(inputs, _FORMAL_AE_CORE_SPEC, errors)

    matrix = _rational_kaucher_matrix(
        inputs.get('characteristic_matrix_endpoints')
    )
    rhs = _rational_bounds(inputs.get('rhs_endpoints'))
    solution = _rational_bounds(inputs.get('formal_solution_endpoints'))
    products = _rational_bounds(inputs.get('product_endpoints'))
    residuals = _rational_bounds(inputs.get('residual_endpoints'))
    tolerance = _fraction(inputs.get('tolerance'))
    if any(item is None for item in (
        matrix, rhs, solution, products, residuals, tolerance
    )):
        errors.append('formal AE core endpoints must be finite rational vectors')
        return CertificateCheck(False, tuple(errors), False)
    assert matrix is not None and rhs is not None and solution is not None
    assert products is not None and residuals is not None and tolerance is not None

    rows = len(matrix)
    columns = len(matrix[0])
    if (
        rows == 0
        or columns == 0
        or any(len(row) != columns for row in matrix)
        or len(rhs) != rows
        or len(solution) != columns
        or len(products) != rows
        or len(residuals) != rows
    ):
        errors.append('formal AE core dimensions are inconsistent')
        return CertificateCheck(False, tuple(errors), False)
    if tolerance < 0:
        errors.append('tolerance must be finite and nonnegative')
    elif tolerance != 0:
        errors.append('formal AE core requires zero tolerance')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    expected_products = []
    for row_index, row in enumerate(matrix):
        product = (Fraction(0), Fraction(0))
        for column, coefficient in enumerate(row):
            product = _kaucher_add(
                product, _kaucher_mul(coefficient, solution[column])
            )
        expected_products.append(product)
    if products != expected_products:
        errors.append('product endpoints do not match the exact Kaucher product')

    expected_residuals = [
        (
            abs(expected_products[row][0] - rhs[row][0]),
            abs(expected_products[row][1] - rhs[row][1]),
        )
        for row in range(rows)
    ]
    if residuals != expected_residuals:
        errors.append('residual endpoints do not match the exact formal residual')

    zero_residual = all(pair == (0, 0) for pair in expected_residuals)
    row_formal = all(
        expected_products[row] == rhs[row] for row in range(rows)
    )
    if bool(inputs.get('zero_residual_holds')) is not zero_residual:
        errors.append('zero residual flag does not match the recomputed residual')
    if bool(inputs.get('row_formal_holds')) is not row_formal:
        errors.append('row formal flag does not match the recomputed equations')
    if zero_residual != row_formal:
        errors.append('zero residual is not equivalent to the formal row equations')

    solution_is_proper = all(lower <= upper for lower, upper in solution)
    if bool(inputs.get('formal_solution_is_proper')) is not solution_is_proper:
        errors.append('formal solution properness flag does not match the endpoints')
    if not solution_is_proper:
        errors.append('formal solution is not proper')

    declared_tags = inputs.get('column_tags')
    declared_flags = inputs.get('column_maximality_holds')
    if (
        not isinstance(declared_tags, (list, tuple))
        or len(declared_tags) != columns
    ):
        errors.append('column tags have the wrong shape')
        return CertificateCheck(False, tuple(errors), False)
    if (
        not isinstance(declared_flags, (list, tuple))
        or len(declared_flags) != columns
    ):
        errors.append('column maximality flags have the wrong shape')
        return CertificateCheck(False, tuple(errors), False)

    computed_tags = []
    computed_flags = []
    for column in range(columns):
        tag, holds = _formal_ae_core_column_tag(
            matrix, solution, solution_is_proper, column
        )
        computed_tags.append(tag)
        computed_flags.append(holds)
    if tuple(declared_tags) != tuple(computed_tags):
        errors.append('column tags do not match the recomputed classification')
    if tuple(bool(item) for item in declared_flags) != tuple(computed_flags):
        errors.append(
            'column maximality flags do not match the recomputed conditions'
        )
    if bool(inputs.get('column_tag_soundness_holds')) is not all(computed_flags):
        errors.append('column tag soundness flag does not match the recomputed tags')

    claim_holds = bool(
        not errors
        and zero_residual
        and row_formal
        and solution_is_proper
        and all(computed_flags)
    )
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _check_one_bridge_case_core_inputs(
    case: Any, errors: List[str]
) -> bool:
    """Recompute one case payload without checking envelope-level contract fields."""
    if not isinstance(case, dict):
        errors.append('bridge case payload must be a dictionary')
        return False
    observed = _single_kernel_interval(case.get('observed_endpoints'))
    declared_exact = _single_kernel_interval(case.get('exact_endpoints'))
    if observed is None or declared_exact is None:
        errors.append('bridge case endpoints must be rational pairs')
        return False
    observed_ordered = observed[0] <= observed[1]
    if bool(case.get('observed_endpoints_ordered')) is not observed_ordered:
        errors.append('observed endpoint order flag does not match the endpoints')
    if not observed_ordered:
        errors.append('observed endpoints are not ordered')

    case_kind = case.get('case_kind')
    operation = case.get('operation_tag')
    arithmetic_kind = case.get('arithmetic_kind')
    exact: Optional[Tuple[Fraction, Fraction]] = None
    if case_kind == 'binary':
        if arithmetic_kind not in _KERNEL_ARITHMETIC_KINDS:
            errors.append('unknown arithmetic kind')
        if operation not in _KERNEL_BINARY_OPERATIONS:
            errors.append('unknown bridge operation tag')
        left = _single_kernel_interval(case.get('left_endpoints'))
        right = _single_kernel_interval(case.get('right_endpoints'))
        if left is None or right is None:
            errors.append('binary bridge operands must be rational pairs')
        elif not errors:
            exact = _kernel_binary_result(str(arithmetic_kind), str(operation), left, right)
            if exact is None:
                errors.append('binary operation is undefined for these operands')
    elif case_kind == 'elementary_function':
        if arithmetic_kind != '':
            errors.append('elementary bridge cases do not declare arithmetic kind')
        if operation not in _OUTWARD_FUNCTION_NAMES:
            errors.append('unknown bridge function tag')
        order = _outward_integer(case.get('order'))
        dyadic_exponent = _outward_integer(case.get('dyadic_exponent'))
        if order is None or order < 1:
            errors.append('series order must be a positive integer')
        if dyadic_exponent is None:
            errors.append('dyadic exponent must be an integer')
        if not errors:
            facts = outward_function_proof_facts(
                {
                    'function': operation,
                    'argument': case.get('argument'),
                    'lower': observed[0],
                    'upper': observed[1],
                    'order': order,
                    'dyadic_exponent': dyadic_exponent,
                }
            )
            errors.extend(str(item) for item in facts['errors'])
            if not facts['errors']:
                exact = (
                    facts['recomputed_lower'],
                    facts['recomputed_upper'],
                )
    else:
        errors.append('unknown bridge case kind')

    if errors or exact is None:
        return False
    exact_matches = declared_exact == exact
    if bool(case.get('exact_endpoints_match_rule')) is not exact_matches:
        errors.append('exact endpoint match flag does not match recomputation')
    enclosure = observed[0] <= exact[0] and exact[1] <= observed[1]
    if bool(case.get('enclosure_holds')) is not enclosure:
        errors.append('enclosure flag does not match the rational recomputation')
    return bool(
        not errors and exact_matches and observed_ordered and enclosure
    )


def check_bridge_case_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute rational enclosure for one or finitely many recorded cases.

    Only rational endpoints, discrete tags and recomputed flags are used. No
    compiled arithmetic is invoked and no claim is made that the observations
    were produced by the declared binary or by IEEE-754/Cython execution.
    """
    envelope = check_certificate(
        certificate, BRIDGE_CASE_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(inputs, _BRIDGE_CASE_CORE_SPEC, errors)

    if inputs.get('protocol') != BRIDGE_CASE_CORE_PROTOCOL:
        errors.append('bridge case protocol tag is incompatible')
    tolerance = _fraction(inputs.get('tolerance'))
    if tolerance is None or tolerance < 0:
        errors.append('tolerance must be finite and nonnegative')
    elif tolerance != 0:
        errors.append('bridge case core requires zero tolerance')

    if 'cases' in inputs:
        cases = inputs.get('cases')
        if not isinstance(cases, list) or not cases:
            errors.append('bridge case batch must be a nonempty list')
            return CertificateCheck(False, tuple(errors), False)
        declared_count = inputs.get('case_count')
        if (
            isinstance(declared_count, bool)
            or not isinstance(declared_count, int)
            or declared_count != len(cases)
        ):
            errors.append('case count does not match the bridge batch')
        case_holds = []
        for index, case in enumerate(cases):
            case_errors: List[str] = []
            case_holds.append(
                _check_one_bridge_case_core_inputs(case, case_errors)
            )
            errors.extend(f'case {index}: {item}' for item in case_errors)
        all_cases_hold = all(case_holds)
        if bool(inputs.get('all_cases_hold')) is not all_cases_hold:
            errors.append('all-cases flag does not match the bridge batch')
        claim_holds = bool(not errors and all_cases_hold)
        return CertificateCheck(not errors, tuple(errors), claim_holds)

    claim_holds = _check_one_bridge_case_core_inputs(inputs, errors)
    return CertificateCheck(not errors, tuple(errors), claim_holds)


_SOLVER_THEOREM_SPECS = {
    PRECONDITIONING_THEOREM_CLAIM: {
        'theorem_name': 'preconditioning_section_7_5_applicability',
        'base_claim': PRECONDITIONING_CLAIM,
        'base_checker': check_preconditioning_proof,
        'external_hypotheses': (
            'positive_vector_bound_implies_condition_7_38',
            'condition_7_38_implies_preconditioner_applicability',
        ),
        'checked_facts': (
            'condition_matrix_recomputed_from_rational_inputs',
            'positive_witness_inequality_checked_exactly',
            'applicability_flag_recomputed',
            'k_step_contraction_linkage_recomputed',
        ),
        'excluded_claims': (
            'solution_set_preservation',
            'optimal_preconditioner',
            'compiled_kernel_verification',
        ),
        'conclusion': 'preconditioner_applicable_by_section_7_5_condition',
    },
    EXISTENCE_THEOREM_CLAIM: {
        'theorem_name': 'krawczyk_existence_uniqueness',
        'base_claim': EXISTENCE_UNIQUENESS_CLAIM,
        'base_checker': check_existence_proof,
        'external_hypotheses': (
            'supplied_jacobian_box_encloses_the_true_jacobian',
            'krawczyk_fixed_point_theorem',
        ),
        'checked_facts': (
            'krawczyk_image_enclosure_recomputed',
            'preconditioner_nonsingularity_recomputed',
            'strict_inclusion_flags_recomputed',
            'affine_nesting_linkage_recomputed',
        ),
        'excluded_claims': (
            'global_uniqueness_outside_the_supplied_box',
            'residual_function_algorithm_verification',
            'compiled_kernel_verification',
        ),
        'conclusion': 'unique_zero_in_the_supplied_box',
    },
    OETTLI_THEOREM_CLAIM: {
        'theorem_name': 'oettli_characterization_membership',
        'base_claim': OETTLI_MEMBERSHIP_CLAIM,
        'base_checker': check_oettli_proof,
        'external_hypotheses': (
            'oettli_characterization_matches_the_declared_solution_set',
            'serialized_system_data_represents_the_supplied_interval_system',
        ),
        'checked_facts': (
            'left_and_right_sides_recomputed',
            'tolerance_condition_recomputed',
            'membership_flag_recomputed',
            'batch_residual_linkage_recomputed',
        ),
        'excluded_claims': (
            'complete_solution_set_enumeration',
            'lp_solver_verification',
            'compiled_kernel_verification',
        ),
        'conclusion': 'point_belongs_to_the_declared_solution_set',
    },
    ORTHANT_CELL_THEOREM_CLAIM: {
        'theorem_name': 'oettli_section_9_1_orthant_cell_feasibility',
        'base_claim': ORTHANT_CELL_CLAIM,
        'base_checker': check_rohn_cell_proof,
        'external_hypotheses': (
            'oettli_characterization_matches_the_orthant_constraints',
            'fourier_motzkin_elimination_is_sound',
        ),
        'checked_facts': (
            'point_constraint_violations_recomputed',
            'elimination_trace_replayed',
            'cell_decision_flags_recomputed',
            'fm_step_soundness_linkage_recomputed',
        ),
        'excluded_claims': (
            'rohn_theorem_9_3_1_extremal_hull',
            'global_solution_set_hull_from_one_cell',
            'complete_orthant_enumeration',
            'lp_solver_verification',
            'compiled_kernel_verification',
        ),
        'conclusion': 'orthant_cell_feasibility_decided_by_the_witness',
    },
    CELL_ENUMERATION_THEOREM_CLAIM: {
        'theorem_name': 'checked_cell_prefix_sequential_guarantee',
        'base_claim': CELL_ENUMERATION_CLAIM,
        'base_checker': check_jansson_guarantee_proof,
        'external_hypotheses': (
            'checked_orthant_cell_witnesses_are_sound',
            'distinct_sign_patterns_cover_the_enumerated_cells',
        ),
        'checked_facts': (
            'processed_cell_witnesses_rechecked',
            'sign_patterns_distinct_and_in_range',
            'sequential_guarantee_recomputed',
            'enumeration_completion_recomputed',
            'cell_points_batch_linkage_recomputed',
        ),
        'excluded_claims': (
            'jansson_stop_theorem',
            'canonical_itertools_product_order',
            'global_hull_before_full_enumeration',
            'complete_solution_set_without_full_enumeration',
            'lp_solver_verification',
            'compiled_kernel_verification',
        ),
        'conclusion': 'sequential_guarantee_from_checked_cells',
    },
    SUBDIVISION_BOUNDS_THEOREM_CLAIM: {
        'theorem_name': 'pss_pps_bounds_guarantee',
        'base_claim': SUBDIVISION_BOUNDS_CLAIM,
        'base_checker': check_subdivision_proof,
        'external_hypotheses': (
            'pss_pps_methods_are_sequentially_guaranteeing',
            'checked_cell_enumeration_supplies_reference_bounds',
        ),
        'checked_facts': (
            'history_bounds_recomputed',
            'tolerance_based_bounds_recomputed',
            'reference_hull_comparison_recomputed',
            'sequential_guarantee_recomputed',
            'enumeration_completion_recomputed',
            'history_nesting_linkage_recomputed',
        ),
        'excluded_claims': (
            'exact_optimal_hull_from_tolerance_comparison',
            'monotonicity_as_the_definition_of_sequential_guarantee',
            'optimality_outside_the_certified_hull',
            'correctness_of_the_legacy_pss_pps_implementation',
            'compiled_kernel_verification',
        ),
        'conclusion': 'bounds_guarantee_from_checked_history_and_cells',
    },
    FORMAL_AE_INNER_THEOREM_CLAIM: {
        'theorem_name': 'formal_ae_inner_estimate',
        'base_claim': FORMAL_AE_INNER_CLAIM,
        'base_checker': check_formal_ae_proof,
        'external_hypotheses': (
            'ae_characterization_matches_the_declared_solution_set',
            'kaucher_arithmetic_is_sound_for_the_declared_quantifiers',
        ),
        'checked_facts': (
            'characteristic_system_recomputed',
            'per_coefficient_quantifiers_recomputed',
            'max_abs_residual_recomputed',
            'inner_estimate_flag_recomputed',
            'formal_ae_core_linkage_recomputed',
        ),
        'excluded_claims': (
            'maximality_of_the_inner_box',
            'correctness_of_lp_fe_solver',
            'compiled_kernel_verification',
        ),
        'conclusion': 'inner_box_from_exact_residual_free_system',
    },
    FORMAL_AE_MAXIMALITY_THEOREM_CLAIM: {
        'theorem_name': 'formal_ae_inner_maximality',
        'base_claim': FORMAL_AE_MAXIMALITY_CLAIM,
        'base_checker': check_formal_ae_proof,
        'external_hypotheses': (
            'ae_characterization_matches_the_declared_solution_set',
            'theorem_11_4_2_column_conditions_imply_maximality',
        ),
        'checked_facts': (
            'characteristic_system_recomputed',
            'per_coefficient_quantifiers_recomputed',
            'max_abs_residual_recomputed',
            'column_conditions_recomputed',
            'maximality_flags_recomputed',
            'formal_ae_core_linkage_recomputed',
        ),
        'excluded_claims': (
            'maximality_for_undeclared_quantifier_distributions',
            'correctness_of_lp_fe_solver',
            'compiled_kernel_verification',
        ),
        'conclusion': 'maximal_inner_box_from_checked_column_conditions',
    },
}


_KERNEL_ARITHMETIC_KINDS = ('IR', 'KR')
_KERNEL_BINARY_OPERATIONS = ('add', 'sub', 'mul', 'div')


def _single_kernel_interval(value: Any) -> Optional[Tuple[Fraction, Fraction]]:
    if not isinstance(value, (list, tuple)):
        return None
    parsed = _rational_vector(value, 2)
    if parsed is None:
        return None
    return parsed[0], parsed[1]


def _ir_binary_result(
    operation: str,
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Optional[Tuple[Fraction, Fraction]]:
    if left[0] > left[1] or right[0] > right[1]:
        return None
    if operation == 'add':
        return left[0] + right[0], left[1] + right[1]
    if operation == 'sub':
        return left[0] - right[1], left[1] - right[0]
    if operation == 'mul':
        products = [
            left[0] * right[0],
            left[0] * right[1],
            left[1] * right[0],
            left[1] * right[1],
        ]
        return min(products), max(products)
    if operation == 'div':
        if right[0] <= 0 <= right[1]:
            return None
        quotients = [
            left[0] / right[0],
            left[0] / right[1],
            left[1] / right[0],
            left[1] / right[1],
        ]
        return min(quotients), max(quotients)
    return None


def _kr_binary_result(
    operation: str,
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Optional[Tuple[Fraction, Fraction]]:
    if operation == 'add':
        return left[0] + right[0], left[1] + right[1]
    if operation == 'sub':
        return left[0] - right[1], left[1] - right[0]
    if operation == 'mul':
        return _kaucher_mul(left, right)
    if operation == 'div':
        if min(right) <= 0 <= max(right):
            return None
        reciprocal = (Fraction(1) / right[1], Fraction(1) / right[0])
        return _kaucher_mul(left, reciprocal)
    return None


def _kernel_binary_result(
    arithmetic_kind: str,
    operation: str,
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Optional[Tuple[Fraction, Fraction]]:
    if arithmetic_kind == 'IR':
        return _ir_binary_result(operation, left, right)
    if arithmetic_kind == 'KR':
        return _kr_binary_result(operation, left, right)
    return None


def _kaucher_subset(
    inner: Tuple[Fraction, Fraction],
    outer: Tuple[Fraction, Fraction],
) -> bool:
    return outer[0] <= inner[0] and inner[1] <= outer[1]


def check_kernel_arithmetic_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute finite IR/KR operation and inclusion witnesses exactly."""
    claim = getattr(certificate, 'claim', None)
    if claim not in KERNEL_ARITHMETIC_CLAIMS:
        envelope = check_certificate(certificate, claim, expected_inputs_hash)
        errors = list(envelope.errors)
        if 'claim does not match the expected claim' not in errors:
            errors.append('unknown kernel arithmetic claim')
        return CertificateCheck(False, tuple(errors), False)
    envelope = check_certificate(certificate, claim, expected_inputs_hash)
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if not isinstance(proof, dict) or 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    inputs = proof['inputs']
    if not isinstance(inputs, dict):
        errors.append('proof inputs must be a dictionary')
        return CertificateCheck(False, tuple(errors), False)

    arithmetic_kind = inputs.get('arithmetic_kind')
    operation = inputs.get('operation')
    left = _single_kernel_interval(inputs.get('left_endpoints'))
    right = _single_kernel_interval(inputs.get('right_endpoints'))
    result = _single_kernel_interval(inputs.get('result_endpoints'))
    if arithmetic_kind not in _KERNEL_ARITHMETIC_KINDS:
        errors.append('unknown arithmetic kind')
    if operation not in _KERNEL_BINARY_OPERATIONS:
        errors.append('unknown binary operation')
    if left is None:
        errors.append('left endpoints have the wrong shape')
    if right is None:
        errors.append('right endpoints have the wrong shape')
    if result is None:
        errors.append('result endpoints have the wrong shape')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert left is not None and right is not None and result is not None

    ir_operands_are_nonproper = arithmetic_kind == 'IR' and (
        left[0] > left[1] or right[0] > right[1]
    )
    if ir_operands_are_nonproper:
        errors.append('IR operands must be proper intervals')

    recomputed = _kernel_binary_result(arithmetic_kind, operation, left, right)
    if recomputed is None:
        if not ir_operands_are_nonproper:
            errors.append('operation is undefined for the supplied divisor')
        return CertificateCheck(False, tuple(errors), False)
    if recomputed != result:
        errors.append('result endpoints do not match exact kernel semantics')

    certificate_result = _single_kernel_interval(
        getattr(certificate, 'result_endpoints', None)
    )
    if certificate_result != result:
        errors.append('certificate result endpoints do not match the proof')
    if bool(getattr(certificate, 'is_result_proper', None)) != (
        recomputed[0] <= recomputed[1]
    ):
        errors.append('result properness flag does not match the exact result')

    if claim == KERNEL_ARITHMETIC_CLAIM:
        claim_holds = not errors
        return CertificateCheck(not errors, tuple(errors), claim_holds)

    inclusion_fields = {
        'left_inner_endpoints': 'left inner endpoints',
        'left_outer_endpoints': 'left outer endpoints',
        'right_inner_endpoints': 'right inner endpoints',
        'right_outer_endpoints': 'right outer endpoints',
        'result_inner_endpoints': 'result inner endpoints',
        'result_outer_endpoints': 'result outer endpoints',
    }
    parsed_fields = {
        name: _single_kernel_interval(inputs.get(name))
        for name in inclusion_fields
    }
    for name, description in inclusion_fields.items():
        if parsed_fields[name] is None:
            errors.append(f'{description} have the wrong shape')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    left_inner = parsed_fields['left_inner_endpoints']
    left_outer = parsed_fields['left_outer_endpoints']
    right_inner = parsed_fields['right_inner_endpoints']
    right_outer = parsed_fields['right_outer_endpoints']
    result_inner = parsed_fields['result_inner_endpoints']
    result_outer = parsed_fields['result_outer_endpoints']
    assert left_inner is not None and left_outer is not None
    assert right_inner is not None and right_outer is not None
    assert result_inner is not None and result_outer is not None

    if not _kaucher_subset(left_inner, left_outer):
        errors.append('left operand inclusion does not hold')
    if not _kaucher_subset(right_inner, right_outer):
        errors.append('right operand inclusion does not hold')
    ir_operands_are_nonproper = arithmetic_kind == 'IR' and any(
        interval[0] > interval[1]
        for interval in (left_inner, left_outer, right_inner, right_outer)
    )
    if ir_operands_are_nonproper:
        errors.append('IR inclusion operands must be proper intervals')

    recomputed_inner = _kernel_binary_result(
        arithmetic_kind, operation, left_inner, right_inner
    )
    recomputed_outer = _kernel_binary_result(
        arithmetic_kind, operation, left_outer, right_outer
    )
    if recomputed_inner is None or recomputed_outer is None:
        if not ir_operands_are_nonproper:
            errors.append('operation is undefined for an inclusion divisor')
        return CertificateCheck(False, tuple(errors), False)
    if recomputed_inner != result_inner:
        errors.append('inner result does not match exact kernel semantics')
    if recomputed_outer != result_outer:
        errors.append('outer result does not match exact kernel semantics')
    if not _kaucher_subset(result_inner, result_outer):
        errors.append('inclusion monotonicity fails for the supplied operands')

    for name, expected in parsed_fields.items():
        certificate_value = _single_kernel_interval(getattr(certificate, name, None))
        if certificate_value != expected:
            errors.append(f'certificate {name} do not match the proof')

    claim_holds = not errors
    return CertificateCheck(not errors, tuple(errors), claim_holds)


_KAUCHER_IDENTITY_LAWS = frozenset((
    'dual_involution',
    'dual_add',
    'dual_sub',
    'dual_mul',
    'dual_opp',
    'opp_involution',
    'opp_add',
    'inv_involution',
    'inv_dual',
    'pro_involution',
    'pro_dual',
))
_KAUCHER_UNARY_LAWS = frozenset((
    'dual_involution',
    'dual_opp',
    'opp_involution',
    'inv_involution',
    'inv_dual',
    'pro_involution',
    'pro_dual',
))


def _kaucher_opp(value: Tuple[Fraction, Fraction]) -> Tuple[Fraction, Fraction]:
    return -value[0], -value[1]


def _kaucher_pro(value: Tuple[Fraction, Fraction]) -> Tuple[Fraction, Fraction]:
    return min(value), max(value)


def _kaucher_meet(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    return max(left[0], right[0]), min(left[1], right[1])


def _kaucher_join(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    return min(left[0], right[0]), max(left[1], right[1])


def _kaucher_inv(value: Tuple[Fraction, Fraction]) -> Optional[Tuple[Fraction, Fraction]]:
    if min(value) <= 0 <= max(value):
        return None
    return Fraction(1) / value[0], Fraction(1) / value[1]


def _kaucher_nonzero(value: Tuple[Fraction, Fraction]) -> bool:
    return value != (Fraction(0), Fraction(0))


def _kaucher_zero(value: Tuple[Fraction, Fraction]) -> bool:
    return value == (Fraction(0), Fraction(0))


def _kaucher_identity_sides(
    law: str,
    operands: List[Tuple[Fraction, Fraction]],
) -> Optional[Tuple[Tuple[Fraction, Fraction], Tuple[Fraction, Fraction]]]:
    if law in _KAUCHER_UNARY_LAWS and len(operands) != 1:
        return None
    if law not in _KAUCHER_UNARY_LAWS and len(operands) != 2:
        return None
    first = operands[0]
    if law == 'dual_involution':
        return _kaucher_dual(_kaucher_dual(first)), first
    if law == 'opp_involution':
        return _kaucher_opp(_kaucher_opp(first)), first
    if law == 'pro_involution':
        return _kaucher_pro(_kaucher_pro(first)), _kaucher_pro(first)
    if law == 'pro_dual':
        return _kaucher_pro(_kaucher_dual(first)), _kaucher_pro(first)
    if law == 'inv_involution':
        inverse = _kaucher_inv(first)
        if inverse is None:
            return None
        second_inverse = _kaucher_inv(inverse)
        return second_inverse, first
    if law == 'inv_dual':
        inverse = _kaucher_inv(first)
        dual_inverse = _kaucher_inv(_kaucher_dual(first))
        if inverse is None or dual_inverse is None:
            return None
        return dual_inverse, _kaucher_dual(inverse)
    if law == 'dual_opp':
        return _kaucher_opp(_kaucher_dual(first)), _kaucher_dual(_kaucher_opp(first))
    second = operands[1]
    if law == 'dual_add':
        return (
            _kaucher_dual(_kaucher_add(first, second)),
            _kaucher_add(_kaucher_dual(first), _kaucher_dual(second)),
        )
    if law == 'dual_sub':
        return (
            _kaucher_dual(_kaucher_sub(first, second)),
            _kaucher_sub(_kaucher_dual(first), _kaucher_dual(second)),
        )
    if law == 'dual_mul':
        return (
            _kaucher_dual(_kaucher_mul(first, second)),
            _kaucher_mul(_kaucher_dual(first), _kaucher_dual(second)),
        )
    if law == 'opp_add':
        return (
            _kaucher_opp(_kaucher_add(first, second)),
            _kaucher_add(_kaucher_opp(first), _kaucher_opp(second)),
        )
    return None


def _kaucher_sub(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    return left[0] - right[1], left[1] - right[0]


def kaucher_identity_proof_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute one exact Kaucher identity without trusting the solver."""
    if not isinstance(inputs, dict):
        return {'errors': ['proof inputs must be a dictionary']}
    errors: List[str] = []
    law = inputs.get('law')
    if law not in _KAUCHER_IDENTITY_LAWS:
        errors.append('unknown Kaucher identity law')

    raw_operands = inputs.get('operands')
    operands = None
    if not isinstance(raw_operands, (list, tuple)) or not raw_operands:
        errors.append('identity operands have the wrong shape')
    else:
        operands = []
        for index, item in enumerate(raw_operands):
            parsed = _rational_bounds([item])
            if parsed is None or len(parsed) != 1:
                errors.append(f'operand {index} has the wrong shape')
                operands = None
                break
            operands.append(parsed[0])

    expected = _rational_bounds([inputs.get('expected_endpoints')])
    if expected is None or len(expected) != 1:
        errors.append('expected endpoints have the wrong shape')
        expected = None
    if errors:
        return {'errors': tuple(errors)}

    assert isinstance(law, str) and operands is not None and expected is not None
    sides = _kaucher_identity_sides(law, operands)
    if sides is None:
        errors.append('identity law is undefined for the supplied operands')
        return {'errors': tuple(errors)}
    left, right = sides
    claimed_expected = expected[0]
    identity_holds = left == right and claimed_expected == left
    return {
        'errors': (),
        'law': law,
        'operands': tuple(operands),
        'expected': left,
        'claimed_expected': claimed_expected,
        'expected_matches': claimed_expected == left,
        'left': left,
        'right': right,
        'identity_holds': identity_holds,
    }


def kaucher_zero_divisor_proof_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute whether two exact Kaucher pairs multiply to zero."""
    if not isinstance(inputs, dict):
        return {'errors': ['proof inputs must be a dictionary']}
    errors: List[str] = []
    left = _rational_bounds([inputs.get('left_endpoints')])
    right = _rational_bounds([inputs.get('right_endpoints')])
    product = _rational_bounds([inputs.get('product_endpoints')])
    if left is None or len(left) != 1:
        errors.append('left endpoints have the wrong shape')
    if right is None or len(right) != 1:
        errors.append('right endpoints have the wrong shape')
    if product is None or len(product) != 1:
        errors.append('product endpoints have the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None and product is not None

    recomputed = _kaucher_mul(left[0], right[0])
    is_zero_divisor = bool(
        _kaucher_zero(recomputed)
        and _kaucher_nonzero(left[0])
        and _kaucher_nonzero(right[0])
    )
    product_matches = product[0] == recomputed
    return {
        'errors': (),
        'left': left[0],
        'right': right[0],
        'product': product[0],
        'recomputed_product': recomputed,
        'product_matches': product_matches,
        'is_zero_divisor': is_zero_divisor,
    }


def kaucher_lattice_proof_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute exact Kaucher meet/join and lattice-law witnesses."""
    if not isinstance(inputs, dict):
        return {'errors': ['proof inputs must be a dictionary']}
    errors: List[str] = []
    parsed: Dict[str, Tuple[Fraction, Fraction]] = {}
    for name in ('left_endpoints', 'right_endpoints', 'meet_endpoints', 'join_endpoints'):
        value = _rational_bounds([inputs.get(name)])
        if value is None or len(value) != 1:
            errors.append(f'{name} have the wrong shape')
        else:
            parsed[name] = value[0]
    if errors:
        return {'errors': tuple(errors)}

    left = parsed['left_endpoints']
    right = parsed['right_endpoints']
    meet = _kaucher_meet(left, right)
    join = _kaucher_join(left, right)
    facts = {
        'errors': (),
        'left': left,
        'right': right,
        'meet': meet,
        'join': join,
        'claimed_meet': parsed['meet_endpoints'],
        'claimed_join': parsed['join_endpoints'],
        'meet_matches': meet == parsed['meet_endpoints'],
        'join_matches': join == parsed['join_endpoints'],
        'meet_commutative': _kaucher_meet(left, right) == _kaucher_meet(right, left),
        'join_commutative': _kaucher_join(left, right) == _kaucher_join(right, left),
        'meet_idempotent': _kaucher_meet(left, left) == left,
        'join_idempotent': _kaucher_join(left, left) == left,
        'meet_absorption': _kaucher_meet(left, join) == left,
        'join_absorption': _kaucher_join(left, meet) == left,
        'meet_below_left': _kaucher_subset(meet, left),
        'meet_below_right': _kaucher_subset(meet, right),
        'left_below_join': _kaucher_subset(left, join),
        'right_below_join': _kaucher_subset(right, join),
    }
    law_names = (
        'meet_matches',
        'join_matches',
        'meet_commutative',
        'join_commutative',
        'meet_idempotent',
        'join_idempotent',
        'meet_absorption',
        'join_absorption',
        'meet_below_left',
        'meet_below_right',
        'left_below_join',
        'right_below_join',
    )
    facts['all_laws_hold'] = all(facts[name] for name in law_names)
    return facts


def check_kernel_kaucher_algebra_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute Kaucher identities, zero divisors and lattice laws exactly."""
    claim = getattr(certificate, 'claim', None)
    if claim not in KERNEL_KAUCHER_ALGEBRA_CLAIMS:
        envelope = check_certificate(certificate, claim, expected_inputs_hash)
        errors = list(envelope.errors)
        if 'claim does not match the expected claim' not in errors:
            errors.append('unknown kernel Kaucher algebra claim')
        return CertificateCheck(False, tuple(errors), False)
    envelope = check_certificate(certificate, claim, expected_inputs_hash)
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if not isinstance(proof, dict) or 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    inputs = proof['inputs']
    if not isinstance(inputs, dict):
        errors.append('proof inputs must be a dictionary')
        return CertificateCheck(False, tuple(errors), False)

    if claim == KERNEL_KAUCHER_LAW_CLAIM:
        facts = kaucher_identity_proof_facts(inputs)
        errors.extend(str(item) for item in facts['errors'])
        if errors:
            return CertificateCheck(False, tuple(errors), False)
        if getattr(certificate, 'law', None) != facts['law']:
            errors.append('law does not match the proof inputs')
        if _rational_bounds(getattr(certificate, 'operands_endpoints', None)) != list(
            facts['operands']
        ):
            errors.append('identity operands do not match the proof inputs')
        if _rational_bounds(
            [getattr(certificate, 'expected_endpoints', None)]
        ) != [facts['claimed_expected']]:
            errors.append('expected endpoints do not match the proof inputs')
        if not facts['expected_matches']:
            errors.append('claimed expected endpoints do not match the identity')
        if _rational_bounds(
            [getattr(certificate, 'recomputed_left', None)]
        ) != [facts['left']]:
            errors.append('left identity side does not match the recomputation')
        if _rational_bounds(
            [getattr(certificate, 'recomputed_right', None)]
        ) != [facts['right']]:
            errors.append('right identity side does not match the recomputation')
        if bool(getattr(certificate, 'identity_holds', None)) is not facts[
            'identity_holds'
        ]:
            errors.append('identity flag does not match the recomputation')
        return CertificateCheck(
            not errors, tuple(errors), bool(facts['identity_holds'])
        )

    if claim == KERNEL_ZERO_DIVISOR_CLAIM:
        facts = kaucher_zero_divisor_proof_facts(inputs)
        errors.extend(str(item) for item in facts['errors'])
        if errors:
            return CertificateCheck(False, tuple(errors), False)
        if not facts['product_matches']:
            errors.append('product endpoints do not match the exact product')
        if bool(getattr(certificate, 'is_zero_divisor', None)) is not facts[
            'is_zero_divisor'
        ]:
            errors.append('zero-divisor flag does not match the exact product')
        if _rational_bounds(
            [getattr(certificate, 'recomputed_product', None)]
        ) != [facts['recomputed_product']]:
            errors.append('recomputed product does not match the proof inputs')
        return CertificateCheck(
            not errors, tuple(errors), bool(facts['is_zero_divisor'])
        )

    facts = kaucher_lattice_proof_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if not facts['meet_matches']:
        errors.append('meet endpoints do not match exact lattice meet')
    if not facts['join_matches']:
        errors.append('join endpoints do not match exact lattice join')
    if _rational_bounds([getattr(certificate, 'meet_endpoints', None)]) != [
        facts['claimed_meet']
    ]:
        errors.append('certificate meet endpoints do not match the proof')
    if _rational_bounds([getattr(certificate, 'join_endpoints', None)]) != [
        facts['claimed_join']
    ]:
        errors.append('certificate join endpoints do not match the proof')
    if _rational_bounds([getattr(certificate, 'recomputed_meet', None)]) != [
        facts['meet']
    ]:
        errors.append('certificate meet does not match the recomputation')
    if _rational_bounds([getattr(certificate, 'recomputed_join', None)]) != [
        facts['join']
    ]:
        errors.append('certificate join does not match the recomputation')
    if bool(getattr(certificate, 'all_laws_hold', None)) is not facts['all_laws_hold']:
        errors.append('lattice flags do not match the recomputation')
    return CertificateCheck(not errors, tuple(errors), bool(facts['all_laws_hold']))


_OUTWARD_FUNCTION_NAMES = frozenset(('sqrt', 'exp', 'log', 'sin', 'cos'))
_MAX_LOG_DYADIC_EXPONENT = 64


def _outward_integer(value: Any) -> Optional[int]:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return None
    return None


def _floor_fraction(value: Fraction) -> Fraction:
    """Exact rational floor; Fraction always carries a positive denominator."""
    return Fraction(value.numerator // value.denominator)


def _ceil_fraction(value: Fraction) -> Fraction:
    """Exact rational ceiling without floating-point arithmetic."""
    return -_floor_fraction(-value)


def _exp_positive_enclosure(
    value: Fraction,
    order: int,
) -> Optional[Tuple[Fraction, Fraction]]:
    if value < 0 or order < 1 or value >= order + 1:
        return None
    partial_sum = Fraction(0)
    term = Fraction(1)
    for index in range(order):
        partial_sum += term
        term *= value / (index + 1)
    tail_ratio = value / (order + 1)
    tail_bound = term / (1 - tail_ratio)
    return partial_sum, partial_sum + tail_bound


def _exp_enclosure(
    value: Fraction,
    order: int,
) -> Optional[Tuple[Fraction, Fraction]]:
    if order < 1:
        return None
    if value >= 0:
        return _exp_positive_enclosure(value, order)
    positive = _exp_positive_enclosure(-value, order)
    if positive is None or positive[0] <= 0:
        return None
    return Fraction(1) / positive[1], Fraction(1) / positive[0]


def _atanh_positive_enclosure(
    value: Fraction,
    order: int,
) -> Optional[Tuple[Fraction, Fraction]]:
    if order < 1 or value < 0 or value >= 1:
        return None
    partial_sum = Fraction(0)
    term = value
    for index in range(order):
        partial_sum += term / (2 * index + 1)
        term *= value * value
    tail_bound = (term / (2 * order + 1)) / (1 - value * value)
    doubled = 2 * partial_sum
    return doubled, doubled + 2 * tail_bound


def _log_enclosure(
    value: Fraction,
    order: int,
    dyadic_exponent: int,
) -> Optional[Tuple[Fraction, Fraction]]:
    if value <= 0 or order < 1 or abs(dyadic_exponent) > _MAX_LOG_DYADIC_EXPONENT:
        return None
    reduced = value / (Fraction(2) ** dyadic_exponent)
    if reduced < 1 or reduced > 2:
        return None
    z_value = (reduced - 1) / (reduced + 1)
    log_reduced = _atanh_positive_enclosure(z_value, order)
    log_two = _atanh_positive_enclosure(Fraction(1, 3), order)
    if log_reduced is None or log_two is None:
        return None
    if dyadic_exponent >= 0:
        lower = dyadic_exponent * log_two[0] + log_reduced[0]
        upper = dyadic_exponent * log_two[1] + log_reduced[1]
    else:
        lower = dyadic_exponent * log_two[1] + log_reduced[0]
        upper = dyadic_exponent * log_two[0] + log_reduced[1]
    return lower, upper


def _alternating_enclosure(
    magnitude: Fraction,
    order: int,
    is_sine: bool,
) -> Optional[Tuple[Fraction, Fraction]]:
    if order < 1 or magnitude < 0 or magnitude > 1:
        return None
    partial_sum = Fraction(0)
    for index in range(order):
        exponent = 2 * index + 1 if is_sine else 2 * index
        partial_sum += (-1) ** index * magnitude ** exponent / factorial(exponent)
    next_exponent = 2 * order + 1 if is_sine else 2 * order
    next_term = magnitude ** next_exponent / factorial(next_exponent)
    if order % 2 == 0:
        return partial_sum, partial_sum + next_term
    return partial_sum - next_term, partial_sum


def _outward_function_bounds(
    function: str,
    argument: Fraction,
    order: int,
    dyadic_exponent: int,
) -> Optional[Tuple[Fraction, Fraction]]:
    if function == 'sqrt':
        if argument < 0:
            return None
        return Fraction(0), max(Fraction(1), argument)
    if function == 'exp':
        return _exp_enclosure(argument, order)
    if function == 'log':
        return _log_enclosure(argument, order, dyadic_exponent)
    if function in ('sin', 'cos'):
        magnitude = abs(argument)
        enclosure = _alternating_enclosure(magnitude, order, function == 'sin')
        if enclosure is None:
            return None
        if function == 'cos' or argument >= 0:
            return enclosure
        return -enclosure[1], -enclosure[0]
    return None


def outward_function_bounds(
    function: str,
    argument: object,
    order: int,
    dyadic_exponent: int = 0,
) -> Optional[Tuple[Fraction, Fraction]]:
    """Return canonical exact rational bounds for one elementary function point."""
    if function not in _OUTWARD_FUNCTION_NAMES:
        return None
    parsed_argument = _fraction(argument)
    if parsed_argument is None:
        return None
    if function == 'sqrt':
        if parsed_argument < 0:
            return None
        return Fraction(0), max(Fraction(1), parsed_argument)
    return _outward_function_bounds(
        function, parsed_argument, order, dyadic_exponent
    )


def outward_function_proof_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute a rational enclosure for one elementary function point."""
    if not isinstance(inputs, dict):
        return {'errors': ['proof inputs must be a dictionary']}
    errors: List[str] = []
    function = inputs.get('function')
    if function not in _OUTWARD_FUNCTION_NAMES:
        errors.append('unknown elementary function')

    argument = _fraction(inputs.get('argument'))
    lower = _fraction(inputs.get('lower'))
    upper = _fraction(inputs.get('upper'))
    order = _outward_integer(inputs.get('order'))
    dyadic_exponent = _outward_integer(inputs.get('dyadic_exponent'))
    if argument is None:
        errors.append('argument must be a finite rational')
    if lower is None:
        errors.append('lower endpoint must be a finite rational')
    if upper is None:
        errors.append('upper endpoint must be a finite rational')
    if order is None or order < 1:
        errors.append('series order must be a positive integer')
    if dyadic_exponent is None:
        errors.append('dyadic exponent must be an integer')
    if errors:
        return {'errors': tuple(errors)}
    assert isinstance(function, str)
    assert argument is not None and lower is not None and upper is not None
    assert order is not None and dyadic_exponent is not None

    bounds = _outward_function_bounds(function, argument, order, dyadic_exponent)
    if bounds is None:
        errors.append('function is undefined for the supplied proof parameters')
        return {'errors': tuple(errors)}
    recomputed_lower, recomputed_upper = bounds
    if function == 'sqrt':
        sqrt_holds = bool(
            argument >= 0
            and lower >= 0
            and lower <= upper
            and lower * lower <= argument <= upper * upper
        )
        is_enclosed = sqrt_holds
    else:
        if lower > upper:
            errors.append('claimed lower endpoint exceeds the upper endpoint')
        is_enclosed = bool(
            lower <= recomputed_lower and recomputed_upper <= upper
        )

    if errors:
        return {'errors': tuple(errors)}
    return {
        'errors': (),
        'function': function,
        'argument': argument,
        'lower': lower,
        'upper': upper,
        'order': order,
        'dyadic_exponent': dyadic_exponent,
        'recomputed_lower': recomputed_lower,
        'recomputed_upper': recomputed_upper,
        'is_enclosed': is_enclosed,
    }


def check_outward_function_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute elementary outward-rounding witnesses without float trust."""
    claim = getattr(certificate, 'claim', None)
    if claim != KERNEL_OUTWARD_FUNCTION_CLAIM:
        envelope = check_certificate(certificate, claim, expected_inputs_hash)
        errors = list(envelope.errors)
        if 'claim does not match the expected claim' not in errors:
            errors.append('unknown outward rounding claim')
        return CertificateCheck(False, tuple(errors), False)
    envelope = check_certificate(certificate, claim, expected_inputs_hash)
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if not isinstance(proof, dict) or 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    facts = outward_function_proof_facts(proof['inputs'])
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    if getattr(certificate, 'function', None) != facts['function']:
        errors.append('function does not match the proof inputs')
    if _fraction(getattr(certificate, 'argument', None)) != facts['argument']:
        errors.append('argument does not match the proof inputs')
    if _fraction(getattr(certificate, 'lower', None)) != facts['lower']:
        errors.append('lower endpoint does not match the proof inputs')
    if _fraction(getattr(certificate, 'upper', None)) != facts['upper']:
        errors.append('upper endpoint does not match the proof inputs')
    if _outward_integer(getattr(certificate, 'order', None)) != facts['order']:
        errors.append('series order does not match the proof inputs')
    if _outward_integer(
        getattr(certificate, 'dyadic_exponent', None)
    ) != facts['dyadic_exponent']:
        errors.append('dyadic exponent does not match the proof inputs')
    if _fraction(getattr(certificate, 'recomputed_lower', None)) != facts[
        'recomputed_lower'
    ]:
        errors.append('recomputed lower bound does not match the exact bound')
    if _fraction(getattr(certificate, 'recomputed_upper', None)) != facts[
        'recomputed_upper'
    ]:
        errors.append('recomputed upper bound does not match the exact bound')
    if bool(getattr(certificate, 'is_enclosed', None)) is not facts['is_enclosed']:
        errors.append('enclosure flag does not match the recomputed proof')

    return CertificateCheck(not errors, tuple(errors), bool(facts['is_enclosed']))


# WP-4 scoped slice: a machine-checked rational witness for the real square
# root. This is not a compiled, IEEE-754, libm or series-remainder claim.


_SQRT_RATIONAL_WITNESS_WIRE_KEY_ERROR = (
    'sqrt rational witness wire keys must be plain strings'
)
_SQRT_RATIONAL_WITNESS_WIRE_VALUE_ERROR = (
    'sqrt rational witness checker inputs must use plain built-in wire values'
)
_SQRT_RATIONAL_WITNESS_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_SQRT_RATIONAL_WITNESS_SPEC: Dict[str, Any] = {
    'theorem_name': 'sqrt_rational_witness_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'argument_nonnegative',
        'endpoints_nonnegative',
        'endpoint_order',
        'lower_square_bound',
        'upper_square_bound',
        'sqrt_witness_recomputed',
        'sqrt_rational_witness_enclosure_holds',
    ),
    'excluded_claims': _SQRT_RATIONAL_WITNESS_NON_CLAIMS,
    'conclusion': 'sqrt_rational_witness_enclosure',
}


def sqrt_rational_witness_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the rational sqrt witness slice."""
    return dict(_SQRT_RATIONAL_WITNESS_SPEC)


# WP-4 strict slice E: compose the rational square-bracket sqrt witness with
# the bounded directed-rounding model. Every theorem hypothesis is a rational
# fact the checker can recompute exactly.
_SQRT_OUTWARD_ROUNDING_WIRE_KEY_ERROR = (
    'sqrt outward rounding wire keys must be plain strings'
)
_SQRT_OUTWARD_ROUNDING_WIRE_VALUE_ERROR = (
    'sqrt outward rounding checker inputs must use plain built-in wire values'
)
_SQRT_OUTWARD_ROUNDING_SPEC: Dict[str, Any] = {
    'theorem_name': 'sqrt_outward_rounding',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'argument_nonnegative',
        'endpoints_nonnegative',
        'endpoint_order',
        'lower_square_bound',
        'upper_square_bound',
        'format_unit_positive',
        'format_steps_positive',
        'lower_in_range',
        'upper_in_range',
        'rounddown_lower_recomputed',
        'roundup_upper_recomputed',
        'directed_lower_witness',
        'directed_upper_witness',
        'sqrt_outward_rounding_holds',
    ),
    'excluded_claims': _SQRT_RATIONAL_WITNESS_NON_CLAIMS,
    'conclusion': 'sqrt_outward_rounding',
}


def sqrt_outward_rounding_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the sqrt outward rounding theorem."""
    return dict(_SQRT_OUTWARD_ROUNDING_SPEC)


def sqrt_outward_rounding_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the sqrt outward-rounding contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'argument_nonnegative': False,
        'endpoints_nonnegative': False,
        'endpoint_order': False,
        'lower_square_bound': False,
        'upper_square_bound': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'lower_in_range': False,
        'upper_in_range': False,
        'rounddown_lower_recomputed': False,
        'roundup_upper_recomputed': False,
        'directed_lower_witness': False,
        'directed_upper_witness': False,
        'sqrt_outward_rounding_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = ('sqrt outward rounding inputs must be a dictionary',)
        return result
    argument = _sqrt_witness_rational(dict.get(inputs, 'argument'))
    lo = _sqrt_witness_rational(dict.get(inputs, 'lo'))
    hi = _sqrt_witness_rational(dict.get(inputs, 'hi'))
    unit = _sqrt_witness_rational(dict.get(inputs, 'format_unit'))
    steps = _exp_witness_order(dict.get(inputs, 'format_steps'))
    if argument is None or lo is None or hi is None or unit is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lo is None:
            errors.append('lo must be an exact rational wire value')
        if hi is None:
            errors.append('hi must be an exact rational wire value')
        if unit is None:
            errors.append('format_unit must be an exact rational wire value')
        result['errors'] = tuple(errors)
        return result
    if steps is None:
        result['errors'] = (
            'format_steps must be an exact built-in positive integer',
        )
        return result

    result['rational_wire_parsed'] = True
    result['argument_nonnegative'] = bool(argument >= 0)
    result['endpoints_nonnegative'] = bool(lo >= 0 and hi >= 0)
    result['endpoint_order'] = bool(lo <= hi)
    result['lower_square_bound'] = bool(lo * lo <= argument)
    result['upper_square_bound'] = bool(argument <= hi * hi)
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    if not (result['format_unit_positive'] and result['format_steps_positive']):
        return result

    limit = _format_limit(unit, steps)
    result['lower_in_range'] = bool(-limit <= lo <= limit)
    result['upper_in_range'] = bool(-limit <= hi <= limit)
    rounded_down = _format_round_down(unit, steps, lo)
    rounded_up = _format_round_up(unit, steps, hi)
    result['rounddown_lower_recomputed'] = True
    result['roundup_upper_recomputed'] = True
    result['directed_lower_witness'] = bool(rounded_down <= lo)
    result['directed_upper_witness'] = bool(hi <= rounded_up)
    result['sqrt_outward_rounding_holds'] = bool(
        result['rational_wire_parsed']
        and result['argument_nonnegative']
        and result['endpoints_nonnegative']
        and result['endpoint_order']
        and result['lower_square_bound']
        and result['upper_square_bound']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['lower_in_range']
        and result['upper_in_range']
        and result['rounddown_lower_recomputed']
        and result['roundup_upper_recomputed']
        and result['directed_lower_witness']
        and result['directed_upper_witness']
    )
    return result


def check_sqrt_outward_rounding_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the sqrt directed-rounding contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _SQRT_OUTWARD_ROUNDING_WIRE_KEY_ERROR,
            _SQRT_OUTWARD_ROUNDING_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sqrt outward rounding inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SQRT_OUTWARD_ROUNDING_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _SQRT_OUTWARD_ROUNDING_SPEC, errors
    )
    facts = sqrt_outward_rounding_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _SQRT_OUTWARD_ROUNDING_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sqrt outward rounding fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a sqrt outward rounding certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sqrt_outward_rounding_holds']),
    )


def _sqrt_witness_rational(value: Any) -> Optional[Fraction]:
    """Parse one exact rational wire value without accepting built-in subclasses."""
    if type(value) is not dict:
        return None
    keys = dict.keys(value)
    if len(keys) != 2 or 'numerator' not in keys or 'denominator' not in keys:
        return None
    numerator = dict.__getitem__(value, 'numerator')
    denominator = dict.__getitem__(value, 'denominator')
    if type(numerator) is not int or type(denominator) is not int:
        return None
    if denominator <= 0:
        return None
    return Fraction(numerator, denominator)


def sqrt_rational_witness_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the rational square-root witness facts without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'argument_nonnegative': False,
        'endpoints_nonnegative': False,
        'endpoint_order': False,
        'lower_square_bound': False,
        'upper_square_bound': False,
        'sqrt_witness_recomputed': False,
        'sqrt_rational_witness_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = ('sqrt rational witness inputs must be a dictionary',)
        return result
    argument = _sqrt_witness_rational(dict.get(inputs, 'argument'))
    lower = _sqrt_witness_rational(dict.get(inputs, 'lo'))
    upper = _sqrt_witness_rational(dict.get(inputs, 'hi'))
    if argument is None or lower is None or upper is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lower is None:
            errors.append('lo must be an exact rational wire value')
        if upper is None:
            errors.append('hi must be an exact rational wire value')
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    result['argument_nonnegative'] = bool(argument >= 0)
    result['endpoints_nonnegative'] = bool(lower >= 0 and upper >= 0)
    result['endpoint_order'] = bool(lower <= upper)
    result['lower_square_bound'] = bool(lower * lower <= argument)
    result['upper_square_bound'] = bool(argument <= upper * upper)
    result['sqrt_witness_recomputed'] = bool(
        result['rational_wire_parsed']
        and result['argument_nonnegative']
        and result['endpoints_nonnegative']
        and result['endpoint_order']
        and result['lower_square_bound']
        and result['upper_square_bound']
    )
    result['sqrt_rational_witness_enclosure_holds'] = bool(
        result['sqrt_witness_recomputed']
    )
    return result


def check_sqrt_rational_witness_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the machine-checked rational sqrt witness core in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _SQRT_RATIONAL_WITNESS_WIRE_KEY_ERROR,
            _SQRT_RATIONAL_WITNESS_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sqrt rational witness inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _SQRT_RATIONAL_WITNESS_SPEC, errors
    )
    facts = sqrt_rational_witness_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _SQRT_RATIONAL_WITNESS_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sqrt witness fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(f'{field} must be true for a sqrt witness certificate')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sqrt_rational_witness_enclosure_holds']),
    )


# WP-4 scoped slice: a Mathlib `Real.exp_bound` rational witness on the unit
# ball. This is not an arbitrary-precision exp, compiled exp, argument
# reduction, IEEE-754 rounding, fenv, libm or series-remainder generality
# claim.


_EXP_RATIONAL_WITNESS_WIRE_KEY_ERROR = (
    'exp rational witness wire keys must be plain strings'
)
_EXP_RATIONAL_WITNESS_WIRE_VALUE_ERROR = (
    'exp rational witness checker inputs must use plain built-in wire values'
)
_EXP_RATIONAL_WITNESS_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_EXP_RATIONAL_WITNESS_SPEC: Dict[str, Any] = {
    'theorem_name': 'exp_rational_witness_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'argument_in_unit_ball',
        'partial_sum_recomputed',
        'remainder_recomputed',
        'lower_witness_recomputed',
        'upper_witness_recomputed',
        'exp_witness_recomputed',
        'exp_rational_witness_enclosure_holds',
    ),
    'excluded_claims': _EXP_RATIONAL_WITNESS_NON_CLAIMS,
    'conclusion': 'exp_rational_witness_enclosure',
}
# WP-4 strict slice A: compose the Mathlib-backed rational exp bracket with the
# bounded directed-rounding model. The checker recomputes the Taylor bracket,
# the format range and both directed endpoints exactly; every theorem hypothesis
# is a rational fact it can verify without trusting a float.
_EXP_OUTWARD_ROUNDING_WIRE_KEY_ERROR = (
    'exp outward rounding wire keys must be plain strings'
)
_EXP_OUTWARD_ROUNDING_WIRE_VALUE_ERROR = (
    'exp outward rounding checker inputs must use plain built-in wire values'
)
_EXP_OUTWARD_ROUNDING_SPEC: Dict[str, Any] = {
    'theorem_name': 'exp_outward_rounding',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'argument_in_unit_ball',
        'partial_sum_recomputed',
        'series_remainder_recomputed',
        'lower_witness_recomputed',
        'upper_witness_recomputed',
        'format_unit_positive',
        'format_steps_positive',
        'lower_in_range',
        'upper_in_range',
        'rounddown_lower_recomputed',
        'roundup_upper_recomputed',
        'directed_lower_witness',
        'directed_upper_witness',
        'exp_outward_rounding_holds',
    ),
    'excluded_claims': _EXP_RATIONAL_WITNESS_NON_CLAIMS,
    'conclusion': 'exp_outward_rounding',
}


def exp_outward_rounding_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the exp outward rounding theorem."""
    return dict(_EXP_OUTWARD_ROUNDING_SPEC)


def exp_rational_witness_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the rational exp witness slice."""
    return dict(_EXP_RATIONAL_WITNESS_SPEC)


def _exp_witness_rational(value: Any) -> Optional[Fraction]:
    """Parse an exact rational wire value using the shared strict shape."""
    return _sqrt_witness_rational(value)


def _exp_witness_order(value: Any) -> Optional[int]:
    """Parse a positive series order without accepting numeric subclasses."""
    if type(value) is not int or value <= 0:
        return None
    return value


def _exp_witness_partial_sum(
    argument: Fraction,
    order: int,
) -> Fraction:
    """Recompute Σ_{m<order} argument^m / m! with exact rationals."""
    result = Fraction(0)
    power = Fraction(1)
    for index in range(order):
        if index:
            power *= argument
        result += power / factorial(index)
    return result


def _exp_witness_remainder(
    argument: Fraction,
    order: int,
) -> Fraction:
    """Recompute |argument|^order * (order+1)/(order!*order) exactly."""
    return (
        abs(argument) ** order
        * Fraction(order + 1, factorial(order) * order)
    )


def exp_rational_witness_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the unit-ball exp witness facts without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'argument_in_unit_ball': False,
        'partial_sum_recomputed': False,
        'remainder_recomputed': False,
        'lower_witness_recomputed': False,
        'upper_witness_recomputed': False,
        'exp_witness_recomputed': False,
        'exp_rational_witness_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = ('exp rational witness inputs must be a dictionary',)
        return result
    argument = _exp_witness_rational(dict.get(inputs, 'argument'))
    lower = _exp_witness_rational(dict.get(inputs, 'lo'))
    upper = _exp_witness_rational(dict.get(inputs, 'hi'))
    order = _exp_witness_order(dict.get(inputs, 'order'))
    if argument is None or lower is None or upper is None or order is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lower is None:
            errors.append('lo must be an exact rational wire value')
        if upper is None:
            errors.append('hi must be an exact rational wire value')
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['argument_in_unit_ball'] = bool(abs(argument) <= 1)
    partial_sum = _exp_witness_partial_sum(argument, order)
    remainder = _exp_witness_remainder(argument, order)
    result['partial_sum_recomputed'] = True
    result['remainder_recomputed'] = True
    result['lower_witness_recomputed'] = bool(lower <= partial_sum - remainder)
    result['upper_witness_recomputed'] = bool(partial_sum + remainder <= upper)
    result['exp_witness_recomputed'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['argument_in_unit_ball']
        and result['partial_sum_recomputed']
        and result['remainder_recomputed']
        and result['lower_witness_recomputed']
        and result['upper_witness_recomputed']
    )
    result['exp_rational_witness_enclosure_holds'] = bool(
        result['exp_witness_recomputed']
    )
    return result


def check_exp_rational_witness_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Mathlib-backed exp witness contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _EXP_RATIONAL_WITNESS_WIRE_KEY_ERROR,
            _EXP_RATIONAL_WITNESS_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('exp rational witness inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _EXP_RATIONAL_WITNESS_SPEC, errors
    )
    facts = exp_rational_witness_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _EXP_RATIONAL_WITNESS_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed exp witness fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(f'{field} must be true for an exp witness certificate')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['exp_rational_witness_enclosure_holds']),
    )


def _format_limit(unit: Fraction, steps: int) -> Fraction:
    """Largest finite magnitude of the bounded rounding format."""
    return unit * steps


def _format_clamp(limit: Fraction, value: Fraction) -> Fraction:
    """Saturating clamp used by both directed roundings."""
    if value < -limit:
        return -limit
    if value > limit:
        return limit
    return value


def _format_round_down(
    unit: Fraction, steps: int, value: Fraction
) -> Fraction:
    """Round toward minus infinity on the fixed quantum, then saturate."""
    limit = _format_limit(unit, steps)
    scaled = value / unit
    return _format_clamp(limit, _floor_fraction(scaled) * unit)


def _format_round_up(
    unit: Fraction, steps: int, value: Fraction
) -> Fraction:
    """Round toward plus infinity on the fixed quantum, then saturate."""
    limit = _format_limit(unit, steps)
    scaled = value / unit
    return _format_clamp(limit, _ceil_fraction(scaled) * unit)


def exp_outward_rounding_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the exp outward-rounding contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'argument_in_unit_ball': False,
        'partial_sum_recomputed': False,
        'series_remainder_recomputed': False,
        'lower_witness_recomputed': False,
        'upper_witness_recomputed': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'lower_in_range': False,
        'upper_in_range': False,
        'rounddown_lower_recomputed': False,
        'roundup_upper_recomputed': False,
        'directed_lower_witness': False,
        'directed_upper_witness': False,
        'exp_outward_rounding_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = ('exp outward rounding inputs must be a dictionary',)
        return result
    argument = _exp_witness_rational(dict.get(inputs, 'argument'))
    lo = _exp_witness_rational(dict.get(inputs, 'lo'))
    hi = _exp_witness_rational(dict.get(inputs, 'hi'))
    unit = _exp_witness_rational(dict.get(inputs, 'format_unit'))
    order = _exp_witness_order(dict.get(inputs, 'order'))
    steps = _exp_witness_order(dict.get(inputs, 'format_steps'))
    if argument is None or lo is None or hi is None or unit is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lo is None:
            errors.append('lo must be an exact rational wire value')
        if hi is None:
            errors.append('hi must be an exact rational wire value')
        if unit is None:
            errors.append('format_unit must be an exact rational wire value')
        result['errors'] = tuple(errors)
        return result
    if order is None or steps is None:
        errors = []
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        if steps is None:
            errors.append(
                'format_steps must be an exact built-in positive integer'
            )
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['argument_in_unit_ball'] = bool(abs(argument) <= 1)
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    partial_sum = _exp_witness_partial_sum(argument, order)
    remainder = _exp_witness_remainder(argument, order)
    result['partial_sum_recomputed'] = True
    result['series_remainder_recomputed'] = True
    result['lower_witness_recomputed'] = bool(lo <= partial_sum - remainder)
    result['upper_witness_recomputed'] = bool(partial_sum + remainder <= hi)
    if not (result['format_unit_positive'] and result['format_steps_positive']):
        return result

    limit = _format_limit(unit, steps)
    result['lower_in_range'] = bool(-limit <= lo <= limit)
    result['upper_in_range'] = bool(-limit <= hi <= limit)
    rounded_down = _format_round_down(unit, steps, lo)
    rounded_up = _format_round_up(unit, steps, hi)
    result['rounddown_lower_recomputed'] = True
    result['roundup_upper_recomputed'] = True
    result['directed_lower_witness'] = bool(
        rounded_down <= partial_sum - remainder
    )
    result['directed_upper_witness'] = bool(
        partial_sum + remainder <= rounded_up
    )
    result['exp_outward_rounding_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['argument_in_unit_ball']
        and result['partial_sum_recomputed']
        and result['series_remainder_recomputed']
        and result['lower_witness_recomputed']
        and result['upper_witness_recomputed']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['lower_in_range']
        and result['upper_in_range']
        and result['rounddown_lower_recomputed']
        and result['roundup_upper_recomputed']
        and result['directed_lower_witness']
        and result['directed_upper_witness']
    )
    return result


def check_exp_outward_rounding_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the exp directed-rounding contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _EXP_OUTWARD_ROUNDING_WIRE_KEY_ERROR,
            _EXP_OUTWARD_ROUNDING_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('exp outward rounding inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, EXP_OUTWARD_ROUNDING_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _EXP_OUTWARD_ROUNDING_SPEC, errors
    )
    facts = exp_outward_rounding_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _EXP_OUTWARD_ROUNDING_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed exp outward rounding fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for an exp outward rounding certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['exp_outward_rounding_holds']),
    )


# WP-4 scoped slice: Mathlib's ready artanh-tail bound gives a rational log
# witness on [1, 2]. This is not dyadic argument reduction, a log-2
# recombination, a compiled log, IEEE-754 rounding, fenv, libm or a general
# arbitrary-precision log operator claim.


_LOG_ARTANH_TAIL_WIRE_KEY_ERROR = (
    'log artanh tail witness wire keys must be plain strings'
)
_LOG_ARTANH_TAIL_WIRE_VALUE_ERROR = (
    'log artanh tail witness checker inputs must use plain built-in wire values'
)
_LOG_ARTANH_TAIL_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_LOG_ARTANH_TAIL_SPEC: Dict[str, Any] = {
    'theorem_name': 'log_artanh_tail_rational_witness_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'argument_in_bracket',
        'z_nonneg',
        'z_lt_one',
        'lower_witness_recomputed',
        'upper_witness_recomputed',
        'log_witness_recomputed',
        'log_artanh_tail_rational_witness_enclosure_holds',
    ),
    'excluded_claims': _LOG_ARTANH_TAIL_NON_CLAIMS,
    'conclusion': 'log_artanh_tail_rational_witness_enclosure',
}


def log_artanh_tail_witness_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the artanh-tail log slice."""
    return dict(_LOG_ARTANH_TAIL_SPEC)


# WP-4 strict slice B: compose the Mathlib artanh-tail log bracket with the
# bounded directed-rounding model. Every theorem hypothesis is a rational fact
# the checker can recompute exactly.
_LOG_OUTWARD_ROUNDING_WIRE_KEY_ERROR = (
    'log outward rounding wire keys must be plain strings'
)
_LOG_OUTWARD_ROUNDING_WIRE_VALUE_ERROR = (
    'log outward rounding checker inputs must use plain built-in wire values'
)
_LOG_OUTWARD_ROUNDING_SPEC: Dict[str, Any] = {
    'theorem_name': 'log_outward_rounding',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'argument_in_bracket',
        'z_nonneg',
        'z_lt_one',
        'lower_witness_recomputed',
        'upper_witness_recomputed',
        'format_unit_positive',
        'format_steps_positive',
        'lower_in_range',
        'upper_in_range',
        'rounddown_lower_recomputed',
        'roundup_upper_recomputed',
        'directed_lower_witness',
        'directed_upper_witness',
        'log_outward_rounding_holds',
    ),
    'excluded_claims': _LOG_ARTANH_TAIL_NON_CLAIMS,
    'conclusion': 'log_outward_rounding',
}


def log_outward_rounding_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the log outward rounding theorem."""
    return dict(_LOG_OUTWARD_ROUNDING_SPEC)


def _log_artanh_tail_witness_rational(value: Any) -> Optional[Fraction]:
    """Parse an exact rational wire value using the shared strict shape."""
    return _sqrt_witness_rational(value)


def _log_artanh_tail_witness_order(value: Any) -> Optional[int]:
    """Parse a positive series order without accepting numeric subclasses."""
    return _exp_witness_order(value)


def log_artanh_tail_witness_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the unit-interval log witness facts without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'argument_in_bracket': False,
        'z_nonneg': False,
        'z_lt_one': False,
        'lower_witness_recomputed': False,
        'upper_witness_recomputed': False,
        'log_witness_recomputed': False,
        'log_artanh_tail_rational_witness_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'log artanh tail witness inputs must be a dictionary',
        )
        return result
    argument = _log_artanh_tail_witness_rational(
        dict.get(inputs, 'argument')
    )
    lower = _log_artanh_tail_witness_rational(dict.get(inputs, 'lo'))
    upper = _log_artanh_tail_witness_rational(dict.get(inputs, 'hi'))
    order = _log_artanh_tail_witness_order(dict.get(inputs, 'order'))
    if argument is None or lower is None or upper is None or order is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lower is None:
            errors.append('lo must be an exact rational wire value')
        if upper is None:
            errors.append('hi must be an exact rational wire value')
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['argument_in_bracket'] = bool(1 <= argument <= 2)
    if not result['argument_in_bracket']:
        result['errors'] = ('argument must lie in [1, 2]',)
        return result

    z_value = (argument - 1) / (argument + 1)
    result['z_nonneg'] = bool(z_value >= 0)
    result['z_lt_one'] = bool(z_value < 1)
    if not (result['z_nonneg'] and result['z_lt_one']):
        result['errors'] = ('artanh argument must lie in [0, 1)',)
        return result

    partial_sum = Fraction(0)
    power = z_value
    for index in range(order):
        partial_sum += power / (2 * index + 1)
        power *= z_value * z_value
    remainder = power / (1 - z_value * z_value)
    lower_bound = 2 * partial_sum
    upper_bound = lower_bound + 2 * remainder
    result['lower_witness_recomputed'] = bool(lower <= lower_bound)
    result['upper_witness_recomputed'] = bool(upper_bound <= upper)
    result['log_witness_recomputed'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['argument_in_bracket']
        and result['z_nonneg']
        and result['z_lt_one']
        and result['lower_witness_recomputed']
        and result['upper_witness_recomputed']
    )
    result['log_artanh_tail_rational_witness_enclosure_holds'] = bool(
        result['log_witness_recomputed']
    )
    return result


def check_log_artanh_tail_witness_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Mathlib-backed log witness contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _LOG_ARTANH_TAIL_WIRE_KEY_ERROR,
            _LOG_ARTANH_TAIL_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('log artanh tail witness inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _LOG_ARTANH_TAIL_SPEC, errors
    )
    facts = log_artanh_tail_witness_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _LOG_ARTANH_TAIL_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed log witness fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(f'{field} must be true for a log witness certificate')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['log_artanh_tail_rational_witness_enclosure_holds']),
    )


def _log_artanh_tail_bracket(
    argument: Fraction,
    order: int,
) -> Tuple[Fraction, Fraction]:
    """Recompute the artanh-tail lower/upper bounds on [1, 2] exactly."""
    z_value = (argument - 1) / (argument + 1)
    partial_sum = Fraction(0)
    power = z_value
    for index in range(order):
        partial_sum += power / (2 * index + 1)
        power *= z_value * z_value
    remainder = power / (1 - z_value * z_value)
    lower_bound = 2 * partial_sum
    upper_bound = lower_bound + 2 * remainder
    return lower_bound, upper_bound


def log_outward_rounding_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the log outward-rounding contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'argument_in_bracket': False,
        'z_nonneg': False,
        'z_lt_one': False,
        'lower_witness_recomputed': False,
        'upper_witness_recomputed': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'lower_in_range': False,
        'upper_in_range': False,
        'rounddown_lower_recomputed': False,
        'roundup_upper_recomputed': False,
        'directed_lower_witness': False,
        'directed_upper_witness': False,
        'log_outward_rounding_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = ('log outward rounding inputs must be a dictionary',)
        return result
    argument = _log_artanh_tail_witness_rational(
        dict.get(inputs, 'argument')
    )
    lo = _log_artanh_tail_witness_rational(dict.get(inputs, 'lo'))
    hi = _log_artanh_tail_witness_rational(dict.get(inputs, 'hi'))
    unit = _log_artanh_tail_witness_rational(dict.get(inputs, 'format_unit'))
    order = _log_artanh_tail_witness_order(dict.get(inputs, 'order'))
    steps = _log_artanh_tail_witness_order(dict.get(inputs, 'format_steps'))
    if argument is None or lo is None or hi is None or unit is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lo is None:
            errors.append('lo must be an exact rational wire value')
        if hi is None:
            errors.append('hi must be an exact rational wire value')
        if unit is None:
            errors.append('format_unit must be an exact rational wire value')
        result['errors'] = tuple(errors)
        return result
    if order is None or steps is None:
        errors = []
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        if steps is None:
            errors.append(
                'format_steps must be an exact built-in positive integer'
            )
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['argument_in_bracket'] = bool(1 <= argument <= 2)
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    if not result['argument_in_bracket']:
        result['errors'] = ('argument must lie in [1, 2]',)
        return result
    z_value = (argument - 1) / (argument + 1)
    result['z_nonneg'] = bool(z_value >= 0)
    result['z_lt_one'] = bool(z_value < 1)
    if not (result['z_nonneg'] and result['z_lt_one']):
        result['errors'] = ('artanh argument must lie in [0, 1)',)
        return result

    lower_bound, upper_bound = _log_artanh_tail_bracket(argument, order)
    result['lower_witness_recomputed'] = bool(lo <= lower_bound)
    result['upper_witness_recomputed'] = bool(upper_bound <= hi)
    if not (result['format_unit_positive'] and result['format_steps_positive']):
        return result

    limit = _format_limit(unit, steps)
    result['lower_in_range'] = bool(-limit <= lo <= limit)
    result['upper_in_range'] = bool(-limit <= hi <= limit)
    rounded_down = _format_round_down(unit, steps, lo)
    rounded_up = _format_round_up(unit, steps, hi)
    result['rounddown_lower_recomputed'] = True
    result['roundup_upper_recomputed'] = True
    result['directed_lower_witness'] = bool(rounded_down <= lower_bound)
    result['directed_upper_witness'] = bool(upper_bound <= rounded_up)
    result['log_outward_rounding_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['argument_in_bracket']
        and result['z_nonneg']
        and result['z_lt_one']
        and result['lower_witness_recomputed']
        and result['upper_witness_recomputed']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['lower_in_range']
        and result['upper_in_range']
        and result['rounddown_lower_recomputed']
        and result['roundup_upper_recomputed']
        and result['directed_lower_witness']
        and result['directed_upper_witness']
    )
    return result


def check_log_outward_rounding_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the log directed-rounding contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _LOG_OUTWARD_ROUNDING_WIRE_KEY_ERROR,
            _LOG_OUTWARD_ROUNDING_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('log outward rounding inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, LOG_OUTWARD_ROUNDING_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _LOG_OUTWARD_ROUNDING_SPEC, errors
    )
    facts = log_outward_rounding_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _LOG_OUTWARD_ROUNDING_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed log outward rounding fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a log outward rounding certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['log_outward_rounding_holds']),
    )


# WP-4 scoped slice: Mathlib's alternating-series error bound gives a rational
# cosine witness on [0, 1]. This is not negative or periodic argument
# reduction, a parity-aware endpoint, a compiled cosine, IEEE-754 rounding,
# fenv, libm or a general arbitrary-precision cosine operator claim.


_COS_RATIONAL_WITNESS_WIRE_KEY_ERROR = (
    'cos rational witness wire keys must be plain strings'
)
_COS_RATIONAL_WITNESS_WIRE_VALUE_ERROR = (
    'cos rational witness checker inputs must use plain built-in wire values'
)
_COS_RATIONAL_WITNESS_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_COS_RATIONAL_WITNESS_SPEC: Dict[str, Any] = {
    'theorem_name': 'cos_rational_witness_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'argument_in_unit_interval',
        'partial_sum_recomputed',
        'remainder_recomputed',
        'lower_witness_recomputed',
        'upper_witness_recomputed',
        'cos_witness_recomputed',
        'cos_rational_witness_enclosure_holds',
    ),
    'excluded_claims': _COS_RATIONAL_WITNESS_NON_CLAIMS,
    'conclusion': 'cos_rational_witness_enclosure',
}


def cos_rational_witness_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the rational cosine witness slice."""
    return dict(_COS_RATIONAL_WITNESS_SPEC)


# WP-4 strict slice C: compose the Mathlib alternating-series cosine bracket
# with the bounded directed-rounding model. Every theorem hypothesis is a
# rational fact the checker can recompute exactly.
_COS_OUTWARD_ROUNDING_WIRE_KEY_ERROR = (
    'cos outward rounding wire keys must be plain strings'
)
_COS_OUTWARD_ROUNDING_WIRE_VALUE_ERROR = (
    'cos outward rounding checker inputs must use plain built-in wire values'
)
_COS_OUTWARD_ROUNDING_SPEC: Dict[str, Any] = {
    'theorem_name': 'cos_outward_rounding',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'argument_in_unit_interval',
        'partial_sum_recomputed',
        'remainder_recomputed',
        'lower_witness_recomputed',
        'upper_witness_recomputed',
        'format_unit_positive',
        'format_steps_positive',
        'lower_in_range',
        'upper_in_range',
        'rounddown_lower_recomputed',
        'roundup_upper_recomputed',
        'directed_lower_witness',
        'directed_upper_witness',
        'cos_outward_rounding_holds',
    ),
    'excluded_claims': _COS_RATIONAL_WITNESS_NON_CLAIMS,
    'conclusion': 'cos_outward_rounding',
}


def cos_outward_rounding_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the cos outward rounding theorem."""
    return dict(_COS_OUTWARD_ROUNDING_SPEC)


def cos_outward_rounding_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the cos outward-rounding contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'argument_in_unit_interval': False,
        'partial_sum_recomputed': False,
        'remainder_recomputed': False,
        'lower_witness_recomputed': False,
        'upper_witness_recomputed': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'lower_in_range': False,
        'upper_in_range': False,
        'rounddown_lower_recomputed': False,
        'roundup_upper_recomputed': False,
        'directed_lower_witness': False,
        'directed_upper_witness': False,
        'cos_outward_rounding_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = ('cos outward rounding inputs must be a dictionary',)
        return result
    argument = _cos_witness_rational(dict.get(inputs, 'argument'))
    lo = _cos_witness_rational(dict.get(inputs, 'lo'))
    hi = _cos_witness_rational(dict.get(inputs, 'hi'))
    unit = _cos_witness_rational(dict.get(inputs, 'format_unit'))
    order = _cos_witness_order(dict.get(inputs, 'order'))
    steps = _cos_witness_order(dict.get(inputs, 'format_steps'))
    if argument is None or lo is None or hi is None or unit is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lo is None:
            errors.append('lo must be an exact rational wire value')
        if hi is None:
            errors.append('hi must be an exact rational wire value')
        if unit is None:
            errors.append('format_unit must be an exact rational wire value')
        result['errors'] = tuple(errors)
        return result
    if order is None or steps is None:
        errors = []
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        if steps is None:
            errors.append(
                'format_steps must be an exact built-in positive integer'
            )
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['argument_in_unit_interval'] = bool(0 <= argument <= 1)
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    if not result['order_positive']:
        result['errors'] = ('order must be positive',)
        return result
    if not result['argument_in_unit_interval']:
        result['errors'] = ('argument must lie in [0, 1]',)
        return result

    partial_sum = _cos_witness_partial_sum(argument, order)
    remainder = _cos_witness_remainder(argument, order)
    result['partial_sum_recomputed'] = True
    result['remainder_recomputed'] = True
    result['lower_witness_recomputed'] = bool(
        lo <= partial_sum - remainder
    )
    result['upper_witness_recomputed'] = bool(
        partial_sum + remainder <= hi
    )
    if not (result['format_unit_positive'] and result['format_steps_positive']):
        return result

    limit = _format_limit(unit, steps)
    result['lower_in_range'] = bool(-limit <= lo <= limit)
    result['upper_in_range'] = bool(-limit <= hi <= limit)
    rounded_down = _format_round_down(unit, steps, lo)
    rounded_up = _format_round_up(unit, steps, hi)
    result['rounddown_lower_recomputed'] = True
    result['roundup_upper_recomputed'] = True
    result['directed_lower_witness'] = bool(
        rounded_down <= partial_sum - remainder
    )
    result['directed_upper_witness'] = bool(
        partial_sum + remainder <= rounded_up
    )
    result['cos_outward_rounding_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['argument_in_unit_interval']
        and result['partial_sum_recomputed']
        and result['remainder_recomputed']
        and result['lower_witness_recomputed']
        and result['upper_witness_recomputed']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['lower_in_range']
        and result['upper_in_range']
        and result['rounddown_lower_recomputed']
        and result['roundup_upper_recomputed']
        and result['directed_lower_witness']
        and result['directed_upper_witness']
    )
    return result


def check_cos_outward_rounding_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the cos directed-rounding contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _COS_OUTWARD_ROUNDING_WIRE_KEY_ERROR,
            _COS_OUTWARD_ROUNDING_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('cos outward rounding inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, COS_OUTWARD_ROUNDING_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _COS_OUTWARD_ROUNDING_SPEC, errors
    )
    facts = cos_outward_rounding_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _COS_OUTWARD_ROUNDING_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed cos outward rounding fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a cos outward rounding certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['cos_outward_rounding_holds']),
    )


def _cos_witness_rational(value: Any) -> Optional[Fraction]:
    """Parse an exact rational wire value using the shared strict shape."""
    return _sqrt_witness_rational(value)


def _cos_witness_order(value: Any) -> Optional[int]:
    """Parse a positive series order without accepting numeric subclasses."""
    return _exp_witness_order(value)


def _cos_witness_partial_sum(
    argument: Fraction,
    order: int,
) -> Fraction:
    """Recompute Σ_{m<order} (-1)^m argument^(2m)/(2m)! exactly."""
    result = Fraction(0)
    power = Fraction(1)
    for index in range(order):
        term = power / factorial(2 * index)
        if index % 2:
            result -= term
        else:
            result += term
        power *= argument * argument
    return result


def _cos_witness_remainder(
    argument: Fraction,
    order: int,
) -> Fraction:
    """Recompute Mathlib's symmetric term argument^(2n)/(2n)! exactly."""
    return argument ** (2 * order) / factorial(2 * order)


def cos_rational_witness_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the unit-interval cosine witness facts without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'argument_in_unit_interval': False,
        'partial_sum_recomputed': False,
        'remainder_recomputed': False,
        'lower_witness_recomputed': False,
        'upper_witness_recomputed': False,
        'cos_witness_recomputed': False,
        'cos_rational_witness_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = ('cos rational witness inputs must be a dictionary',)
        return result
    argument = _cos_witness_rational(dict.get(inputs, 'argument'))
    lower = _cos_witness_rational(dict.get(inputs, 'lo'))
    upper = _cos_witness_rational(dict.get(inputs, 'hi'))
    order = _cos_witness_order(dict.get(inputs, 'order'))
    if argument is None or lower is None or upper is None or order is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lower is None:
            errors.append('lo must be an exact rational wire value')
        if upper is None:
            errors.append('hi must be an exact rational wire value')
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['argument_in_unit_interval'] = bool(0 <= argument <= 1)
    guard_errors = []
    if not result['order_positive']:
        guard_errors.append('order must be positive')
    if not result['argument_in_unit_interval']:
        guard_errors.append('argument must lie in [0, 1]')
    if guard_errors:
        result['errors'] = tuple(guard_errors)
        return result

    partial_sum = _cos_witness_partial_sum(argument, order)
    remainder = _cos_witness_remainder(argument, order)
    result['partial_sum_recomputed'] = True
    result['remainder_recomputed'] = True
    result['lower_witness_recomputed'] = bool(
        lower <= partial_sum - remainder
    )
    result['upper_witness_recomputed'] = bool(
        partial_sum + remainder <= upper
    )
    result['cos_witness_recomputed'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['argument_in_unit_interval']
        and result['partial_sum_recomputed']
        and result['remainder_recomputed']
        and result['lower_witness_recomputed']
        and result['upper_witness_recomputed']
    )
    result['cos_rational_witness_enclosure_holds'] = bool(
        result['cos_witness_recomputed']
    )
    return result


def check_cos_rational_witness_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Mathlib-backed cosine witness contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _COS_RATIONAL_WITNESS_WIRE_KEY_ERROR,
            _COS_RATIONAL_WITNESS_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('cos rational witness inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _COS_RATIONAL_WITNESS_SPEC, errors
    )
    facts = cos_rational_witness_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _COS_RATIONAL_WITNESS_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed cos witness fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(f'{field} must be true for a cos witness certificate')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['cos_rational_witness_enclosure_holds']),
    )


# WP-4 scoped slice: Mathlib's alternating-series error bound gives a rational
# sine witness on the unit ball |argument| <= 1. The bracket is oriented by the
# parsed sign and flipped with Real.sin_neg for negative arguments. This is not
# periodic or pi reduction, a dyadic exponent, a parity-aware endpoint, a
# compiled sine, IEEE-754 rounding, fenv, libm or a general arbitrary-precision
# sine operator claim.


_SIN_RATIONAL_WITNESS_WIRE_KEY_ERROR = (
    'sin rational witness wire keys must be plain strings'
)
_SIN_RATIONAL_WITNESS_WIRE_VALUE_ERROR = (
    'sin rational witness checker inputs must use plain built-in wire values'
)
_SIN_RATIONAL_WITNESS_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_SIN_RATIONAL_WITNESS_SPEC: Dict[str, Any] = {
    'theorem_name': 'sin_rational_witness_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'argument_in_unit_ball',
        'sign_branch_recomputed',
        'series_terms_recomputed',
        'lower_witness_recomputed',
        'upper_witness_recomputed',
        'sin_witness_recomputed',
        'sin_rational_witness_enclosure_holds',
    ),
    'excluded_claims': _SIN_RATIONAL_WITNESS_NON_CLAIMS,
    'conclusion': 'sin_rational_witness_enclosure',
}


def sin_rational_witness_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the rational sine witness slice."""
    return dict(_SIN_RATIONAL_WITNESS_SPEC)


# WP-4 strict slice D: compose the Mathlib sign-oriented sine bracket with the
# bounded directed-rounding model. Every theorem hypothesis is a rational fact
# the checker can recompute exactly.
_SIN_OUTWARD_ROUNDING_WIRE_KEY_ERROR = (
    'sin outward rounding wire keys must be plain strings'
)
_SIN_OUTWARD_ROUNDING_WIRE_VALUE_ERROR = (
    'sin outward rounding checker inputs must use plain built-in wire values'
)
_SIN_OUTWARD_ROUNDING_SPEC: Dict[str, Any] = {
    'theorem_name': 'sin_outward_rounding',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'argument_in_unit_ball',
        'sign_branch_recomputed',
        'series_terms_recomputed',
        'lower_witness_recomputed',
        'upper_witness_recomputed',
        'format_unit_positive',
        'format_steps_positive',
        'lower_in_range',
        'upper_in_range',
        'rounddown_lower_recomputed',
        'roundup_upper_recomputed',
        'directed_lower_witness',
        'directed_upper_witness',
        'sin_outward_rounding_holds',
    ),
    'excluded_claims': _SIN_RATIONAL_WITNESS_NON_CLAIMS,
    'conclusion': 'sin_outward_rounding',
}


def sin_outward_rounding_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the sin outward rounding theorem."""
    return dict(_SIN_OUTWARD_ROUNDING_SPEC)


def _sin_witness_bracket(
    argument: Fraction,
    order: int,
) -> Tuple[Fraction, Fraction]:
    """Recompute the sign-oriented sine bracket on the unit ball exactly."""
    magnitude = abs(argument)
    partial_sum = _sin_witness_partial_sum(magnitude, order)
    remainder = _sin_witness_remainder(magnitude, order)
    if argument >= 0:
        return partial_sum - remainder, partial_sum + remainder
    return -(partial_sum + remainder), -(partial_sum - remainder)


def sin_outward_rounding_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the sin outward-rounding contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'argument_in_unit_ball': False,
        'sign_branch_recomputed': False,
        'series_terms_recomputed': False,
        'lower_witness_recomputed': False,
        'upper_witness_recomputed': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'lower_in_range': False,
        'upper_in_range': False,
        'rounddown_lower_recomputed': False,
        'roundup_upper_recomputed': False,
        'directed_lower_witness': False,
        'directed_upper_witness': False,
        'sin_outward_rounding_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = ('sin outward rounding inputs must be a dictionary',)
        return result
    argument = _sin_witness_rational(dict.get(inputs, 'argument'))
    lo = _sin_witness_rational(dict.get(inputs, 'lo'))
    hi = _sin_witness_rational(dict.get(inputs, 'hi'))
    unit = _sin_witness_rational(dict.get(inputs, 'format_unit'))
    order = _sin_witness_order(dict.get(inputs, 'order'))
    steps = _sin_witness_order(dict.get(inputs, 'format_steps'))
    if argument is None or lo is None or hi is None or unit is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lo is None:
            errors.append('lo must be an exact rational wire value')
        if hi is None:
            errors.append('hi must be an exact rational wire value')
        if unit is None:
            errors.append('format_unit must be an exact rational wire value')
        result['errors'] = tuple(errors)
        return result
    if order is None or steps is None:
        errors = []
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        if steps is None:
            errors.append(
                'format_steps must be an exact built-in positive integer'
            )
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['argument_in_unit_ball'] = bool(abs(argument) <= 1)
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    if not result['order_positive']:
        result['errors'] = ('order must be positive',)
        return result
    if not result['argument_in_unit_ball']:
        result['errors'] = (
            'argument must lie in the unit ball |argument| <= 1',
        )
        return result

    result['sign_branch_recomputed'] = True
    result['series_terms_recomputed'] = True
    lower_bracket, upper_bracket = _sin_witness_bracket(argument, order)
    result['lower_witness_recomputed'] = bool(lo <= lower_bracket)
    result['upper_witness_recomputed'] = bool(upper_bracket <= hi)
    if not (result['format_unit_positive'] and result['format_steps_positive']):
        return result

    limit = _format_limit(unit, steps)
    result['lower_in_range'] = bool(-limit <= lo <= limit)
    result['upper_in_range'] = bool(-limit <= hi <= limit)
    rounded_down = _format_round_down(unit, steps, lo)
    rounded_up = _format_round_up(unit, steps, hi)
    result['rounddown_lower_recomputed'] = True
    result['roundup_upper_recomputed'] = True
    result['directed_lower_witness'] = bool(rounded_down <= lower_bracket)
    result['directed_upper_witness'] = bool(upper_bracket <= rounded_up)
    result['sin_outward_rounding_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['argument_in_unit_ball']
        and result['sign_branch_recomputed']
        and result['series_terms_recomputed']
        and result['lower_witness_recomputed']
        and result['upper_witness_recomputed']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['lower_in_range']
        and result['upper_in_range']
        and result['rounddown_lower_recomputed']
        and result['roundup_upper_recomputed']
        and result['directed_lower_witness']
        and result['directed_upper_witness']
    )
    return result


def check_sin_outward_rounding_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the sin directed-rounding contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _SIN_OUTWARD_ROUNDING_WIRE_KEY_ERROR,
            _SIN_OUTWARD_ROUNDING_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sin outward rounding inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SIN_OUTWARD_ROUNDING_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _SIN_OUTWARD_ROUNDING_SPEC, errors
    )
    facts = sin_outward_rounding_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _SIN_OUTWARD_ROUNDING_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sin outward rounding fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a sin outward rounding certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sin_outward_rounding_holds']),
    )


# C3-strict slice 1: strip integer periods of 2*pi from sin/cos arguments.
# The period bounds are fixed d20 literals (Mathlib pi_gt_d20/pi_lt_d20);
# every other theorem hypothesis is an exact rational or integer fact the
# checker recomputes. The sine/cosine identities themselves are Mathlib's
# sin_sub_int_mul_two_pi / cos_sub_int_mul_two_pi.
_PERIOD_TWO_PI_LO = Fraction(628318530717958647692, 10 ** 20)
_PERIOD_TWO_PI_HI = Fraction(628318530717958647694, 10 ** 20)
_PERIOD_REDUCTION_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_PERIOD_REDUCTION_SPEC: Dict[str, Any] = {
    'theorem_name': 'sin_cos_period_reduction',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'integer_wire_parsed',
        'period_bounds_recomputed',
        'reduced_argument_recomputed',
        'reduction_quality_recomputed',
        'sin_cos_period_reduction_holds',
    ),
    'excluded_claims': _PERIOD_REDUCTION_NON_CLAIMS,
    'conclusion': 'sin_cos_period_reduction',
}


def sin_cos_period_reduction_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the period reduction theorem."""
    return dict(_PERIOD_REDUCTION_SPEC)


def _period_reduction_integer(value: Any) -> Optional[int]:
    """Parse an exact built-in integer period count of either sign."""
    if type(value) is not int:
        return None
    return value


def sin_cos_period_reduction_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the period reduction contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'integer_wire_parsed': False,
        'period_bounds_recomputed': False,
        'reduced_argument_recomputed': False,
        'reduction_quality_recomputed': False,
        'sin_cos_period_reduction_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'sin cos period reduction inputs must be a dictionary',
        )
        return result
    argument = _sin_witness_rational(dict.get(inputs, 'argument'))
    period = _sin_witness_rational(dict.get(inputs, 'period'))
    reduced = _sin_witness_rational(dict.get(inputs, 'reduced'))
    count = _period_reduction_integer(dict.get(inputs, 'count'))
    if argument is None or period is None or reduced is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if period is None:
            errors.append('period must be an exact rational wire value')
        if reduced is None:
            errors.append('reduced must be an exact rational wire value')
        result['errors'] = tuple(errors)
        return result
    if count is None:
        result['errors'] = (
            'count must be an exact built-in integer of either sign',
        )
        return result

    result['rational_wire_parsed'] = True
    result['integer_wire_parsed'] = True
    result['period_bounds_recomputed'] = bool(
        _PERIOD_TWO_PI_LO <= period <= _PERIOD_TWO_PI_HI
    )
    result['reduced_argument_recomputed'] = bool(
        reduced == argument - count * period
    )
    result['reduction_quality_recomputed'] = bool(
        period > 0 and abs(reduced) <= period / 2
    )
    result['sin_cos_period_reduction_holds'] = bool(
        result['rational_wire_parsed']
        and result['integer_wire_parsed']
        and result['period_bounds_recomputed']
        and result['reduced_argument_recomputed']
        and result['reduction_quality_recomputed']
    )
    return result


def check_sin_cos_period_reduction_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the sin/cos period reduction contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            'sin cos period reduction wire keys must be plain strings',
            'sin cos period reduction checker inputs must use plain built-in wire values',
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sin cos period reduction inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SIN_COS_PERIOD_REDUCTION_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _PERIOD_REDUCTION_SPEC, errors
    )
    facts = sin_cos_period_reduction_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _PERIOD_REDUCTION_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sin cos period reduction fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a sin cos period reduction certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sin_cos_period_reduction_holds']),
    )


# C3-strict slice 2: move a period-stripped argument into [-pi/2, pi/2]
# with explicit rational error terms. The case selector k in {0, 1, 2}
# chooses identity, reflection s = q/2 - r, or reflection s = q/2 + r;
# the signs and the output range are recomputed from k exactly.
_SYMMETRY_DELTA = Fraction(1, 10 ** 20)
_SYMMETRY_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_SYMMETRY_SPEC: Dict[str, Any] = {
    'theorem_name': 'sin_cos_symmetry_reduction',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'case_wire_parsed',
        'period_bounds_recomputed',
        'case_valid_recomputed',
        'case_equation_recomputed',
        'quality_recomputed',
        'output_range_recomputed',
        'sin_cos_symmetry_reduction_holds',
    ),
    'excluded_claims': _SYMMETRY_NON_CLAIMS,
    'conclusion': 'sin_cos_symmetry_reduction',
}


def sin_cos_symmetry_reduction_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the symmetry reduction theorem."""
    return dict(_SYMMETRY_SPEC)


def _symmetry_case(value: Any) -> Optional[int]:
    """Parse an exact built-in case selector in {0, 1, 2}."""
    if type(value) is not int or value < 0:
        return None
    return value


def sin_cos_symmetry_reduction_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the symmetry reduction contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'case_wire_parsed': False,
        'period_bounds_recomputed': False,
        'case_valid_recomputed': False,
        'case_equation_recomputed': False,
        'quality_recomputed': False,
        'output_range_recomputed': False,
        'sin_cos_symmetry_reduction_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'sin cos symmetry reduction inputs must be a dictionary',
        )
        return result
    argument = _sin_witness_rational(dict.get(inputs, 'argument'))
    reduced = _sin_witness_rational(dict.get(inputs, 'reduced'))
    period = _sin_witness_rational(dict.get(inputs, 'period'))
    case = _symmetry_case(dict.get(inputs, 'case'))
    if argument is None or reduced is None or period is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if reduced is None:
            errors.append('reduced must be an exact rational wire value')
        if period is None:
            errors.append('period must be an exact rational wire value')
        result['errors'] = tuple(errors)
        return result
    if case is None:
        result['errors'] = (
            'case must be an exact built-in integer 0, 1 or 2',
        )
        return result

    result['rational_wire_parsed'] = True
    result['case_wire_parsed'] = True
    result['period_bounds_recomputed'] = bool(
        _PERIOD_TWO_PI_LO <= period <= _PERIOD_TWO_PI_HI
    )
    result['case_valid_recomputed'] = bool(case <= 2)
    if case == 0:
        expected = argument
    elif case == 1:
        expected = period / 2 - argument
    else:
        expected = period / 2 + argument
    result['case_equation_recomputed'] = bool(reduced == expected)
    if case == 0:
        quality = abs(argument) <= period / 4
    elif case == 1:
        quality = period / 4 < argument <= period / 2
    else:
        quality = -period / 2 <= argument < -period / 4
    result['quality_recomputed'] = bool(quality)
    result['output_range_recomputed'] = bool(
        abs(reduced) <= period / 4 and period > 0
    )
    result['sin_cos_symmetry_reduction_holds'] = bool(
        result['rational_wire_parsed']
        and result['case_wire_parsed']
        and result['period_bounds_recomputed']
        and result['case_valid_recomputed']
        and result['case_equation_recomputed']
        and result['quality_recomputed']
        and result['output_range_recomputed']
    )
    return result


def check_sin_cos_symmetry_reduction_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the sin/cos symmetry reduction contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            'sin cos symmetry reduction wire keys must be plain strings',
            'sin cos symmetry reduction checker inputs must use plain built-in wire values',
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sin cos symmetry reduction inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SIN_COS_SYMMETRY_REDUCTION_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _SYMMETRY_SPEC, errors
    )
    facts = sin_cos_symmetry_reduction_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _SYMMETRY_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sin cos symmetry reduction fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a sin cos symmetry reduction certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sin_cos_symmetry_reduction_holds']),
    )


# C3-strict slice 3: enclose sin/cos on the primary interval with an
# alternating-tail bracket inside the unit ball and the coarse global
# +-1 frame outside it. The checker recomputes the exact rational
# partial sums, Mathlib remainders and both branches; the Lean theorem
# composes the accepted rational witnesses (negative cosine goes through
# -s with Real.cos_neg) with Real.neg_one_le_sin/sin_le_one and the
# cosine +-1 bounds.
_PRIMARY_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_PRIMARY_SPEC: Dict[str, Any] = {
    'theorem_name': 'sin_cos_primary_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'input_range_recomputed',
        'sin_series_recomputed',
        'cos_series_recomputed',
        'sin_lower_recomputed',
        'sin_upper_recomputed',
        'cos_lower_recomputed',
        'cos_upper_recomputed',
        'sin_cos_primary_enclosure_holds',
    ),
    'excluded_claims': _PRIMARY_NON_CLAIMS,
    'conclusion': 'sin_cos_primary_enclosure',
}


def sin_cos_primary_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the primary enclosure theorem."""
    return dict(_PRIMARY_SPEC)


def sin_cos_primary_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the primary enclosure contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'input_range_recomputed': False,
        'sin_series_recomputed': False,
        'cos_series_recomputed': False,
        'sin_lower_recomputed': False,
        'sin_upper_recomputed': False,
        'cos_lower_recomputed': False,
        'cos_upper_recomputed': False,
        'sin_cos_primary_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'sin cos primary enclosure inputs must be a dictionary',
        )
        return result
    argument = _sin_witness_rational(dict.get(inputs, 'argument'))
    period = _sin_witness_rational(dict.get(inputs, 'period'))
    sin_lo = _sin_witness_rational(dict.get(inputs, 'sin_lo'))
    sin_hi = _sin_witness_rational(dict.get(inputs, 'sin_hi'))
    cos_lo = _sin_witness_rational(dict.get(inputs, 'cos_lo'))
    cos_hi = _sin_witness_rational(dict.get(inputs, 'cos_hi'))
    order = _sin_witness_order(dict.get(inputs, 'order'))
    if (
        argument is None
        or period is None
        or sin_lo is None
        or sin_hi is None
        or cos_lo is None
        or cos_hi is None
    ):
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if period is None:
            errors.append('period must be an exact rational wire value')
        if sin_lo is None:
            errors.append('sin_lo must be an exact rational wire value')
        if sin_hi is None:
            errors.append('sin_hi must be an exact rational wire value')
        if cos_lo is None:
            errors.append('cos_lo must be an exact rational wire value')
        if cos_hi is None:
            errors.append('cos_hi must be an exact rational wire value')
        result['errors'] = tuple(errors)
        return result
    if order is None:
        result['errors'] = (
            'order must be an exact built-in positive integer',
        )
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    if not result['order_positive']:
        result['errors'] = ('order must be positive',)
        return result
    result['input_range_recomputed'] = bool(
        _PERIOD_TWO_PI_LO <= period
        and period <= _PERIOD_TWO_PI_HI
        and abs(argument) <= period / 4
    )

    magnitude = abs(argument)
    sin_partial = _sin_witness_partial_sum(magnitude, order)
    sin_remainder = _sin_witness_remainder(magnitude, order)
    result['sin_series_recomputed'] = True
    cos_arg = argument if argument >= 0 else -argument
    cos_partial = _cos_witness_partial_sum(cos_arg, order)
    cos_remainder = _cos_witness_remainder(cos_arg, order)
    result['cos_series_recomputed'] = True

    if abs(argument) <= 1:
        if argument >= 0:
            result['sin_lower_recomputed'] = bool(
                sin_lo <= sin_partial - sin_remainder
            )
            result['sin_upper_recomputed'] = bool(
                sin_partial + sin_remainder <= sin_hi
            )
            result['cos_lower_recomputed'] = bool(
                cos_lo <= cos_partial - cos_remainder
            )
            result['cos_upper_recomputed'] = bool(
                cos_partial + cos_remainder <= cos_hi
            )
        else:
            result['sin_lower_recomputed'] = bool(
                sin_lo <= -(sin_partial + sin_remainder)
            )
            result['sin_upper_recomputed'] = bool(
                -(sin_partial - sin_remainder) <= sin_hi
            )
            result['cos_lower_recomputed'] = bool(
                cos_lo <= cos_partial - cos_remainder
            )
            result['cos_upper_recomputed'] = bool(
                cos_partial + cos_remainder <= cos_hi
            )
    else:
        result['sin_lower_recomputed'] = bool(sin_lo <= -1)
        result['sin_upper_recomputed'] = bool(1 <= sin_hi)
        result['cos_lower_recomputed'] = bool(cos_lo <= -1)
        result['cos_upper_recomputed'] = bool(1 <= cos_hi)
    result['sin_cos_primary_enclosure_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['input_range_recomputed']
        and result['sin_series_recomputed']
        and result['cos_series_recomputed']
        and result['sin_lower_recomputed']
        and result['sin_upper_recomputed']
        and result['cos_lower_recomputed']
        and result['cos_upper_recomputed']
    )
    return result


def check_sin_cos_primary_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the sin/cos primary enclosure contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            'sin cos primary enclosure wire keys must be plain strings',
            'sin cos primary enclosure checker inputs must use plain built-in wire values',
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sin cos primary enclosure inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SIN_COS_PRIMARY_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _PRIMARY_SPEC, errors
    )
    facts = sin_cos_primary_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _PRIMARY_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sin cos primary enclosure fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a sin cos primary enclosure certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sin_cos_primary_enclosure_holds']),
    )


# C3-strict slice 4: full outward enclosure for sin/cos on the whole
# rational line. The checker recomputes the period stripping, the
# symmetry reduction, the exact alternating-tail brackets, the transfer
# error E = symmDelta + |n|*(twoPiHi - twoPiLo), the four endpoint
# hypotheses and the bounded-format range facts from exact built-in wire
# values. The Lean theorem composes slices 1-3 with the directed-rounding
# model; it is not IEEE-754 rounding, a compiled sine/cosine, fenv, libm
# conformance or a global beyond-period reduction claim.
_FULL_OUTWARD_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_FULL_OUTWARD_SPEC: Dict[str, Any] = {
    'theorem_name': 'sin_cos_full_outward_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'format_unit_positive',
        'format_steps_positive',
        'period_bounds_recomputed',
        'reduced_equation_recomputed',
        'reduced_quality_recomputed',
        'case_valid_recomputed',
        'case_equation_recomputed',
        'symmetry_quality_recomputed',
        'sin_lower_recomputed',
        'sin_upper_recomputed',
        'cos_lower_recomputed',
        'cos_upper_recomputed',
        'sin_lo_in_range',
        'sin_hi_in_range',
        'cos_lo_in_range',
        'cos_hi_in_range',
        'sin_cos_full_outward_enclosure_holds',
    ),
    'excluded_claims': _FULL_OUTWARD_NON_CLAIMS,
    'conclusion': 'sin_cos_full_outward_enclosure',
}


def sin_cos_full_outward_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the full outward enclosure theorem."""
    return dict(_FULL_OUTWARD_SPEC)


def _full_outward_integer(value: Any) -> Optional[int]:
    """Parse an exact built-in signed integer without numeric subclasses."""
    if type(value) is not int:
        return None
    return value


def _full_outward_sin_bracket(
    partial: Fraction, remainder: Fraction, case: int, positive: bool
) -> Tuple[Fraction, Fraction]:
    """Lower/upper rational bracket for sin s (magnitude partial/remainder)."""
    if case == 2:
        if positive:
            return -(partial + remainder), -(partial - remainder)
        return partial - remainder, partial + remainder
    if positive:
        return partial - remainder, partial + remainder
    return -(partial + remainder), -(partial - remainder)


def _full_outward_cos_bracket(
    partial: Fraction, remainder: Fraction, case: int
) -> Tuple[Fraction, Fraction]:
    """Lower/upper rational bracket for cos s (magnitude partial/remainder)."""
    if case == 0:
        return partial - remainder, partial + remainder
    return -(partial + remainder), -(partial - remainder)


def sin_cos_full_outward_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the full sin/cos outward enclosure contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'period_bounds_recomputed': False,
        'reduced_equation_recomputed': False,
        'reduced_quality_recomputed': False,
        'case_valid_recomputed': False,
        'case_equation_recomputed': False,
        'symmetry_quality_recomputed': False,
        'sin_lower_recomputed': False,
        'sin_upper_recomputed': False,
        'cos_lower_recomputed': False,
        'cos_upper_recomputed': False,
        'sin_lo_in_range': False,
        'sin_hi_in_range': False,
        'cos_lo_in_range': False,
        'cos_hi_in_range': False,
        'sin_cos_full_outward_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'sin cos full outward enclosure inputs must be a dictionary',
        )
        return result
    argument = _sin_witness_rational(dict.get(inputs, 'argument'))
    period = _sin_witness_rational(dict.get(inputs, 'period'))
    reduced = _sin_witness_rational(dict.get(inputs, 'reduced'))
    primary = _sin_witness_rational(dict.get(inputs, 'primary'))
    multiple = _full_outward_integer(dict.get(inputs, 'period_multiple'))
    case = _symmetry_case(dict.get(inputs, 'case'))
    order = _sin_witness_order(dict.get(inputs, 'order'))
    unit = _sin_witness_rational(dict.get(inputs, 'format_unit'))
    steps = _exp_witness_order(dict.get(inputs, 'format_steps'))
    sin_lo = _sin_witness_rational(dict.get(inputs, 'sin_lo'))
    sin_hi = _sin_witness_rational(dict.get(inputs, 'sin_hi'))
    cos_lo = _sin_witness_rational(dict.get(inputs, 'cos_lo'))
    cos_hi = _sin_witness_rational(dict.get(inputs, 'cos_hi'))
    missing = []
    for name, value in (
        ('argument', argument),
        ('period', period),
        ('reduced', reduced),
        ('primary', primary),
        ('format_unit', unit),
        ('sin_lo', sin_lo),
        ('sin_hi', sin_hi),
        ('cos_lo', cos_lo),
        ('cos_hi', cos_hi),
    ):
        if value is None:
            missing.append(name + ' must be an exact rational wire value')
    if missing:
        result['errors'] = tuple(missing)
        return result
    if multiple is None:
        result['errors'] = (
            'period_multiple must be an exact built-in integer',
        )
        return result
    if case is None:
        result['errors'] = (
            'case must be an exact built-in integer 0, 1 or 2',
        )
        return result
    if order is None:
        result['errors'] = (
            'order must be an exact built-in positive integer',
        )
        return result
    if steps is None:
        result['errors'] = (
            'format_steps must be an exact built-in positive integer',
        )
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    if not (
        result['order_positive']
        and result['format_unit_positive']
        and result['format_steps_positive']
    ):
        return result

    result['period_bounds_recomputed'] = bool(
        _PERIOD_TWO_PI_LO <= period <= _PERIOD_TWO_PI_HI
    )
    result['reduced_equation_recomputed'] = bool(
        reduced == argument - multiple * period
    )
    result['reduced_quality_recomputed'] = bool(
        abs(reduced) <= period / 2
    )
    result['case_valid_recomputed'] = bool(case <= 2)
    if case == 0:
        expected_primary = reduced
    elif case == 1:
        expected_primary = period / 2 - reduced
    else:
        expected_primary = period / 2 + reduced
    result['case_equation_recomputed'] = bool(primary == expected_primary)
    if case == 0:
        quality = abs(reduced) <= period / 4
    elif case == 1:
        quality = period / 4 < reduced <= period / 2
    else:
        quality = -period / 2 <= reduced < -period / 4
    result['symmetry_quality_recomputed'] = bool(quality)

    delta = (_PERIOD_TWO_PI_HI - _PERIOD_TWO_PI_LO) / 2
    error = delta + abs(multiple) * (_PERIOD_TWO_PI_HI - _PERIOD_TWO_PI_LO)
    magnitude = abs(primary)
    sin_partial = _sin_witness_partial_sum(magnitude, order)
    sin_remainder = _sin_witness_remainder(magnitude, order)
    cos_partial = _cos_witness_partial_sum(magnitude, order)
    cos_remainder = _cos_witness_remainder(magnitude, order)

    if abs(primary) <= 1:
        sin_lower_bound, sin_upper_bound = _full_outward_sin_bracket(
            sin_partial, sin_remainder, case, primary >= 0
        )
        cos_lower_bound, cos_upper_bound = _full_outward_cos_bracket(
            cos_partial, cos_remainder, case
        )
    else:
        sin_lower_bound = Fraction(-1)
        sin_upper_bound = Fraction(1)
        cos_lower_bound = Fraction(-1)
        cos_upper_bound = Fraction(1)

    result['sin_lower_recomputed'] = bool(sin_lo <= sin_lower_bound - error)
    result['sin_upper_recomputed'] = bool(sin_upper_bound + error <= sin_hi)
    result['cos_lower_recomputed'] = bool(cos_lo <= cos_lower_bound - error)
    result['cos_upper_recomputed'] = bool(cos_upper_bound + error <= cos_hi)

    limit = _format_limit(unit, steps)
    result['sin_lo_in_range'] = bool(-limit <= sin_lo <= limit)
    result['sin_hi_in_range'] = bool(-limit <= sin_hi <= limit)
    result['cos_lo_in_range'] = bool(-limit <= cos_lo <= limit)
    result['cos_hi_in_range'] = bool(-limit <= cos_hi <= limit)

    result['sin_cos_full_outward_enclosure_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['period_bounds_recomputed']
        and result['reduced_equation_recomputed']
        and result['reduced_quality_recomputed']
        and result['case_valid_recomputed']
        and result['case_equation_recomputed']
        and result['symmetry_quality_recomputed']
        and result['sin_lower_recomputed']
        and result['sin_upper_recomputed']
        and result['cos_lower_recomputed']
        and result['cos_upper_recomputed']
        and result['sin_lo_in_range']
        and result['sin_hi_in_range']
        and result['cos_lo_in_range']
        and result['cos_hi_in_range']
    )
    return result


def check_sin_cos_full_outward_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the sin/cos full outward enclosure contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            'sin cos full outward enclosure wire keys must be plain strings',
            'sin cos full outward enclosure checker inputs must use plain built-in wire values',
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sin cos full outward enclosure inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SIN_COS_FULL_OUTWARD_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _FULL_OUTWARD_SPEC, errors
    )
    facts = sin_cos_full_outward_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _FULL_OUTWARD_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sin cos full outward enclosure fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a sin cos full outward enclosure certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sin_cos_full_outward_enclosure_holds']),
    )


# C3-strict slice 5: tight monotone ring for sin/cos on `1 <= |s| <= pi/2`.
# The checker recomputes the ring range, the alternating-tail brackets at the
# endpoint 1 and the four tight witness bounds from exact built-in wire values.
# The Lean theorem turns monotonicity plus the accepted endpoint-1 witnesses
# into the rational ring brackets; it is not IEEE-754 rounding, a compiled
# sine/cosine, fenv, libm conformance or a global beyond-period reduction claim.
_RING_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_RING_SPEC: Dict[str, Any] = {
    'theorem_name': 'sin_cos_monotone_ring_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'ring_range_recomputed',
        'sin1_series_recomputed',
        'cos1_series_recomputed',
        'sin1_lower_recomputed',
        'sin1_upper_recomputed',
        'cos1_lower_recomputed',
        'cos1_upper_recomputed',
        'sin_cos_monotone_ring_holds',
    ),
    'excluded_claims': _RING_NON_CLAIMS,
    'conclusion': 'sin_cos_monotone_ring_enclosure',
}

_RING_PI_HALF_LO = _PERIOD_TWO_PI_LO / 4


def sin_cos_monotone_ring_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the monotone ring theorem."""
    return dict(_RING_SPEC)


def sin_cos_monotone_ring_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the tight monotone ring contract without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'ring_range_recomputed': False,
        'sin1_series_recomputed': False,
        'cos1_series_recomputed': False,
        'sin1_lower_recomputed': False,
        'sin1_upper_recomputed': False,
        'cos1_lower_recomputed': False,
        'cos1_upper_recomputed': False,
        'sin_cos_monotone_ring_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'sin cos monotone ring inputs must be a dictionary',
        )
        return result
    argument = _sin_witness_rational(dict.get(inputs, 'argument'))
    order = _sin_witness_order(dict.get(inputs, 'order'))
    sin1_lo = _sin_witness_rational(dict.get(inputs, 'sin1_lo'))
    sin1_hi = _sin_witness_rational(dict.get(inputs, 'sin1_hi'))
    cos1_lo = _sin_witness_rational(dict.get(inputs, 'cos1_lo'))
    cos1_hi = _sin_witness_rational(dict.get(inputs, 'cos1_hi'))
    missing = []
    for name, value in (
        ('argument', argument),
        ('sin1_lo', sin1_lo),
        ('sin1_hi', sin1_hi),
        ('cos1_lo', cos1_lo),
        ('cos1_hi', cos1_hi),
    ):
        if value is None:
            missing.append(name + ' must be an exact rational wire value')
    if missing:
        result['errors'] = tuple(missing)
        return result
    if order is None:
        result['errors'] = (
            'order must be an exact built-in positive integer',
        )
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    if not result['order_positive']:
        result['errors'] = ('order must be positive',)
        return result
    result['ring_range_recomputed'] = bool(
        1 <= abs(argument) <= _RING_PI_HALF_LO
    )

    unit = Fraction(1)
    sin1_partial = _sin_witness_partial_sum(unit, order)
    sin1_remainder = _sin_witness_remainder(unit, order)
    cos1_partial = _cos_witness_partial_sum(unit, order)
    cos1_remainder = _cos_witness_remainder(unit, order)
    result['sin1_series_recomputed'] = True
    result['cos1_series_recomputed'] = True

    result['sin1_lower_recomputed'] = bool(
        sin1_lo <= sin1_partial - sin1_remainder
    )
    result['sin1_upper_recomputed'] = bool(
        sin1_partial + sin1_remainder <= sin1_hi
    )
    result['cos1_lower_recomputed'] = bool(
        cos1_lo <= cos1_partial - cos1_remainder
    )
    result['cos1_upper_recomputed'] = bool(
        cos1_partial + cos1_remainder <= cos1_hi
    )
    result['sin_cos_monotone_ring_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['ring_range_recomputed']
        and result['sin1_series_recomputed']
        and result['cos1_series_recomputed']
        and result['sin1_lower_recomputed']
        and result['sin1_upper_recomputed']
        and result['cos1_lower_recomputed']
        and result['cos1_upper_recomputed']
    )
    return result


def check_sin_cos_monotone_ring_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the sin/cos monotone ring contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            'sin cos monotone ring wire keys must be plain strings',
            'sin cos monotone ring checker inputs must use plain built-in wire values',
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sin cos monotone ring inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SIN_COS_MONOTONE_RING_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _RING_SPEC, errors
    )
    facts = sin_cos_monotone_ring_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _RING_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sin cos monotone ring fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a sin cos monotone ring certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sin_cos_monotone_ring_holds']),
    )


# C3-strict slice 6: tight full outward enclosure for sin/cos on the whole
# rational line. The checker recomputes the tight period (`q = twoPiLo`), the
# period stripping, the symmetry reduction, the endpoint-1 witnesses, the
# alternating-tail brackets inside the unit ball, the monotone ring brackets
# `[sin1_lo, 1]` / `[0, cos1_hi]` outside it, the transfer error
# `E = symmDelta + |n|*(twoPiHi - twoPiLo)`, the four endpoint hypotheses and
# the bounded-format range facts from exact built-in wire values. The Lean
# theorem composes slices 1-5 with the directed-rounding model; it is not
# IEEE-754 rounding, a compiled sine/cosine, fenv, libm conformance or a
# global beyond-period reduction claim.
_TIGHT_FULL_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_TIGHT_FULL_SPEC: Dict[str, Any] = {
    'theorem_name': 'sin_cos_tight_full_outward_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'format_unit_positive',
        'format_steps_positive',
        'period_bounds_recomputed',
        'reduced_equation_recomputed',
        'reduced_quality_recomputed',
        'case_valid_recomputed',
        'case_equation_recomputed',
        'symmetry_quality_recomputed',
        'sin1_lower_recomputed',
        'sin1_upper_recomputed',
        'cos1_lower_recomputed',
        'cos1_upper_recomputed',
        'sin_lower_recomputed',
        'sin_upper_recomputed',
        'cos_lower_recomputed',
        'cos_upper_recomputed',
        'sin_lo_in_range',
        'sin_hi_in_range',
        'cos_lo_in_range',
        'cos_hi_in_range',
        'sin_cos_tight_full_outward_enclosure_holds',
    ),
    'excluded_claims': _TIGHT_FULL_NON_CLAIMS,
    'conclusion': 'sin_cos_tight_full_outward_enclosure',
}


def sin_cos_tight_full_outward_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the tight full enclosure theorem."""
    return dict(_TIGHT_FULL_SPEC)


def _tight_full_outer_sin_bracket(
    sin1_lo: Fraction, case: int, positive: bool
) -> Tuple[Fraction, Fraction]:
    """Outer ring bracket for sin x, including the symmetry sign."""
    if case == 2:
        return Fraction(-1), -sin1_lo
    if positive:
        return sin1_lo, Fraction(1)
    return Fraction(-1), -sin1_lo


def _tight_full_outer_cos_bracket(
    cos1_hi: Fraction, case: int
) -> Tuple[Fraction, Fraction]:
    """Outer ring bracket for cos x, including the symmetry sign."""
    if case == 0:
        return Fraction(0), cos1_hi
    return -cos1_hi, Fraction(0)


def sin_cos_tight_full_outward_enclosure_facts(
    inputs: Any,
) -> Dict[str, Any]:
    """Recompute the tight full sin/cos outward enclosure contract exactly."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'period_bounds_recomputed': False,
        'reduced_equation_recomputed': False,
        'reduced_quality_recomputed': False,
        'case_valid_recomputed': False,
        'case_equation_recomputed': False,
        'symmetry_quality_recomputed': False,
        'sin1_lower_recomputed': False,
        'sin1_upper_recomputed': False,
        'cos1_lower_recomputed': False,
        'cos1_upper_recomputed': False,
        'sin_lower_recomputed': False,
        'sin_upper_recomputed': False,
        'cos_lower_recomputed': False,
        'cos_upper_recomputed': False,
        'sin_lo_in_range': False,
        'sin_hi_in_range': False,
        'cos_lo_in_range': False,
        'cos_hi_in_range': False,
        'sin_cos_tight_full_outward_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'sin cos tight full outward enclosure inputs must be a dictionary',
        )
        return result
    argument = _sin_witness_rational(dict.get(inputs, 'argument'))
    period = _sin_witness_rational(dict.get(inputs, 'period'))
    reduced = _sin_witness_rational(dict.get(inputs, 'reduced'))
    primary = _sin_witness_rational(dict.get(inputs, 'primary'))
    multiple = _full_outward_integer(dict.get(inputs, 'period_multiple'))
    case = _symmetry_case(dict.get(inputs, 'case'))
    order = _sin_witness_order(dict.get(inputs, 'order'))
    unit = _sin_witness_rational(dict.get(inputs, 'format_unit'))
    steps = _exp_witness_order(dict.get(inputs, 'format_steps'))
    sin1_lo = _sin_witness_rational(dict.get(inputs, 'sin1_lo'))
    sin1_hi = _sin_witness_rational(dict.get(inputs, 'sin1_hi'))
    cos1_lo = _sin_witness_rational(dict.get(inputs, 'cos1_lo'))
    cos1_hi = _sin_witness_rational(dict.get(inputs, 'cos1_hi'))
    sin_lo = _sin_witness_rational(dict.get(inputs, 'sin_lo'))
    sin_hi = _sin_witness_rational(dict.get(inputs, 'sin_hi'))
    cos_lo = _sin_witness_rational(dict.get(inputs, 'cos_lo'))
    cos_hi = _sin_witness_rational(dict.get(inputs, 'cos_hi'))
    missing = []
    for name, value in (
        ('argument', argument),
        ('period', period),
        ('reduced', reduced),
        ('primary', primary),
        ('format_unit', unit),
        ('sin1_lo', sin1_lo),
        ('sin1_hi', sin1_hi),
        ('cos1_lo', cos1_lo),
        ('cos1_hi', cos1_hi),
        ('sin_lo', sin_lo),
        ('sin_hi', sin_hi),
        ('cos_lo', cos_lo),
        ('cos_hi', cos_hi),
    ):
        if value is None:
            missing.append(name + ' must be an exact rational wire value')
    if missing:
        result['errors'] = tuple(missing)
        return result
    if multiple is None:
        result['errors'] = (
            'period_multiple must be an exact built-in integer',
        )
        return result
    if case is None:
        result['errors'] = (
            'case must be an exact built-in integer 0, 1 or 2',
        )
        return result
    if order is None:
        result['errors'] = (
            'order must be an exact built-in positive integer',
        )
        return result
    if steps is None:
        result['errors'] = (
            'format_steps must be an exact built-in positive integer',
        )
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    if not (
        result['order_positive']
        and result['format_unit_positive']
        and result['format_steps_positive']
    ):
        return result

    result['period_bounds_recomputed'] = bool(period == _PERIOD_TWO_PI_LO)
    result['reduced_equation_recomputed'] = bool(
        reduced == argument - multiple * period
    )
    result['reduced_quality_recomputed'] = bool(
        abs(reduced) <= period / 2
    )
    result['case_valid_recomputed'] = bool(case <= 2)
    if case == 0:
        expected_primary = reduced
    elif case == 1:
        expected_primary = period / 2 - reduced
    else:
        expected_primary = period / 2 + reduced
    result['case_equation_recomputed'] = bool(primary == expected_primary)
    if case == 0:
        quality = abs(reduced) <= period / 4
    elif case == 1:
        quality = period / 4 < reduced <= period / 2
    else:
        quality = -period / 2 <= reduced < -period / 4
    result['symmetry_quality_recomputed'] = bool(quality)

    # Endpoint-1 witnesses.
    one = Fraction(1)
    sin1_partial = _sin_witness_partial_sum(one, order)
    sin1_remainder = _sin_witness_remainder(one, order)
    cos1_partial = _cos_witness_partial_sum(one, order)
    cos1_remainder = _cos_witness_remainder(one, order)
    result['sin1_lower_recomputed'] = bool(
        sin1_lo <= sin1_partial - sin1_remainder
    )
    result['sin1_upper_recomputed'] = bool(
        sin1_partial + sin1_remainder <= sin1_hi
    )
    result['cos1_lower_recomputed'] = bool(
        cos1_lo <= cos1_partial - cos1_remainder
    )
    result['cos1_upper_recomputed'] = bool(
        cos1_partial + cos1_remainder <= cos1_hi
    )

    delta = (_PERIOD_TWO_PI_HI - _PERIOD_TWO_PI_LO) / 2
    error = delta + abs(multiple) * (_PERIOD_TWO_PI_HI - _PERIOD_TWO_PI_LO)
    magnitude = abs(primary)
    sin_partial = _sin_witness_partial_sum(magnitude, order)
    sin_remainder = _sin_witness_remainder(magnitude, order)
    cos_partial = _cos_witness_partial_sum(magnitude, order)
    cos_remainder = _cos_witness_remainder(magnitude, order)

    if abs(primary) <= 1:
        sin_lower_bound, sin_upper_bound = _full_outward_sin_bracket(
            sin_partial, sin_remainder, case, primary >= 0
        )
        cos_lower_bound, cos_upper_bound = _full_outward_cos_bracket(
            cos_partial, cos_remainder, case
        )
    else:
        sin_lower_bound, sin_upper_bound = _tight_full_outer_sin_bracket(
            sin1_lo, case, primary >= 0
        )
        cos_lower_bound, cos_upper_bound = _tight_full_outer_cos_bracket(
            cos1_hi, case
        )

    result['sin_lower_recomputed'] = bool(sin_lo <= sin_lower_bound - error)
    result['sin_upper_recomputed'] = bool(sin_upper_bound + error <= sin_hi)
    result['cos_lower_recomputed'] = bool(cos_lo <= cos_lower_bound - error)
    result['cos_upper_recomputed'] = bool(cos_upper_bound + error <= cos_hi)

    limit = _format_limit(unit, steps)
    result['sin_lo_in_range'] = bool(-limit <= sin_lo <= limit)
    result['sin_hi_in_range'] = bool(-limit <= sin_hi <= limit)
    result['cos_lo_in_range'] = bool(-limit <= cos_lo <= limit)
    result['cos_hi_in_range'] = bool(-limit <= cos_hi <= limit)

    result['sin_cos_tight_full_outward_enclosure_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['period_bounds_recomputed']
        and result['reduced_equation_recomputed']
        and result['reduced_quality_recomputed']
        and result['case_valid_recomputed']
        and result['case_equation_recomputed']
        and result['symmetry_quality_recomputed']
        and result['sin1_lower_recomputed']
        and result['sin1_upper_recomputed']
        and result['cos1_lower_recomputed']
        and result['cos1_upper_recomputed']
        and result['sin_lower_recomputed']
        and result['sin_upper_recomputed']
        and result['cos_lower_recomputed']
        and result['cos_upper_recomputed']
        and result['sin_lo_in_range']
        and result['sin_hi_in_range']
        and result['cos_lo_in_range']
        and result['cos_hi_in_range']
    )
    return result


def check_sin_cos_tight_full_outward_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the sin/cos tight full outward enclosure contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            'sin cos tight full outward enclosure wire keys must be plain strings',
            'sin cos tight full outward enclosure checker inputs must use plain built-in wire values',
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sin cos tight full outward enclosure inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _TIGHT_FULL_SPEC, errors
    )
    facts = sin_cos_tight_full_outward_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _TIGHT_FULL_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sin cos tight full outward enclosure fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a sin cos tight full outward enclosure certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sin_cos_tight_full_outward_enclosure_holds']),
    )


# C3-strict slice 7: full-range outward enclosure for `Real.exp` via exact
# doubling. The checker recomputes the split `x = y * 2^k` (with a bounded
# shift so the exact power stays feasible), the unit-ball Taylor/remainder
# witness at `y`, the monotone power bracket `[lo_y^(2^k), hi_y^(2^k)]`, the
# two endpoint hypotheses and the bounded-format range facts from exact
# built-in wire values. The Lean theorem composes the accepted unit-ball
# witness with `Real.exp_natCast_mul` and `pow_le_pow_left₀`; it is not a
# compiled exponential, IEEE-754 rounding, fenv, libm conformance or a
# non-integer argument reduction claim.
_EXP_FULL_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_EXP_FULL_SHIFT_MAX = 8
_EXP_FULL_SPEC: Dict[str, Any] = {
    'theorem_name': 'exp_full_outward_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'format_unit_positive',
        'format_steps_positive',
        'doubling_shift_bounded',
        'doubling_equation_recomputed',
        'reduced_in_unit_ball',
        'reduced_nonnegative',
        'partial_sum_recomputed',
        'series_remainder_recomputed',
        'lower_y_recomputed',
        'upper_y_recomputed',
        'lower_power_recomputed',
        'upper_power_recomputed',
        'lower_in_range',
        'upper_in_range',
        'exp_full_outward_enclosure_holds',
    ),
    'excluded_claims': _EXP_FULL_NON_CLAIMS,
    'conclusion': 'exp_full_outward_enclosure',
}


def exp_full_outward_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the exp full enclosure theorem."""
    return dict(_EXP_FULL_SPEC)


def _exp_full_shift(value: Any) -> Optional[int]:
    """Parse a nonnegative doubling shift without numeric subclasses."""
    if type(value) is not int or value < 0:
        return None
    return value


def exp_full_outward_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the exp full-range outward enclosure contract exactly."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'doubling_shift_bounded': False,
        'doubling_equation_recomputed': False,
        'reduced_in_unit_ball': False,
        'reduced_nonnegative': False,
        'partial_sum_recomputed': False,
        'series_remainder_recomputed': False,
        'lower_y_recomputed': False,
        'upper_y_recomputed': False,
        'lower_power_recomputed': False,
        'upper_power_recomputed': False,
        'lower_in_range': False,
        'upper_in_range': False,
        'exp_full_outward_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'exp full outward enclosure inputs must be a dictionary',
        )
        return result
    argument = _exp_witness_rational(dict.get(inputs, 'argument'))
    reduced = _exp_witness_rational(dict.get(inputs, 'reduced'))
    lo_y = _exp_witness_rational(dict.get(inputs, 'lo_y'))
    hi_y = _exp_witness_rational(dict.get(inputs, 'hi_y'))
    lo = _exp_witness_rational(dict.get(inputs, 'lo'))
    hi = _exp_witness_rational(dict.get(inputs, 'hi'))
    unit = _exp_witness_rational(dict.get(inputs, 'format_unit'))
    order = _exp_witness_order(dict.get(inputs, 'order'))
    steps = _exp_witness_order(dict.get(inputs, 'format_steps'))
    shift = _exp_full_shift(dict.get(inputs, 'doubling'))
    missing = []
    for name, value in (
        ('argument', argument),
        ('reduced', reduced),
        ('lo_y', lo_y),
        ('hi_y', hi_y),
        ('lo', lo),
        ('hi', hi),
        ('format_unit', unit),
    ):
        if value is None:
            missing.append(name + ' must be an exact rational wire value')
    if missing:
        result['errors'] = tuple(missing)
        return result
    if order is None or steps is None:
        errors = []
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        if steps is None:
            errors.append(
                'format_steps must be an exact built-in positive integer'
            )
        result['errors'] = tuple(errors)
        return result
    if shift is None:
        result['errors'] = (
            'doubling must be an exact built-in nonnegative integer',
        )
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    result['doubling_shift_bounded'] = bool(shift <= _EXP_FULL_SHIFT_MAX)
    if not result['doubling_shift_bounded']:
        return result
    result['doubling_equation_recomputed'] = bool(
        argument == reduced * (2 ** shift)
    )
    result['reduced_in_unit_ball'] = bool(abs(reduced) <= 1)
    result['reduced_nonnegative'] = bool(0 <= lo_y)
    partial_sum = _exp_witness_partial_sum(reduced, order)
    remainder = _exp_witness_remainder(reduced, order)
    result['partial_sum_recomputed'] = True
    result['series_remainder_recomputed'] = True
    result['lower_y_recomputed'] = bool(lo_y <= partial_sum - remainder)
    result['upper_y_recomputed'] = bool(partial_sum + remainder <= hi_y)
    power = 2 ** shift
    result['lower_power_recomputed'] = bool(lo <= lo_y ** power)
    result['upper_power_recomputed'] = bool(hi_y ** power <= hi)
    if not (result['format_unit_positive'] and result['format_steps_positive']):
        return result

    limit = _format_limit(unit, steps)
    result['lower_in_range'] = bool(-limit <= lo <= limit)
    result['upper_in_range'] = bool(-limit <= hi <= limit)
    result['exp_full_outward_enclosure_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['doubling_shift_bounded']
        and result['doubling_equation_recomputed']
        and result['reduced_in_unit_ball']
        and result['reduced_nonnegative']
        and result['partial_sum_recomputed']
        and result['series_remainder_recomputed']
        and result['lower_y_recomputed']
        and result['upper_y_recomputed']
        and result['lower_power_recomputed']
        and result['upper_power_recomputed']
        and result['lower_in_range']
        and result['upper_in_range']
    )
    return result


def check_exp_full_outward_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the exp full-range outward enclosure contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            'exp full outward enclosure wire keys must be plain strings',
            'exp full outward enclosure checker inputs must use plain built-in wire values',
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('exp full outward enclosure inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, EXP_FULL_OUTWARD_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _EXP_FULL_SPEC, errors
    )
    facts = exp_full_outward_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _EXP_FULL_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed exp full outward enclosure fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for an exp full outward enclosure certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['exp_full_outward_enclosure_holds']),
    )


# C3-strict slice 8: full-range outward enclosure for `Real.log` via exact
# dyadic reduction. The checker recomputes the split `x = y * 2^k` (with a
# bounded shift so the exact power stays feasible), the artanh-tail
# witnesses at `y ∈ [1, 2]` and at `2`, the sign-selected combination
# `lo_y + k*lo2_or_hi2` / `hi_y + k*hi2_or_lo2`, the two endpoint
# hypotheses and the bounded-format range facts from exact built-in wire
# values. The Lean theorem composes the accepted `[1, 2]` witnesses with
# `Real.log_mul` and `Real.log_zpow`; it is not a compiled logarithm,
# IEEE-754 rounding, fenv, libm conformance or a non-dyadic argument
# reduction claim.
_LOG_FULL_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_LOG_FULL_SHIFT_MAX = 32
_LOG_FULL_SPEC: Dict[str, Any] = {
    'theorem_name': 'log_full_outward_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'order_positive',
        'format_unit_positive',
        'format_steps_positive',
        'dyadic_shift_bounded',
        'doubling_equation_recomputed',
        'argument_positive',
        'reduced_in_bracket',
        'series_recomputed',
        'log2_series_recomputed',
        'lower_y_recomputed',
        'upper_y_recomputed',
        'log2_lower_recomputed',
        'log2_upper_recomputed',
        'lower_combined_recomputed',
        'upper_combined_recomputed',
        'lower_in_range',
        'upper_in_range',
        'log_full_outward_enclosure_holds',
    ),
    'excluded_claims': _LOG_FULL_NON_CLAIMS,
    'conclusion': 'log_full_outward_enclosure',
}


def log_full_outward_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the log full enclosure theorem."""
    return dict(_LOG_FULL_SPEC)


def _log_full_shift(value: Any) -> Optional[int]:
    """Parse a signed dyadic shift without numeric subclasses."""
    if type(value) is not int:
        return None
    return value


def log_full_outward_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the log full-range outward enclosure contract exactly."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'dyadic_shift_bounded': False,
        'doubling_equation_recomputed': False,
        'argument_positive': False,
        'reduced_in_bracket': False,
        'series_recomputed': False,
        'log2_series_recomputed': False,
        'lower_y_recomputed': False,
        'upper_y_recomputed': False,
        'log2_lower_recomputed': False,
        'log2_upper_recomputed': False,
        'lower_combined_recomputed': False,
        'upper_combined_recomputed': False,
        'lower_in_range': False,
        'upper_in_range': False,
        'log_full_outward_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'log full outward enclosure inputs must be a dictionary',
        )
        return result
    argument = _log_artanh_tail_witness_rational(dict.get(inputs, 'argument'))
    reduced = _log_artanh_tail_witness_rational(dict.get(inputs, 'reduced'))
    lo_y = _log_artanh_tail_witness_rational(dict.get(inputs, 'lo_y'))
    hi_y = _log_artanh_tail_witness_rational(dict.get(inputs, 'hi_y'))
    lo2 = _log_artanh_tail_witness_rational(dict.get(inputs, 'lo2'))
    hi2 = _log_artanh_tail_witness_rational(dict.get(inputs, 'hi2'))
    lo = _log_artanh_tail_witness_rational(dict.get(inputs, 'lo'))
    hi = _log_artanh_tail_witness_rational(dict.get(inputs, 'hi'))
    unit = _log_artanh_tail_witness_rational(dict.get(inputs, 'format_unit'))
    order = _log_artanh_tail_witness_order(dict.get(inputs, 'order'))
    steps = _log_artanh_tail_witness_order(dict.get(inputs, 'format_steps'))
    shift = _log_full_shift(dict.get(inputs, 'dyadic'))
    missing = []
    for name, value in (
        ('argument', argument),
        ('reduced', reduced),
        ('lo_y', lo_y),
        ('hi_y', hi_y),
        ('lo2', lo2),
        ('hi2', hi2),
        ('lo', lo),
        ('hi', hi),
        ('format_unit', unit),
    ):
        if value is None:
            missing.append(name + ' must be an exact rational wire value')
    if missing:
        result['errors'] = tuple(missing)
        return result
    if order is None or steps is None:
        errors = []
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        if steps is None:
            errors.append(
                'format_steps must be an exact built-in positive integer'
            )
        result['errors'] = tuple(errors)
        return result
    if shift is None:
        result['errors'] = (
            'dyadic must be an exact built-in integer',
        )
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    result['dyadic_shift_bounded'] = bool(abs(shift) <= _LOG_FULL_SHIFT_MAX)
    if not result['dyadic_shift_bounded']:
        return result
    result['doubling_equation_recomputed'] = bool(
        argument == reduced * (Fraction(2) ** shift)
    )
    result['argument_positive'] = bool(argument > 0)
    result['reduced_in_bracket'] = bool(1 <= reduced <= 2)
    if not result['reduced_in_bracket']:
        result['errors'] = ('reduced must lie in [1, 2]',)
        return result
    lower_y, upper_y = _log_artanh_tail_bracket(reduced, order)
    lower_2, upper_2 = _log_artanh_tail_bracket(Fraction(2), order)
    result['series_recomputed'] = True
    result['log2_series_recomputed'] = True
    result['lower_y_recomputed'] = bool(lo_y <= lower_y)
    result['upper_y_recomputed'] = bool(upper_y <= hi_y)
    result['log2_lower_recomputed'] = bool(lo2 <= lower_2)
    result['log2_upper_recomputed'] = bool(upper_2 <= hi2)
    if shift >= 0:
        lower_expected = lo_y + shift * lo2
        upper_expected = hi_y + shift * hi2
    else:
        lower_expected = lo_y + shift * hi2
        upper_expected = hi_y + shift * lo2
    result['lower_combined_recomputed'] = bool(lo <= lower_expected)
    result['upper_combined_recomputed'] = bool(upper_expected <= hi)
    if not (result['format_unit_positive'] and result['format_steps_positive']):
        return result

    limit = _format_limit(unit, steps)
    result['lower_in_range'] = bool(-limit <= lo <= limit)
    result['upper_in_range'] = bool(-limit <= hi <= limit)
    result['log_full_outward_enclosure_holds'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['dyadic_shift_bounded']
        and result['doubling_equation_recomputed']
        and result['argument_positive']
        and result['reduced_in_bracket']
        and result['series_recomputed']
        and result['log2_series_recomputed']
        and result['lower_y_recomputed']
        and result['upper_y_recomputed']
        and result['log2_lower_recomputed']
        and result['log2_upper_recomputed']
        and result['lower_combined_recomputed']
        and result['upper_combined_recomputed']
        and result['lower_in_range']
        and result['upper_in_range']
    )
    return result


def check_log_full_outward_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the log full-range outward enclosure contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            'log full outward enclosure wire keys must be plain strings',
            'log full outward enclosure checker inputs must use plain built-in wire values',
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('log full outward enclosure inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, LOG_FULL_OUTWARD_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _LOG_FULL_SPEC, errors
    )
    facts = log_full_outward_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _LOG_FULL_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed log full outward enclosure fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a log full outward enclosure certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['log_full_outward_enclosure_holds']),
    )


# C3-strict slice 9: full-range outward enclosure for `Real.sqrt` via exact
# scaling. The checker recomputes the split `x = y * 4^k` (with a bounded
# shift so the exact power stays feasible), the reduced bracket `1 <= y <= 4`,
# the square-bracket witnesses `lo_y^2 <= y <= hi_y^2`, the scaled
# combination `2^k * lo_y` / `2^k * hi_y`, the two endpoint hypotheses and
# the bounded-format range facts from exact built-in wire values. Arguments
# in `[0, 1]` are already covered by the accepted square-bracket witness
# with small endpoints, so the scaled piece (`1 <= x`) completes the whole
# `[0, ∞)` line. The Lean theorem composes the accepted witness with
# `Real.sqrt_mul` and `Real.sqrt_sq_eq_abs`; it is not a compiled square
# root, IEEE-754 rounding, fenv, libm conformance or a non-quartic argument
# reduction claim.
_SQRT_FULL_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
)
_SQRT_FULL_SHIFT_MAX = 16
_SQRT_FULL_SPEC: Dict[str, Any] = {
    'theorem_name': 'sqrt_full_outward_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'format_unit_positive',
        'format_steps_positive',
        'scaling_shift_bounded',
        'doubling_equation_recomputed',
        'argument_ge_one',
        'reduced_in_bracket',
        'reduced_nonnegative',
        'lo_y_nonnegative',
        'hi_y_nonnegative',
        'lower_y_recomputed',
        'upper_y_recomputed',
        'lower_combined_recomputed',
        'upper_combined_recomputed',
        'lower_in_range',
        'upper_in_range',
        'sqrt_full_outward_enclosure_holds',
    ),
    'excluded_claims': _SQRT_FULL_NON_CLAIMS,
    'conclusion': 'sqrt_full_outward_enclosure',
}


def sqrt_full_outward_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the sqrt full enclosure theorem."""
    return dict(_SQRT_FULL_SPEC)


def _sqrt_full_shift(value: Any) -> Optional[int]:
    """Parse a nonnegative scaling shift without numeric subclasses."""
    if type(value) is not int or value < 0:
        return None
    return value


def sqrt_full_outward_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the sqrt full-range outward enclosure contract exactly."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'format_unit_positive': False,
        'format_steps_positive': False,
        'scaling_shift_bounded': False,
        'doubling_equation_recomputed': False,
        'argument_ge_one': False,
        'reduced_in_bracket': False,
        'reduced_nonnegative': False,
        'lo_y_nonnegative': False,
        'hi_y_nonnegative': False,
        'lower_y_recomputed': False,
        'upper_y_recomputed': False,
        'lower_combined_recomputed': False,
        'upper_combined_recomputed': False,
        'lower_in_range': False,
        'upper_in_range': False,
        'sqrt_full_outward_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'sqrt full outward enclosure inputs must be a dictionary',
        )
        return result
    argument = _sqrt_witness_rational(dict.get(inputs, 'argument'))
    reduced = _sqrt_witness_rational(dict.get(inputs, 'reduced'))
    lo_y = _sqrt_witness_rational(dict.get(inputs, 'lo_y'))
    hi_y = _sqrt_witness_rational(dict.get(inputs, 'hi_y'))
    lo = _sqrt_witness_rational(dict.get(inputs, 'lo'))
    hi = _sqrt_witness_rational(dict.get(inputs, 'hi'))
    unit = _sqrt_witness_rational(dict.get(inputs, 'format_unit'))
    steps = _exp_witness_order(dict.get(inputs, 'format_steps'))
    shift = _sqrt_full_shift(dict.get(inputs, 'scaling'))
    missing = []
    for name, value in (
        ('argument', argument),
        ('reduced', reduced),
        ('lo_y', lo_y),
        ('hi_y', hi_y),
        ('lo', lo),
        ('hi', hi),
        ('format_unit', unit),
    ):
        if value is None:
            missing.append(name + ' must be an exact rational wire value')
    if missing:
        result['errors'] = tuple(missing)
        return result
    if steps is None:
        result['errors'] = (
            'format_steps must be an exact built-in positive integer',
        )
        return result
    if shift is None:
        result['errors'] = (
            'scaling must be an exact built-in nonnegative integer',
        )
        return result

    result['rational_wire_parsed'] = True
    result['format_unit_positive'] = bool(unit > 0)
    result['format_steps_positive'] = bool(steps > 0)
    result['scaling_shift_bounded'] = bool(shift <= _SQRT_FULL_SHIFT_MAX)
    if not result['scaling_shift_bounded']:
        return result
    result['doubling_equation_recomputed'] = bool(
        argument == reduced * (4 ** shift)
    )
    result['argument_ge_one'] = bool(argument >= 1)
    result['reduced_in_bracket'] = bool(1 <= reduced <= 4)
    if not result['reduced_in_bracket']:
        result['errors'] = ('reduced must lie in [1, 4]',)
        return result
    result['reduced_nonnegative'] = bool(reduced >= 0)
    result['lo_y_nonnegative'] = bool(lo_y >= 0)
    result['hi_y_nonnegative'] = bool(hi_y >= 0)
    result['lower_y_recomputed'] = bool(lo_y ** 2 <= reduced)
    result['upper_y_recomputed'] = bool(reduced <= hi_y ** 2)
    scale = 2 ** shift
    result['lower_combined_recomputed'] = bool(lo <= scale * lo_y)
    result['upper_combined_recomputed'] = bool(scale * hi_y <= hi)
    if not (result['format_unit_positive'] and result['format_steps_positive']):
        return result

    limit = _format_limit(unit, steps)
    result['lower_in_range'] = bool(-limit <= lo <= limit)
    result['upper_in_range'] = bool(-limit <= hi <= limit)
    result['sqrt_full_outward_enclosure_holds'] = bool(
        result['rational_wire_parsed']
        and result['format_unit_positive']
        and result['format_steps_positive']
        and result['scaling_shift_bounded']
        and result['doubling_equation_recomputed']
        and result['argument_ge_one']
        and result['reduced_in_bracket']
        and result['reduced_nonnegative']
        and result['lo_y_nonnegative']
        and result['hi_y_nonnegative']
        and result['lower_y_recomputed']
        and result['upper_y_recomputed']
        and result['lower_combined_recomputed']
        and result['upper_combined_recomputed']
        and result['lower_in_range']
        and result['upper_in_range']
    )
    return result


def check_sqrt_full_outward_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the sqrt full-range outward enclosure contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            'sqrt full outward enclosure wire keys must be plain strings',
            'sqrt full outward enclosure checker inputs must use plain built-in wire values',
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sqrt full outward enclosure inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SQRT_FULL_OUTWARD_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _SQRT_FULL_SPEC, errors
    )
    facts = sqrt_full_outward_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _SQRT_FULL_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sqrt full outward enclosure fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a sqrt full outward enclosure certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sqrt_full_outward_enclosure_holds']),
    )


def _sin_witness_rational(value: Any) -> Optional[Fraction]:
    """Parse an exact rational wire value using the shared strict shape."""
    return _sqrt_witness_rational(value)


def _sin_witness_order(value: Any) -> Optional[int]:
    """Parse a positive series order without accepting numeric subclasses."""
    return _exp_witness_order(value)


def _sin_witness_partial_sum(
    magnitude: Fraction,
    order: int,
) -> Fraction:
    """Recompute Σ_{i<order} (-1)^i m^(2i+1)/(2i+1)! exactly."""
    result = Fraction(0)
    power = magnitude
    for index in range(order):
        term = power / factorial(2 * index + 1)
        if index % 2:
            result -= term
        else:
            result += term
        power *= magnitude * magnitude
    return result


def _sin_witness_remainder(
    magnitude: Fraction,
    order: int,
) -> Fraction:
    """Recompute Mathlib's symmetric term m^(2n+1)/(2n+1)! exactly."""
    return magnitude ** (2 * order + 1) / factorial(2 * order + 1)


def sin_rational_witness_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the unit-ball sine witness facts without float trust."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'order_positive': False,
        'argument_in_unit_ball': False,
        'sign_branch_recomputed': False,
        'series_terms_recomputed': False,
        'lower_witness_recomputed': False,
        'upper_witness_recomputed': False,
        'sin_witness_recomputed': False,
        'sin_rational_witness_enclosure_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = ('sin rational witness inputs must be a dictionary',)
        return result
    argument = _sin_witness_rational(dict.get(inputs, 'argument'))
    lower = _sin_witness_rational(dict.get(inputs, 'lo'))
    upper = _sin_witness_rational(dict.get(inputs, 'hi'))
    order = _sin_witness_order(dict.get(inputs, 'order'))
    if argument is None or lower is None or upper is None or order is None:
        errors = []
        if argument is None:
            errors.append('argument must be an exact rational wire value')
        if lower is None:
            errors.append('lo must be an exact rational wire value')
        if upper is None:
            errors.append('hi must be an exact rational wire value')
        if order is None:
            errors.append('order must be an exact built-in positive integer')
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    result['order_positive'] = bool(order > 0)
    result['argument_in_unit_ball'] = bool(abs(argument) <= 1)
    guard_errors = []
    if not result['order_positive']:
        guard_errors.append('order must be positive')
    if not result['argument_in_unit_ball']:
        guard_errors.append('argument must lie in the unit ball |argument| <= 1')
    if guard_errors:
        result['errors'] = tuple(guard_errors)
        return result

    nonnegative = argument >= 0
    result['sign_branch_recomputed'] = True
    magnitude = abs(argument)
    partial_sum = _sin_witness_partial_sum(magnitude, order)
    remainder = _sin_witness_remainder(magnitude, order)
    result['series_terms_recomputed'] = True
    if nonnegative:
        lower_bracket = partial_sum - remainder
        upper_bracket = partial_sum + remainder
    else:
        lower_bracket = -(partial_sum + remainder)
        upper_bracket = -(partial_sum - remainder)
    result['lower_witness_recomputed'] = bool(lower <= lower_bracket)
    result['upper_witness_recomputed'] = bool(upper_bracket <= upper)
    result['sin_witness_recomputed'] = bool(
        result['rational_wire_parsed']
        and result['order_positive']
        and result['argument_in_unit_ball']
        and result['sign_branch_recomputed']
        and result['series_terms_recomputed']
        and result['lower_witness_recomputed']
        and result['upper_witness_recomputed']
    )
    result['sin_rational_witness_enclosure_holds'] = bool(
        result['sin_witness_recomputed']
    )
    return result


def check_sin_rational_witness_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Mathlib-backed sine witness contract in Python."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _SIN_RATIONAL_WITNESS_WIRE_KEY_ERROR,
            _SIN_RATIONAL_WITNESS_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('sin rational witness inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _SIN_RATIONAL_WITNESS_SPEC, errors
    )
    facts = sin_rational_witness_enclosure_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _SIN_RATIONAL_WITNESS_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed sin witness fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(f'{field} must be true for a sin witness certificate')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['sin_rational_witness_enclosure_holds']),
    )


# WP-5 scoped slice: the extracted integer mirror has ordered endpoints for
# every positive format and denominator, including saturated out-of-range
# values. This is a theorem about the integer mirror only; no generated C,
# compiler flags, .so, native witness, Cython, double, fenv or IEEE-754
# conformance is claimed.
_STAGE5_ENDPOINT_ORDER_WIRE_KEY_ERROR = (
    'stage5 endpoint order wire keys must be plain strings'
)
_STAGE5_ENDPOINT_ORDER_WIRE_VALUE_ERROR = (
    'stage5 endpoint order checker inputs must use plain built-in wire values'
)
_STAGE5_ENDPOINT_ORDER_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'full_binary64_conformance',
    'compiled_fenv_conformance',
    'out_of_range_overflow_enclosure',
    'stage5_extracted_kernel_implementation',
    'extracted_c_binary_conformance',
)
_STAGE5_ENDPOINT_ORDER_SPEC: Dict[str, Any] = {
    'theorem_name': 'stage5_extracted_endpoints_ordered',
    'external_hypotheses': (),
    'checked_facts': (
        'rational_wire_parsed',
        'positive_format_parameters',
        'endpoints_recomputed',
        'endpoints_ordered',
        'endpoint_order_witness_recomputed',
        'stage5_extracted_endpoint_order_holds',
    ),
    'excluded_claims': _STAGE5_ENDPOINT_ORDER_NON_CLAIMS,
    'conclusion': 'stage5_extracted_endpoints_ordered',
}


def stage5_extracted_endpoint_order_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the extracted endpoint-order slice."""
    return dict(_STAGE5_ENDPOINT_ORDER_SPEC)


def stage5_extracted_endpoint_order_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the exact integer-mirror endpoints and their order."""
    result: Dict[str, Any] = {
        'errors': (),
        'rational_wire_parsed': False,
        'positive_format_parameters': False,
        'endpoints_recomputed': False,
        'endpoints_ordered': False,
        'endpoint_order_witness_recomputed': False,
        'stage5_extracted_endpoint_order_holds': False,
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'stage5 extracted endpoint order inputs must be a dictionary',
        )
        return result

    fields = {}
    errors = []
    for name in (
        'unit_den',
        'steps',
        'numerator',
        'denominator',
        'down_scaled',
        'up_scaled',
    ):
        value = dict.get(inputs, name)
        if type(value) is not int:
            errors.append(f'{name} must be an exact built-in integer')
        else:
            fields[name] = value
    if errors:
        result['errors'] = tuple(errors)
        return result

    result['rational_wire_parsed'] = True
    positive = (
        fields['unit_den'] > 0
        and fields['steps'] > 0
        and fields['denominator'] > 0
    )
    result['positive_format_parameters'] = bool(positive)
    if not positive:
        result['errors'] = (
            'quantum denominator, steps and denominator must be positive',
        )
        return result

    scaled = Fraction(fields['numerator'], fields['denominator']) * fields[
        'unit_den'
    ]
    expected_down = int(_floor_fraction(scaled))
    expected_up = int(_ceil_fraction(scaled))
    steps = fields['steps']
    expected_down = max(-steps, min(steps, expected_down))
    expected_up = max(-steps, min(steps, expected_up))
    result['endpoints_recomputed'] = True
    result['endpoints_ordered'] = bool(
        fields['down_scaled'] == expected_down
        and fields['up_scaled'] == expected_up
        and expected_down <= expected_up
    )
    result['endpoint_order_witness_recomputed'] = bool(
        result['rational_wire_parsed']
        and result['positive_format_parameters']
        and result['endpoints_recomputed']
        and result['endpoints_ordered']
    )
    result['stage5_extracted_endpoint_order_holds'] = bool(
        result['endpoint_order_witness_recomputed']
    )
    return result


def check_stage5_extracted_endpoint_order_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Decide the extracted endpoint-order contract from exact integers."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _STAGE5_ENDPOINT_ORDER_WIRE_KEY_ERROR,
            _STAGE5_ENDPOINT_ORDER_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('stage5 endpoint order inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _STAGE5_ENDPOINT_ORDER_SPEC, errors
    )
    facts = stage5_extracted_endpoint_order_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _STAGE5_ENDPOINT_ORDER_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed endpoint-order fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for an endpoint-order certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['stage5_extracted_endpoint_order_holds']),
    )


# WP-5 slice 2: the exported Int64 entry points are ordered, and a native
# result is accepted only through a trusted harness attestation produced
# outside proof.inputs. The checker stays stdlib-only; the ctypes binding
# lives in stage5_reference.py and re-exports the attestation type from here.
@dataclass(frozen=True)
class Stage5NativeAttestation:
    """Trusted observation of one loaded Stage 5 native library call."""

    library_sha256: str
    exported_symbols: Tuple[str, ...]
    unit_den: int
    steps: int
    numerator: int
    denominator: int
    native_down_scaled: int
    native_up_scaled: int


@dataclass(frozen=True)
class _Stage5NativeBuildPin:
    compiler_version: str
    cc_flags: Tuple[str, ...]
    generated_c_sha256: str
    library_sha256: str
    exported_symbols: Tuple[str, ...]


STAGE5_NATIVE_BUILD_PIN = _Stage5NativeBuildPin(
    compiler_version=(
        'Ubuntu clang version 22.1.8 '
        '(++20260613092327+e80beda6e255-1~exp1~20260613092437.81)'
    ),
    cc_flags=(
        '-shared', '-fPIC', '-fno-fast-math', '-ffp-contract=off',
        '-fno-associative-math',
    ),
    generated_c_sha256=(
        '926f501e848ad9b81aaefd03c3df89cb2711e962f8639e62d8f14e88675393d6'
    ),
    library_sha256=(
        'c4b4a2dddb9abd8fec158cfae37ee0f53e0fc6027832fbff2024ef7595bb5ba0'
    ),
    exported_symbols=(
        'stage5a_round_down_scaled_i64',
        'stage5a_round_up_scaled_i64',
    ),
)

_STAGE5_EXPORTED_WIRE_KEY_ERROR = (
    'stage5 exported endpoint order wire keys must be plain strings'
)
_STAGE5_EXPORTED_WIRE_VALUE_ERROR = (
    'stage5 exported endpoint order checker inputs must use plain built-in '
    'wire values'
)
_STAGE5_EXPORTED_ATTESTATION_ERROR = (
    'stage5 native attestation fields must use plain built-in values'
)
_STAGE5_INT64_MIN = -(1 << 63)
_STAGE5_INT64_LIMIT = 1 << 63
_STAGE5_EXPORTED_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'transcendental_operations',
    'full_binary64_conformance',
    'compiled_fenv_conformance',
    'out_of_range_overflow_enclosure',
    'stage5_extracted_kernel_implementation',
    'extracted_c_binary_conformance',
)
_STAGE5_EXPORTED_FACTS: Tuple[str, ...] = (
    'native_attestation_matches_pin',
    'native_wire_parsed',
    'positive_format_parameters',
    'attestation_inputs_match_wire',
    'native_endpoints_match_mirror',
    'native_endpoints_ordered',
    'stage5_exported_endpoint_order_holds',
)
_STAGE5_EXPORTED_SPEC: Dict[str, Any] = {
    'theorem_name': 'stage5_exported_endpoints_ordered',
    'external_hypotheses': (),
    'checked_facts': _STAGE5_EXPORTED_FACTS,
    'excluded_claims': _STAGE5_EXPORTED_NON_CLAIMS,
    'conclusion': 'stage5_exported_endpoints_ordered',
}


def stage5_exported_endpoint_order_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the attested native-endpoint slice."""
    return dict(_STAGE5_EXPORTED_SPEC)


def _plain_stage5_native_attestation(
    attestation: Any, errors: List[str]
) -> Optional[Dict[str, Any]]:
    """Normalize a trusted attestation's fields to exact built-in values."""
    if type(attestation) is not Stage5NativeAttestation:
        errors.append(
            'stage5 native attestation must be an exact Stage5NativeAttestation'
        )
        return None
    raw = {
        'library_sha256': attestation.library_sha256,
        'exported_symbols': attestation.exported_symbols,
        'unit_den': attestation.unit_den,
        'steps': attestation.steps,
        'numerator': attestation.numerator,
        'denominator': attestation.denominator,
        'native_down_scaled': attestation.native_down_scaled,
        'native_up_scaled': attestation.native_up_scaled,
    }
    try:
        plain = _plain_exact_builtin_wire(
            raw,
            _STAGE5_EXPORTED_WIRE_KEY_ERROR,
            _STAGE5_EXPORTED_ATTESTATION_ERROR,
        )
    except ValueError as error:
        errors.append(str(error))
        return None
    if type(plain['library_sha256']) is not str:
        errors.append('attestation library_sha256 must be an exact string')
    if type(plain['exported_symbols']) is not tuple or any(
        type(name) is not str for name in plain['exported_symbols']
    ):
        errors.append('attestation exported_symbols must be exact strings')
    for field in (
        'unit_den', 'steps', 'numerator', 'denominator',
        'native_down_scaled', 'native_up_scaled',
    ):
        if type(plain[field]) is not int:
            errors.append('attestation ' + field + ' must be an exact integer')
    if errors:
        return None
    return plain


def stage5_exported_endpoint_order_facts(
    inputs: Any, attestation: Any = None
) -> Dict[str, Any]:
    """Recompute the attested native-endpoint contract from exact values."""
    result: Dict[str, Any] = {
        'errors': (),
        **{field: False for field in _STAGE5_EXPORTED_FACTS},
    }
    errors: List[str] = []
    plain_attestation = _plain_stage5_native_attestation(attestation, errors)
    if plain_attestation is None:
        if not errors:
            errors.append('stage5 native attestation is required')
        result['errors'] = tuple(errors)
        return result
    if (
        plain_attestation['library_sha256']
        != STAGE5_NATIVE_BUILD_PIN.library_sha256
    ):
        errors.append('attestation library digest does not match the pin')
    if (
        plain_attestation['exported_symbols']
        != STAGE5_NATIVE_BUILD_PIN.exported_symbols
    ):
        errors.append('attestation exported symbols do not match the pin')
    if errors:
        result['errors'] = tuple(errors)
        return result
    result['native_attestation_matches_pin'] = True

    if type(inputs) is not dict:
        result['errors'] = (
            'stage5 exported endpoint order inputs must be a dictionary',
        )
        return result
    fields: Dict[str, int] = {}
    for name in (
        'unit_den', 'steps', 'numerator', 'denominator',
        'down_scaled', 'up_scaled',
    ):
        value = dict.get(inputs, name)
        if type(value) is not int:
            errors.append(f'{name} must be an exact built-in integer')
        elif not _STAGE5_INT64_MIN <= value < _STAGE5_INT64_LIMIT:
            errors.append(f'{name} must fit in signed Int64')
        else:
            fields[name] = value
    if errors:
        result['errors'] = tuple(errors)
        return result
    result['native_wire_parsed'] = True

    positive = (
        fields['unit_den'] > 0
        and fields['steps'] > 0
        and fields['denominator'] > 0
    )
    result['positive_format_parameters'] = bool(positive)
    if not positive:
        result['errors'] = (
            'quantum denominator, steps and denominator must be positive',
        )
        return result

    matches = all(
        fields[name] == plain_attestation[name]
        for name in ('unit_den', 'steps', 'numerator', 'denominator')
    )
    result['attestation_inputs_match_wire'] = bool(matches)
    if not matches:
        result['errors'] = ('attestation inputs do not match the wire',)
        return result

    scaled = Fraction(fields['numerator'], fields['denominator']) * fields[
        'unit_den'
    ]
    steps = fields['steps']
    expected_down = max(-steps, min(steps, int(_floor_fraction(scaled))))
    expected_up = max(-steps, min(steps, int(_ceil_fraction(scaled))))
    endpoints_match = (
        plain_attestation['native_down_scaled'] == expected_down
        and plain_attestation['native_up_scaled'] == expected_up
        and fields['down_scaled'] == expected_down
        and fields['up_scaled'] == expected_up
    )
    result['native_endpoints_match_mirror'] = bool(endpoints_match)
    result['native_endpoints_ordered'] = bool(
        endpoints_match and expected_down <= expected_up
    )
    result['stage5_exported_endpoint_order_holds'] = all(
        result[field] is True for field in _STAGE5_EXPORTED_FACTS[:-1]
    )
    return result


def check_stage5_exported_endpoint_order_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
    native_attestation: Optional[Stage5NativeAttestation] = None,
) -> CertificateCheck:
    """Decide the attested native-endpoint contract from exact integers."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _STAGE5_EXPORTED_WIRE_KEY_ERROR,
            _STAGE5_EXPORTED_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False,
            ('stage5 exported endpoint order inputs must be a dictionary',),
            False,
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _STAGE5_EXPORTED_SPEC, errors
    )
    facts = stage5_exported_endpoint_order_facts(
        plain_inputs, native_attestation
    )
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _STAGE5_EXPORTED_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed native-endpoint fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for an attested endpoint certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['stage5_exported_endpoint_order_holds']),
    )


def directed_rounding_value(
    unit: Any,
    steps: Any,
    value: Any,
    direction: str,
) -> Optional[Fraction]:
    """Recompute one bounded directed rounding witness with exact rationals."""
    parsed_unit = _fraction(unit)
    parsed_steps = _outward_integer(steps)
    parsed_value = _fraction(value)
    if parsed_unit is None or parsed_unit <= 0:
        return None
    if parsed_steps is None or parsed_steps <= 0:
        return None
    if parsed_value is None:
        return None
    if direction not in ('down', 'up'):
        return None
    limit = parsed_steps * parsed_unit
    if parsed_value < -limit or limit < parsed_value:
        return None
    scaled = parsed_value / parsed_unit
    index = (
        _floor_fraction(scaled) if direction == 'down'
        else _ceil_fraction(scaled)
    )
    rounded = index * parsed_unit
    return max(-limit, min(limit, rounded))


def stage5_reference_proof_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the Stage 5 integer-mirror endpoints from exact rationals.

    The Stage 5 Lean module proves that these integer endpoints coincide with
    Stage 3 ``roundDown``/``roundUp`` for positive quantum, step count and
    denominator. This checker independently recomputes the same integer
    endpoints and refuses malformed or tampered certificates.
    """
    if not isinstance(inputs, dict):
        return {'errors': ['proof inputs must be a dictionary']}
    errors: List[str] = []
    unit_den = _outward_integer(inputs.get('unit_den'))
    steps = _outward_integer(inputs.get('steps'))
    numerator = _outward_integer(inputs.get('numerator'))
    denominator = _outward_integer(inputs.get('denominator'))
    down_scaled = _outward_integer(inputs.get('down_scaled'))
    up_scaled = _outward_integer(inputs.get('up_scaled'))
    if unit_den is None or unit_den <= 0:
        errors.append('quantum denominator must be a positive integer')
    if steps is None or steps <= 0:
        errors.append('steps must be a positive integer')
    if denominator is None or denominator <= 0:
        errors.append('denominator must be a positive integer')
    if numerator is None:
        errors.append('numerator must be an integer')
    if down_scaled is None or up_scaled is None:
        errors.append('both scaled endpoints must be integers')
    if errors:
        return {'errors': errors, 'is_valid': False}

    value = Fraction(numerator, denominator)
    scaled = value * unit_den
    expected_down = int(_floor_fraction(scaled))
    expected_up = int(_ceil_fraction(scaled))
    is_valid = (
        down_scaled == max(-steps, min(steps, expected_down))
        and up_scaled == max(-steps, min(steps, expected_up))
    )
    limit = Fraction(steps, unit_den)
    return {
        'errors': [],
        'is_valid': is_valid,
        'in_range': -limit <= value <= limit,
        'expected_down_scaled': max(-steps, min(steps, expected_down)),
        'expected_up_scaled': max(-steps, min(steps, expected_up)),
        'exact_scaled': scaled,
    }


def check_stage5_reference_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Decide a Stage 5 reference-kernel certificate through exact rationals."""
    envelope = check_certificate(
        certificate, KERNEL_STAGE5_REFERENCE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    proof = certificate.proof
    if not isinstance(proof, dict) or 'inputs' not in proof:
        return CertificateCheck(False, ('proof has no inputs',), False)
    facts = stage5_reference_proof_facts(proof['inputs'])
    errors = list(facts.get('errors', ()))
    if not facts.get('is_valid', False):
        errors.append('stage5 scaled endpoints do not match the exact mirror')
    return CertificateCheck(not errors, tuple(errors), not errors)


def outward_arithmetic_proof_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the bounded outward rounding witness for one exact value."""
    if not isinstance(inputs, dict):
        return {'errors': ['proof inputs must be a dictionary']}
    errors: List[str] = []
    unit = _fraction(inputs.get('unit'))
    steps = _outward_integer(inputs.get('steps'))
    value = _fraction(inputs.get('value'))
    lower = _fraction(inputs.get('lower'))
    upper = _fraction(inputs.get('upper'))
    if unit is None or unit <= 0:
        errors.append('unit must be a positive finite rational')
    if steps is None or steps <= 0:
        errors.append('steps must be a positive integer')
    if value is None:
        errors.append('exact value must be a finite rational')
    if lower is None:
        errors.append('lower endpoint must be a finite rational')
    if upper is None:
        errors.append('upper endpoint must be a finite rational')
    if errors:
        return {'errors': tuple(errors)}
    assert unit is not None and steps is not None and value is not None
    assert lower is not None and upper is not None

    limit = steps * unit
    if value < -limit or limit < value:
        errors.append('exact value is outside the declared finite range')
    recomputed_lower = directed_rounding_value(unit, steps, value, 'down')
    recomputed_upper = directed_rounding_value(unit, steps, value, 'up')
    if recomputed_lower is None or recomputed_upper is None:
        errors.append('bounded directed rounding is undefined for these inputs')
    if errors:
        return {'errors': tuple(errors)}
    assert recomputed_lower is not None and recomputed_upper is not None
    if lower > upper:
        errors.append('claimed lower endpoint exceeds the upper endpoint')
    is_enclosed = bool(lower <= value <= upper)
    if not is_enclosed:
        errors.append('claimed endpoints do not enclose the exact value')
    if lower != recomputed_lower:
        errors.append('lower endpoint is not the canonical downward rounding')
    if upper != recomputed_upper:
        errors.append('upper endpoint is not the canonical upward rounding')
    if errors:
        return {'errors': tuple(errors)}
    return {
        'errors': (),
        'unit': unit,
        'steps': steps,
        'limit': limit,
        'value': value,
        'lower': lower,
        'upper': upper,
        'recomputed_lower': recomputed_lower,
        'recomputed_upper': recomputed_upper,
        'is_enclosed': is_enclosed,
    }


def check_outward_arithmetic_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Check a bounded directed-rounding witness without float trust."""
    envelope = check_certificate(
        certificate, KERNEL_OUTWARD_ARITHMETIC_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    claim = getattr(certificate, 'claim', None)
    if (
        claim != KERNEL_OUTWARD_ARITHMETIC_CLAIM
        and 'claim does not match the expected claim' not in errors
    ):
        errors.append('unknown outward arithmetic claim')
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = getattr(certificate, 'proof', None)
    if not isinstance(proof, dict) or 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    facts = outward_arithmetic_proof_facts(proof['inputs'])
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    if _fraction(getattr(certificate, 'unit', None)) != facts['unit']:
        errors.append('unit does not match the proof inputs')
    if _outward_integer(getattr(certificate, 'steps', None)) != facts['steps']:
        errors.append('steps do not match the proof inputs')
    if _fraction(getattr(certificate, 'value', None)) != facts['value']:
        errors.append('exact value does not match the proof inputs')
    if _fraction(getattr(certificate, 'lower', None)) != facts['lower']:
        errors.append('lower endpoint does not match the proof inputs')
    if _fraction(getattr(certificate, 'upper', None)) != facts['upper']:
        errors.append('upper endpoint does not match the proof inputs')
    if _fraction(getattr(certificate, 'recomputed_lower', None)) != facts[
        'recomputed_lower'
    ]:
        errors.append('recomputed lower endpoint is stale')
    if _fraction(getattr(certificate, 'recomputed_upper', None)) != facts[
        'recomputed_upper'
    ]:
        errors.append('recomputed upper endpoint is stale')
    if bool(getattr(certificate, 'is_enclosed', None)) is not facts['is_enclosed']:
        errors.append('enclosure flag does not match the recomputed proof')

    return CertificateCheck(not errors, tuple(errors), bool(facts['is_enclosed']))


_ROUNDING_CONTEXT_MODES = frozenset(('downward', 'upward'))


def rounding_context_proof_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute an explicit rounding-context restoration witness."""
    if not isinstance(inputs, dict):
        return {'errors': ['proof inputs must be a dictionary']}
    errors: List[str] = []
    fields = ('outer_mode', 'requested_mode', 'active_mode', 'restored_mode')
    modes = {name: inputs.get(name) for name in fields}
    for name, value in modes.items():
        if not isinstance(value, str) or value not in _ROUNDING_CONTEXT_MODES:
            errors.append(name + ' must be downward or upward')
    if errors:
        return {'errors': tuple(errors)}
    is_requested = modes['active_mode'] == modes['requested_mode']
    is_restored = modes['restored_mode'] == modes['outer_mode']
    if not is_requested:
        errors.append('active mode is not the requested mode')
    if not is_restored:
        errors.append('restored mode is not the caller mode')
    if errors:
        return {'errors': tuple(errors)}
    return {
        'errors': (),
        'outer_mode': modes['outer_mode'],
        'requested_mode': modes['requested_mode'],
        'active_mode': modes['active_mode'],
        'restored_mode': modes['restored_mode'],
        'is_requested': is_requested,
        'is_restored': is_restored,
    }


def check_rounding_context_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Check explicit rounding-context restoration without trusting `fenv`."""
    envelope = check_certificate(
        certificate, KERNEL_ROUNDING_CONTEXT_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    claim = getattr(certificate, 'claim', None)
    if (
        claim != KERNEL_ROUNDING_CONTEXT_CLAIM
        and 'claim does not match the expected claim' not in errors
    ):
        errors.append('unknown rounding context claim')
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = getattr(certificate, 'proof', None)
    if not isinstance(proof, dict) or 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    facts = rounding_context_proof_facts(proof['inputs'])
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    for name in ('outer_mode', 'requested_mode', 'active_mode', 'restored_mode'):
        if getattr(certificate, name, None) != facts[name]:
            errors.append(name + ' does not match the proof inputs')
    if bool(getattr(certificate, 'is_restored', None)) is not facts['is_restored']:
        errors.append('restoration flag does not match the recomputed proof')

    return CertificateCheck(not errors, tuple(errors), bool(facts['is_restored']))


_KERNEL_BRIDGE_BUILD_FIELDS = (
    'protocol_version',
    'package_version',
    'python_version',
    'python_implementation',
    'platform',
    'cython_source_sha256',
    'extension_sha256',
)
_KERNEL_BRIDGE_CERTIFICATE_FIELDS = {
    'protocol_version': 'bridge_protocol_version',
    'package_version': 'package_version',
    'python_version': 'python_version',
    'python_implementation': 'python_implementation',
    'platform': 'platform',
    'cython_source_sha256': 'cython_source_sha256',
    'extension_sha256': 'extension_sha256',
}


def kernel_bridge_case_facts(case: Any) -> Dict[str, Any]:
    """Recompute one Cython-kernel conformance case from exact endpoints."""
    if not isinstance(case, dict):
        return {'errors': ['bridge case must be a dictionary']}
    errors: List[str] = []
    case_kind = case.get('case_kind')
    observed = _single_kernel_interval(case.get('observed_endpoints'))
    if observed is None:
        errors.append('observed endpoints have the wrong shape')

    if case_kind == 'binary':
        arithmetic_kind = case.get('arithmetic_kind')
        operation = case.get('operation')
        left = _single_kernel_interval(case.get('left_endpoints'))
        right = _single_kernel_interval(case.get('right_endpoints'))
        if arithmetic_kind not in _KERNEL_ARITHMETIC_KINDS:
            errors.append('unknown arithmetic kind')
        if operation not in _KERNEL_BINARY_OPERATIONS:
            errors.append('unknown binary operation')
        if left is None:
            errors.append('left endpoints have the wrong shape')
        if right is None:
            errors.append('right endpoints have the wrong shape')
        if errors:
            return {'errors': tuple(errors)}
        assert arithmetic_kind is not None and operation is not None
        assert left is not None and right is not None and observed is not None

        if arithmetic_kind == 'IR' and (left[0] > left[1] or right[0] > right[1]):
            errors.append('IR bridge operands must be proper')
        exact = _kernel_binary_result(arithmetic_kind, operation, left, right)
        if exact is None:
            errors.append('binary operation is undefined for the supplied operands')
            return {'errors': tuple(errors)}
        claimed_exact = _single_kernel_interval(case.get('exact_endpoints'))
        if claimed_exact != exact:
            errors.append('exact endpoints do not match the kernel specification')
        conforms = bool(observed[0] <= exact[0] and exact[1] <= observed[1])
        return {
            'errors': (),
            'case_kind': case_kind,
            'observed': observed,
            'exact': exact,
            'conforms': conforms,
        }

    if case_kind == 'elementary_function':
        function = case.get('function')
        order = _outward_integer(case.get('order'))
        dyadic_exponent = _outward_integer(case.get('dyadic_exponent'))
        if function not in _OUTWARD_FUNCTION_NAMES:
            errors.append('unknown elementary function')
        if order is None or order < 1:
            errors.append('series order must be a positive integer')
        if dyadic_exponent is None:
            errors.append('dyadic exponent must be an integer')
        if observed is None:
            return {'errors': tuple(errors)}
        facts = outward_function_proof_facts(
            {
                'function': function,
                'argument': case.get('argument'),
                'lower': case['observed_endpoints'][0],
                'upper': case['observed_endpoints'][1],
                'order': order,
                'dyadic_exponent': dyadic_exponent,
            }
        )
        errors.extend(str(item) for item in facts['errors'])
        if errors:
            return {'errors': tuple(errors)}
        exact = (facts['recomputed_lower'], facts['recomputed_upper'])
        claimed_exact = _single_kernel_interval(case.get('exact_endpoints'))
        if claimed_exact != exact:
            errors.append('exact endpoints do not match the kernel specification')
        return {
            'errors': (),
            'case_kind': case_kind,
            'observed': observed,
            'exact': exact,
            'conforms': bool(facts['is_enclosed']),
        }

    errors.append('unknown bridge case kind')
    return {'errors': tuple(errors)}


def check_kernel_bridge_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Check that observed Cython results conform to the exact specification."""
    claim = getattr(certificate, 'claim', None)
    if claim != KERNEL_BRIDGE_CLAIM:
        envelope = check_certificate(certificate, claim, expected_inputs_hash)
        errors = list(envelope.errors)
        if 'claim does not match the expected claim' not in errors:
            errors.append('unknown kernel bridge claim')
        return CertificateCheck(False, tuple(errors), False)
    envelope = check_certificate(certificate, claim, expected_inputs_hash)
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    proof = certificate.proof
    if not isinstance(proof, dict) or 'inputs' not in proof:
        errors.append('proof has no inputs')
        return CertificateCheck(False, tuple(errors), False)
    inputs = proof['inputs']
    if not isinstance(inputs, dict):
        errors.append('proof inputs must be a dictionary')
        return CertificateCheck(False, tuple(errors), False)
    build = inputs.get('build')
    cases = inputs.get('cases')
    if not isinstance(build, dict):
        errors.append('bridge build metadata must be a dictionary')
        return CertificateCheck(False, tuple(errors), False)
    if not isinstance(cases, list) or not cases:
        errors.append('bridge cases must be a nonempty list')
        return CertificateCheck(False, tuple(errors), False)

    for field in _KERNEL_BRIDGE_BUILD_FIELDS:
        value = build.get(field)
        if not isinstance(value, str) or not value:
            errors.append(f'{field} is missing from the build metadata')
        elif getattr(
            certificate, _KERNEL_BRIDGE_CERTIFICATE_FIELDS[field], None
        ) != value:
            errors.append(f'{field} does not match the proof inputs')
    if build.get('protocol_version') != KERNEL_BRIDGE_PROTOCOL_VERSION:
        errors.append('kernel bridge protocol version is incompatible')

    if getattr(certificate, 'build_fingerprint', None) != canonical_digest(build):
        errors.append('build fingerprint does not match the proof inputs')
    if getattr(certificate, 'cases_digest', None) != canonical_digest(cases):
        errors.append('cases digest does not match the proof inputs')
    if getattr(certificate, 'case_count', None) != len(cases):
        errors.append('case count does not match the proof inputs')

    conforming_count = 0
    for index, case in enumerate(cases):
        facts = kernel_bridge_case_facts(case)
        errors.extend(f'{index}: {item}' for item in facts['errors'])
        if facts['errors']:
            continue
        if facts['conforms']:
            conforming_count += 1
    if getattr(certificate, 'conforming_case_count', None) != conforming_count:
        errors.append('conforming case count does not match the recomputation')
    all_cases_conform = conforming_count == len(cases)
    if bool(getattr(certificate, 'all_cases_conform', None)) is not all_cases_conform:
        errors.append('bridge conformance flag does not match the recomputation')

    return CertificateCheck(not errors, tuple(errors), bool(all_cases_conform))


# WP-5 step 3: the broad Cython regression-bridge hypothesis is replaced by a
# checker that verifies the live trusted-base registry and boundary. The finite
# Lean theorem classifies tags; this checker binds those tags to the real
# registered claim IDs and refuses any conformance promotion.
_STAGE5_BRIDGE_WIRE_KEY_ERROR = (
    'stage5 bridge role wire keys must be plain strings'
)
_STAGE5_BRIDGE_WIRE_VALUE_ERROR = (
    'stage5 bridge role checker inputs must use plain built-in wire values'
)
_STAGE5_BRIDGE_SUBJECT_CLAIMS: Tuple[str, ...] = (
    KERNEL_BRIDGE_CLAIM,
    KERNEL_STAGE5_REFERENCE_CLAIM,
)
_STAGE5_BRIDGE_ROLES: Tuple[str, ...] = (
    'regression_bridge',
    'reference_oracle',
)
_STAGE5_BRIDGE_ROLE_BY_CLAIM: Dict[str, str] = {
    KERNEL_BRIDGE_CLAIM: 'regression_bridge',
    KERNEL_STAGE5_REFERENCE_CLAIM: 'reference_oracle',
    KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM: 'extracted_mirror',
    KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM: 'exported_witness',
}
_STAGE5_BRIDGE_CHECKER_BY_CLAIM: Dict[str, Any] = {
    KERNEL_BRIDGE_CLAIM: check_kernel_bridge_proof,
    KERNEL_STAGE5_REFERENCE_CLAIM: check_stage5_reference_proof,
}
_STAGE5_BRIDGE_COMPILED_EXCLUSIONS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'full_binary64_conformance',
    'compiled_fenv_conformance',
    'stage5_extracted_kernel_implementation',
    'extracted_c_binary_conformance',
)
_STAGE5_BRIDGE_ROLE_FACTS: Tuple[str, ...] = (
    'subject_claims_parsed',
    'declared_roles_parsed',
    'registered_checkers_match_roles',
    'compiled_conformance_excluded',
    'declared_roles_match_recomputation',
    'stage5_bridge_role_holds',
)
_STAGE5_BRIDGE_ROLE_SPEC: Dict[str, Any] = {
    'theorem_name': (
        'stage5_bridge_claims_are_not_kernel_conformance_proofs'
    ),
    'external_hypotheses': (),
    'checked_facts': _STAGE5_BRIDGE_ROLE_FACTS,
    'excluded_claims': _STAGE5_EXPORTED_NON_CLAIMS,
    'conclusion': (
        'stage5_bridge_claims_are_not_kernel_conformance_proofs'
    ),
}


def stage5_bridge_role_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the bounded bridge-role slice."""
    return dict(_STAGE5_BRIDGE_ROLE_SPEC)


def stage5_bridge_role_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the bridge-role contract from the live trusted base."""
    result: Dict[str, Any] = {
        'errors': (),
        **{field: False for field in _STAGE5_BRIDGE_ROLE_FACTS},
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'stage5 bridge role inputs must be a dictionary',
        )
        return result
    errors: List[str] = []
    subject = dict.get(inputs, 'subject_claims')
    declared = dict.get(inputs, 'declared_roles')
    if (
        type(subject) is not list
        or len(subject) != 2
        or any(type(claim) is not str for claim in subject)
    ):
        errors.append('subject_claims must be a plain list of two strings')
    elif tuple(subject) != _STAGE5_BRIDGE_SUBJECT_CLAIMS:
        errors.append(
            'subject_claims must name the exact registered bridge and '
            'reference claims'
        )
    else:
        result['subject_claims_parsed'] = True
    if (
        type(declared) is not list
        or len(declared) != 2
        or any(type(role) is not str for role in declared)
    ):
        errors.append('declared_roles must be a plain list of two strings')
    elif tuple(declared) != _STAGE5_BRIDGE_ROLES:
        errors.append(
            'declared_roles must name the exact regression bridge and '
            'reference oracle roles'
        )
    else:
        result['declared_roles_parsed'] = True
    if errors:
        result['errors'] = tuple(errors)
        return result

    checkers_ok = all(
        _TRUSTED_BASE_CHECKERS.get(claim) is expected
        for claim, expected in _STAGE5_BRIDGE_CHECKER_BY_CLAIM.items()
    )
    result['registered_checkers_match_roles'] = bool(checkers_ok)
    if not checkers_ok:
        errors.append('registered checkers do not match the declared roles')

    boundary_exclusions = tuple(
        trusted_base_boundary_facts()['excluded_claims']
    )
    exclusions_ok = all(
        token in boundary_exclusions
        for token in _STAGE5_BRIDGE_COMPILED_EXCLUSIONS
    )
    result['compiled_conformance_excluded'] = bool(exclusions_ok)
    if not exclusions_ok:
        errors.append('a compiled-conformance token is no longer excluded')

    recomputed = tuple(
        _STAGE5_BRIDGE_ROLE_BY_CLAIM[claim] for claim in subject
    )
    roles_ok = (
        tuple(declared) == recomputed
        and 'kernel_conformance_proof' not in recomputed
    )
    result['declared_roles_match_recomputation'] = bool(roles_ok)
    if not roles_ok:
        errors.append('declared roles do not match the recomputed roles')
    result['stage5_bridge_role_holds'] = all(
        result[field] is True for field in _STAGE5_BRIDGE_ROLE_FACTS[:-1]
    )
    result['errors'] = tuple(errors)
    return result


def check_stage5_bridge_role_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Decide the bounded bridge-role contract through the live trusted base."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _STAGE5_BRIDGE_WIRE_KEY_ERROR,
            _STAGE5_BRIDGE_WIRE_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False, ('stage5 bridge role inputs must be a dictionary',), False
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, KERNEL_STAGE5_BRIDGE_ROLE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _STAGE5_BRIDGE_ROLE_SPEC, errors
    )
    facts = stage5_bridge_role_facts(plain_inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _STAGE5_BRIDGE_ROLE_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed bridge-role fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(f'{field} must be true for a bridge-role certificate')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['stage5_bridge_role_holds']),
    )


# WP-5 step 4: the broad proof-input serialization hypothesis is replaced by a
# scoped boundary declaration and a checker over the live Stage 5 exact-wire
# registry. The Lean theorem is only an illustrative finite analogue; it is
# deliberately not connected to `canonical_digest` by a proved encoding.
_STAGE5_WIRE_SERIALIZATION_KEY_ERROR = (
    'stage5 wire serialization wire keys must be plain strings'
)
_STAGE5_WIRE_SERIALIZATION_VALUE_ERROR = (
    'stage5 wire serialization inputs must use plain built-in wire values'
)
_STAGE5_WIRE_SUBJECT_CLAIMS: Tuple[str, ...] = (
    KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
    KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
    KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
)
_STAGE5_WIRE_DECLARED_CHECKERS: Tuple[str, ...] = (
    'check_stage5_extracted_endpoint_order_proof',
    'check_stage5_exported_endpoint_order_proof',
    'check_stage5_bridge_role_proof',
)
_STAGE5_WIRE_SERIALIZATION_TAGS: Tuple[str, ...] = (
    'exact_builtin_wire',
    'canonical_json_digest',
    'recomputed_facts',
)
_STAGE5_WIRE_NARROWED_HYPOTHESIS = (
    'legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path'
)
_STAGE5_WIRE_BROAD_HYPOTHESIS = (
    'proof_inputs_faithfully_serialize_the_mathematical_objects'
)
_STAGE5_WIRE_FACTS: Tuple[str, ...] = (
    'subject_claims_parsed',
    'declared_checkers_parsed',
    'registered_checkers_match_claims',
    'boundary_scope_narrowed',
    'exact_wire_normalized',
    'canonical_digest_recomputed',
    'stage5_serialization_scope_holds',
)
_STAGE5_WIRE_SPEC: Dict[str, Any] = {
    'theorem_name': 'canonical_record_serialization_preserves_multiset',
    'external_hypotheses': (),
    'checked_facts': _STAGE5_WIRE_FACTS,
    'excluded_claims': _STAGE5_EXPORTED_NON_CLAIMS,
    'conclusion': 'canonical_record_serialization_preserves_multiset',
}


def stage5_wire_serialization_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the bounded wire-serialization slice."""
    return dict(_STAGE5_WIRE_SPEC)


def stage5_wire_serialization_facts(
    inputs: Any,
    expected_inputs_hash: Optional[str] = None,
) -> Dict[str, Any]:
    """Recompute the Stage 5 wire boundary facts from the live trusted base."""
    result: Dict[str, Any] = {
        'errors': (),
        **{field: False for field in _STAGE5_WIRE_FACTS},
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'stage5 wire serialization inputs must be a dictionary',
        )
        return result
    try:
        plain = _plain_exact_builtin_wire(
            inputs,
            _STAGE5_WIRE_SERIALIZATION_KEY_ERROR,
            _STAGE5_WIRE_SERIALIZATION_VALUE_ERROR,
        )
    except ValueError as error:
        result['errors'] = (str(error),)
        return result
    if type(plain) is not dict:
        result['errors'] = (
            'stage5 wire serialization inputs must be a dictionary',
        )
        return result
    errors: List[str] = []

    def _string_triple(value: Any) -> bool:
        return (
            type(value) is list
            and len(value) == 3
            and all(type(item) is str for item in value)
        )

    subject = dict.get(plain, 'subject_claims')
    declared = dict.get(plain, 'declared_checkers')
    serialization = dict.get(plain, 'declared_serialization')
    if not _string_triple(subject):
        errors.append('subject_claims must be a plain list of three strings')
    elif tuple(subject) != _STAGE5_WIRE_SUBJECT_CLAIMS:
        errors.append('subject_claims must name the three exact Stage 5 claims')
    else:
        result['subject_claims_parsed'] = True
    if not _string_triple(declared):
        errors.append('declared_checkers must be a plain list of three strings')
    elif tuple(declared) != _STAGE5_WIRE_DECLARED_CHECKERS:
        errors.append('declared_checkers must name the exact registered checkers')
    else:
        result['declared_checkers_parsed'] = True
    serialization_ok = _string_triple(serialization) and tuple(
        serialization
    ) == _STAGE5_WIRE_SERIALIZATION_TAGS
    if not serialization_ok:
        errors.append(
            'declared_serialization must name the exact wire contract tags'
        )

    expected_callables = (
        check_stage5_extracted_endpoint_order_proof,
        check_stage5_exported_endpoint_order_proof,
        check_stage5_bridge_role_proof,
    )
    registered_ok = all(
        _TRUSTED_BASE_CHECKERS.get(claim) is expected
        for claim, expected in zip(
            _STAGE5_WIRE_SUBJECT_CLAIMS, expected_callables
        )
    )
    result['registered_checkers_match_claims'] = bool(registered_ok)
    if not registered_ok:
        errors.append('registered checkers do not match the subject claims')

    hypotheses = tuple(
        trusted_base_boundary_facts()['external_hypotheses']
    )
    boundary_ok = (
        _STAGE5_WIRE_NARROWED_HYPOTHESIS in hypotheses
        and _STAGE5_WIRE_BROAD_HYPOTHESIS not in hypotheses
    )
    result['boundary_scope_narrowed'] = bool(boundary_ok)
    if not boundary_ok:
        errors.append('the Stage 5 wire boundary scope is no longer declared')

    result['exact_wire_normalized'] = bool(serialization_ok)
    if type(expected_inputs_hash) is not str:
        errors.append('expected inputs hash must be a plain built-in string')
    elif expected_inputs_hash != canonical_digest(plain):
        errors.append('inputs hash does not match the canonical wire digest')
    else:
        result['canonical_digest_recomputed'] = True

    result['stage5_serialization_scope_holds'] = all(
        result[field] is True for field in _STAGE5_WIRE_FACTS[:-1]
    )
    result['errors'] = tuple(errors)
    return result


def check_stage5_wire_serialization_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Decide the Stage 5 wire boundary contract through the live trusted base."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _STAGE5_WIRE_SERIALIZATION_KEY_ERROR,
            _STAGE5_WIRE_SERIALIZATION_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False, ('stage5 wire serialization inputs must be a dictionary',), False
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _STAGE5_WIRE_SPEC, errors
    )
    facts = stage5_wire_serialization_facts(plain_inputs, clean.inputs_hash)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _STAGE5_WIRE_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed wire-serialization fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(f'{field} must be true for a wire-serialization certificate')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['stage5_serialization_scope_holds']),
    )


# WP-6: the broad transcendental hypothesis is replaced by an explicit scope
# declaration and a bounded role check over the four accepted WP-4 claims. The
# finite Lean theorem is only a finite role classification; the soundness of
# each enclosure lives in the independent WP-4 theorems already accepted.
_RATIONAL_WITNESS_KEY_ERROR = (
    'rational witness role wire keys must be plain strings'
)
_RATIONAL_WITNESS_VALUE_ERROR = (
    'rational witness role inputs must use plain built-in wire values'
)
_RATIONAL_WITNESS_SUBJECT_CLAIMS: Tuple[str, ...] = (
    EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
    LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM,
    COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
    SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM,
)
_RATIONAL_WITNESS_DECLARED_CHECKERS: Tuple[str, ...] = (
    'check_exp_rational_witness_enclosure_proof',
    'check_log_artanh_tail_witness_enclosure_proof',
    'check_cos_rational_witness_enclosure_proof',
    'check_sin_rational_witness_enclosure_proof',
)
_RATIONAL_WITNESS_ROLES: Tuple[str, ...] = (
    'exp_mathlib_bound',
    'log_artanh_tail',
    'cos_alternating_tail',
    'sin_alternating_tail',
)
_RATIONAL_WITNESS_FORBIDDEN_ROLE = 'unproved_transcendental_enclosure'
_RATIONAL_WITNESS_NARROWED_HYPOTHESIS = (
    'other_transcendental_paths_are_outside_machine_checked_kernel_scope'
)
_RATIONAL_WITNESS_BROAD_HYPOTHESIS = (
    'rational_enclosures_for_exp_log_sin_and_cos_are_sound'
)
_RATIONAL_WITNESS_BOUNDARY_EXCLUSIONS: Tuple[str, ...] = (
    'machine_checked_transcendental_theorems',
    'verified_compiled_kernel',
    'solver_decides_its_own_acceptance',
    'full_binary64_conformance',
    'compiled_fenv_conformance',
    'machine_checked_series_remainders',
    'verified_libm_conformance',
    'global_argument_reduction',
    'stage5_extracted_kernel_implementation',
    'extracted_c_binary_conformance',
)
_RATIONAL_WITNESS_FACTS: Tuple[str, ...] = (
    'subject_claims_parsed',
    'declared_checkers_parsed',
    'registered_checkers_match_claims',
    'declared_roles_match_recomputation',
    'boundary_scope_narrowed',
    'transcendental_exclusions_preserved',
    'exact_wire_normalized',
    'canonical_digest_recomputed',
    'rational_witness_role_holds',
)
_RATIONAL_WITNESS_SPEC: Dict[str, Any] = {
    'theorem_name': (
        'wp4_rational_witness_claims_are_not_'
        'unproved_transcendental_enclosures'
    ),
    'external_hypotheses': (),
    'checked_facts': _RATIONAL_WITNESS_FACTS,
    'excluded_claims': _STAGE5_EXPORTED_NON_CLAIMS,
    'conclusion': (
        'wp4_rational_witness_claims_are_not_'
        'unproved_transcendental_enclosures'
    ),
}


def rational_witness_role_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the WP-6 rational-witness role slice."""
    return dict(_RATIONAL_WITNESS_SPEC)


def rational_witness_role_facts(
    inputs: Any,
    expected_inputs_hash: Optional[str] = None,
) -> Dict[str, Any]:
    """Recompute the WP-6 role facts from the live trusted base."""
    result: Dict[str, Any] = {
        'errors': (),
        **{field: False for field in _RATIONAL_WITNESS_FACTS},
    }
    if type(inputs) is not dict:
        result['errors'] = (
            'rational witness role inputs must be a dictionary',
        )
        return result
    try:
        plain = _plain_exact_builtin_wire(
            inputs,
            _RATIONAL_WITNESS_KEY_ERROR,
            _RATIONAL_WITNESS_VALUE_ERROR,
        )
    except ValueError as error:
        result['errors'] = (str(error),)
        return result
    if type(plain) is not dict:
        result['errors'] = (
            'rational witness role inputs must be a dictionary',
        )
        return result
    result['exact_wire_normalized'] = bool(plain == inputs)
    errors: List[str] = []

    def _string_quad(value: Any) -> bool:
        return (
            type(value) is list
            and len(value) == 4
            and all(type(item) is str for item in value)
        )

    subject = dict.get(plain, 'subject_claims')
    declared = dict.get(plain, 'declared_checkers')
    roles = dict.get(plain, 'declared_roles')
    subject_ok = _string_quad(subject)
    if not subject_ok:
        errors.append('subject_claims must be a plain list of four strings')
    elif tuple(subject) != _RATIONAL_WITNESS_SUBJECT_CLAIMS:
        errors.append('subject_claims must name the four exact WP-4 claims')
    else:
        result['subject_claims_parsed'] = True
    if not _string_quad(declared):
        errors.append('declared_checkers must be a plain list of four strings')
    elif tuple(declared) != _RATIONAL_WITNESS_DECLARED_CHECKERS:
        errors.append('declared_checkers must name the exact registered checkers')
    else:
        result['declared_checkers_parsed'] = True
    roles_ok = (
        subject_ok
        and tuple(subject) == _RATIONAL_WITNESS_SUBJECT_CLAIMS
        and _string_quad(roles)
        and tuple(roles) == _RATIONAL_WITNESS_ROLES
        and _RATIONAL_WITNESS_FORBIDDEN_ROLE not in roles
    )
    result['declared_roles_match_recomputation'] = bool(roles_ok)
    if not roles_ok:
        errors.append('declared roles do not match the finite WP-4 recomputation')

    expected_callables = (
        check_exp_rational_witness_enclosure_proof,
        check_log_artanh_tail_witness_enclosure_proof,
        check_cos_rational_witness_enclosure_proof,
        check_sin_rational_witness_enclosure_proof,
    )
    registered_ok = all(
        _TRUSTED_BASE_CHECKERS.get(claim) is expected
        for claim, expected in zip(
            _RATIONAL_WITNESS_SUBJECT_CLAIMS, expected_callables
        )
    )
    result['registered_checkers_match_claims'] = bool(registered_ok)
    if not registered_ok:
        errors.append('registered checkers do not match the subject claims')

    boundary = trusted_base_boundary_facts()
    hypotheses = tuple(boundary['external_hypotheses'])
    boundary_ok = (
        _RATIONAL_WITNESS_NARROWED_HYPOTHESIS in hypotheses
        and _RATIONAL_WITNESS_BROAD_HYPOTHESIS not in hypotheses
    )
    result['boundary_scope_narrowed'] = bool(boundary_ok)
    if not boundary_ok:
        errors.append('the WP-6 transcendental boundary scope is not declared')
    exclusions = tuple(boundary['excluded_claims'])
    exclusions_ok = all(
        token in exclusions for token in _RATIONAL_WITNESS_BOUNDARY_EXCLUSIONS
    )
    result['transcendental_exclusions_preserved'] = bool(exclusions_ok)
    if not exclusions_ok:
        errors.append('a preserved transcendental non-claim is no longer excluded')

    if type(expected_inputs_hash) is not str:
        errors.append('expected inputs hash must be a plain built-in string')
    elif expected_inputs_hash != canonical_digest(plain):
        errors.append('inputs hash does not match the canonical wire digest')
    else:
        result['canonical_digest_recomputed'] = True

    result['rational_witness_role_holds'] = all(
        result[field] is True for field in _RATIONAL_WITNESS_FACTS[:-1]
    )
    result['errors'] = tuple(errors)
    return result


def check_rational_witness_role_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Decide the WP-6 rational-witness role contract through the trusted base."""
    if type(certificate) is not Certificate:
        return CertificateCheck(
            False, ('certificate must be a built-in Certificate instance',), False
        )
    clean, expected, errors = _plain_exact_builtin_envelope(
        certificate, expected_inputs_hash
    )
    if errors:
        return CertificateCheck(False, errors, False)
    assert clean is not None
    try:
        raw_inputs = dict.__getitem__(clean.proof, 'inputs')
    except KeyError:
        return CertificateCheck(False, ('proof has no inputs',), False)
    try:
        plain_inputs = _plain_exact_builtin_wire(
            raw_inputs,
            _RATIONAL_WITNESS_KEY_ERROR,
            _RATIONAL_WITNESS_VALUE_ERROR,
        )
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if type(plain_inputs) is not dict:
        return CertificateCheck(
            False, ('rational witness role inputs must be a dictionary',), False
        )
    clean = Certificate(
        claim=clean.claim,
        proof={'inputs': plain_inputs},
        checker_version=clean.checker_version,
        inputs_hash=clean.inputs_hash,
    )
    envelope = check_certificate(
        clean, KERNEL_RATIONAL_WITNESS_ROLE_CLAIM, expected
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    errors = []
    _check_declared_core_contract_fields(
        plain_inputs, _RATIONAL_WITNESS_SPEC, errors
    )
    facts = rational_witness_role_facts(plain_inputs, clean.inputs_hash)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in _RATIONAL_WITNESS_SPEC['checked_facts']:
        if plain_inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed rational-witness fact'
            )
        if plain_inputs.get(field) is not True:
            errors.append(f'{field} must be true for a rational-witness certificate')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['rational_witness_role_holds']),
    )


_EXPRESSION_BINARY_OPERATIONS = frozenset(
    ('addition', 'subtraction', 'multiplication', 'division', 'power')
)
_EXPRESSION_UNARY_OPERATIONS = frozenset(('negation',))


def _proper_interval_negate(value: Tuple[Fraction, Fraction]) -> Tuple[Fraction, Fraction]:
    return -value[1], -value[0]


def _proper_interval_mul(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return min(products), max(products)


def _proper_interval_div(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Optional[Tuple[Fraction, Fraction]]:
    if right[0] <= 0 <= right[1]:
        return None
    inverse = (Fraction(1) / right[1], Fraction(1) / right[0])
    return _proper_interval_mul(left, inverse)


def _proper_interval_power(
    base: Tuple[Fraction, Fraction],
    exponent: int,
) -> Optional[Tuple[Fraction, Fraction]]:
    if exponent == 0:
        return (Fraction(1), Fraction(1))
    if exponent < 0:
        reciprocal = _proper_interval_div((Fraction(1), Fraction(1)), base)
        if reciprocal is None:
            return None
        return _proper_interval_power(reciprocal, -exponent)
    result = (Fraction(1), Fraction(1))
    for _ in range(exponent):
        result = _proper_interval_mul(result, base)
    return result


def _evaluate_rational_expression_dag(
    node: Any,
    box: Sequence[Tuple[Fraction, Fraction]],
) -> Optional[Tuple[Fraction, Fraction]]:
    """Evaluate a serialized rational expression DAG by exact interval arithmetic."""
    if not isinstance(node, dict):
        return None
    kind = node.get('kind')
    if kind == 'constant':
        return _rational_kaucher_pair(node.get('endpoints'))
    if kind == 'variable':
        index = node.get('index')
        if isinstance(index, bool) or not isinstance(index, int):
            return None
        if index < 0 or index >= len(box):
            return None
        return box[index]
    if kind == 'binary':
        operation = node.get('operation')
        if operation not in _EXPRESSION_BINARY_OPERATIONS:
            return None
        left = _evaluate_rational_expression_dag(node.get('left'), box)
        right = _evaluate_rational_expression_dag(node.get('right'), box)
        if left is None or right is None:
            return None
        if left[0] > left[1] or right[0] > right[1]:
            return None
        if operation == 'addition':
            return _kaucher_add(left, right)
        if operation == 'subtraction':
            return _kaucher_add(left, _proper_interval_negate(right))
        if operation == 'multiplication':
            return _proper_interval_mul(left, right)
        if operation == 'division':
            return _proper_interval_div(left, right)
        exponent = right[0]
        if right[1] != exponent or exponent.denominator != 1:
            return None
        return _proper_interval_power(left, int(exponent))
    if kind == 'unary':
        operation = node.get('operation')
        if operation not in _EXPRESSION_UNARY_OPERATIONS:
            return None
        operand = _evaluate_rational_expression_dag(node.get('operand'), box)
        if operand is None or operand[0] > operand[1]:
            return None
        if operation == 'negation':
            return _proper_interval_negate(operand)
    return None


def check_expression_inclusion_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute an expression DAG on nested boxes from exact rational inputs."""
    envelope = check_certificate(
        certificate, EXPRESSION_INCLUSION_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    inputs = certificate.proof['inputs']
    dag = inputs.get('dag')
    inner_box = _rational_bounds(inputs.get('inner_box'))
    outer_box = _rational_bounds(inputs.get('outer_box'))
    if not isinstance(dag, dict):
        errors.append('expression DAG must be a dictionary')
    if inner_box is None:
        errors.append('inner box has the wrong shape')
    if outer_box is None:
        errors.append('outer box has the wrong shape')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert inner_box is not None and outer_box is not None
    if len(inner_box) != len(outer_box) or not inner_box:
        errors.append('inner and outer boxes must have the same positive dimension')
        return CertificateCheck(False, tuple(errors), False)
    for index, (inner, outer) in enumerate(zip(inner_box, outer_box)):
        if inner[0] > inner[1] or outer[0] > outer[1]:
            errors.append(f'box coordinate {index} is not a proper interval')
        elif not (outer[0] <= inner[0] and inner[1] <= outer[1]):
            errors.append(f'inner box is not included in outer box at coordinate {index}')
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    inner_value = _evaluate_rational_expression_dag(dag, inner_box)
    outer_value = _evaluate_rational_expression_dag(dag, outer_box)
    if inner_value is None:
        errors.append('expression DAG cannot be evaluated on the inner box')
    if outer_value is None:
        errors.append('expression DAG cannot be evaluated on the outer box')
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    assert inner_value is not None and outer_value is not None

    if _rational_kaucher_pair(
        getattr(certificate, 'inner_value', None)
    ) != inner_value:
        errors.append('inner value does not match the recomputed DAG evaluation')
    if _rational_kaucher_pair(
        getattr(certificate, 'outer_value', None)
    ) != outer_value:
        errors.append('outer value does not match the recomputed DAG evaluation')

    inclusion_preserved = bool(
        outer_value[0] <= inner_value[0] and inner_value[1] <= outer_value[1]
    )
    if bool(getattr(certificate, 'inclusion_preserved', None)) is not inclusion_preserved:
        errors.append('inclusion flag does not match the recomputed enclosure relation')

    return CertificateCheck(not errors, tuple(errors), inclusion_preserved)


_EXPRESSION_FORM_SPECS = {
    EXPRESSION_CENTERED_FORM_CLAIM: {
        'form': 'centered',
        'external_hypotheses': (
            'serialized_dag_represents_the_supplied_expression',
            'centered_form_mean_value_identity_for_the_supplied_expression',
        ),
        'checked_facts': (
            'center_belongs_to_the_box',
            'dag_value_at_center_recomputed',
            'jacobian_partials_recomputed',
            'form_value_recomputed',
            'observed_form_encloses_exact_value',
        ),
        'excluded_claims': (
            'machine_checked_mean_value_theorem',
            'transcendental_expression_support',
            'compiled_kernel_verification',
            'global_range_optimality',
        ),
        'conclusion': 'centered_form_value_recomputed_from_the_dag',
    },
    EXPRESSION_WIDENED_CENTERED_FORM_CLAIM: {
        # ``slope`` is the internal coefficient mode; this is not the book
        # slope form of definition 3.3.4.
        'form': 'slope',
        'external_hypotheses': (
            'serialized_dag_represents_the_supplied_expression',
            'centered_form_mean_value_identity_for_the_supplied_expression',
            'vertex_divided_difference_hull_encloses_coordinate_slopes',
        ),
        'checked_facts': (
            'center_belongs_to_the_box',
            'dag_value_at_center_recomputed',
            'vertex_divided_differences_recomputed',
            'form_value_recomputed',
            'observed_form_encloses_exact_value',
        ),
        'excluded_claims': (
            'book_slope_form_definition_3_3_4',
            'exact_slope_enclosure',
            'machine_checked_mean_value_theorem',
            'transcendental_expression_support',
            'compiled_kernel_verification',
            'global_range_optimality',
        ),
        'conclusion': 'widened_centered_form_value_recomputed_from_the_dag',
    },
    EXPRESSION_BICENTRIC_FORM_CLAIM: {
        'form': 'bicentric',
        'external_hypotheses': (
            'serialized_dag_represents_the_supplied_expression',
            'supplied_centers_are_the_baumann_centers',
            'bicentric_form_mean_value_identity_for_the_supplied_expression',
        ),
        'checked_facts': (
            'both_centers_belong_to_the_box',
            'dag_values_at_both_centers_recomputed',
            'form_values_at_both_centers_recomputed',
            'bicentric_intersection_recomputed',
            'observed_form_encloses_exact_value',
        ),
        'excluded_claims': (
            'machine_checked_baumann_theorem',
            'transcendental_expression_support',
            'compiled_kernel_verification',
            'global_range_optimality',
        ),
        'conclusion': 'bicentric_form_value_recomputed_from_the_dag',
    },
}


def expression_form_spec_facts(claim: str) -> Optional[Dict[str, Any]]:
    """Return the public specification of an expression form claim."""
    specification = _EXPRESSION_FORM_SPECS.get(claim)
    if specification is None:
        return None
    return dict(specification)


# Non-claims shared by the post-Stage 6 rational algebraic cores. Keeping one
# canonical token set here and in ``theorem_registry.json`` prevents the public
# spec, the generated documentation and the formal manifest from drifting apart.
_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS: Tuple[str, ...] = (
    'verified_compiled_kernel',
    'IEEE_754_rounding',
    'Cython_extension_conformance',
    'verified_libm_conformance',
    'compiled_fenv_conformance',
    'compiled_binary64_conformance',
    'transcendental_operations',
    'division_support',
    'integer_power_support',
    'machine_checked_mean_value_theorem',
    'compiled_kernel_verification',
)


_EXPRESSION_POLYNOMIAL_CORE_SPEC: Dict[str, Any] = {
    'theorem_name': 'rational_polynomial_dag_inclusion_core',
    'external_hypotheses': (),
    'checked_facts': (
        'inner_box_proper',
        'outer_box_proper',
        'inner_box_included_in_outer_box',
        'constant_intervals_proper',
        'dag_uses_only_polynomial_operations',
        'inner_value_recomputed',
        'outer_value_recomputed',
        'value_inclusion_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'global_range_optimality',
        'exact_slope_enclosure',
        'centered_form_solution_set_inclusion',
    ),
    'conclusion': 'polynomial_dag_value_on_inner_box_included_in_outer_box',
}


def expression_polynomial_core_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the rational polynomial DAG core."""
    return dict(_EXPRESSION_POLYNOMIAL_CORE_SPEC)


_INTERVAL_SUBDISTRIBUTIVITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'irMul_add_subdistributive',
    'external_hypotheses': (),
    'checked_facts': (
        'intervals_proper',
        'sum_recomputed',
        'left_product_recomputed',
        'right_product_recomputed',
        'product_sum_recomputed',
        'composite_product_recomputed',
        'inclusion_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'equality_distributivity',
        'improper_kaucher_intervals',
        'solution_set_inclusion',
        'global_range_optimality',
    ),
    'conclusion': 'proper_interval_product_of_sum_included_in_sum_of_products',
}


def interval_subdistributivity_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the rational subdistributivity core."""
    return dict(_INTERVAL_SUBDISTRIBUTIVITY_SPEC)


_POLYNOMIAL_DAG_WIDTH_SPEC: Dict[str, Any] = {
    'theorem_name': 'rational_polynomial_dag_width_monotonicity',
    'external_hypotheses': (),
    'checked_facts': (
        'inner_box_proper',
        'outer_box_proper',
        'inner_box_included_in_outer_box',
        'constant_intervals_proper',
        'dag_uses_only_polynomial_operations',
        'inner_value_recomputed',
        'outer_value_recomputed',
        'value_inclusion_recomputed',
        'inner_width_recomputed',
        'outer_width_recomputed',
        'width_monotonicity_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_width_inclusion',
        'optimal_or_sharp_enclosure',
    ),
    'conclusion': 'polynomial_dag_width_on_inner_box_not_greater_than_outer_width',
}


def polynomial_dag_width_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the polynomial DAG width core."""
    return dict(_POLYNOMIAL_DAG_WIDTH_SPEC)


_SPLIT_REFINEMENT_ENCLOSURE_SPEC: Dict[str, Any] = {
    'theorem_name': 'split_refinement_polynomial_dag_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'parent_box_proper',
        'cut_in_parent_coordinate',
        'point_in_parent',
        'point_in_split_recomputed',
        'lower_box_proper',
        'upper_box_proper',
        'constant_intervals_proper',
        'dag_uses_only_polynomial_operations',
        'point_value_recomputed',
        'lower_value_recomputed',
        'upper_value_recomputed',
        'hull_recomputed',
        'enclosure_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'point_dag_value_included_in_split_refinement_hull',
}


def split_refinement_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the split refinement core."""
    return dict(_SPLIT_REFINEMENT_ENCLOSURE_SPEC)


_MULTI_BOX_HULL_ENCLOSURE_SPEC: Dict[str, Any] = {
    'theorem_name': 'rational_polynomial_dag_family_hull_enclosure',
    'external_hypotheses': (),
    'checked_facts': (
        'boxes_proper',
        'family_hull_proper',
        'point_in_family_recomputed',
        'member_box_proper',
        'point_in_member_recomputed',
        'constant_intervals_proper',
        'dag_uses_only_polynomial_operations',
        'point_value_recomputed',
        'member_value_recomputed',
        'hull_value_recomputed',
        'member_value_in_hull_recomputed',
        'enclosure_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'point_dag_value_included_in_family_hull_evaluation',
}


def multi_box_hull_enclosure_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the family-hull core."""
    return dict(_MULTI_BOX_HULL_ENCLOSURE_SPEC)


_INTERVAL_WIDTH_ADDITIVITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'interval_width_additivity',
    'external_hypotheses': (),
    'checked_facts': (
        'left_interval_proper',
        'right_interval_proper',
        'sum_interval_proper_recomputed',
        'sum_endpoints_recomputed',
        'left_width_recomputed',
        'right_width_recomputed',
        'sum_width_recomputed',
        'width_additivity_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_width_inclusion',
        'optimal_or_sharp_enclosure',
    ),
    'conclusion': 'sum_interval_width_equals_sum_of_input_widths',
}


def interval_width_additivity_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the interval width additivity core."""
    return dict(_INTERVAL_WIDTH_ADDITIVITY_SPEC)


_FAMILY_HULL_MONOTONICITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'family_hull_monotonicity',
    'external_hypotheses': (),
    'checked_facts': (
        'inner_family_nonempty',
        'families_same_cardinality',
        'member_inclusion_recomputed',
        'inner_hull_recomputed',
        'outer_hull_recomputed',
        'hull_inclusion_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'componentwise_hull_is_inclusion_isotone_under_memberwise_growth',
}


_FAMILY_HULL_REFINEMENT_MONOTONICITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'family_hull_refinement_monotonicity',
    'external_hypotheses': (),
    'checked_facts': (
        'families_nonempty',
        'assignment_covers_fine_family',
        'refinement_inclusions_recomputed',
        'hull_nesting_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
        'sequential_subdivision_guarantee',
    ),
    'conclusion': 'refinement_hull_nests_in_coarse_hull',
}


def family_hull_refinement_monotonicity_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the refinement monotonicity core."""
    return dict(_FAMILY_HULL_REFINEMENT_MONOTONICITY_SPEC)


def family_hull_monotonicity_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the family-hull monotonicity core."""
    return dict(_FAMILY_HULL_MONOTONICITY_SPEC)


_BOX_LATTICE_LAWS_SPEC: Dict[str, Any] = {
    'theorem_name': 'box_lattice_laws',
    'external_hypotheses': (),
    'checked_facts': (
        'boxes_same_dimension',
        'meet_endpoints_recomputed',
        'join_endpoints_recomputed',
        'meet_below_left_recomputed',
        'meet_below_right_recomputed',
        'lower_below_meet_recomputed',
        'left_below_join_recomputed',
        'right_below_join_recomputed',
        'join_below_upper_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'endpointwise_meet_is_greatest_lower_bound_and_join_is_least_upper_bound',
}


def box_lattice_laws_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the box lattice laws core."""
    return dict(_BOX_LATTICE_LAWS_SPEC)


_POLYNOMIAL_DAG_POINT_EVALUATION_SPEC: Dict[str, Any] = {
    'theorem_name': 'polynomial_dag_point_evaluation_exact',
    'external_hypotheses': (),
    'checked_facts': (
        'dag_uses_only_polynomial_operations',
        'constant_intervals_degenerate',
        'point_box_proper',
        'point_evaluation_recomputed',
        'scalar_evaluation_recomputed',
        'evaluation_exact',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'non_degenerate_constant_support',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'interval_evaluation_on_point_box_equals_scalar_rational_evaluation',
}


def polynomial_dag_point_evaluation_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the polynomial DAG point core."""
    return dict(_POLYNOMIAL_DAG_POINT_EVALUATION_SPEC)


_SPLIT_HULL_EQUALITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'split_hull_equality',
    'external_hypotheses': (),
    'checked_facts': (
        'box_proper',
        'coordinate_in_range',
        'cut_within_coordinate',
        'lower_box_recomputed',
        'upper_box_recomputed',
        'hull_box_recomputed',
        'hull_equals_parent_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'componentwise_hull_of_two_split_boxes_equals_parent_box',
}


def split_hull_equality_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the split hull equality core."""
    return dict(_SPLIT_HULL_EQUALITY_SPEC)


_SPLIT_WIDTH_ADDITIVITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'split_width_additivity',
    'external_hypotheses': (),
    'checked_facts': (
        'box_proper',
        'coordinate_in_range',
        'cut_within_coordinate',
        'lower_box_recomputed',
        'upper_box_recomputed',
        'lower_width_recomputed',
        'upper_width_recomputed',
        'parent_width_recomputed',
        'width_additivity_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'split_child_widths_add_to_parent_width',
}


def split_width_additivity_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the split width additivity core."""
    return dict(_SPLIT_WIDTH_ADDITIVITY_SPEC)


_FAMILY_HULL_JOIN_OF_TWO_SPEC: Dict[str, Any] = {
    'theorem_name': 'family_hull_join_of_two',
    'external_hypotheses': (),
    'checked_facts': (
        'boxes_same_dimension',
        'family_hull_recomputed',
        'join_box_recomputed',
        'hull_equals_join_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'two_member_componentwise_hull_equals_endpointwise_join',
}


def family_hull_join_of_two_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the two-member hull-join core."""
    return dict(_FAMILY_HULL_JOIN_OF_TWO_SPEC)


_SPLIT_TREE_HULL_EQUALITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'split_tree_hull_equality',
    'external_hypotheses': (),
    'checked_facts': (
        'root_box_proper',
        'tree_valid',
        'tree_hull_recomputed',
        'hull_equals_root_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'valid_split_tree_leaf_hull_equals_root_box',
}


def split_tree_hull_equality_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the split tree hull core."""
    return dict(_SPLIT_TREE_HULL_EQUALITY_SPEC)


_INTERVAL_INCLUSION_ORDER_LAWS_SPEC: Dict[str, Any] = {
    'theorem_name': 'interval_inclusion_order_laws',
    'external_hypotheses': (),
    'checked_facts': (
        'inclusion_reflexive',
        'inclusion_transitive',
        'inclusion_antisymmetric',
        'included_dual_reverses',
        'included_opp_reverses',
        'declared_inclusions_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'kaucher_inclusion_is_reflexive_transitive_antisymmetric_and_reversed_by_dual_and_opp',
}


def interval_inclusion_order_laws_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the inclusion order laws core."""
    return dict(_INTERVAL_INCLUSION_ORDER_LAWS_SPEC)


_INTERVAL_LATTICE_ASSOCIATIVITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'interval_lattice_associativity',
    'external_hypotheses': (),
    'checked_facts': (
        'meet_associative',
        'join_associative',
        'declared_endpoints_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'kaucher_meet_and_join_are_associative_on_all_rational_endpoint_pairs',
}


def interval_lattice_associativity_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the lattice associativity core."""
    return dict(_INTERVAL_LATTICE_ASSOCIATIVITY_SPEC)


_INTERVAL_LATTICE_DISTRIBUTIVITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'interval_lattice_distributivity',
    'external_hypotheses': (),
    'checked_facts': (
        'meet_distributes_over_join',
        'join_distributes_over_meet',
        'declared_endpoints_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'kaucher_meet_and_join_distribute_over_each_other_on_all_rational_endpoint_pairs',
}


def interval_lattice_distributivity_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the lattice distributivity core."""
    return dict(_INTERVAL_LATTICE_DISTRIBUTIVITY_SPEC)


_INTERVAL_LATTICE_DUALITY_SPEC: Dict[str, Any] = {
    'theorem_name': 'interval_lattice_duality',
    'external_hypotheses': (),
    'checked_facts': (
        'dual_meet_is_join_of_duals',
        'dual_join_is_meet_of_duals',
        'opp_meet_is_join_of_opps',
        'opp_join_is_meet_of_opps',
        'dual_involution',
        'opp_involution',
        'declared_endpoints_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'kaucher_dual_and_opp_satisfy_lattice_de_morgan_laws_and_are_involutions',
}


def interval_lattice_duality_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the lattice duality core."""
    return dict(_INTERVAL_LATTICE_DUALITY_SPEC)


_INTERVAL_SUBDISTRIBUTIVITY_RIGHT_SPEC: Dict[str, Any] = {
    'theorem_name': 'irMul_add_subdistributive_right',
    'external_hypotheses': (),
    'checked_facts': (
        'intervals_proper',
        'sum_recomputed',
        'left_product_recomputed',
        'right_product_recomputed',
        'product_sum_recomputed',
        'composite_product_recomputed',
        'inclusion_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'equality_distributivity',
        'improper_kaucher_intervals',
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_inclusion',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'proper_interval_sum_product_included_in_sum_of_products_right',
}


def interval_subdistributivity_right_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the right subdistributivity core."""
    return dict(_INTERVAL_SUBDISTRIBUTIVITY_RIGHT_SPEC)


_INTERVAL_WIDTH_NEGATION_SUBTRACTION_SPEC: Dict[str, Any] = {
    'theorem_name': 'interval_width_negation_subtraction',
    'external_hypotheses': (),
    'checked_facts': (
        'negation_endpoints_recomputed',
        'subtraction_endpoints_recomputed',
        'first_width_recomputed',
        'negated_width_recomputed',
        'second_width_recomputed',
        'subtraction_width_recomputed',
        'width_negation_recomputed',
        'width_subtraction_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_width_inclusion',
        'optimal_or_sharp_enclosure',
        'point_value_enclosure',
        'dag_evaluation_enclosure',
    ),
    'conclusion': 'negation_preserves_width_and_subtraction_adds_widths',
}


def interval_width_negation_subtraction_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the width algebra core."""
    return dict(_INTERVAL_WIDTH_NEGATION_SUBTRACTION_SPEC)


_RATIONAL_MIDPOINT_BISECTION_SPEC: Dict[str, Any] = {
    'theorem_name': 'rational_midpoint_bisection_identity',
    'external_hypotheses': (),
    'checked_facts': (
        'order_holds',
        'midpoint_recomputed',
        'lower_le_midpoint',
        'midpoint_le_upper',
        'left_distance_recomputed',
        'right_distance_recomputed',
        'total_width_recomputed',
        'left_halves_width',
        'right_halves_width',
        'distances_sum_to_width',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'binary64_midpoint',
        'floating_point_midpoint',
        'interval_midpoint',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'point_value_enclosure',
        'dag_evaluation_enclosure',
    ),
    'conclusion': 'scalar_rational_midpoint_bisects_ordered_endpoints',
}


def rational_midpoint_bisection_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the scalar midpoint core."""
    return dict(_RATIONAL_MIDPOINT_BISECTION_SPEC)


_INTERVAL_WIDTH_MONO_SPEC: Dict[str, Any] = {
    'theorem_name': 'interval_width_mono',
    'external_hypotheses': (),
    'checked_facts': (
        'inclusion_holds',
        'inner_width_recomputed',
        'outer_width_recomputed',
        'width_monotone',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'solution_set_width_inclusion',
        'optimal_or_sharp_enclosure',
        'point_value_enclosure',
        'dag_evaluation_enclosure',
    ),
    'conclusion': 'inclusion_of_rational_intervals_implies_width_monotonicity',
}


def interval_width_mono_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the promoted width-monotonicity helper."""
    return dict(_INTERVAL_WIDTH_MONO_SPEC)


_ADD_PROPER_SPEC: Dict[str, Any] = {
    'theorem_name': 'add_proper',
    'external_hypotheses': (),
    'checked_facts': (
        'left_interval_proper',
        'right_interval_proper',
        'sum_endpoints_recomputed',
        'sum_interval_proper',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'improper_kaucher_intervals',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'point_value_enclosure',
        'dag_evaluation_enclosure',
    ),
    'conclusion': 'endpointwise_sum_of_proper_intervals_is_proper',
}


def add_proper_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the promoted addition-properness helper."""
    return dict(_ADD_PROPER_SPEC)


_FAMILY_HULL_CONTAINS_MEMBER_SPEC: Dict[str, Any] = {
    'theorem_name': 'family_hull_contains_member',
    'external_hypotheses': (),
    'checked_facts': (
        'family_nonempty',
        'boxes_same_dimension',
        'member_index_valid',
        'member_recomputed',
        'family_hull_recomputed',
        'member_subset_hull_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'componentwise_hull_contains_every_nonempty_family_member',
}


def family_hull_contains_member_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the promoted family-hull helper."""
    return dict(_FAMILY_HULL_CONTAINS_MEMBER_SPEC)


_SPLIT_BOXES_SUBSET_PARENT_SPEC: Dict[str, Any] = {
    'theorem_name': 'split_boxes_subset_parent',
    'external_hypotheses': (),
    'checked_facts': (
        'coordinate_valid',
        'cut_in_range',
        'lower_half_recomputed',
        'upper_half_recomputed',
        'lower_subset_parent_recomputed',
        'upper_subset_parent_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'both_halves_of_an_interior_split_are_subsets_of_the_parent',
}


def split_boxes_subset_parent_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the promoted split-subset helper."""
    return dict(_SPLIT_BOXES_SUBSET_PARENT_SPEC)


_INCLUDED_TRANSITIVE_SPEC: Dict[str, Any] = {
    'theorem_name': 'included_transitive',
    'external_hypotheses': (),
    'checked_facts': (
        'inner_middle_holds',
        'middle_outer_holds',
        'transitive_inclusion_recomputed',
    ),
    'excluded_claims': _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'interval_inclusion_is_transitive_for_rational_endpoints',
}


def included_transitive_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the promoted transitivity helper."""
    return dict(_INCLUDED_TRANSITIVE_SPEC)


# This Stage 2 slice provides rational division support, so the shared
# ``division_support`` exclusion does not apply to this claim. Division by a
# zero-containing or improper denominator remains outside the slice.
_RATIONAL_DIVISION_CORE_NON_CLAIMS: Tuple[str, ...] = tuple(
    item
    for item in _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    if item != 'division_support'
) + ('division_by_zero_enclosure', 'improper_denominator_division')


_RATIONAL_DIVISION_ZERO_FREE_SPEC: Dict[str, Any] = {
    'theorem_name': 'included_krDiv_zero_free',
    'external_hypotheses': (),
    'checked_facts': (
        'inner_left_proper_holds',
        'outer_left_proper_holds',
        'inner_right_proper_holds',
        'outer_right_proper_holds',
        'inner_right_zero_free_holds',
        'outer_right_zero_free_holds',
        'left_inclusion_holds',
        'right_inclusion_holds',
        'inner_division_recomputed',
        'outer_division_recomputed',
        'reciprocal_inclusion_holds',
        'division_inclusion_recomputed',
    ),
    'excluded_claims': _RATIONAL_DIVISION_CORE_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'kr_division_is_inclusion_isotone_for_zero_free_rational_denominators'
    ),
}


def rational_division_zero_free_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the zero-free division core."""
    return dict(_RATIONAL_DIVISION_ZERO_FREE_SPEC)


# This Stage 2 slice proves one explicit improper zero-divisor witness class.
# It uses the shared algebraic non-claims plus an explicit exclusion for the
# remaining unclassified improper cases.
_RATIONAL_IMPROPER_ZERO_DIVISOR_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + ('full_improper_zero_divisor_characterization',)
)


_RATIONAL_IMPROPER_ZERO_DIVISOR_SPEC: Dict[str, Any] = {
    'theorem_name': 'improper_crossing_zero_divisor',
    'external_hypotheses': (),
    'orientation_fields': (
        'left_improper_crossing_holds',
        'left_proper_crossing_holds',
        'right_improper_crossing_holds',
        'right_proper_crossing_holds',
    ),
    'checked_facts': (
        'orientation_holds',
        'left_nonzero_holds',
        'right_nonzero_holds',
        'product_zero_holds',
        'product_matches',
        'zero_divisor_holds',
    ),
    'excluded_claims': _RATIONAL_IMPROPER_ZERO_DIVISOR_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'crossing_improper_interval_yields_exact_kaucher_zero_divisor_witness'
    ),
}


def improper_crossing_zero_divisor_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the improper witness core."""
    return dict(_RATIONAL_IMPROPER_ZERO_DIVISOR_SPEC)


# This Stage 2 slice proves the complementary case: zero-free rational endpoint
# pairs are never zero divisors. The shared algebraic non-claims already cover
# compiled/IEEE/divisions/powers; a full zero-divisor classification stays out.
_RATIONAL_ZERO_FREE_PRODUCT_NONZERO_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + ('full_zero_divisor_characterization',)
)


_RATIONAL_ZERO_FREE_PRODUCT_NONZERO_SPEC: Dict[str, Any] = {
    'theorem_name': 'zero_free_product_nonzero',
    'external_hypotheses': (),
    'checked_facts': (
        'left_zero_free_holds',
        'right_zero_free_holds',
        'product_recomputed',
        'product_nonzero_holds',
        'zero_divisor_absent_holds',
    ),
    'excluded_claims': _RATIONAL_ZERO_FREE_PRODUCT_NONZERO_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': 'zero_free_rational_endpoint_pairs_have_nonzero_kaucher_product',
}


def zero_free_product_nonzero_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the complementary zero-divisor core."""
    return dict(_RATIONAL_ZERO_FREE_PRODUCT_NONZERO_SPEC)


# This Stage 2 slice proves one improper touching-zero zero-divisor witness
# class. It uses the shared algebraic non-claims and excludes both the full
# zero-divisor classification and the full improper classification.
_RATIONAL_IMPROPER_TOUCHING_ZERO_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_zero_divisor_characterization',
        'full_improper_zero_divisor_characterization',
    )
)


_RATIONAL_IMPROPER_TOUCHING_ZERO_SPEC: Dict[str, Any] = {
    'theorem_name': 'improper_touching_zero_zero_divisor',
    'external_hypotheses': (),
    'orientation_fields': (
        'left_improper_touching_holds',
        'left_proper_contains_zero_holds',
        'right_improper_touching_holds',
        'right_proper_contains_zero_holds',
    ),
    'checked_facts': (
        'orientation_holds',
        'left_nonzero_holds',
        'right_nonzero_holds',
        'product_zero_holds',
        'product_matches',
        'zero_divisor_holds',
    ),
    'excluded_claims': _RATIONAL_IMPROPER_TOUCHING_ZERO_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'improper_touching_zero_factor_with_proper_zero_containing_factor'
        '_yields_exact_kaucher_zero_divisor'
    ),
}


def improper_touching_zero_divisor_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the touching-zero witness core."""
    return dict(_RATIONAL_IMPROPER_TOUCHING_ZERO_SPEC)


# This Stage 2 slice proves the remaining explicit witness class found by the
# rational-grid review: a crossing improper factor times a proper factor that
# touches zero. It still excludes the full zero-divisor classifications.
_RATIONAL_IMPROPER_CROSSING_TOUCHING_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_zero_divisor_characterization',
        'full_improper_zero_divisor_characterization',
    )
)


_RATIONAL_IMPROPER_CROSSING_TOUCHING_SPEC: Dict[str, Any] = {
    'theorem_name': 'improper_crossing_touching_zero_divisor',
    'external_hypotheses': (),
    'orientation_fields': (
        'left_crossing_improper_holds',
        'left_proper_touching_zero_holds',
        'right_crossing_improper_holds',
        'right_proper_touching_zero_holds',
    ),
    'checked_facts': (
        'orientation_holds',
        'left_nonzero_holds',
        'right_nonzero_holds',
        'product_zero_holds',
        'product_matches',
        'zero_divisor_holds',
    ),
    'excluded_claims': _RATIONAL_IMPROPER_CROSSING_TOUCHING_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'improper_crossing_factor_with_proper_touching_zero_factor'
        '_yields_exact_kaucher_zero_divisor'
    ),
}


def improper_crossing_touching_zero_divisor_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the crossing-touching core."""
    return dict(_RATIONAL_IMPROPER_CROSSING_TOUCHING_SPEC)


# This Stage 2 slice applies the shared empty/NaI/decoration boundary policy to
# the exact rational Kaucher sum only. Other decorated operations and exception
# flags remain outside the core.
_DECORATED_ADD_BOUNDARY_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_decorated_kernel_support',
        'decorated_non_addition_operations',
        'exception_flag_execution',
    )
)


_DECORATED_ADD_BOUNDARY_SPEC: Dict[str, Any] = {
    'theorem_name': 'decorated_add_boundary_policy',
    'external_hypotheses': (),
    'checked_facts': (
        'left_state_decoded',
        'right_state_decoded',
        'empty_absorbing_holds',
        'nai_absorbing_holds',
        'ill_decoration_holds',
        'decoration_min_rule_holds',
        'sum_result_matches',
        'decorated_add_boundary_policy_holds',
    ),
    'excluded_claims': _DECORATED_ADD_BOUNDARY_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'empty_nai_and_decoration_boundary_policy_for_rational_kaucher_sum'
    ),
}


def decorated_add_boundary_policy_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the decorated-sum core."""
    return dict(_DECORATED_ADD_BOUNDARY_SPEC)


# This Stage 2 slice provides exact finite rational powers for nonnegative
# proper bases, so ``integer_power_support`` is narrowed rather than excluded.
# Negative exponents, zero-crossing or improper bases and unbounded certificate
# exponents remain outside this core.
_NONNEGATIVE_PROPER_NATURAL_POWER_MAX_EXPONENT = 32
_NONNEGATIVE_PROPER_NATURAL_POWER_NON_CLAIMS: Tuple[str, ...] = tuple(
    item
    for item in _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    if item != 'integer_power_support'
) + (
    'full_integer_power_support',
    'negative_integer_power_support',
    'zero_crossing_base_power_support',
    'improper_base_power_support',
    'unbounded_exponent_certificates',
)


_NONNEGATIVE_PROPER_NATURAL_POWER_SPEC: Dict[str, Any] = {
    'theorem_name': 'krNatPow_nonnegative_proper',
    'external_hypotheses': (),
    'max_exponent': _NONNEGATIVE_PROPER_NATURAL_POWER_MAX_EXPONENT,
    'checked_facts': (
        'base_nonnegative_proper_holds',
        'exponent_in_range_holds',
        'result_nonnegative_proper_holds',
        'lower_endpoint_power_holds',
        'upper_endpoint_power_holds',
        'power_result_matches',
        'natural_power_holds',
    ),
    'excluded_claims': _NONNEGATIVE_PROPER_NATURAL_POWER_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'nonnegative_proper_rational_base_has_exact_natural_power_endpoints'
    ),
}


def nonnegative_proper_natural_power_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the natural-power core."""
    return dict(_NONNEGATIVE_PROPER_NATURAL_POWER_SPEC)


# This Stage 2 slice narrows integer powers to bounded negative exponents of
# strictly positive proper bases. Full integer-power support, natural powers,
# unbounded exponent certificates and other base classes remain outside it.
_POSITIVE_PROPER_NEGATIVE_POWER_MAX_MAGNITUDE = 32
_POSITIVE_PROPER_NEGATIVE_POWER_NON_CLAIMS: Tuple[str, ...] = tuple(
    item
    for item in _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    if item != 'integer_power_support'
) + (
    'full_integer_power_support',
    'natural_power_support',
    'zero_crossing_base_power_support',
    'improper_base_power_support',
    'unbounded_exponent_certificates',
)


_POSITIVE_PROPER_NEGATIVE_POWER_SPEC: Dict[str, Any] = {
    'theorem_name': 'positive_proper_negative_power',
    'external_hypotheses': (),
    'max_exponent_magnitude': _POSITIVE_PROPER_NEGATIVE_POWER_MAX_MAGNITUDE,
    'checked_facts': (
        'base_strictly_positive_proper_holds',
        'exponent_in_range_holds',
        'reciprocal_matches',
        'result_strictly_positive_proper_holds',
        'lower_endpoint_power_holds',
        'upper_endpoint_power_holds',
        'negative_power_result_matches',
        'positive_proper_negative_power_holds',
    ),
    'excluded_claims': _POSITIVE_PROPER_NEGATIVE_POWER_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'strictly_positive_proper_rational_base_has_exact_bounded_negative_power_endpoints'
    ),
}


def positive_proper_negative_power_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the bounded negative-power core."""
    return dict(_POSITIVE_PROPER_NEGATIVE_POWER_SPEC)


# This Stage 2 slice narrows integer powers to bounded natural exponents of
# strictly negative proper bases. Full integer-power support, negative
# exponents, unbounded exponent certificates and other base classes remain
# outside this core.
_NEGATIVE_PROPER_NATURAL_POWER_MAX_EXPONENT = 32
_NEGATIVE_PROPER_NATURAL_POWER_NON_CLAIMS: Tuple[str, ...] = tuple(
    item
    for item in _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    if item != 'integer_power_support'
) + (
    'full_integer_power_support',
    'negative_integer_power_support',
    'positive_base_power_support',
    'zero_crossing_base_power_support',
    'improper_base_power_support',
    'unbounded_exponent_certificates',
)


_NEGATIVE_PROPER_NATURAL_POWER_SPEC: Dict[str, Any] = {
    'theorem_name': 'negative_proper_natural_power',
    'external_hypotheses': (),
    'max_exponent': _NEGATIVE_PROPER_NATURAL_POWER_MAX_EXPONENT,
    'checked_facts': (
        'base_strictly_negative_proper_holds',
        'exponent_in_range_holds',
        'result_sign_matches_parity_holds',
        'lower_endpoint_power_holds',
        'upper_endpoint_power_holds',
        'power_result_matches',
        'negative_proper_natural_power_holds',
    ),
    'excluded_claims': _NEGATIVE_PROPER_NATURAL_POWER_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'strictly_negative_proper_rational_base_has_exact_bounded_natural_power_endpoints'
    ),
}


def negative_proper_natural_power_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the negative-base power core."""
    return dict(_NEGATIVE_PROPER_NATURAL_POWER_SPEC)


# This Stage 2 slice narrows division support to zero-free positive improper
# denominators and nonnegative proper numerators. Zero-containing denominators,
# negative improper denominators, improper numerators and full division support
# remain outside the core.
_ZERO_FREE_IMPROPER_DIVISION_NON_CLAIMS: Tuple[str, ...] = tuple(
    item
    for item in _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    if item != 'division_support'
) + (
    'full_division_support',
    'division_by_zero_enclosure',
    'zero_containing_denominator_division',
    'negative_improper_denominator_division',
    'improper_numerator_division',
)


_ZERO_FREE_IMPROPER_DIVISION_SPEC: Dict[str, Any] = {
    'theorem_name': 'included_krDiv_zero_free_improper',
    'external_hypotheses': (),
    'checked_facts': (
        'inner_left_nonnegative_proper_holds',
        'outer_left_nonnegative_proper_holds',
        'inner_right_positive_improper_holds',
        'outer_right_positive_improper_holds',
        'left_inclusion_holds',
        'right_inclusion_holds',
        'inner_reciprocal_recomputed',
        'outer_reciprocal_recomputed',
        'reciprocal_inclusion_holds',
        'inner_division_recomputed',
        'outer_division_recomputed',
        'division_inclusion_recomputed',
    ),
    'excluded_claims': _ZERO_FREE_IMPROPER_DIVISION_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'kr_division_is_inclusion_isotone_for_zero_free_positive_improper_denominators'
    ),
}


def zero_free_improper_division_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the improper-division core."""
    return dict(_ZERO_FREE_IMPROPER_DIVISION_SPEC)


# This Stage 2 slice narrows integer powers to bounded negative exponents of
# strictly negative proper bases. Full integer-power support, natural powers of
# negative bases, unbounded exponent certificates and other base classes remain
# outside this core.
_NEGATIVE_PROPER_NEGATIVE_POWER_MAX_MAGNITUDE = 32
_NEGATIVE_PROPER_NEGATIVE_POWER_NON_CLAIMS: Tuple[str, ...] = tuple(
    item
    for item in _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    if item != 'integer_power_support'
) + (
    'full_integer_power_support',
    'natural_power_support',
    'positive_base_power_support',
    'zero_crossing_base_power_support',
    'improper_base_power_support',
    'unbounded_exponent_certificates',
)


_NEGATIVE_PROPER_NEGATIVE_POWER_SPEC: Dict[str, Any] = {
    'theorem_name': 'negative_proper_negative_power',
    'external_hypotheses': (),
    'max_exponent_magnitude': (
        _NEGATIVE_PROPER_NEGATIVE_POWER_MAX_MAGNITUDE
    ),
    'checked_facts': (
        'base_strictly_negative_proper_holds',
        'exponent_in_range_holds',
        'reciprocal_matches',
        'result_sign_matches_parity_holds',
        'lower_endpoint_power_holds',
        'upper_endpoint_power_holds',
        'negative_power_result_matches',
        'negative_proper_negative_power_holds',
    ),
    'excluded_claims': _NEGATIVE_PROPER_NEGATIVE_POWER_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'strictly_negative_proper_rational_base_has_exact_bounded_negative_power_endpoints'
    ),
}


def negative_proper_negative_power_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the bounded negative-power core."""
    return dict(_NEGATIVE_PROPER_NEGATIVE_POWER_SPEC)


# This WP-2 slice adds NaI/unsupported boundary results for proper zero
# divisors. Only the new claim replaces `division_support` with
# `full_division_support`; all existing claims keep their non-claim sets.
_PROPER_ZERO_DIVISOR_NON_CLAIMS: Tuple[str, ...] = tuple(
    item
    for item in _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    if item != 'division_support'
) + (
    'full_division_support',
    'division_by_zero_enclosure',
    'zero_containing_denominator_division',
    'nonzero_numerator_zero_divisor_division',
    'unbounded_zero_divisor_results',
    'improper_zero_divisor_division',
)


_PROPER_ZERO_DIVISOR_SPEC: Dict[str, Any] = {
    'theorem_name': 'proper_zero_divisor_boundary_laws',
    'external_hypotheses': (),
    'checked_facts': (
        'left_state_decoded',
        'right_state_decoded',
        'result_state_decoded',
        'left_proper_holds',
        'right_proper_holds',
        'decorations_not_ill_holds',
        'zero_over_zero_law_holds',
        'point_zero_law_holds',
        'nondegenerate_zero_divisor_law_holds',
        'result_matches_recomputed',
        'proper_zero_divisor_boundary_holds',
    ),
    'excluded_claims': _PROPER_ZERO_DIVISOR_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'proper_zero_divisor_boundary_returns_nai_or_unsupported_none'
    ),
}


def proper_zero_divisor_boundary_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the proper zero-divisor core."""
    return dict(_PROPER_ZERO_DIVISOR_SPEC)


# This WP-2 slice adds NaI/unsupported boundary results for the inverse of a
# proper zero divisor. The base rational non-claims are kept in full; the new
# tokens are scoped to this claim only.
_PROPER_ZERO_INVERSE_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_division_support',
        'full_inverse_support',
        'inverse_by_zero_enclosure',
        'zero_containing_inverse',
        'nondegenerate_zero_divisor_inverse',
        'unbounded_inverse_results',
        'improper_zero_divisor_inverse',
        'IEEE_1788_inverse_conformance',
    )
)


_PROPER_ZERO_INVERSE_SPEC: Dict[str, Any] = {
    'theorem_name': 'proper_zero_inverse_boundary_laws',
    'external_hypotheses': (),
    'checked_facts': (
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
    ),
    'excluded_claims': _PROPER_ZERO_INVERSE_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'proper_zero_inverse_boundary_returns_nai_or_unsupported_none'
    ),
}


def proper_zero_inverse_boundary_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the proper zero-inverse core."""
    return dict(_PROPER_ZERO_INVERSE_SPEC)


# WP-2 step 2, algebraic slice: total krDiv by the exact [0,0] interval. The
# shared ``division_support`` exclusion is retained because this single total
# operation law is not general division support. Decorated, guarded, IEEE and
# compiled behavior remain outside the claim.
_TRUE_ZERO_INTERVAL_DIVISION_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_division_support',
        'division_by_zero_enclosure',
        'decorated_zero_division',
        'IEEE_754_division_conformance',
        'IEEE_1788_division_conformance',
        'NaN_infinity_enclosure',
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    )
)


_TRUE_ZERO_INTERVAL_DIVISION_SPEC: Dict[str, Any] = {
    'theorem_name': 'true_zero_interval_division_laws',
    'external_hypotheses': (),
    'checked_facts': (
        'operand_decoded',
        'result_decoded',
        'operand_rational_holds',
        'result_is_zero_interval',
        'division_by_zero_law_holds',
        'zero_divided_law_holds',
        'result_matches_recomputed',
        'true_zero_interval_division_holds',
    ),
    'excluded_claims': _TRUE_ZERO_INTERVAL_DIVISION_NON_CLAIMS,
    'conclusion': (
        'total_krDiv_by_exact_zero_interval_is_zero_in_both_orientations'
    ),
}


def true_zero_interval_division_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the algebraic zero-division core."""
    return dict(_TRUE_ZERO_INTERVAL_DIVISION_SPEC)


# WP-2 step 2, classification slice: a full iff for exact Kaucher zero
# products in the finite rational endpoint model. The shared algebraic
# non-claims are retained; the endpoints are not a semantic sign taxonomy.
_KAUCHER_ZERO_DIVISOR_IFF_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_division_support',
        'full_inverse_support',
        'semantic_sign_taxonomy',
        'unbounded_zero_divisor_results',
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    )
)


_KAUCHER_ZERO_DIVISOR_IFF_SPEC: Dict[str, Any] = {
    'theorem_name': 'kaucher_zero_divisor_iff',
    'external_hypotheses': (),
    'checked_facts': (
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
    ),
    'excluded_claims': _KAUCHER_ZERO_DIVISOR_IFF_NON_CLAIMS,
    'conclusion': (
        'exact_kaucher_zero_product_iff_endpoint_equations_for_all_finite_'
        'rational_pairs'
    ),
}


def kaucher_zero_divisor_iff_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the Kaucher zero-divisor iff core."""
    return dict(_KAUCHER_ZERO_DIVISOR_IFF_SPEC)


# WP-3 slice 3a: exact decode of positive normal binary64 bit patterns into a
# rational number. The bit container is executable; IEEE rounding, arithmetic,
# subnormal/overflow/NaN classes, fenv and compiled conformance stay excluded.
_BINARY64_POSITIVE_NORMAL_DECODE_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'binary64_outward_rounding',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_POSITIVE_NORMAL_DECODE_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_positive_normal_decode_encode',
    'external_hypotheses': (),
    'checked_facts': (
        'bits_decoded',
        'sign_positive_holds',
        'exponent_normal_holds',
        'mantissa_field_holds',
        'value_rational_holds',
        'value_matches_recomputed',
        'decode_encode_holds',
        'binary64_positive_normal_decode_holds',
    ),
    'excluded_claims': _BINARY64_POSITIVE_NORMAL_DECODE_NON_CLAIMS,
    'conclusion': (
        'exact_positive_normal_binary64_decode_encode_round_trip'
    ),
}


def binary64_positive_normal_decode_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 positive-normal core."""
    return dict(_BINARY64_POSITIVE_NORMAL_DECODE_SPEC)


# WP-3 slice 3b: outward binary64 enclosures for rational values whose scaled
# significand is inside the positive normal range. This is a model-level floor
# and ceiling enclosure, not IEEE rounding-mode or compiled conformance.
_BINARY64_NORMAL_OUTWARD_ROUNDING_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_outward_rounding',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'rounding_mode_conformance',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_NORMAL_OUTWARD_ROUNDING_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_positive_normal_outward_rounding',
    'external_hypotheses': (),
    'checked_facts': (
        'bits_encoded',
        'exponent_normal_holds',
        'value_rational_holds',
        'scaled_in_range',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_value',
        'value_le_up',
        'outward_rounding_holds',
    ),
    'excluded_claims': _BINARY64_NORMAL_OUTWARD_ROUNDING_NON_CLAIMS,
    'conclusion': (
        'exact_rational_value_enclosed_by_binary64_positive_normal_floor_ceil'
    ),
}


def binary64_normal_outward_rounding_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 outward core."""
    return dict(_BINARY64_NORMAL_OUTWARD_ROUNDING_SPEC)


# WP-3 slice 3c1: exact-sum enclosure for two same-binade positive normal bit
# patterns. This is not full binary64 addition or arithmetic.
_BINARY64_POSITIVE_NORMAL_ADDITION_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'binary64_subtraction',
        'binary64_multiplication',
        'binary64_division',
        'cross_binade_renormalization',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_POSITIVE_NORMAL_ADDITION_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_positive_normal_addition_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'sum_matches_recomputed',
        'scaled_matches_average',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_sum',
        'sum_le_up',
        'outward_addition_holds',
    ),
    'excluded_claims': _BINARY64_POSITIVE_NORMAL_ADDITION_NON_CLAIMS,
    'conclusion': (
        'exact_sum_enclosed_by_binary64_positive_normal_floor_ceil'
    ),
}


def binary64_positive_normal_addition_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 addition core."""
    return dict(_BINARY64_POSITIVE_NORMAL_ADDITION_SPEC)


# WP-3 slice 3c2: exact-difference enclosure for two same-binade positive
# normal bit patterns with a checked output-binade witness. This is not full
# binary64 subtraction or arithmetic.
_BINARY64_POSITIVE_NORMAL_SUBTRACTION_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'binary64_multiplication',
        'binary64_division',
        'cross_binade_renormalization',
        'binary64_negative_difference',
        'binary64_zero_difference',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_POSITIVE_NORMAL_SUBTRACTION_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_positive_normal_subtraction_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'output_exponent_normal_holds',
        'shift_nonnegative_holds',
        'exponent_relation_holds',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'difference_matches_recomputed',
        'difference_nonnegative_holds',
        'shifted_difference_in_range',
        'scaled_matches_shifted_difference',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_difference',
        'difference_le_up',
        'outward_subtraction_holds',
    ),
    'excluded_claims': _BINARY64_POSITIVE_NORMAL_SUBTRACTION_NON_CLAIMS,
    'conclusion': (
        'exact_difference_enclosed_by_binary64_positive_normal_floor_ceil'
    ),
}


def binary64_positive_normal_subtraction_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 subtraction core."""
    return dict(_BINARY64_POSITIVE_NORMAL_SUBTRACTION_SPEC)


# WP-3 slice 3c3: exact-product enclosure for two same-binade positive normal bit
# patterns with a checked output-binade witness. This is not full binary64
# multiplication, exact product representability or arithmetic.
_BINARY64_POSITIVE_NORMAL_MULTIPLICATION_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'full_binary64_multiplication',
        'binary64_division',
        'cross_binade_renormalization',
        'binary64_exact_product',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_POSITIVE_NORMAL_MULTIPLICATION_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_positive_normal_multiplication_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'output_exponent_normal_holds',
        'shift_nonnegative_holds',
        'exponent_relation_holds',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'product_matches_recomputed',
        'shifted_product_in_range',
        'scaled_matches_shifted_product',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_product',
        'product_le_up',
        'outward_multiplication_holds',
    ),
    'excluded_claims': _BINARY64_POSITIVE_NORMAL_MULTIPLICATION_NON_CLAIMS,
    'conclusion': (
        'exact_product_enclosed_by_binary64_positive_normal_floor_ceil'
    ),
}


def binary64_positive_normal_multiplication_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 multiplication core."""
    return dict(_BINARY64_POSITIVE_NORMAL_MULTIPLICATION_SPEC)


# WP-3 slice 3c4: exact-quotient enclosure for two same-binade positive normal
# bit patterns with a checked output-binade witness. The generic
# ``division_support`` non-claim is omitted only for this narrow claim.
_BINARY64_POSITIVE_NORMAL_DIVISION_NON_CLAIMS: Tuple[str, ...] = (
    (
        'verified_compiled_kernel',
        'IEEE_754_rounding',
        'Cython_extension_conformance',
        'verified_libm_conformance',
        'compiled_fenv_conformance',
        'compiled_binary64_conformance',
        'transcendental_operations',
        'integer_power_support',
        'machine_checked_mean_value_theorem',
        'compiled_kernel_verification',
    )
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'full_binary64_multiplication',
        'cross_binade_renormalization',
        'binary64_exact_product',
        'binary64_exact_quotient',
        'division_by_zero_enclosure',
        'improper_denominator_division',
        'binary64_zero_divisor',
        'full_binary64_division',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_POSITIVE_NORMAL_DIVISION_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_positive_normal_division_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'output_exponent_normal_holds',
        'shift_nonnegative_holds',
        'exponent_relation_holds',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'quotient_matches_recomputed',
        'shifted_quotient_in_range',
        'scaled_matches_shifted_quotient',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_quotient',
        'quotient_le_up',
        'outward_division_holds',
    ),
    'excluded_claims': _BINARY64_POSITIVE_NORMAL_DIVISION_NON_CLAIMS,
    'conclusion': (
        'exact_quotient_enclosed_by_binary64_positive_normal_floor_ceil'
    ),
}


def binary64_positive_normal_division_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 division core."""
    return dict(_BINARY64_POSITIVE_NORMAL_DIVISION_SPEC)


# WP-3 slice 3d1: outward enclosure for exact rational values on the positive
# zero/subnormal grid. The compound ``overflow_underflow_subnormal`` and generic
# ``binary64_outward_rounding`` non-claims are omitted only for this narrow
# claim and replaced by more precise boundaries.
_BINARY64_ZERO_SUBNORMAL_NON_CLAIMS: Tuple[str, ...] = (
    (
        'verified_compiled_kernel',
        'IEEE_754_rounding',
        'Cython_extension_conformance',
        'verified_libm_conformance',
        'compiled_fenv_conformance',
        'compiled_binary64_conformance',
        'transcendental_operations',
        'integer_power_support',
        'machine_checked_mean_value_theorem',
        'compiled_kernel_verification',
    )
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'full_binary64_multiplication',
        'full_binary64_division',
        'cross_binade_renormalization',
        'binary64_exact_product',
        'binary64_exact_quotient',
        'binary64_exact_subnormal',
        'normal_subnormal_transition',
        'overflow_underflow_policy',
        'underflow_exception_model',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_ZERO_SUBNORMAL_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_zero_subnormal_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'down_exponent_zero_holds',
        'up_exponent_zero_holds',
        'value_rational_holds',
        'scaled_in_range',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'bits_encoded',
        'down_kind_matches',
        'up_kind_matches',
        'down_decodes',
        'up_decodes',
        'down_le_value',
        'value_le_up',
        'outward_zero_subnormal_holds',
    ),
    'excluded_claims': _BINARY64_ZERO_SUBNORMAL_NON_CLAIMS,
    'conclusion': (
        'exact_rational_value_enclosed_by_binary64_zero_subnormal_floor_ceil'
    ),
}


def binary64_zero_subnormal_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 zero/subnormal core."""
    return dict(_BINARY64_ZERO_SUBNORMAL_SPEC)


# WP-3 slice 3d2: finite-range boundary policy for the positive binary64 model.
# The retained base is ``_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS`` minus
# ``division_support``, as in the accepted 3c4 and 3d1 slices. The compound
# ``overflow_underflow_subnormal`` and generic ``binary64_outward_rounding``
# non-claims are replaced by precise boundaries.
_BINARY64_OUT_OF_RANGE_BOUNDARY_NON_CLAIMS: Tuple[str, ...] = (
    (
        'verified_compiled_kernel',
        'IEEE_754_rounding',
        'Cython_extension_conformance',
        'verified_libm_conformance',
        'compiled_fenv_conformance',
        'compiled_binary64_conformance',
        'transcendental_operations',
        'integer_power_support',
        'machine_checked_mean_value_theorem',
        'compiled_kernel_verification',
    )
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'full_binary64_multiplication',
        'full_binary64_division',
        'cross_binade_renormalization',
        'binary64_exact_product',
        'binary64_exact_quotient',
        'binary64_exact_subnormal',
        'normal_subnormal_transition',
        'overflow_underflow_policy',
        'overflow_exception_model',
        'underflow_exception_model',
        'infinity_substitution',
        'NaN_infinity_enclosure',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_OUT_OF_RANGE_BOUNDARY_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_out_of_range_boundary',
    'external_hypotheses': (),
    'checked_facts': (
        'overflow_value_rational_holds',
        'finite_upper_bound_computed',
        'overflow_condition_holds',
        'no_finite_enclosure_holds',
        'underflow_value_rational_holds',
        'subnormal_step_computed',
        'underflow_scaled_positive',
        'underflow_scaled_lt_one',
        'underflow_down_exponent_zero_holds',
        'underflow_up_exponent_zero_holds',
        'underflow_down_mantissa_zero',
        'underflow_up_mantissa_one',
        'underflow_bits_encoded',
        'underflow_down_kind_matches',
        'underflow_up_kind_matches',
        'underflow_endpoints_decode',
        'underflow_down_le_value',
        'underflow_value_le_up',
        'out_of_range_boundary_policy_holds',
    ),
    'excluded_claims': _BINARY64_OUT_OF_RANGE_BOUNDARY_NON_CLAIMS,
    'conclusion': (
        'binary64_out_of_range_finite_boundary_and_subnormal_underflow_bracket'
    ),
}


def binary64_out_of_range_boundary_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 finite-boundary core."""
    return dict(_BINARY64_OUT_OF_RANGE_BOUNDARY_SPEC)


# WP-3 slice 3d3: confirmed exclusion of exponent=2047 from the positive
# finite decode domain and a syntactic zero/nonzero reserved-pattern tag.
# The retained base is ``_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS`` minus
# ``division_support``, as in the accepted 3c4, 3d1 and 3d2 slices. The 3d2
# slice-specific tokens are retained and four IEEE infinity/NaN semantics
# tokens are added; no previous non-claim is removed or restored.
_BINARY64_INFINITY_NAN_EXCLUSION_NON_CLAIMS: Tuple[str, ...] = (
    (
        'verified_compiled_kernel',
        'IEEE_754_rounding',
        'Cython_extension_conformance',
        'verified_libm_conformance',
        'compiled_fenv_conformance',
        'compiled_binary64_conformance',
        'transcendental_operations',
        'integer_power_support',
        'machine_checked_mean_value_theorem',
        'compiled_kernel_verification',
    )
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'full_binary64_multiplication',
        'full_binary64_division',
        'cross_binade_renormalization',
        'binary64_exact_product',
        'binary64_exact_quotient',
        'binary64_exact_subnormal',
        'normal_subnormal_transition',
        'overflow_underflow_policy',
        'overflow_exception_model',
        'underflow_exception_model',
        'infinity_substitution',
        'NaN_infinity_enclosure',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
        'IEEE_754_infinity_nan_conformance',
        'signed_infinity_semantics',
        'quiet_signaling_nan_distinction',
        'nan_payload_semantics',
        'invalid_operation_exception',
        'nan_comparison_semantics',
    )
)


_BINARY64_INFINITY_NAN_EXCLUSION_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_infinity_nan_exclusion',
    'external_hypotheses': (),
    'checked_facts': (
        'reserved_bits_parsed',
        'sign_positive_holds',
        'exponent_reserved_holds',
        'mantissa_field_holds',
        'non_finite_tag_matches',
        'finite_domain_excluded',
        'infinity_classification_holds',
        'nan_classification_holds',
        'no_rational_decode_claim_holds',
        'binary64_infinity_nan_exclusion_holds',
    ),
    'excluded_claims': _BINARY64_INFINITY_NAN_EXCLUSION_NON_CLAIMS,
    'conclusion': 'binary64_infinity_nan_reserved_pattern_exclusion',
}


def binary64_infinity_nan_exclusion_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the reserved-pattern exclusion."""
    return dict(_BINARY64_INFINITY_NAN_EXCLUSION_SPEC)


# WP-3 slice 3e: machine-checked independence of the declared checker from an
# abstract compiled context. The accepted 3d3 non-claims are retained and six
# fenv/compiled-interface non-claims are appended. The theorem models finite
# tags only; it does not verify, observe or implement a process fenv, an
# exception flag model, LLVM/Cython code or a concrete double link.


def _plain_exact_builtin_wire(
    value: Any,
    key_error: str,
    value_error: str,
) -> Any:
    """Normalize certificate wire data to exact built-in Python values.

    Subclasses of ``dict``, ``list``, ``tuple``, ``str``, ``int``, ``bool`` or
    ``float`` can override containment, equality and comparison operators; a
    mutable view whose canonical digest agrees with hidden values must never
    decide acceptance. Unknown fields keep their plain built-in values and are
    ignored by each slice's fact recomputation. This is the normalizer
    introduced by the GATE-3 checker-wire remediation.
    """
    if type(value) is dict:
        plain: Dict[str, Any] = {}
        for key in dict.keys(value):
            if type(key) is not str:
                raise ValueError(key_error)
            plain[key] = _plain_exact_builtin_wire(
                dict.__getitem__(value, key), key_error, value_error
            )
        return plain
    if type(value) is list:
        return [
            _plain_exact_builtin_wire(
                list.__getitem__(value, index), key_error, value_error
            )
            for index in range(len(value))
        ]
    if type(value) is tuple:
        return tuple(
            _plain_exact_builtin_wire(
                tuple.__getitem__(value, index), key_error, value_error
            )
            for index in range(len(value))
        )
    if type(value) in (bool, int, float, str, type(None)):
        return value
    raise ValueError(value_error)


def _plain_binary64_checker_wire(value: Any) -> Any:
    """Normalize binary64 certificate wire data to exact built-ins.

    Used by every binary64 checker. Subclasses of ``dict``, ``list``, ``tuple``,
    ``str``, ``int`` or ``bool`` can override containment, equality and
    comparison operators; a mutable view whose canonical digest agrees with
    hidden values must never decide acceptance. Unknown fields keep their
    plain built-in values and are ignored by each slice's fact recomputation.
    """
    return _plain_exact_builtin_wire(
        value,
        'binary64 wire keys must be plain strings',
        'binary64 checker inputs must use plain built-in wire values',
    )


_BINARY64_CHECKER_FENV_FORBIDDEN_FIELDS: Tuple[str, ...] = (
    'fenv',
    'rounding_mode',
    'roundingMode',
    'exception_flags',
    'exception_flag',
    'exceptionFlags',
    'compiled_context',
    'llvm_context',
    'cython_context',
    'interfaceTag',
    'value',
    'finite_value',
    'rational_value',
    'decode',
    'real_double',
    'float_value',
)
_BINARY64_CHECKER_FENV_SIDE_FIELDS = frozenset(
    ('fenv', 'rounding_mode', 'roundingMode', 'exception_flags',
     'exception_flag', 'exceptionFlags')
)
_BINARY64_CHECKER_COMPILED_FIELDS = frozenset(
    ('compiled_context', 'llvm_context', 'cython_context', 'interfaceTag')
)
_BINARY64_CHECKER_NUMERIC_DECODE_FIELDS = frozenset(
    ('value', 'finite_value', 'rational_value', 'decode', 'real_double',
     'float_value')
)
_BINARY64_CHECKER_FENV_INDEPENDENCE_NON_CLAIMS: Tuple[str, ...] = (
    _BINARY64_INFINITY_NAN_EXCLUSION_NON_CLAIMS
    + (
        'verified_process_fenv_independence',
        'LLVM_Cython_implementation_contract',
        'observed_exception_flags',
        'observed_process_rounding_mode',
        'real_double_link',
        'compiled_interface_conformance',
    )
)

_BINARY64_CHECKER_FENV_INDEPENDENCE_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_checker_fenv_independence',
    'external_hypotheses': (),
    'checked_facts': (
        'bits_parsed',
        'declared_verdict_parsed',
        'pure_wire_fields_only',
        'reserved_pattern_verdict_recomputed',
        'declared_verdict_matches',
        'no_fenv_fields',
        'no_compiled_context_fields',
        'no_numeric_decode_fields',
        'context_independence_recorded',
        'binary64_checker_fenv_independence_holds',
    ),
    'excluded_claims': _BINARY64_CHECKER_FENV_INDEPENDENCE_NON_CLAIMS,
    'conclusion': 'binary64_checker_fenv_independence',
}


def binary64_checker_fenv_independence_spec_facts() -> Dict[str, Any]:
    """Return the public specification of checker fenv independence."""
    return dict(_BINARY64_CHECKER_FENV_INDEPENDENCE_SPEC)


_BINARY64_CHECKER_KNOWN_INPUT_KEYS = frozenset(
    tuple(_BINARY64_CHECKER_FENV_INDEPENDENCE_SPEC)
    + ('bits', 'declared_verdict')
    + tuple(_BINARY64_CHECKER_FENV_INDEPENDENCE_SPEC['checked_facts'])
    + tuple(_BINARY64_CHECKER_FENV_FORBIDDEN_FIELDS)
)
_BINARY64_CHECKER_KNOWN_BIT_KEYS = frozenset(
    ('sign', 'exponent', 'mantissa')
    + tuple(_BINARY64_CHECKER_FENV_FORBIDDEN_FIELDS)
)


def _plain_binary64_checker_bits(value: Any) -> Any:
    """Normalize only the declared bit fields; ignore unknown bit keys."""
    if type(value) is not dict:
        return _plain_binary64_checker_wire(value)
    plain: Dict[str, Any] = {}
    for key in dict.keys(value):
        if type(key) is not str or key not in _BINARY64_CHECKER_KNOWN_BIT_KEYS:
            continue
        plain[key] = _plain_binary64_checker_wire(
            dict.__getitem__(value, key)
        )
    return plain


def _plain_binary64_checker_inputs(value: Any) -> Any:
    """Normalize only contract and forbidden fields; ignore unknown fields."""
    if type(value) is not dict:
        return _plain_binary64_checker_wire(value)
    plain: Dict[str, Any] = {}
    for key in dict.keys(value):
        if (
            type(key) is not str or
            key not in _BINARY64_CHECKER_KNOWN_INPUT_KEYS
        ):
            continue
        item = dict.__getitem__(value, key)
        if key == 'bits':
            plain[key] = _plain_binary64_checker_bits(item)
        else:
            plain[key] = _plain_binary64_checker_wire(item)
    return plain


def _plain_exact_builtin_envelope(
    certificate: Any,
    expected_inputs_hash: Optional[str],
) -> Tuple[Optional[Certificate], Optional[str], Tuple[str, ...]]:
    """Read envelope fields once and require exact built-in types.

    A ``str`` subclass with overridden equality can make the shared envelope
    checker accept a foreign checker version or a stale hash, and a mapping
    subclass can hide the real proof inputs. Every checker hardened after the
    GATE-3 finding validates these fields before delegating to
    ``check_certificate``.
    """
    claim = getattr(certificate, 'claim', None)
    checker_version = getattr(certificate, 'checker_version', None)
    inputs_hash = getattr(certificate, 'inputs_hash', None)
    proof = getattr(certificate, 'proof', None)
    expected = expected_inputs_hash
    errors: List[str] = []
    for field, value in (
        ('claim', claim),
        ('checker_version', checker_version),
        ('inputs_hash', inputs_hash),
    ):
        if type(value) is not str:
            errors.append(
                f'certificate {field} must be a plain built-in string'
            )
    if type(proof) is not dict:
        errors.append('certificate proof must be a plain built-in dictionary')
    if expected is not None and type(expected) is not str:
        errors.append('expected_inputs_hash must be a plain built-in string')
    if errors:
        return None, None, tuple(errors)
    clean = Certificate(
        claim=claim,
        proof=proof,
        checker_version=checker_version,
        inputs_hash=inputs_hash,
    )
    return clean, expected, ()


def _plain_binary64_checker_envelope(
    certificate: Any,
    expected_inputs_hash: Optional[str],
) -> Tuple[Optional[Certificate], Optional[str], Tuple[str, ...]]:
    """Require exact built-in envelope fields on any binary64 certificate."""
    return _plain_exact_builtin_envelope(certificate, expected_inputs_hash)


def _binary64_normalized_facts(function):
    """Recompute binary64 facts only from exact built-in wire values."""
    @wraps(function)
    def normalized(inputs):
        try:
            plain_inputs = _plain_binary64_checker_wire(inputs)
        except ValueError as error:
            return {'errors': (str(error),)}
        return function(plain_inputs)
    del normalized.__wrapped__
    return normalized


def _binary64_normalized_checker(function):
    """Validate envelope and wire types before any binary64 checker runs."""
    @wraps(function)
    def normalized(certificate, expected_inputs_hash=None):
        clean, expected, errors = _plain_binary64_checker_envelope(
            certificate, expected_inputs_hash
        )
        if errors:
            return CertificateCheck(False, errors, False)
        assert clean is not None
        try:
            plain_inputs = _plain_binary64_checker_wire(
                dict.__getitem__(clean.proof, 'inputs')
            )
        except (KeyError, ValueError) as error:
            return CertificateCheck(False, (str(error),), False)
        plain_proof = dict(clean.proof)
        plain_proof['inputs'] = plain_inputs
        clean = Certificate(
            claim=clean.claim,
            proof=plain_proof,
            checker_version=clean.checker_version,
            inputs_hash=clean.inputs_hash,
        )
        return function(clean, expected)
    del normalized.__wrapped__
    return normalized


# This Stage 2 slice adds explicit empty/NaI states and the five-decoration
# minimum rule for the rational Kaucher product only. Other decorated
# operations and exception-flag execution remain outside the core.
_DECORATED_MUL_BOUNDARY_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_decorated_kernel_support',
        'decorated_non_multiplication_operations',
        'exception_flag_execution',
    )
)


_DECORATED_MUL_BOUNDARY_SPEC: Dict[str, Any] = {
    'theorem_name': 'decorated_mul_boundary_policy',
    'external_hypotheses': (),
    'checked_facts': (
        'left_state_decoded',
        'right_state_decoded',
        'empty_absorbing_holds',
        'nai_absorbing_holds',
        'ill_decoration_holds',
        'decoration_min_rule_holds',
        'product_result_matches',
        'decorated_mul_boundary_policy_holds',
    ),
    'excluded_claims': _DECORATED_MUL_BOUNDARY_NON_CLAIMS + (
        'point_value_enclosure',
        'dag_evaluation_enclosure',
        'solution_set_enclosure',
        'optimal_or_sharp_enclosure',
        'global_range_optimality',
    ),
    'conclusion': (
        'empty_nai_and_decoration_boundary_policy_for_rational_kaucher_product'
    ),
}


def decorated_mul_boundary_policy_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the decorated-product core."""
    return dict(_DECORATED_MUL_BOUNDARY_SPEC)


def _is_dyadic(value: Fraction) -> bool:
    """Return whether a rational has a power-of-two denominator."""
    denominator = value.denominator
    return denominator & (denominator - 1) == 0


def _rational_interval_subtract(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    return _kaucher_add(left, _proper_interval_negate(right))


def _rational_dual_expression_dag(
    node: Any,
    box: Sequence[Tuple[Fraction, Fraction]],
) -> Optional[Tuple[Tuple[Fraction, Fraction], List[Tuple[Fraction, Fraction]]]]:
    """Evaluate a DAG together with exact interval partial derivatives."""
    if not isinstance(node, dict):
        return None
    zero = (Fraction(0), Fraction(0))
    kind = node.get('kind')
    if kind == 'constant':
        value = _rational_kaucher_pair(node.get('endpoints'))
        if value is None:
            return None
        return value, [zero for _ in box]
    if kind == 'variable':
        index = node.get('index')
        if isinstance(index, bool) or not isinstance(index, int):
            return None
        if index < 0 or index >= len(box):
            return None
        partials = [zero for _ in box]
        partials[index] = (Fraction(1), Fraction(1))
        return box[index], partials
    if kind == 'unary':
        if node.get('operation') != 'negation':
            return None
        operand = _rational_dual_expression_dag(node.get('operand'), box)
        if operand is None:
            return None
        value, partials = operand
        return _proper_interval_negate(value), [
            _proper_interval_negate(partial) for partial in partials
        ]
    if kind != 'binary':
        return None
    operation = node.get('operation')
    if operation not in _EXPRESSION_BINARY_OPERATIONS:
        return None
    left = _rational_dual_expression_dag(node.get('left'), box)
    right = _rational_dual_expression_dag(node.get('right'), box)
    if left is None or right is None:
        return None
    left_value, left_partials = left
    right_value, right_partials = right
    if left_value[0] > left_value[1] or right_value[0] > right_value[1]:
        return None
    if operation == 'addition':
        return (
            _kaucher_add(left_value, right_value),
            [
                _kaucher_add(left_partials[i], right_partials[i])
                for i in range(len(box))
            ],
        )
    if operation == 'subtraction':
        return (
            _rational_interval_subtract(left_value, right_value),
            [
                _rational_interval_subtract(left_partials[i], right_partials[i])
                for i in range(len(box))
            ],
        )
    if operation == 'multiplication':
        value = _proper_interval_mul(left_value, right_value)
        return value, [
            _kaucher_add(
                _proper_interval_mul(left_value, right_partials[i]),
                _proper_interval_mul(right_value, left_partials[i]),
            )
            for i in range(len(box))
        ]
    if operation == 'division':
        value = _proper_interval_div(left_value, right_value)
        if value is None:
            return None
        return value, [
            _proper_interval_div(
                _rational_interval_subtract(
                    left_partials[i], _proper_interval_mul(value, right_partials[i])
                ),
                right_value,
            )
            for i in range(len(box))
        ]
    exponent_value = right_value
    exponent = exponent_value[0]
    if (
        exponent_value[0] != exponent_value[1]
        or exponent.denominator != 1
        or exponent < 0
    ):
        return None
    integer_exponent = int(exponent)
    value = _proper_interval_power(left_value, integer_exponent)
    if value is None:
        return None
    if integer_exponent == 0:
        return value, [zero for _ in box]
    factor = _proper_interval_mul(
        _proper_interval_power(left_value, integer_exponent - 1),
        (exponent, exponent),
    )
    return value, [
        _proper_interval_mul(factor, left_partials[i]) for i in range(len(box))
    ]


def _rational_vertex_slope(
    dag: Any,
    box: Sequence[Tuple[Fraction, Fraction]],
    index: int,
    derivative: Tuple[Fraction, Fraction],
) -> Optional[Tuple[Fraction, Fraction]]:
    """Recompute one coordinate slope from exact vertex evaluations."""
    bound = box[index]
    if bound[0] == bound[1]:
        return derivative
    width = bound[1] - bound[0]
    other_indices = [other for other in range(len(box)) if other != index]
    candidates = [derivative]
    for endpoint_choices in product((0, 1), repeat=len(other_indices)):
        lower_bindings = [
            (endpoint, endpoint) for endpoint, _ in box
        ]
        upper_bindings = [
            (endpoint, endpoint) for endpoint, _ in box
        ]
        for other_index, endpoint_choice in zip(other_indices, endpoint_choices):
            lower_bindings[other_index] = (box[other_index][endpoint_choice],) * 2
            upper_bindings[other_index] = (box[other_index][endpoint_choice],) * 2
        lower_bindings[index] = (bound[0], bound[0])
        upper_bindings[index] = (bound[1], bound[1])
        lower_value = _evaluate_rational_expression_dag(dag, lower_bindings)
        upper_value = _evaluate_rational_expression_dag(dag, upper_bindings)
        if lower_value is None or upper_value is None:
            return None
        numerator = _rational_interval_subtract(upper_value, lower_value)
        candidate = _proper_interval_div(numerator, (width, width))
        if candidate is None:
            return None
        candidates.append(candidate)
    return min(item[0] for item in candidates), max(item[1] for item in candidates)


def _validate_rational_dag_divisors(
    node: Any,
    box: Sequence[Tuple[Fraction, Fraction]],
) -> bool:
    """Return whether every division operand is separated from zero."""
    if not isinstance(node, dict):
        return False
    kind = node.get('kind')
    if kind in ('constant', 'variable'):
        return _evaluate_rational_expression_dag(node, box) is not None
    if kind == 'unary':
        return _validate_rational_dag_divisors(node.get('operand'), box)
    if kind != 'binary':
        return False
    if not (
        _validate_rational_dag_divisors(node.get('left'), box)
        and _validate_rational_dag_divisors(node.get('right'), box)
    ):
        return False
    if node.get('operation') != 'division':
        return True
    divisor = _evaluate_rational_expression_dag(node.get('right'), box)
    return divisor is not None and not (divisor[0] <= 0 <= divisor[1])


def expression_form_proof_facts(inputs: Any, claim: str) -> Dict[str, Any]:
    """Recompute one centered, slope or bicentric form from exact rational inputs."""
    errors: List[str] = []
    specification = _EXPRESSION_FORM_SPECS.get(claim)
    if specification is None:
        return {'errors': ['unknown expression form claim']}
    if not isinstance(inputs, dict):
        return {'errors': ['expression form inputs must be a dictionary']}

    form = specification['form']
    if inputs.get('form') != form:
        errors.append('form does not match the claim')
    dag = inputs.get('dag')
    if not isinstance(dag, dict):
        errors.append('expression DAG must be a dictionary')
    box = _rational_bounds(inputs.get('box'))
    if box is None:
        errors.append('box has the wrong shape')
    center = None
    second_center = None
    use_slopes = inputs.get('use_slopes', False)
    if not isinstance(use_slopes, bool):
        errors.append('use_slopes must be a boolean')
    if box is not None:
        center = _rational_vector(inputs.get('center'), len(box))
        if center is None:
            errors.append('center has the wrong shape')
        if claim == EXPRESSION_BICENTRIC_FORM_CLAIM:
            second_center = _rational_vector(inputs.get('second_center'), len(box))
            if second_center is None:
                errors.append('second center has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert box is not None and center is not None
    assert use_slopes is not None
    if claim == EXPRESSION_BICENTRIC_FORM_CLAIM:
        assert second_center is not None

    for index, bound in enumerate(box):
        if bound[0] > bound[1]:
            errors.append(f'box coordinate {index} is not a proper interval')
        elif not (_is_dyadic(bound[0]) and _is_dyadic(bound[1])):
            errors.append(f'box coordinate {index} is not dyadic')
    for name, point in (('center', center), ('second center', second_center)):
        if point is None:
            continue
        for index, coordinate in enumerate(point):
            if not _is_dyadic(coordinate):
                errors.append(f'{name} coordinate {index} is not dyadic')
            elif not (box[index][0] <= coordinate <= box[index][1]):
                errors.append(f'{name} does not belong to the box')
    if errors:
        return {'errors': tuple(errors)}
    if not _validate_rational_dag_divisors(dag, box):
        return {'errors': ['division by an interval containing zero is not certified']}

    exact_values = []
    jacobian = None
    points = [center] if second_center is None else [center, second_center]
    for point in points:
        point_bindings = [(coordinate, coordinate) for coordinate in point]
        value_at_center = _evaluate_rational_expression_dag(dag, point_bindings)
        dual = _rational_dual_expression_dag(dag, box)
        if value_at_center is None or dual is None:
            return {'errors': ['expression DAG is outside the rational fragment']}
        _, partials = dual
        if jacobian is None:
            jacobian = tuple(partials)
        if form == 'centered' or (
            form == 'bicentric' and not bool(inputs.get('use_slopes', False))
        ):
            coefficients = partials
        else:
            coefficients = []
            for index in range(len(box)):
                slope = _rational_vertex_slope(dag, box, index, partials[index])
                if slope is None:
                    return {'errors': ['vertex slopes cannot be recomputed exactly']}
                coefficients.append(slope)
        result = value_at_center
        for index, coefficient in enumerate(coefficients):
            deviation = _rational_interval_subtract(box[index], point_bindings[index])
            result = _kaucher_add(result, _proper_interval_mul(coefficient, deviation))
        exact_values.append(result)

    if second_center is not None:
        lower = max(item[0] for item in exact_values)
        upper = min(item[1] for item in exact_values)
        if lower > upper:
            return {'errors': ['bicentric centered enclosures do not intersect']}
        exact = (lower, upper)
    else:
        exact = exact_values[0]

    observed = _rational_kaucher_pair(inputs.get('observed_value'))
    if observed is None:
        errors.append('observed form value has the wrong shape')
        return {'errors': tuple(errors)}
    conforms = bool(observed[0] <= exact[0] and exact[1] <= observed[1])
    return {
        'errors': (),
        'form': form,
        'exact': exact,
        'jacobian': jacobian,
        'observed': observed,
        'conforms': conforms,
    }


def check_expression_form_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute a centered, slope or bicentric form from its serialized proof."""
    claim = getattr(certificate, 'claim', None)
    envelope = check_certificate(certificate, claim, expected_inputs_hash)
    errors: List[str] = list(envelope.errors)
    if claim not in _EXPRESSION_FORM_SPECS:
        errors.append('unknown expression form claim')
    if not envelope.is_valid or claim not in _EXPRESSION_FORM_SPECS:
        return CertificateCheck(False, tuple(errors), False)

    specification = _EXPRESSION_FORM_SPECS[claim]
    inputs = certificate.proof['inputs']
    facts = expression_form_proof_facts(inputs, claim)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    for field in ('external_hypotheses', 'checked_facts', 'excluded_claims'):
        declared = getattr(certificate, field, None)
        expected = tuple(specification[field])
        if not isinstance(declared, (list, tuple)) or tuple(declared) != expected:
            errors.append(f'{field} does not match the form specification')
    if getattr(certificate, 'conclusion', None) != specification['conclusion']:
        errors.append('conclusion does not match the form specification')
    if _rational_kaucher_pair(getattr(certificate, 'exact_value', None)) != facts['exact']:
        errors.append('exact value does not match the recomputed form')
    claimed_jacobian = _rational_bounds(getattr(certificate, 'jacobian_value', None))
    if claimed_jacobian is None or tuple(claimed_jacobian) != tuple(facts['jacobian']):
        errors.append('jacobian does not match the recomputed partial derivatives')
    if _rational_kaucher_pair(getattr(certificate, 'observed_value', None)) != facts['observed']:
        errors.append('observed value does not match the proof inputs')

    return CertificateCheck(not errors, tuple(errors), bool(facts['conforms']))


def _validate_polynomial_rational_dag(node: Any) -> bool:
    """Return whether a serialized DAG uses only proper polynomial nodes."""
    if not isinstance(node, dict):
        return False
    kind = node.get('kind')
    if kind == 'constant':
        value = _rational_kaucher_pair(node.get('endpoints'))
        return value is not None and value[0] <= value[1]
    if kind == 'variable':
        index = node.get('index')
        return isinstance(index, int) and not isinstance(index, bool) and index >= 0
    if kind == 'unary':
        return node.get('operation') == 'negation' and _validate_polynomial_rational_dag(
            node.get('operand')
        )
    if kind == 'binary':
        if node.get('operation') not in (
            'addition',
            'subtraction',
            'multiplication',
        ):
            return False
        return _validate_polynomial_rational_dag(
            node.get('left')
        ) and _validate_polynomial_rational_dag(node.get('right'))
    return False


def _polynomial_rational_dag_uses_variable(node: Any) -> bool:
    """Return whether a serialized DAG contains a variable node.

    Malformed nodes are reported conservatively as variable-dependent so that
    the caller can reject them independently of the box dimension.
    """
    if not isinstance(node, dict):
        return True
    kind = node.get('kind')
    if kind == 'constant':
        return False
    if kind == 'variable':
        return True
    if kind == 'unary':
        return _polynomial_rational_dag_uses_variable(node.get('operand'))
    if kind == 'binary':
        return _polynomial_rational_dag_uses_variable(
            node.get('left')
        ) or _polynomial_rational_dag_uses_variable(node.get('right'))
    return True


def _rational_bounds_allowing_empty(
    value: Any,
) -> Optional[List[Tuple[Fraction, Fraction]]]:
    """Parse a rational box, accepting the zero-dimensional empty box."""
    if not isinstance(value, (list, tuple)):
        return None
    bounds: List[Tuple[Fraction, Fraction]] = []
    for pair in value:
        parsed = _rational_vector(pair, 2)
        if parsed is None:
            return None
        bounds.append((parsed[0], parsed[1]))
    return bounds


def expression_polynomial_core_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute rational polynomial DAG values on an inner and outer box."""
    errors: List[str] = []
    if not isinstance(inputs, dict):
        return {'errors': ('expression polynomial core inputs must be a dictionary',)}
    dag = inputs.get('dag')
    inner_box = _rational_bounds_allowing_empty(inputs.get('inner_box'))
    outer_box = _rational_bounds_allowing_empty(inputs.get('outer_box'))
    if not isinstance(dag, dict):
        errors.append('expression DAG must be a dictionary')
    if inner_box is None:
        errors.append('inner box has the wrong shape')
    if outer_box is None:
        errors.append('outer box has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert inner_box is not None and outer_box is not None
    if len(inner_box) != len(outer_box):
        errors.append('boxes must have the same dimension')
        return {'errors': tuple(errors)}
    if not inner_box and _polynomial_rational_dag_uses_variable(dag):
        errors.append('variable DAG requires a nonempty box')
        return {'errors': tuple(errors)}
    for index, (inner, outer) in enumerate(zip(inner_box, outer_box)):
        if inner[0] > inner[1]:
            errors.append(f'inner box coordinate {index} is not proper')
        if outer[0] > outer[1]:
            errors.append(f'outer box coordinate {index} is not proper')
        elif outer[0] > inner[0] or inner[1] > outer[1]:
            errors.append(f'inner box is not included in outer box coordinate {index}')
    if not _validate_polynomial_rational_dag(dag):
        errors.append('DAG is outside the proper rational polynomial fragment')
    if errors:
        return {'errors': tuple(errors)}

    inner_value = _evaluate_rational_expression_dag(dag, inner_box)
    outer_value = _evaluate_rational_expression_dag(dag, outer_box)
    if inner_value is None:
        errors.append('expression DAG cannot be evaluated on the inner box')
    if outer_value is None:
        errors.append('expression DAG cannot be evaluated on the outer box')
    if errors:
        return {'errors': tuple(errors)}
    assert inner_value is not None and outer_value is not None
    inclusion_preserved = bool(
        outer_value[0] <= inner_value[0] and inner_value[1] <= outer_value[1]
    )
    return {
        'errors': (),
        'inner_value': inner_value,
        'outer_value': outer_value,
        'inclusion_preserved': inclusion_preserved,
    }


def check_expression_polynomial_core_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean rational polynomial DAG inclusion core in Python."""
    envelope = check_certificate(
        certificate, EXPRESSION_POLYNOMIAL_CORE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _EXPRESSION_POLYNOMIAL_CORE_SPEC, errors
    )
    for field in (
        'inner_box_proper',
        'outer_box_proper',
        'inner_box_included_in_outer_box',
        'constant_intervals_proper',
        'dag_uses_only_polynomial_operations',
        'inner_value_recomputed',
        'outer_value_recomputed',
        'value_inclusion_recomputed',
    ):
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the polynomial core contract')
    facts = expression_polynomial_core_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _rational_kaucher_pair(inputs.get('inner_value')) != facts['inner_value']:
        errors.append('inner value does not match the recomputed DAG evaluation')
    if _rational_kaucher_pair(inputs.get('outer_value')) != facts['outer_value']:
        errors.append('outer value does not match the recomputed DAG evaluation')
    if inputs.get('inclusion_preserved') is not facts['inclusion_preserved']:
        errors.append('inclusion flag does not match the recomputed enclosure relation')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['inclusion_preserved'])
    )


def interval_subdistributivity_core_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute proper rational interval subdistributivity endpoints."""
    errors: List[str] = []
    if not isinstance(inputs, dict):
        return {
            'errors': ('interval subdistributivity inputs must be a dictionary',)
        }
    left = _rational_kaucher_pair(inputs.get('left_endpoints'))
    right_left = _rational_kaucher_pair(inputs.get('right_left_endpoints'))
    right_right = _rational_kaucher_pair(inputs.get('right_right_endpoints'))
    named = (
        ('left', left),
        ('right left', right_left),
        ('right right', right_right),
    )
    for name, pair in named:
        if pair is None:
            errors.append(f'{name} endpoints have the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right_left is not None and right_right is not None
    for name, pair in named:
        assert pair is not None
        if pair[0] > pair[1]:
            errors.append(f'{name} interval is not proper')
    if errors:
        return {'errors': tuple(errors)}

    sum_endpoints = (
        right_left[0] + right_right[0],
        right_left[1] + right_right[1],
    )
    composite_product = _ir_binary_result('mul', left, sum_endpoints)
    left_product = _ir_binary_result('mul', left, right_left)
    right_product = _ir_binary_result('mul', left, right_right)
    for name, pair in (
        ('composite product', composite_product),
        ('left product', left_product),
        ('right product', right_product),
    ):
        if pair is None:
            errors.append(f'{name} endpoints cannot be recomputed')
    if errors:
        return {'errors': tuple(errors)}
    assert composite_product is not None
    assert left_product is not None and right_product is not None
    product_sum = (
        left_product[0] + right_product[0],
        left_product[1] + right_product[1],
    )
    return {
        'errors': (),
        'sum_endpoints': sum_endpoints,
        'left_product': left_product,
        'right_product': right_product,
        'product_sum': product_sum,
        'composite_product': composite_product,
        'inclusion_preserved': _kaucher_subset(composite_product, product_sum),
    }


def check_interval_subdistributivity_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean rational interval subdistributivity core in Python."""
    envelope = check_certificate(
        certificate, INTERVAL_SUBDISTRIBUTIVITY_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _INTERVAL_SUBDISTRIBUTIVITY_SPEC, errors
    )
    for field in _INTERVAL_SUBDISTRIBUTIVITY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the subdistributivity contract')
    facts = interval_subdistributivity_core_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    comparisons = (
        ('sum_endpoints', 'sum_endpoints'),
        ('left_product_endpoints', 'left_product'),
        ('right_product_endpoints', 'right_product'),
        ('product_sum_endpoints', 'product_sum'),
        ('composite_product_endpoints', 'composite_product'),
    )
    for field, key in comparisons:
        if _rational_kaucher_pair(inputs.get(field)) != facts[key]:
            errors.append(f'{field} does not match the recomputed endpoints')
    if inputs.get('inclusion_preserved') is not facts['inclusion_preserved']:
        errors.append('inclusion flag does not match the recomputed enclosure relation')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['inclusion_preserved'])
    )


def polynomial_dag_width_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute rational polynomial DAG widths on inner and outer boxes."""
    core_facts = expression_polynomial_core_facts(inputs)
    if core_facts['errors']:
        return {'errors': core_facts['errors']}
    inner_value = core_facts['inner_value']
    outer_value = core_facts['outer_value']
    inner_width = inner_value[1] - inner_value[0]
    outer_width = outer_value[1] - outer_value[0]
    return {
        'errors': (),
        'inner_value': inner_value,
        'outer_value': outer_value,
        'inclusion_preserved': core_facts['inclusion_preserved'],
        'inner_width': inner_width,
        'outer_width': outer_width,
        'width_monotonicity_preserved': inner_width <= outer_width,
    }


def check_polynomial_dag_width_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean polynomial DAG width monotonicity core in Python."""
    envelope = check_certificate(
        certificate, POLYNOMIAL_DAG_WIDTH_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _POLYNOMIAL_DAG_WIDTH_SPEC, errors
    )
    for field in _POLYNOMIAL_DAG_WIDTH_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the width monotonicity contract')
    facts = polynomial_dag_width_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _rational_kaucher_pair(inputs.get('inner_value')) != facts['inner_value']:
        errors.append('inner value does not match the recomputed DAG evaluation')
    if _rational_kaucher_pair(inputs.get('outer_value')) != facts['outer_value']:
        errors.append('outer value does not match the recomputed DAG evaluation')
    if inputs.get('inclusion_preserved') is not facts['inclusion_preserved']:
        errors.append('inclusion flag does not match the recomputed enclosure relation')
    if _fraction(inputs.get('inner_width')) != facts['inner_width']:
        errors.append('inner width does not match the recomputed DAG value')
    if _fraction(inputs.get('outer_width')) != facts['outer_width']:
        errors.append('outer width does not match the recomputed DAG value')
    if (
        inputs.get('width_monotonicity_preserved')
        is not facts['width_monotonicity_preserved']
    ):
        errors.append('width monotonicity flag does not match the recomputed widths')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['width_monotonicity_preserved'])
    )


def _rational_point(value: Any) -> Optional[List[Fraction]]:
    """Parse a finite rational point."""
    if not isinstance(value, (list, tuple)):
        return None
    point: List[Fraction] = []
    for coordinate in value:
        parsed = _fraction(coordinate)
        if parsed is None:
            return None
        point.append(parsed)
    return point


def split_refinement_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute a one-step split refinement enclosure for a polynomial DAG."""
    errors: List[str] = []
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'split refinement enclosure inputs must be a dictionary',
            )
        }
    dag = inputs.get('dag')
    parent = _rational_bounds(inputs.get('parent_box'))
    point = _rational_point(inputs.get('point'))
    coordinate = inputs.get('coordinate')
    cut = _fraction(inputs.get('cut'))
    if not isinstance(dag, dict):
        errors.append('expression DAG must be a dictionary')
    if parent is None:
        errors.append('parent box has the wrong shape')
    if point is None:
        errors.append('point has the wrong shape')
    if isinstance(coordinate, bool) or not isinstance(coordinate, int):
        errors.append('split coordinate must be an integer')
    if cut is None:
        errors.append('split cut must be a rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert parent is not None and point is not None and cut is not None
    if coordinate < 0 or coordinate >= len(parent):
        errors.append('split coordinate is outside the parent box')
    if len(point) != len(parent):
        errors.append('point dimension does not match the parent box')
    if not parent or not isinstance(coordinate, int):
        return {'errors': tuple(errors)}
    if errors:
        return {'errors': tuple(errors)}
    for index, (lower, upper) in enumerate(parent):
        if lower > upper:
            errors.append(f'parent box coordinate {index} is not proper')
    if not errors and (
        cut < parent[coordinate][0] or cut > parent[coordinate][1]
    ):
        errors.append('split cut is outside the parent coordinate')
    for index, value in enumerate(point):
        if index < len(parent) and not (
            parent[index][0] <= value <= parent[index][1]
        ):
            errors.append(f'point is outside parent box coordinate {index}')
    if not _validate_polynomial_rational_dag(dag):
        errors.append('DAG is outside the proper rational polynomial fragment')
    if errors:
        return {'errors': tuple(errors)}

    lower_box = list(parent)
    upper_box = list(parent)
    lower_box[coordinate] = (parent[coordinate][0], cut)
    upper_box[coordinate] = (cut, parent[coordinate][1])
    point_box = [(value, value) for value in point]
    point_value = _evaluate_rational_expression_dag(dag, point_box)
    lower_value = _evaluate_rational_expression_dag(dag, lower_box)
    upper_value = _evaluate_rational_expression_dag(dag, upper_box)
    for name, value in (
        ('point value', point_value),
        ('lower value', lower_value),
        ('upper value', upper_value),
    ):
        if value is None:
            errors.append(f'{name} cannot be recomputed')
    if errors:
        return {'errors': tuple(errors)}
    assert point_value is not None and lower_value is not None
    assert upper_value is not None
    hull_value = (
        min(lower_value[0], upper_value[0]),
        max(lower_value[1], upper_value[1]),
    )
    point_in_lower = point[coordinate] <= cut
    point_in_upper = cut <= point[coordinate]
    enclosure_preserved = bool(
        hull_value[0] <= point_value[0] and point_value[1] <= hull_value[1]
    )
    return {
        'errors': (),
        'lower_box': lower_box,
        'upper_box': upper_box,
        'point_value': point_value,
        'lower_value': lower_value,
        'upper_value': upper_value,
        'hull_value': hull_value,
        'point_in_lower': point_in_lower,
        'point_in_upper': point_in_upper,
        'point_in_split': point_in_lower or point_in_upper,
        'enclosure_preserved': enclosure_preserved,
    }


def check_split_refinement_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean split refinement enclosure core in Python."""
    envelope = check_certificate(
        certificate, SPLIT_REFINEMENT_ENCLOSURE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _SPLIT_REFINEMENT_ENCLOSURE_SPEC, errors
    )
    for field in _SPLIT_REFINEMENT_ENCLOSURE_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the split refinement contract')
    facts = split_refinement_enclosure_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _rational_bounds(inputs.get('lower_box')) != facts['lower_box']:
        errors.append('lower box does not match the recomputed split')
    if _rational_bounds(inputs.get('upper_box')) != facts['upper_box']:
        errors.append('upper box does not match the recomputed split')
    comparisons = (
        ('point_value', 'point_value'),
        ('lower_value', 'lower_value'),
        ('upper_value', 'upper_value'),
        ('hull_value', 'hull_value'),
    )
    for field, key in comparisons:
        if _rational_kaucher_pair(inputs.get(field)) != facts[key]:
            errors.append(f'{field} does not match the recomputed endpoints')
    if (
        inputs.get('point_in_split_recomputed')
        is not facts['point_in_split']
    ):
        errors.append('point-in-split flag does not match the recomputed split')
    if inputs.get('enclosure_preserved') is not facts['enclosure_preserved']:
        errors.append('enclosure flag does not match the recomputed hull')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['enclosure_preserved'])
    )


def _rational_box_family(
    value: Any,
) -> Optional[List[List[Tuple[Fraction, Fraction]]]]:
    """Parse a finite family of rational boxes, accepting zero-dimensional boxes."""
    if not isinstance(value, (list, tuple)):
        return None
    family: List[List[Tuple[Fraction, Fraction]]] = []
    for item in value:
        parsed = _rational_bounds_allowing_empty(item)
        if parsed is None:
            return None
        family.append(parsed)
    return family


def multi_box_hull_enclosure_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute a finite-family hull enclosure for a polynomial DAG."""
    errors: List[str] = []
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'multi-box hull enclosure inputs must be a dictionary',
            )
        }
    dag = inputs.get('dag')
    boxes = _rational_box_family(inputs.get('boxes'))
    point = _rational_point(inputs.get('point'))
    member_index = inputs.get('member_index')
    if not isinstance(dag, dict):
        errors.append('expression DAG must be a dictionary')
    if boxes is None:
        errors.append('box family has the wrong shape')
    if point is None:
        errors.append('point has the wrong shape')
    if isinstance(member_index, bool) or not isinstance(member_index, int):
        errors.append('family member index must be an integer')
    if errors:
        return {'errors': tuple(errors)}
    assert boxes is not None and point is not None
    if not boxes:
        errors.append('box family must be nonempty')
    if member_index < 0 or member_index >= len(boxes):
        errors.append('family member index is outside the box family')
    if errors:
        return {'errors': tuple(errors)}
    dimension = len(point)
    for index, box in enumerate(boxes):
        if len(box) != dimension:
            errors.append(f'family box {index} has the wrong dimension')
        for coordinate, (lower, upper) in enumerate(box):
            if lower > upper:
                errors.append(
                    f'family box {index} coordinate {coordinate} is not proper'
                )
    if errors:
        return {'errors': tuple(errors)}
    member_box = boxes[member_index]
    point_in_member = all(
        lower <= value <= upper
        for (lower, upper), value in zip(member_box, point)
    )
    if not point_in_member:
        errors.append('point is outside the selected family box')
    if not _validate_polynomial_rational_dag(dag):
        errors.append('DAG is outside the proper rational polynomial fragment')
    if errors:
        return {'errors': tuple(errors)}

    family_hull = [
        (
            min(box[coordinate][0] for box in boxes),
            max(box[coordinate][1] for box in boxes),
        )
        for coordinate in range(dimension)
    ]
    point_box = [(value, value) for value in point]
    point_value = _evaluate_rational_expression_dag(dag, point_box)
    member_value = _evaluate_rational_expression_dag(dag, member_box)
    hull_value = _evaluate_rational_expression_dag(dag, family_hull)
    for name, value in (
        ('point value', point_value),
        ('member value', member_value),
        ('hull value', hull_value),
    ):
        if value is None:
            errors.append(f'{name} cannot be recomputed')
    if errors:
        return {'errors': tuple(errors)}
    assert point_value is not None and member_value is not None
    assert hull_value is not None
    member_in_hull = bool(
        hull_value[0] <= member_value[0] and member_value[1] <= hull_value[1]
    )
    enclosure_preserved = bool(
        hull_value[0] <= point_value[0] and point_value[1] <= hull_value[1]
    )
    return {
        'errors': (),
        'boxes': boxes,
        'member_index': member_index,
        'family_hull': family_hull,
        'point_value': point_value,
        'member_value': member_value,
        'hull_value': hull_value,
        'point_in_family': True,
        'point_in_member': point_in_member,
        'member_value_in_hull': member_in_hull,
        'enclosure_preserved': enclosure_preserved,
    }


def check_multi_box_hull_enclosure_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean family-hull enclosure core in Python."""
    envelope = check_certificate(
        certificate, MULTI_BOX_HULL_ENCLOSURE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _MULTI_BOX_HULL_ENCLOSURE_SPEC, errors
    )
    for field in _MULTI_BOX_HULL_ENCLOSURE_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the family-hull contract')
    facts = multi_box_hull_enclosure_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _rational_box_family(inputs.get('boxes')) != facts['boxes']:
        errors.append('box family does not match the recomputed family')
    if inputs.get('member_index') != facts['member_index']:
        errors.append('family member index does not match the recomputed index')
    if (
        _rational_bounds_allowing_empty(inputs.get('family_hull'))
        != facts['family_hull']
    ):
        errors.append('family hull does not match the recomputed hull')
    comparisons = (
        ('point_value', 'point_value'),
        ('member_value', 'member_value'),
        ('hull_value', 'hull_value'),
    )
    for field, key in comparisons:
        if _rational_kaucher_pair(inputs.get(field)) != facts[key]:
            errors.append(f'{field} does not match the recomputed endpoints')
    if (
        inputs.get('point_in_family_recomputed')
        is not facts['point_in_family']
    ):
        errors.append('point-in-family flag does not match the recomputed family')
    if (
        inputs.get('point_in_member_recomputed')
        is not facts['point_in_member']
    ):
        errors.append('point-in-member flag does not match the recomputed box')
    if (
        inputs.get('member_value_in_hull_recomputed')
        is not facts['member_value_in_hull']
    ):
        errors.append('member-value flag does not match the recomputed hull')
    if inputs.get('enclosure_preserved') is not facts['enclosure_preserved']:
        errors.append('enclosure flag does not match the recomputed hull')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['enclosure_preserved'])
    )


def interval_width_additivity_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute endpointwise addition and width additivity over rationals."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'interval width additivity inputs must be a dictionary',
            )
        }
    left = _rational_kaucher_pair(inputs.get('left_interval'))
    right = _rational_kaucher_pair(inputs.get('right_interval'))
    errors: List[str] = []
    if left is None:
        errors.append('left interval has the wrong shape')
    if right is None:
        errors.append('right interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None
    if left[0] > left[1] or right[0] > right[1]:
        errors.append('both input intervals must be proper')
        return {'errors': tuple(errors)}
    sum_interval = _kaucher_add(left, right)
    left_width = left[1] - left[0]
    right_width = right[1] - right[0]
    sum_width = sum_interval[1] - sum_interval[0]
    return {
        'errors': (),
        'left_interval': left,
        'right_interval': right,
        'sum_interval': sum_interval,
        'sum_interval_proper': sum_interval[0] <= sum_interval[1],
        'left_width': left_width,
        'right_width': right_width,
        'sum_width': sum_width,
        'width_additivity': sum_width == left_width + right_width,
    }


def check_interval_width_additivity_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean interval width additivity core in Python."""
    envelope = check_certificate(
        certificate, INTERVAL_WIDTH_ADDITIVITY_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _INTERVAL_WIDTH_ADDITIVITY_SPEC, errors
    )
    for field in _INTERVAL_WIDTH_ADDITIVITY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the width additivity contract')
    facts = interval_width_additivity_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    comparisons = (
        ('left_interval', 'left_interval'),
        ('right_interval', 'right_interval'),
        ('sum_interval', 'sum_interval'),
    )
    for field, key in comparisons:
        if _rational_kaucher_pair(inputs.get(field)) != facts[key]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in ('left_width', 'right_width', 'sum_width'):
        if _fraction(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed width')
    if (
        inputs.get('sum_interval_proper_recomputed')
        is not facts['sum_interval_proper']
    ):
        errors.append('sum properness flag does not match the recomputed sum')
    if inputs.get('width_additivity') is not facts['width_additivity']:
        errors.append('width additivity flag does not match the recomputed widths')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['width_additivity'])
    )


def family_hull_monotonicity_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute two finite-family hulls and their endpoint inclusion."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'family hull monotonicity inputs must be a dictionary',
            )
        }
    inner_boxes = _rational_box_family(inputs.get('inner_boxes'))
    outer_boxes = _rational_box_family(inputs.get('outer_boxes'))
    errors: List[str] = []
    if inner_boxes is None:
        errors.append('inner box family has the wrong shape')
    if outer_boxes is None:
        errors.append('outer box family has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert inner_boxes is not None and outer_boxes is not None
    if not inner_boxes:
        errors.append('inner box family must be nonempty')
    if len(inner_boxes) != len(outer_boxes):
        errors.append('box families must have the same cardinality')
    if errors:
        return {'errors': tuple(errors)}
    dimension = len(inner_boxes[0])
    for name, family in (('inner', inner_boxes), ('outer', outer_boxes)):
        for index, box in enumerate(family):
            if len(box) != dimension:
                errors.append(f'{name} family member {index} has the wrong dimension')
    if errors:
        return {'errors': tuple(errors)}
    member_inclusion = all(
        outer_box[coordinate][0] <= inner_box[coordinate][0]
        and inner_box[coordinate][1] <= outer_box[coordinate][1]
        for inner_box, outer_box in zip(inner_boxes, outer_boxes)
        for coordinate in range(dimension)
    )
    inner_hull = [
        (
            min(box[coordinate][0] for box in inner_boxes),
            max(box[coordinate][1] for box in inner_boxes),
        )
        for coordinate in range(dimension)
    ]
    outer_hull = [
        (
            min(box[coordinate][0] for box in outer_boxes),
            max(box[coordinate][1] for box in outer_boxes),
        )
        for coordinate in range(dimension)
    ]
    hull_inclusion = all(
        outer_hull[coordinate][0] <= inner_hull[coordinate][0]
        and inner_hull[coordinate][1] <= outer_hull[coordinate][1]
        for coordinate in range(dimension)
    )
    return {
        'errors': (),
        'inner_boxes': inner_boxes,
        'outer_boxes': outer_boxes,
        'member_inclusion': member_inclusion,
        'inner_hull': inner_hull,
        'outer_hull': outer_hull,
        'hull_inclusion': hull_inclusion,
    }


def check_family_hull_monotonicity_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean family-hull monotonicity core in Python."""
    envelope = check_certificate(
        certificate, FAMILY_HULL_MONOTONICITY_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _FAMILY_HULL_MONOTONICITY_SPEC, errors
    )
    for field in _FAMILY_HULL_MONOTONICITY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the family-hull contract')
    facts = family_hull_monotonicity_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _rational_box_family(inputs.get('inner_boxes')) != facts['inner_boxes']:
        errors.append('inner box family does not match the recomputed family')
    if _rational_box_family(inputs.get('outer_boxes')) != facts['outer_boxes']:
        errors.append('outer box family does not match the recomputed family')
    if (
        _rational_bounds_allowing_empty(inputs.get('inner_hull'))
        != facts['inner_hull']
    ):
        errors.append('inner hull does not match the recomputed hull')
    if (
        _rational_bounds_allowing_empty(inputs.get('outer_hull'))
        != facts['outer_hull']
    ):
        errors.append('outer hull does not match the recomputed hull')
    if (
        inputs.get('member_inclusion_recomputed')
        is not facts['member_inclusion']
    ):
        errors.append('member inclusion flag does not match the recomputed boxes')
    if inputs.get('hull_inclusion') is not facts['hull_inclusion']:
        errors.append('hull inclusion flag does not match the recomputed hulls')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['hull_inclusion'])
    )


def check_family_hull_refinement_monotonicity_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean family-hull refinement monotonicity core in Python.

    This is the certificate checker for
    ``FamilyHullMonotonicity.family_hull_refinement_monotonicity``: it
    verifies that every fine box is included in its assigned coarse box and
    that the recomputed fine hull nests in the recomputed coarse hull. It
    proves no solution-set soundness, optimal width, sequential subdivision
    guarantee or compiled execution; those remain excluded.
    """
    envelope = check_certificate(
        certificate, FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _FAMILY_HULL_REFINEMENT_MONOTONICITY_SPEC, errors
    )
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    ok, _hull, chain_errors = subdivision_refinement_hull_bound(
        inputs.get('coarse_boxes'),
        inputs.get('fine_boxes'),
        inputs.get('assignment'),
    )
    errors.extend(chain_errors)
    if errors:
        return CertificateCheck(False, tuple(errors), ok)
    if inputs.get('refinement_holds') is not True:
        errors.append('refinement hull flag is not true')
    return CertificateCheck(not errors, tuple(errors), not errors)


def _rational_box_included(
    inner: Sequence[Tuple[Fraction, Fraction]],
    outer: Sequence[Tuple[Fraction, Fraction]],
) -> bool:
    """Endpointwise Kaucher inclusion of two rational boxes."""
    if len(inner) != len(outer):
        return False
    return all(
        outer[index][0] <= inner[index][0]
        and inner[index][1] <= outer[index][1]
        for index in range(len(inner))
    )


def box_lattice_laws_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute endpointwise meet, join and the six lattice relations."""
    if not isinstance(inputs, dict):
        return {'errors': ('box lattice law inputs must be a dictionary',)}
    fields = (
        'left_box',
        'right_box',
        'lower_box',
        'upper_box',
        'meet_box',
        'join_box',
    )
    parsed: Dict[str, List[Tuple[Fraction, Fraction]]] = {}
    errors: List[str] = []
    for field in fields:
        value = _rational_bounds_allowing_empty(inputs.get(field))
        if value is None:
            errors.append(f'{field} has the wrong shape')
        else:
            parsed[field] = value
    if errors:
        return {'errors': tuple(errors)}
    dimension = len(parsed['left_box'])
    for field in fields:
        if len(parsed[field]) != dimension:
            errors.append(f'{field} has the wrong dimension')
    if errors:
        return {'errors': tuple(errors)}
    left = parsed['left_box']
    right = parsed['right_box']
    meet_box = [
        (max(left[i][0], right[i][0]), min(left[i][1], right[i][1]))
        for i in range(dimension)
    ]
    join_box = [
        (min(left[i][0], right[i][0]), max(left[i][1], right[i][1]))
        for i in range(dimension)
    ]
    return {
        'errors': (),
        'left_box': left,
        'right_box': right,
        'lower_box': parsed['lower_box'],
        'upper_box': parsed['upper_box'],
        'meet_box': meet_box,
        'join_box': join_box,
        'meet_below_left': _rational_box_included(meet_box, left),
        'meet_below_right': _rational_box_included(meet_box, right),
        'lower_below_meet': _rational_box_included(parsed['lower_box'], meet_box),
        'left_below_join': _rational_box_included(left, join_box),
        'right_below_join': _rational_box_included(right, join_box),
        'join_below_upper': _rational_box_included(join_box, parsed['upper_box']),
    }


def check_box_lattice_laws_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean box lattice law core in Python."""
    envelope = check_certificate(
        certificate, BOX_LATTICE_LAWS_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(inputs, _BOX_LATTICE_LAWS_SPEC, errors)
    for field in _BOX_LATTICE_LAWS_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the box lattice contract')
    facts = box_lattice_laws_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in (
        'left_box',
        'right_box',
        'lower_box',
        'upper_box',
        'meet_box',
        'join_box',
    ):
        if _rational_bounds_allowing_empty(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed box')
    comparisons = (
        ('meet_below_left_recomputed', 'meet_below_left'),
        ('meet_below_right_recomputed', 'meet_below_right'),
        ('lower_below_meet_recomputed', 'lower_below_meet'),
        ('left_below_join_recomputed', 'left_below_join'),
        ('right_below_join_recomputed', 'right_below_join'),
        ('join_below_upper_recomputed', 'join_below_upper'),
    )
    for field, key in comparisons:
        if inputs.get(field) is not facts[key]:
            errors.append(f'{field} does not match the recomputed relation')
    return CertificateCheck(
        not errors,
        tuple(errors),
        all(bool(facts[key]) for _, key in comparisons),
    )


def _rational_point_allowing_empty(value: Any) -> Optional[List[Fraction]]:
    """Parse a rational point, accepting the zero-dimensional empty point."""
    if not isinstance(value, (list, tuple)):
        return None
    parsed = [_fraction(item) for item in value]
    if any(item is None for item in parsed):
        return None
    return [item for item in parsed if item is not None]


def _evaluate_scalar_polynomial_dag(
    node: Any,
    point: Sequence[Fraction],
) -> Optional[Fraction]:
    """Evaluate a scalar polynomial DAG with degenerate rational constants."""
    if not isinstance(node, dict):
        return None
    kind = node.get('kind')
    if kind == 'constant':
        endpoints = _rational_kaucher_pair(node.get('endpoints'))
        if endpoints is None or endpoints[0] != endpoints[1]:
            return None
        return endpoints[0]
    if kind == 'variable':
        index = node.get('index')
        if isinstance(index, bool) or not isinstance(index, int):
            return None
        if index < 0 or index >= len(point):
            return None
        return point[index]
    if kind == 'unary':
        if node.get('operation') != 'negation':
            return None
        operand = _evaluate_scalar_polynomial_dag(node.get('operand'), point)
        return None if operand is None else -operand
    if kind == 'binary':
        operation = node.get('operation')
        if operation not in ('addition', 'subtraction', 'multiplication'):
            return None
        left = _evaluate_scalar_polynomial_dag(node.get('left'), point)
        right = _evaluate_scalar_polynomial_dag(node.get('right'), point)
        if left is None or right is None:
            return None
        if operation == 'addition':
            return left + right
        if operation == 'subtraction':
            return left - right
        return left * right
    return None


def polynomial_dag_point_evaluation_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute interval and scalar evaluations of a polynomial DAG at a point."""
    if not isinstance(inputs, dict):
        return {'errors': ('polynomial point evaluation inputs must be a dictionary',)}
    dag = inputs.get('dag')
    point = _rational_point_allowing_empty(inputs.get('point'))
    errors: List[str] = []
    if not isinstance(dag, dict):
        errors.append('expression DAG must be a dictionary')
    if point is None:
        errors.append('point has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert point is not None
    point_box = [(value, value) for value in point]
    interval_value = _evaluate_rational_expression_dag(dag, point_box)
    scalar_value = _evaluate_scalar_polynomial_dag(dag, point)
    if interval_value is None:
        errors.append('DAG cannot be evaluated exactly on the point box')
    if scalar_value is None:
        errors.append('DAG is outside the degenerate-constant scalar polynomial fragment')
    if errors:
        return {'errors': tuple(errors)}
    assert interval_value is not None and scalar_value is not None
    evaluation_exact = (
        interval_value[0] == interval_value[1] == scalar_value
    )
    return {
        'errors': (),
        'point': point,
        'point_box': point_box,
        'interval_value': interval_value,
        'scalar_value': scalar_value,
        'evaluation_exact': evaluation_exact,
    }


def check_polynomial_dag_point_evaluation_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean polynomial DAG point evaluation core in Python."""
    envelope = check_certificate(
        certificate, POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _POLYNOMIAL_DAG_POINT_EVALUATION_SPEC, errors
    )
    for field in _POLYNOMIAL_DAG_POINT_EVALUATION_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the point evaluation contract')
    facts = polynomial_dag_point_evaluation_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _rational_point_allowing_empty(inputs.get('point')) != facts['point']:
        errors.append('point does not match the recomputed point')
    if (
        _rational_bounds_allowing_empty(inputs.get('point_box'))
        != facts['point_box']
    ):
        errors.append('point box does not match the recomputed point box')
    if (
        _rational_kaucher_pair(inputs.get('point_box_value'))
        != facts['interval_value']
    ):
        errors.append('point box value does not match the recomputed evaluation')
    if _fraction(inputs.get('scalar_value')) != facts['scalar_value']:
        errors.append('scalar value does not match the recomputed evaluation')
    if inputs.get('evaluation_exact') is not facts['evaluation_exact']:
        errors.append('evaluation exact flag does not match the recomputed values')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['evaluation_exact'])
    )


def split_hull_equality_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute a one-step split and its componentwise hull."""
    if not isinstance(inputs, dict):
        return {'errors': ('split hull equality inputs must be a dictionary',)}
    parent = _rational_bounds(inputs.get('parent_box'))
    coordinate = inputs.get('coordinate')
    cut = _fraction(inputs.get('cut'))
    errors: List[str] = []
    if parent is None:
        errors.append('parent box has the wrong shape')
    if isinstance(coordinate, bool) or not isinstance(coordinate, int):
        errors.append('split coordinate must be an integer')
    if cut is None:
        errors.append('split cut must be a rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert parent is not None and cut is not None
    coordinate_in_range = 0 <= coordinate < len(parent)
    if not coordinate_in_range:
        errors.append('split coordinate is outside the parent box')
    box_proper = all(lower <= upper for lower, upper in parent)
    if not box_proper:
        errors.append('parent box is not proper')
    cut_within_coordinate = (
        coordinate_in_range
        and parent[coordinate][0] <= cut <= parent[coordinate][1]
    )
    if not cut_within_coordinate:
        errors.append('split cut is outside the parent coordinate')
    if errors:
        return {'errors': tuple(errors)}

    lower_box = list(parent)
    upper_box = list(parent)
    lower_box[coordinate] = (parent[coordinate][0], cut)
    upper_box[coordinate] = (cut, parent[coordinate][1])
    hull_box = [
        (min(lower[0], upper[0]), max(lower[1], upper[1]))
        for lower, upper in zip(lower_box, upper_box)
    ]
    return {
        'errors': (),
        'parent_box': parent,
        'coordinate': coordinate,
        'cut': cut,
        'lower_box': lower_box,
        'upper_box': upper_box,
        'hull_box': hull_box,
        'box_proper': box_proper,
        'coordinate_in_range': coordinate_in_range,
        'cut_within_coordinate': cut_within_coordinate,
        'hull_equals_parent': hull_box == parent,
    }


def check_split_hull_equality_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean split hull equality core in Python."""
    envelope = check_certificate(
        certificate, SPLIT_HULL_EQUALITY_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _SPLIT_HULL_EQUALITY_SPEC, errors
    )
    for field in _SPLIT_HULL_EQUALITY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the split hull contract')
    facts = split_hull_equality_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    if _rational_bounds(inputs.get('parent_box')) != facts['parent_box']:
        errors.append('parent box does not match the recomputed box')
    if inputs.get('coordinate') != facts['coordinate']:
        errors.append('coordinate does not match the recomputed split')
    if _fraction(inputs.get('cut')) != facts['cut']:
        errors.append('split cut does not match the recomputed split')
    for field in ('lower_box', 'upper_box', 'hull_box'):
        if _rational_bounds(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed box')
    comparisons = (
        ('box_proper', 'box_proper'),
        ('coordinate_in_range', 'coordinate_in_range'),
        ('cut_within_coordinate', 'cut_within_coordinate'),
        ('hull_equals_parent_recomputed', 'hull_equals_parent'),
    )
    for field, key in comparisons:
        if inputs.get(field) is not facts[key]:
            errors.append(f'{field} does not match the recomputed relation')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['hull_equals_parent'])
    )


def _split_width_additivity_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute a one-step split and its selected-coordinate endpoint widths."""
    if not isinstance(inputs, dict):
        return {'errors': ('split width additivity inputs must be a dictionary',)}
    parent = _rational_bounds(inputs.get('parent_box'))
    coordinate = inputs.get('coordinate')
    cut = _fraction(inputs.get('cut'))
    errors: List[str] = []
    if parent is None:
        errors.append('parent box has the wrong shape')
    if isinstance(coordinate, bool) or not isinstance(coordinate, int):
        errors.append('split coordinate must be an integer')
    if cut is None:
        errors.append('split cut must be a rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert parent is not None and cut is not None
    coordinate_in_range = 0 <= coordinate < len(parent)
    if not coordinate_in_range:
        errors.append('split coordinate is outside the parent box')
    box_proper = all(lower <= upper for lower, upper in parent)
    if not box_proper:
        errors.append('parent box is not proper')
    cut_within_coordinate = (
        coordinate_in_range
        and parent[coordinate][0] <= cut <= parent[coordinate][1]
    )
    if not cut_within_coordinate:
        errors.append('split cut is outside the parent coordinate')
    if errors:
        return {'errors': tuple(errors)}

    lower_box = list(parent)
    upper_box = list(parent)
    lower_box[coordinate] = (parent[coordinate][0], cut)
    upper_box[coordinate] = (cut, parent[coordinate][1])
    lower_width = cut - parent[coordinate][0]
    upper_width = parent[coordinate][1] - cut
    parent_width = parent[coordinate][1] - parent[coordinate][0]
    return {
        'errors': (),
        'parent_box': parent,
        'coordinate': coordinate,
        'cut': cut,
        'lower_box': lower_box,
        'upper_box': upper_box,
        'lower_width': lower_width,
        'upper_width': upper_width,
        'parent_width': parent_width,
        'box_proper': box_proper,
        'coordinate_in_range': coordinate_in_range,
        'cut_within_coordinate': cut_within_coordinate,
        'lower_width_recomputed': (
            lower_width == lower_box[coordinate][1] - lower_box[coordinate][0]
        ),
        'upper_width_recomputed': (
            upper_width == upper_box[coordinate][1] - upper_box[coordinate][0]
        ),
        'parent_width_recomputed': (
            parent_width == parent[coordinate][1] - parent[coordinate][0]
        ),
        'width_additivity': lower_width + upper_width == parent_width,
    }


def split_width_additivity_facts(inputs: Any) -> Dict[str, Any]:
    """Public alias for recomputed split width additivity facts."""
    return _split_width_additivity_facts(inputs)


def check_split_width_additivity_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean split width additivity core in Python."""
    envelope = check_certificate(
        certificate, SPLIT_WIDTH_ADDITIVITY_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _SPLIT_WIDTH_ADDITIVITY_SPEC, errors
    )
    for field in _SPLIT_WIDTH_ADDITIVITY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the split width contract')
    facts = split_width_additivity_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)

    if _rational_bounds(inputs.get('parent_box')) != facts['parent_box']:
        errors.append('parent box does not match the recomputed box')
    if inputs.get('coordinate') != facts['coordinate']:
        errors.append('coordinate does not match the recomputed split')
    if _fraction(inputs.get('cut')) != facts['cut']:
        errors.append('split cut does not match the recomputed split')
    for field in ('lower_box', 'upper_box'):
        if _rational_bounds(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed box')
    width_labels = {
        'lower_width': 'lower width',
        'upper_width': 'upper width',
        'parent_width': 'parent width',
    }
    for field, label in width_labels.items():
        if _fraction(inputs.get(field)) != facts[field]:
            errors.append(f'{label} does not match the recomputed split')
    comparisons = (
        ('box_proper', 'box_proper'),
        ('coordinate_in_range', 'coordinate_in_range'),
        ('cut_within_coordinate', 'cut_within_coordinate'),
        ('lower_width_recomputed', 'lower_width_recomputed'),
        ('upper_width_recomputed', 'upper_width_recomputed'),
        ('parent_width_recomputed', 'parent_width_recomputed'),
        ('width_additivity_recomputed', 'width_additivity'),
    )
    for field, key in comparisons:
        if inputs.get(field) is not facts[key]:
            errors.append(f'{field} does not match the recomputed relation')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['width_additivity'])
    )


def _family_hull_join_of_two_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the componentwise hull and join of two rational boxes."""
    if not isinstance(inputs, dict):
        return {'errors': ('family hull join inputs must be a dictionary',)}
    left_box = _rational_bounds_allowing_empty(inputs.get('left_box'))
    right_box = _rational_bounds_allowing_empty(inputs.get('right_box'))
    errors: List[str] = []
    if left_box is None:
        errors.append('left box has the wrong shape')
    if right_box is None:
        errors.append('right box has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left_box is not None and right_box is not None
    boxes_same_dimension = len(left_box) == len(right_box)
    if not boxes_same_dimension:
        errors.append('the two boxes have different dimensions')
        return {'errors': tuple(errors)}
    family_hull = [
        (
            min(left[0], right[0]),
            max(left[1], right[1]),
        )
        for left, right in zip(left_box, right_box)
    ]
    join_box = list(family_hull)
    return {
        'errors': (),
        'left_box': left_box,
        'right_box': right_box,
        'family_hull': family_hull,
        'join_box': join_box,
        'boxes_same_dimension': boxes_same_dimension,
        'family_hull_recomputed': True,
        'join_box_recomputed': True,
        'hull_equals_join': family_hull == join_box,
    }


def family_hull_join_of_two_facts(inputs: Any) -> Dict[str, Any]:
    """Public alias for recomputed two-member hull-join facts."""
    return _family_hull_join_of_two_facts(inputs)


def check_family_hull_join_of_two_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean two-member hull-join core in Python."""
    envelope = check_certificate(
        certificate, FAMILY_HULL_JOIN_OF_TWO_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _FAMILY_HULL_JOIN_OF_TWO_SPEC, errors
    )
    for field in _FAMILY_HULL_JOIN_OF_TWO_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the hull-join contract')
    facts = family_hull_join_of_two_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('left_box', 'right_box', 'family_hull', 'join_box'):
        if _rational_bounds_allowing_empty(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed box')
    comparisons = (
        ('boxes_same_dimension', 'boxes_same_dimension'),
        ('family_hull_recomputed', 'family_hull_recomputed'),
        ('join_box_recomputed', 'join_box_recomputed'),
        ('hull_equals_join_recomputed', 'hull_equals_join'),
    )
    for field, key in comparisons:
        if inputs.get(field) is not facts[key]:
            errors.append(f'{field} does not match the recomputed relation')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['hull_equals_join'])
    )


def _split_tree_leaf_hull(node, expected_parent, errors, path):
    """Recompute a split-tree node's leaf hull against its expected parent."""
    if not isinstance(node, dict):
        errors.append(f'{path} node must be a dictionary')
        return None
    kind = node.get('kind')
    if kind == 'leaf':
        declared = _rational_bounds_allowing_empty(node.get('box'))
        if declared is None:
            errors.append(f'{path} leaf box has the wrong shape')
            return None
        if declared != expected_parent:
            errors.append(f'{path} leaf box does not match its expected parent')
        return declared
    if kind == 'node':
        coordinate = node.get('coordinate')
        cut = _fraction(node.get('cut'))
        if isinstance(coordinate, bool) or not isinstance(coordinate, int):
            errors.append(f'{path} split coordinate must be an integer')
            return None
        if cut is None:
            errors.append(f'{path} split cut must be a rational value')
            return None
        if not 0 <= coordinate < len(expected_parent):
            errors.append(f'{path} split coordinate is outside the parent box')
            return None
        lower, upper = expected_parent[coordinate]
        if not lower <= cut <= upper:
            errors.append(f'{path} split cut is outside the parent coordinate')
            return None
        lower_parent = list(expected_parent)
        upper_parent = list(expected_parent)
        lower_parent[coordinate] = (lower, cut)
        upper_parent[coordinate] = (cut, upper)
        left_hull = _split_tree_leaf_hull(
            node.get('left'), lower_parent, errors, path + '.left'
        )
        right_hull = _split_tree_leaf_hull(
            node.get('right'), upper_parent, errors, path + '.right'
        )
        if left_hull is None or right_hull is None:
            return None
        return [
            (min(left[0], right[0]), max(left[1], right[1]))
            for left, right in zip(left_hull, right_hull)
        ]
    errors.append(f'{path} has an unknown node kind')
    return None


def split_tree_hull_equality_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute a finite binary split tree, its validity and its leaf hull."""
    if not isinstance(inputs, dict):
        return {'errors': ('split tree hull inputs must be a dictionary',)}
    root_box = _rational_bounds_allowing_empty(inputs.get('root_box'))
    if root_box is None:
        return {'errors': ('root box has the wrong shape',)}
    errors: List[str] = []
    hull = _split_tree_leaf_hull(inputs.get('tree'), root_box, errors, 'tree')
    declared_hull = _rational_bounds_allowing_empty(inputs.get('tree_hull'))
    return {
        'errors': tuple(errors),
        'root_box': root_box,
        'tree_hull': hull,
        'root_box_proper': all(lower <= upper for lower, upper in root_box),
        'tree_valid': not errors,
        'tree_hull_recomputed': hull is not None and declared_hull == hull,
        'hull_equals_root': hull is not None and hull == root_box,
    }


def check_split_tree_hull_equality_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean split tree hull equality core in Python."""
    envelope = check_certificate(
        certificate, SPLIT_TREE_HULL_EQUALITY_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _SPLIT_TREE_HULL_EQUALITY_SPEC, errors
    )
    for field in _SPLIT_TREE_HULL_EQUALITY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the split tree contract')
    facts = split_tree_hull_equality_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _rational_bounds_allowing_empty(inputs.get('root_box')) != facts['root_box']:
        errors.append('root box does not match the recomputed root box')
    if _rational_bounds_allowing_empty(inputs.get('tree_hull')) != facts['tree_hull']:
        errors.append('tree hull does not match the recomputed leaf hull')
    comparisons = (
        ('root_box_proper', 'root_box_proper'),
        ('tree_valid', 'tree_valid'),
        ('tree_hull_recomputed', 'tree_hull_recomputed'),
        ('hull_equals_root_recomputed', 'hull_equals_root'),
    )
    for field, key in comparisons:
        if inputs.get(field) is not facts[key]:
            errors.append(f'{field} does not match the recomputed relation')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['hull_equals_root'])
    )


def _kaucher_included(inner, outer):
    """Endpointwise Kaucher inclusion of two rational endpoint pairs."""
    return outer[0] <= inner[0] and inner[1] <= outer[1]


def interval_inclusion_order_laws_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute inclusion relations and their order-law facts."""
    if not isinstance(inputs, dict):
        return {'errors': ('inclusion order law inputs must be a dictionary',)}
    left_values = _rational_vector(inputs.get('left'), 2)
    middle_values = _rational_vector(inputs.get('middle'), 2)
    right_values = _rational_vector(inputs.get('right'), 2)
    left = None if left_values is None else (left_values[0], left_values[1])
    middle = None if middle_values is None else (middle_values[0], middle_values[1])
    right = None if right_values is None else (right_values[0], right_values[1])
    errors: List[str] = []
    if left is None:
        errors.append('left interval has the wrong shape')
    if middle is None:
        errors.append('middle interval has the wrong shape')
    if right is None:
        errors.append('right interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and middle is not None and right is not None

    included_left_left = _kaucher_included(left, left)
    included_left_middle = _kaucher_included(left, middle)
    included_middle_right = _kaucher_included(middle, right)
    included_left_right = _kaucher_included(left, right)
    included_middle_left = _kaucher_included(middle, left)
    dual_left = (left[1], left[0])
    dual_middle = (middle[1], middle[0])
    opp_left = (-left[0], -left[1])
    opp_middle = (-middle[0], -middle[1])
    included_dual = _kaucher_included(dual_left, dual_middle)
    included_opp = _kaucher_included(opp_left, opp_middle)
    declared_fields = (
        'left_included_left',
        'left_included_middle',
        'middle_included_right',
        'left_included_right',
        'middle_included_left',
        'dual_left_included_dual_middle',
        'opp_left_included_opp_middle',
    )
    recomputed = {
        'left_included_left': included_left_left,
        'left_included_middle': included_left_middle,
        'middle_included_right': included_middle_right,
        'left_included_right': included_left_right,
        'middle_included_left': included_middle_left,
        'dual_left_included_dual_middle': included_dual,
        'opp_left_included_opp_middle': included_opp,
    }
    return {
        'errors': (),
        'declared_fields': declared_fields,
        **recomputed,
        'inclusion_reflexive': included_left_left,
        'inclusion_transitive': (
            not (included_left_middle and included_middle_right)
            or included_left_right
        ),
        'inclusion_antisymmetric': (
            not (included_left_middle and included_middle_left)
            or left == middle
        ),
        'included_dual_reverses': included_dual == included_middle_left,
        'included_opp_reverses': included_opp == included_middle_left,
        'declared_inclusions_recomputed': all(
            inputs.get(field) is value
            for field, value in recomputed.items()
        ),
    }


def check_interval_inclusion_order_laws_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean inclusion order law core in Python."""
    envelope = check_certificate(
        certificate, INTERVAL_INCLUSION_ORDER_LAWS_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _INTERVAL_INCLUSION_ORDER_LAWS_SPEC, errors
    )
    for field in _INTERVAL_INCLUSION_ORDER_LAWS_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the inclusion order contract')
    facts = interval_inclusion_order_laws_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field, value in facts.items():
        if field in facts['declared_fields'] and inputs.get(field) is not value:
            errors.append(f'{field} does not match the recomputed inclusion')
    law_fields = (
        'inclusion_reflexive',
        'inclusion_transitive',
        'inclusion_antisymmetric',
        'included_dual_reverses',
        'included_opp_reverses',
        'declared_inclusions_recomputed',
    )
    for field in law_fields:
        if inputs.get(field) is not facts[field]:
            errors.append(f'{field} does not match the recomputed relation')
    claim_holds = all(bool(facts[field]) for field in law_fields)
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _kaucher_meet_pair(left, right):
    """Endpointwise Kaucher meet of two rational endpoint pairs."""
    return (max(left[0], right[0]), min(left[1], right[1]))


def _kaucher_join_pair(left, right):
    """Endpointwise Kaucher join of two rational endpoint pairs."""
    return (min(left[0], right[0]), max(left[1], right[1]))


def interval_lattice_associativity_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute meet/join parenthesisations and their equality."""
    if not isinstance(inputs, dict):
        return {'errors': ('lattice associativity inputs must be a dictionary',)}
    left_values = _rational_vector(inputs.get('left'), 2)
    middle_values = _rational_vector(inputs.get('middle'), 2)
    right_values = _rational_vector(inputs.get('right'), 2)
    errors: List[str] = []
    if left_values is None:
        errors.append('left interval has the wrong shape')
    if middle_values is None:
        errors.append('middle interval has the wrong shape')
    if right_values is None:
        errors.append('right interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left_values is not None
    assert middle_values is not None
    assert right_values is not None
    left = (left_values[0], left_values[1])
    middle = (middle_values[0], middle_values[1])
    right = (right_values[0], right_values[1])

    meet_left_assoc = _kaucher_meet_pair(
        _kaucher_meet_pair(left, middle), right
    )
    meet_right_assoc = _kaucher_meet_pair(
        left, _kaucher_meet_pair(middle, right)
    )
    join_left_assoc = _kaucher_join_pair(
        _kaucher_join_pair(left, middle), right
    )
    join_right_assoc = _kaucher_join_pair(
        left, _kaucher_join_pair(middle, right)
    )
    declared = {
        'meet_left_assoc': _rational_vector(
            inputs.get('meet_left_assoc'), 2
        ),
        'meet_right_assoc': _rational_vector(
            inputs.get('meet_right_assoc'), 2
        ),
        'join_left_assoc': _rational_vector(
            inputs.get('join_left_assoc'), 2
        ),
        'join_right_assoc': _rational_vector(
            inputs.get('join_right_assoc'), 2
        ),
    }
    recomputed = {
        'meet_left_assoc': meet_left_assoc,
        'meet_right_assoc': meet_right_assoc,
        'join_left_assoc': join_left_assoc,
        'join_right_assoc': join_right_assoc,
    }
    for field, value in declared.items():
        if value is None:
            errors.append(f'{field} has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    return {
        'errors': (),
        'declared_fields': tuple(declared),
        **{field: tuple(value) for field, value in declared.items()
           if value is not None},
        'recomputed': recomputed,
        'meet_associative': meet_left_assoc == meet_right_assoc,
        'join_associative': join_left_assoc == join_right_assoc,
        'declared_endpoints_recomputed': all(
            tuple(declared[field]) == recomputed[field]
            for field in declared if declared[field] is not None
        ),
    }


def check_interval_lattice_associativity_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean lattice associativity core in Python."""
    envelope = check_certificate(
        certificate, INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _INTERVAL_LATTICE_ASSOCIATIVITY_SPEC, errors
    )
    for field in _INTERVAL_LATTICE_ASSOCIATIVITY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the lattice associativity contract'
            )
    facts = interval_lattice_associativity_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in facts['declared_fields']:
        declared_values = _rational_vector(inputs.get(field), 2)
        if declared_values is None or (
            tuple(declared_values) != facts['recomputed'][field]
        ):
            errors.append(f'{field} does not match the recomputed endpoints')
    law_fields = (
        'meet_associative',
        'join_associative',
        'declared_endpoints_recomputed',
    )
    for field in law_fields:
        if inputs.get(field) is not facts[field]:
            errors.append(f'{field} does not match the recomputed relation')
    claim_holds = all(bool(facts[field]) for field in law_fields)
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def interval_lattice_distributivity_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute meet/join distributivity and their endpoint identities."""
    if not isinstance(inputs, dict):
        return {'errors': ('lattice distributivity inputs must be a dictionary',)}
    a_values = _rational_vector(inputs.get('a'), 2)
    b_values = _rational_vector(inputs.get('b'), 2)
    c_values = _rational_vector(inputs.get('c'), 2)
    errors: List[str] = []
    if a_values is None:
        errors.append('a interval has the wrong shape')
    if b_values is None:
        errors.append('b interval has the wrong shape')
    if c_values is None:
        errors.append('c interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert a_values is not None and b_values is not None and c_values is not None
    a = (a_values[0], a_values[1])
    b = (b_values[0], b_values[1])
    c = (c_values[0], c_values[1])

    meet_over_join_left = _kaucher_meet_pair(a, _kaucher_join_pair(b, c))
    meet_over_join_right = _kaucher_join_pair(
        _kaucher_meet_pair(a, b), _kaucher_meet_pair(a, c)
    )
    join_over_meet_left = _kaucher_join_pair(a, _kaucher_meet_pair(b, c))
    join_over_meet_right = _kaucher_meet_pair(
        _kaucher_join_pair(a, b), _kaucher_join_pair(a, c)
    )
    declared = {
        'meet_over_join_left': _rational_vector(
            inputs.get('meet_over_join_left'), 2
        ),
        'meet_over_join_right': _rational_vector(
            inputs.get('meet_over_join_right'), 2
        ),
        'join_over_meet_left': _rational_vector(
            inputs.get('join_over_meet_left'), 2
        ),
        'join_over_meet_right': _rational_vector(
            inputs.get('join_over_meet_right'), 2
        ),
    }
    recomputed = {
        'meet_over_join_left': meet_over_join_left,
        'meet_over_join_right': meet_over_join_right,
        'join_over_meet_left': join_over_meet_left,
        'join_over_meet_right': join_over_meet_right,
    }
    for field, value in declared.items():
        if value is None:
            errors.append(f'{field} has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    return {
        'errors': (),
        'declared_fields': tuple(declared),
        **{field: tuple(value) for field, value in declared.items()
           if value is not None},
        'recomputed': recomputed,
        'meet_distributes_over_join': (
            meet_over_join_left == meet_over_join_right
        ),
        'join_distributes_over_meet': (
            join_over_meet_left == join_over_meet_right
        ),
        'declared_endpoints_recomputed': all(
            tuple(declared[field]) == recomputed[field]
            for field in declared if declared[field] is not None
        ),
    }


def check_interval_lattice_distributivity_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean lattice distributivity core in Python."""
    envelope = check_certificate(
        certificate,
        INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _INTERVAL_LATTICE_DISTRIBUTIVITY_SPEC, errors
    )
    for field in _INTERVAL_LATTICE_DISTRIBUTIVITY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the lattice distributivity contract'
            )
    facts = interval_lattice_distributivity_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in facts['declared_fields']:
        declared_values = _rational_vector(inputs.get(field), 2)
        if declared_values is None or (
            tuple(declared_values) != facts['recomputed'][field]
        ):
            errors.append(f'{field} does not match the recomputed endpoints')
    law_fields = (
        'meet_distributes_over_join',
        'join_distributes_over_meet',
        'declared_endpoints_recomputed',
    )
    for field in law_fields:
        if inputs.get(field) is not facts[field]:
            errors.append(f'{field} does not match the recomputed relation')
    claim_holds = all(bool(facts[field]) for field in law_fields)
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def _kaucher_dual_pair(interval):
    """Kaucher dual: swap the two rational endpoints."""
    return (interval[1], interval[0])


def _kaucher_opp_pair(interval):
    """Kaucher opposite: negate both rational endpoints."""
    return (-interval[0], -interval[1])


def interval_lattice_duality_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute lattice duality identities and involution facts."""
    if not isinstance(inputs, dict):
        return {'errors': ('lattice duality inputs must be a dictionary',)}
    a_values = _rational_vector(inputs.get('a'), 2)
    b_values = _rational_vector(inputs.get('b'), 2)
    errors: List[str] = []
    if a_values is None:
        errors.append('a interval has the wrong shape')
    if b_values is None:
        errors.append('b interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert a_values is not None and b_values is not None
    a = (a_values[0], a_values[1])
    b = (b_values[0], b_values[1])
    dual_a = _kaucher_dual_pair(a)
    dual_b = _kaucher_dual_pair(b)
    opp_a = _kaucher_opp_pair(a)
    opp_b = _kaucher_opp_pair(b)

    dual_meet = _kaucher_dual_pair(_kaucher_meet_pair(a, b))
    join_of_duals = _kaucher_join_pair(dual_a, dual_b)
    dual_join = _kaucher_dual_pair(_kaucher_join_pair(a, b))
    meet_of_duals = _kaucher_meet_pair(dual_a, dual_b)
    opp_meet = _kaucher_opp_pair(_kaucher_meet_pair(a, b))
    join_of_opps = _kaucher_join_pair(opp_a, opp_b)
    opp_join = _kaucher_opp_pair(_kaucher_join_pair(a, b))
    meet_of_opps = _kaucher_meet_pair(opp_a, opp_b)
    dual_dual_a = _kaucher_dual_pair(dual_a)
    opp_opp_a = _kaucher_opp_pair(opp_a)

    declared = {
        'dual_meet': _rational_vector(inputs.get('dual_meet'), 2),
        'dual_join': _rational_vector(inputs.get('dual_join'), 2),
        'opp_meet': _rational_vector(inputs.get('opp_meet'), 2),
        'opp_join': _rational_vector(inputs.get('opp_join'), 2),
        'dual_dual_a': _rational_vector(inputs.get('dual_dual_a'), 2),
        'opp_opp_a': _rational_vector(inputs.get('opp_opp_a'), 2),
    }
    recomputed = {
        'dual_meet': dual_meet,
        'dual_join': dual_join,
        'opp_meet': opp_meet,
        'opp_join': opp_join,
        'dual_dual_a': dual_dual_a,
        'opp_opp_a': opp_opp_a,
    }
    for field, value in declared.items():
        if value is None:
            errors.append(f'{field} has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    return {
        'errors': (),
        'declared_fields': tuple(declared),
        **{field: tuple(value) for field, value in declared.items()
           if value is not None},
        'recomputed': recomputed,
        'dual_meet_is_join_of_duals': dual_meet == join_of_duals,
        'dual_join_is_meet_of_duals': dual_join == meet_of_duals,
        'opp_meet_is_join_of_opps': opp_meet == join_of_opps,
        'opp_join_is_meet_of_opps': opp_join == meet_of_opps,
        'dual_involution': dual_dual_a == a,
        'opp_involution': opp_opp_a == a,
        'declared_endpoints_recomputed': all(
            tuple(declared[field]) == recomputed[field]
            for field in declared if declared[field] is not None
        ),
    }


def check_interval_lattice_duality_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean lattice duality core in Python."""
    envelope = check_certificate(
        certificate, INTERVAL_LATTICE_DUALITY_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _INTERVAL_LATTICE_DUALITY_SPEC, errors
    )
    for field in _INTERVAL_LATTICE_DUALITY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the lattice duality contract')
    facts = interval_lattice_duality_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in facts['declared_fields']:
        declared_values = _rational_vector(inputs.get(field), 2)
        if declared_values is None or (
            tuple(declared_values) != facts['recomputed'][field]
        ):
            errors.append(f'{field} does not match the recomputed endpoints')
    law_fields = _INTERVAL_LATTICE_DUALITY_SPEC['checked_facts']
    for field in law_fields:
        if inputs.get(field) is not facts[field]:
            errors.append(f'{field} does not match the recomputed relation')
    claim_holds = all(bool(facts[field]) for field in law_fields)
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def interval_subdistributivity_right_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute right subdistributivity endpoints for proper intervals."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('right subdistributivity inputs must be a dictionary',)
        }
    left_left = _rational_kaucher_pair(inputs.get('left_left_endpoints'))
    left_right = _rational_kaucher_pair(inputs.get('left_right_endpoints'))
    right = _rational_kaucher_pair(inputs.get('right_endpoints'))
    errors: List[str] = []
    named = (
        ('left left', left_left),
        ('left right', left_right),
        ('right', right),
    )
    for name, pair in named:
        if pair is None:
            errors.append(f'{name} endpoints have the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left_left is not None and left_right is not None and right is not None
    for name, pair in named:
        assert pair is not None
        if pair[0] > pair[1]:
            errors.append(f'{name} interval is not proper')
    if errors:
        return {'errors': tuple(errors)}

    sum_endpoints = (left_left[0] + left_right[0], left_left[1] + left_right[1])
    composite_product = _ir_binary_result('mul', sum_endpoints, right)
    left_product = _ir_binary_result('mul', left_left, right)
    right_product = _ir_binary_result('mul', left_right, right)
    for name, pair in (
        ('composite product', composite_product),
        ('left product', left_product),
        ('right product', right_product),
    ):
        if pair is None:
            errors.append(f'{name} endpoints cannot be recomputed')
    if errors:
        return {'errors': tuple(errors)}
    assert composite_product is not None
    assert left_product is not None and right_product is not None
    product_sum = (
        left_product[0] + right_product[0],
        left_product[1] + right_product[1],
    )
    return {
        'errors': (),
        'sum_endpoints': sum_endpoints,
        'left_product': left_product,
        'right_product': right_product,
        'product_sum': product_sum,
        'composite_product': composite_product,
        'inclusion_preserved': _kaucher_subset(composite_product, product_sum),
    }


def check_interval_subdistributivity_right_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean right subdistributivity core in Python."""
    envelope = check_certificate(
        certificate,
        INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _INTERVAL_SUBDISTRIBUTIVITY_RIGHT_SPEC, errors
    )
    for field in _INTERVAL_SUBDISTRIBUTIVITY_RIGHT_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the right subdistributivity contract'
            )
    facts = interval_subdistributivity_right_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    comparisons = (
        ('sum_endpoints', 'sum_endpoints'),
        ('left_product_endpoints', 'left_product'),
        ('right_product_endpoints', 'right_product'),
        ('product_sum_endpoints', 'product_sum'),
        ('composite_product_endpoints', 'composite_product'),
    )
    for field, key in comparisons:
        if _rational_kaucher_pair(inputs.get(field)) != facts[key]:
            errors.append(f'{field} does not match the recomputed endpoints')
    if inputs.get('inclusion_preserved') is not facts['inclusion_preserved']:
        errors.append(
            'inclusion flag does not match the recomputed enclosure relation'
        )
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['inclusion_preserved'])
    )


def interval_width_negation_subtraction_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute width identities under Kaucher negation and subtraction."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'width negation subtraction inputs must be a dictionary',
            )
        }
    first = _rational_kaucher_pair(inputs.get('first_endpoints'))
    second = _rational_kaucher_pair(inputs.get('second_endpoints'))
    errors: List[str] = []
    if first is None:
        errors.append('first interval has the wrong shape')
    if second is None:
        errors.append('second interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert first is not None and second is not None
    negated = (-first[1], -first[0])
    subtraction = _kaucher_sub(first, second)
    first_width = first[1] - first[0]
    negated_width = negated[1] - negated[0]
    second_width = second[1] - second[0]
    subtraction_width = subtraction[1] - subtraction[0]
    return {
        'errors': (),
        'first': first,
        'second': second,
        'negation_endpoints': negated,
        'subtraction_endpoints': subtraction,
        'first_width': first_width,
        'negated_width': negated_width,
        'second_width': second_width,
        'subtraction_width': subtraction_width,
        'width_negation': negated_width == first_width,
        'width_subtraction': subtraction_width == first_width + second_width,
    }


def check_interval_width_negation_subtraction_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean width algebra core in Python."""
    envelope = check_certificate(
        certificate,
        INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _INTERVAL_WIDTH_NEGATION_SUBTRACTION_SPEC, errors
    )
    for field in _INTERVAL_WIDTH_NEGATION_SUBTRACTION_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the width algebra contract')
    facts = interval_width_negation_subtraction_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    pair_fields = (
        ('first_endpoints', 'first'),
        ('second_endpoints', 'second'),
        ('negation_endpoints', 'negation_endpoints'),
        ('subtraction_endpoints', 'subtraction_endpoints'),
    )
    for field, key in pair_fields:
        if _rational_kaucher_pair(inputs.get(field)) != facts[key]:
            errors.append(f'{field} does not match the recomputed endpoints')
    width_fields = (
        ('first_width', 'first_width'),
        ('negated_width', 'negated_width'),
        ('second_width', 'second_width'),
        ('subtraction_width', 'subtraction_width'),
    )
    for field, key in width_fields:
        if _fraction(inputs.get(field)) != facts[key]:
            errors.append(f'{field} does not match the recomputed width')
    relation_fields = (
        ('width_negation_recomputed', 'width_negation'),
        ('width_subtraction_recomputed', 'width_subtraction'),
    )
    for field, key in relation_fields:
        if inputs.get(field) is not facts[key]:
            errors.append(f'{field} does not match the recomputed relation')
    claim_holds = all(bool(facts[key]) for _, key in relation_fields)
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def rational_midpoint_bisection_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute scalar rational midpoint bisection identities."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('rational midpoint inputs must be a dictionary',)
        }
    lower = _fraction(inputs.get('lower'))
    upper = _fraction(inputs.get('upper'))
    errors: List[str] = []
    if lower is None:
        errors.append('lower endpoint is not a rational number')
    if upper is None:
        errors.append('upper endpoint is not a rational number')
    if errors:
        return {'errors': tuple(errors)}
    assert lower is not None and upper is not None
    if lower > upper:
        errors.append('endpoints must be ordered')
        return {'errors': tuple(errors)}
    midpoint = (lower + upper) / 2
    left_distance = midpoint - lower
    right_distance = upper - midpoint
    total_width = upper - lower
    return {
        'errors': (),
        'lower': lower,
        'upper': upper,
        'midpoint': midpoint,
        'left_distance': left_distance,
        'right_distance': right_distance,
        'total_width': total_width,
        'order_holds': lower <= upper,
        'midpoint_matches': _fraction(inputs.get('midpoint')) == midpoint,
        'lower_le_midpoint': lower <= midpoint,
        'midpoint_le_upper': midpoint <= upper,
        'left_distance_matches': (
            _fraction(inputs.get('left_distance')) == left_distance
        ),
        'right_distance_matches': (
            _fraction(inputs.get('right_distance')) == right_distance
        ),
        'total_width_matches': (
            _fraction(inputs.get('total_width')) == total_width
        ),
        'left_halves_width': left_distance == total_width / 2,
        'right_halves_width': right_distance == total_width / 2,
        'distances_sum_to_width': (
            left_distance + right_distance == total_width
        ),
    }


def check_rational_midpoint_bisection_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean scalar midpoint core in Python."""
    envelope = check_certificate(
        certificate, RATIONAL_MIDPOINT_BISECTION_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _RATIONAL_MIDPOINT_BISECTION_SPEC, errors
    )
    for field in _RATIONAL_MIDPOINT_BISECTION_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the midpoint contract')
    facts = rational_midpoint_bisection_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    flag_fields = (
        ('order_holds', 'order_holds'),
        ('midpoint_recomputed', 'midpoint_matches'),
        ('lower_le_midpoint', 'lower_le_midpoint'),
        ('midpoint_le_upper', 'midpoint_le_upper'),
        ('left_distance_recomputed', 'left_distance_matches'),
        ('right_distance_recomputed', 'right_distance_matches'),
        ('total_width_recomputed', 'total_width_matches'),
        ('left_halves_width', 'left_halves_width'),
        ('right_halves_width', 'right_halves_width'),
        ('distances_sum_to_width', 'distances_sum_to_width'),
    )
    for field, key in flag_fields:
        if inputs.get(field) is not facts[key]:
            errors.append(f'{field} does not match the recomputed midpoint fact')
    claim_holds = all(bool(facts[key]) for _, key in flag_fields)
    return CertificateCheck(not errors, tuple(errors), claim_holds)


def interval_width_mono_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the promoted interval width monotonicity helper."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('interval width monotonicity inputs must be a dictionary',)
        }
    inner = _rational_kaucher_pair(inputs.get('inner'))
    outer = _rational_kaucher_pair(inputs.get('outer'))
    errors: List[str] = []
    if inner is None:
        errors.append('inner interval has the wrong shape')
    if outer is None:
        errors.append('outer interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert inner is not None and outer is not None
    inclusion = outer[0] <= inner[0] and inner[1] <= outer[1]
    inner_width = inner[1] - inner[0]
    outer_width = outer[1] - outer[0]
    return {
        'errors': (),
        'inner': inner,
        'outer': outer,
        'inner_width': inner_width,
        'outer_width': outer_width,
        'inclusion_holds': inclusion,
        'inner_width_recomputed': (
            _fraction(inputs.get('inner_width')) == inner_width
        ),
        'outer_width_recomputed': (
            _fraction(inputs.get('outer_width')) == outer_width
        ),
        'width_monotone': inclusion and inner_width <= outer_width,
    }


def check_interval_width_mono_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the promoted Lean width-monotonicity helper in Python."""
    envelope = check_certificate(
        certificate, INTERVAL_WIDTH_MONO_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _INTERVAL_WIDTH_MONO_SPEC, errors
    )
    for field in _INTERVAL_WIDTH_MONO_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the width monotonicity contract')
    facts = interval_width_mono_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field, key in (
        ('inner', 'inner'),
        ('outer', 'outer'),
    ):
        if _rational_kaucher_pair(inputs.get(field)) != facts[key]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _INTERVAL_WIDTH_MONO_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(f'{field} does not match the recomputed helper fact')
    return CertificateCheck(not errors, tuple(errors), bool(facts['width_monotone']))


def add_proper_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the promoted endpointwise addition properness helper."""
    if not isinstance(inputs, dict):
        return {'errors': ('addition properness inputs must be a dictionary',)}
    left = _rational_kaucher_pair(inputs.get('left'))
    right = _rational_kaucher_pair(inputs.get('right'))
    errors: List[str] = []
    if left is None:
        errors.append('left interval has the wrong shape')
    if right is None:
        errors.append('right interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None
    left_proper = left[0] <= left[1]
    right_proper = right[0] <= right[1]
    if not (left_proper and right_proper):
        errors.append('both input intervals must be proper')
        return {'errors': tuple(errors)}
    sum_interval = _kaucher_add(left, right)
    return {
        'errors': (),
        'left': left,
        'right': right,
        'sum': sum_interval,
        'left_interval_proper': left_proper,
        'right_interval_proper': right_proper,
        'sum_endpoints_recomputed': (
            _rational_kaucher_pair(inputs.get('sum')) == sum_interval
        ),
        'sum_interval_proper': sum_interval[0] <= sum_interval[1],
    }


def check_add_proper_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the promoted Lean addition-properness helper in Python."""
    envelope = check_certificate(
        certificate, ADD_PROPER_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('addition properness inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(inputs, _ADD_PROPER_SPEC, errors)
    for field in _ADD_PROPER_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the addition properness contract')
    facts = add_proper_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field, key in (('left', 'left'), ('right', 'right')):
        if _rational_kaucher_pair(inputs.get(field)) != facts[key]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _ADD_PROPER_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(f'{field} does not match the recomputed helper fact')
    return CertificateCheck(not errors, tuple(errors), bool(facts['sum_interval_proper']))


def family_hull_contains_member_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the promoted family-hull membership helper."""
    if not isinstance(inputs, dict):
        return {'errors': ('family hull membership inputs must be a dictionary',)}
    boxes = _rational_box_family(inputs.get('boxes'))
    errors: List[str] = []
    if boxes is None:
        errors.append('boxes must be a family of rational boxes')
        return {'errors': tuple(errors)}
    family_nonempty = bool(boxes)
    if not family_nonempty:
        errors.append('boxes must be a nonempty family')
        return {'errors': tuple(errors)}
    first_dimension = len(boxes[0])
    boxes_same_dimension = all(len(box) == first_dimension for box in boxes)
    if not boxes_same_dimension:
        errors.append('all boxes must have the same dimension')
        return {'errors': tuple(errors)}
    member_index = inputs.get('member_index')
    member_index_valid = (
        isinstance(member_index, int)
        and not isinstance(member_index, bool)
        and 0 <= member_index < len(boxes)
    )
    if not member_index_valid:
        errors.append('member_index is not a valid family index')
        return {'errors': tuple(errors)}
    assert isinstance(member_index, int)
    member = boxes[member_index]
    family_hull = [
        (
            min(box[coordinate][0] for box in boxes),
            max(box[coordinate][1] for box in boxes),
        )
        for coordinate in range(first_dimension)
    ]
    member_subset_hull = _rational_box_included(member, family_hull)
    return {
        'errors': (),
        'boxes': boxes,
        'member_index': member_index,
        'member': member,
        'family_hull': family_hull,
        'family_nonempty': family_nonempty,
        'boxes_same_dimension': boxes_same_dimension,
        'member_index_valid': member_index_valid,
        'member_recomputed': (
            _rational_bounds_allowing_empty(inputs.get('member')) == member
        ),
        'family_hull_recomputed': (
            _rational_bounds_allowing_empty(inputs.get('family_hull'))
            == family_hull
        ),
        'member_subset_hull_recomputed': member_subset_hull,
    }


def check_family_hull_contains_member_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the promoted Lean family-hull membership helper in Python."""
    envelope = check_certificate(
        certificate, FAMILY_HULL_CONTAINS_MEMBER_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('family hull membership inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _FAMILY_HULL_CONTAINS_MEMBER_SPEC, errors
    )
    for field in _FAMILY_HULL_CONTAINS_MEMBER_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the family hull member contract')
    facts = family_hull_contains_member_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _rational_box_family(inputs.get('boxes')) != facts['boxes']:
        errors.append('boxes do not match the recomputed family')
    for field in ('member', 'family_hull'):
        if (
            _rational_bounds_allowing_empty(inputs.get(field))
            != facts[field]
        ):
            errors.append(f'{field} does not match the recomputed box data')
    if inputs.get('member_index') != facts['member_index']:
        errors.append('member_index does not match the recomputed family index')
    for field in _FAMILY_HULL_CONTAINS_MEMBER_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(f'{field} does not match the recomputed helper fact')
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['member_subset_hull_recomputed'])
    )


def split_boxes_subset_parent_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the promoted split-subset helper."""
    if not isinstance(inputs, dict):
        return {'errors': ('split subset inputs must be a dictionary',)}
    box = _rational_bounds_allowing_empty(inputs.get('box'))
    errors: List[str] = []
    if box is None:
        errors.append('box has the wrong shape')
        return {'errors': tuple(errors)}
    if not box:
        errors.append('box must be nonempty to select a coordinate')
        return {'errors': tuple(errors)}
    coordinate = inputs.get('coordinate')
    coordinate_valid = (
        isinstance(coordinate, int)
        and not isinstance(coordinate, bool)
        and 0 <= coordinate < len(box)
    )
    if not coordinate_valid:
        errors.append('coordinate is not a valid box coordinate')
        return {'errors': tuple(errors)}
    assert isinstance(coordinate, int)
    cut = _fraction(inputs.get('cut'))
    if cut is None:
        errors.append('cut is not a rational number')
        return {'errors': tuple(errors)}
    cut_in_range = box[coordinate][0] <= cut <= box[coordinate][1]
    if not cut_in_range:
        errors.append('cut is not inside the selected coordinate')
        return {'errors': tuple(errors)}
    lower_half = [
        (box[index][0], cut) if index == coordinate else box[index]
        for index in range(len(box))
    ]
    upper_half = [
        (cut, box[index][1]) if index == coordinate else box[index]
        for index in range(len(box))
    ]
    lower_subset = _rational_box_included(lower_half, box)
    upper_subset = _rational_box_included(upper_half, box)
    return {
        'errors': (),
        'box': box,
        'coordinate': coordinate,
        'cut': cut,
        'lower_half': lower_half,
        'upper_half': upper_half,
        'coordinate_valid': coordinate_valid,
        'cut_in_range': cut_in_range,
        'lower_half_recomputed': (
            _rational_bounds_allowing_empty(inputs.get('lower_half'))
            == lower_half
        ),
        'upper_half_recomputed': (
            _rational_bounds_allowing_empty(inputs.get('upper_half'))
            == upper_half
        ),
        'lower_subset_parent_recomputed': lower_subset,
        'upper_subset_parent_recomputed': upper_subset,
    }


def check_split_boxes_subset_parent_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the promoted Lean split-subset helper in Python."""
    envelope = check_certificate(
        certificate, SPLIT_BOXES_SUBSET_PARENT_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('split subset inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _SPLIT_BOXES_SUBSET_PARENT_SPEC, errors
    )
    for field in _SPLIT_BOXES_SUBSET_PARENT_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the split subset contract')
    facts = split_boxes_subset_parent_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _rational_bounds_allowing_empty(inputs.get('box')) != facts['box']:
        errors.append('box does not match the recomputed parent')
    if inputs.get('coordinate') != facts['coordinate']:
        errors.append('coordinate does not match the recomputed coordinate')
    if _fraction(inputs.get('cut')) != facts['cut']:
        errors.append('cut does not match the recomputed rational cut')
    for field in ('lower_half', 'upper_half'):
        if (
            _rational_bounds_allowing_empty(inputs.get(field))
            != facts[field]
        ):
            errors.append(f'{field} does not match the recomputed half')
    for field in _SPLIT_BOXES_SUBSET_PARENT_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(f'{field} does not match the recomputed helper fact')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(
            facts['lower_subset_parent_recomputed']
            and facts['upper_subset_parent_recomputed']
        ),
    )


def included_transitive_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the promoted interval inclusion transitivity helper."""
    if not isinstance(inputs, dict):
        return {'errors': ('included transitive inputs must be a dictionary',)}
    inner = _rational_kaucher_pair(inputs.get('inner'))
    middle = _rational_kaucher_pair(inputs.get('middle'))
    outer = _rational_kaucher_pair(inputs.get('outer'))
    errors: List[str] = []
    if inner is None:
        errors.append('inner interval has the wrong shape')
    if middle is None:
        errors.append('middle interval has the wrong shape')
    if outer is None:
        errors.append('outer interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert inner is not None and middle is not None and outer is not None
    inner_middle = _rational_box_included([inner], [middle])
    middle_outer = _rational_box_included([middle], [outer])
    inner_outer = _rational_box_included([inner], [outer])
    return {
        'errors': (),
        'inner': inner,
        'middle': middle,
        'outer': outer,
        'inner_middle_holds': inner_middle,
        'middle_outer_holds': middle_outer,
        'transitive_inclusion_recomputed': (
            inner_middle and middle_outer and inner_outer
        ),
    }


def check_included_transitive_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the promoted Lean inclusion-transitivity helper in Python."""
    envelope = check_certificate(
        certificate, INCLUDED_TRANSITIVE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('included transitive inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(inputs, _INCLUDED_TRANSITIVE_SPEC, errors)
    for field in _INCLUDED_TRANSITIVE_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(f'{field} does not match the inclusion transitivity contract')
    facts = included_transitive_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('inner', 'middle', 'outer'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _INCLUDED_TRANSITIVE_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(f'{field} does not match the recomputed helper fact')
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['transitive_inclusion_recomputed']),
    )


def _rational_zero_free(value: Tuple[Fraction, Fraction]) -> bool:
    """Return whether both rational endpoints are strictly on one side of zero."""
    lower, upper = value
    return (0 < lower and 0 < upper) or (lower < 0 and upper < 0)


def _rational_reciprocal(
    value: Tuple[Fraction, Fraction],
) -> Optional[Tuple[Fraction, Fraction]]:
    """Return the exact rational reciprocal endpoints for a zero-free interval."""
    if not _rational_zero_free(value):
        return None
    return Fraction(1) / value[1], Fraction(1) / value[0]


def rational_division_zero_free_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the Stage 2 zero-free rational division core in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('zero-free division inputs must be a dictionary',)
        }
    inner_left = _rational_kaucher_pair(inputs.get('inner_left'))
    outer_left = _rational_kaucher_pair(inputs.get('outer_left'))
    inner_right = _rational_kaucher_pair(inputs.get('inner_right'))
    outer_right = _rational_kaucher_pair(inputs.get('outer_right'))
    errors: List[str] = []
    for name, value in (
        ('inner_left', inner_left),
        ('outer_left', outer_left),
        ('inner_right', inner_right),
        ('outer_right', outer_right),
    ):
        if value is None:
            errors.append(f'{name} interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert inner_left is not None and outer_left is not None
    assert inner_right is not None and outer_right is not None
    inner_reciprocal = _rational_reciprocal(inner_right)
    outer_reciprocal = _rational_reciprocal(outer_right)
    if inner_reciprocal is None:
        errors.append('inner_right denominator is not zero-free')
    if outer_reciprocal is None:
        errors.append('outer_right denominator is not zero-free')
    if errors:
        return {'errors': tuple(errors)}
    assert inner_reciprocal is not None and outer_reciprocal is not None
    inner_division = _kaucher_mul(inner_left, inner_reciprocal)
    outer_division = _kaucher_mul(outer_left, outer_reciprocal)
    return {
        'errors': (),
        'inner_left': inner_left,
        'outer_left': outer_left,
        'inner_right': inner_right,
        'outer_right': outer_right,
        'inner_reciprocal': inner_reciprocal,
        'outer_reciprocal': outer_reciprocal,
        'inner_division': inner_division,
        'outer_division': outer_division,
        'inner_left_proper_holds': inner_left[0] <= inner_left[1],
        'outer_left_proper_holds': outer_left[0] <= outer_left[1],
        'inner_right_proper_holds': inner_right[0] <= inner_right[1],
        'outer_right_proper_holds': outer_right[0] <= outer_right[1],
        'inner_right_zero_free_holds': _rational_zero_free(inner_right),
        'outer_right_zero_free_holds': _rational_zero_free(outer_right),
        'left_inclusion_holds': _rational_box_included(
            [inner_left], [outer_left]
        ),
        'right_inclusion_holds': _rational_box_included(
            [inner_right], [outer_right]
        ),
        'inner_division_recomputed': (
            _rational_kaucher_pair(inputs.get('inner_division'))
            == inner_division
        ),
        'outer_division_recomputed': (
            _rational_kaucher_pair(inputs.get('outer_division'))
            == outer_division
        ),
        'reciprocal_inclusion_holds': _rational_box_included(
            [inner_reciprocal], [outer_reciprocal]
        ),
        'division_inclusion_recomputed': _rational_box_included(
            [inner_division], [outer_division]
        ),
    }


def check_rational_division_zero_free_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean zero-free rational division theorem in Python."""
    envelope = check_certificate(
        certificate, RATIONAL_DIVISION_ZERO_FREE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('zero-free division inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _RATIONAL_DIVISION_ZERO_FREE_SPEC, errors
    )
    for field in _RATIONAL_DIVISION_ZERO_FREE_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the zero-free division contract'
            )
    facts = rational_division_zero_free_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in (
        'inner_left',
        'outer_left',
        'inner_right',
        'outer_right',
        'inner_division',
        'outer_division',
    ):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _RATIONAL_DIVISION_ZERO_FREE_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed division fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['division_inclusion_recomputed']),
    )


def _kaucher_proper_crossing(value: Tuple[Fraction, Fraction]) -> bool:
    """Return whether a proper interval strictly crosses zero."""
    return value[0] < 0 < value[1]


def _kaucher_improper_crossing(value: Tuple[Fraction, Fraction]) -> bool:
    """Return whether an improper interval strictly crosses zero."""
    return 0 < value[0] and value[1] < 0


def _kaucher_improper_touching(value: Tuple[Fraction, Fraction]) -> bool:
    """Return whether an improper interval has exactly one endpoint at zero."""
    return (0 < value[0] and value[1] == 0) or (
        value[0] == 0 and value[1] < 0
    )


def _kaucher_proper_contains_zero(value: Tuple[Fraction, Fraction]) -> bool:
    """Return whether a nonzero proper interval contains zero."""
    return (
        value[0] <= value[1]
        and value[0] <= 0
        and 0 <= value[1]
        and _kaucher_nonzero(value)
    )


def _kaucher_proper_touching_zero(value: Tuple[Fraction, Fraction]) -> bool:
    """Return whether a proper interval has exactly one endpoint at zero."""
    return (value[0] == 0 and 0 < value[1]) or (
        value[0] < 0 and value[1] == 0
    )


def improper_crossing_zero_divisor_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the Stage 2 improper zero-divisor witness in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('improper zero-divisor inputs must be a dictionary',)
        }
    left = _rational_kaucher_pair(inputs.get('left'))
    right = _rational_kaucher_pair(inputs.get('right'))
    product = _rational_kaucher_pair(inputs.get('product'))
    errors: List[str] = []
    if left is None:
        errors.append('left interval has the wrong shape')
    if right is None:
        errors.append('right interval has the wrong shape')
    if product is None:
        errors.append('product interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None and product is not None

    left_improper = _kaucher_improper_crossing(left)
    left_proper = _kaucher_proper_crossing(left)
    right_improper = _kaucher_improper_crossing(right)
    right_proper = _kaucher_proper_crossing(right)
    orientation = (left_improper and right_proper) or (
        left_proper and right_improper
    )
    recomputed = _kaucher_mul(left, right)
    product_zero = _kaucher_zero(recomputed)
    product_matches = product == recomputed
    left_nonzero = _kaucher_nonzero(left)
    right_nonzero = _kaucher_nonzero(right)
    return {
        'errors': (),
        'left': left,
        'right': right,
        'product': product,
        'recomputed_product': recomputed,
        'left_improper_crossing_holds': left_improper,
        'left_proper_crossing_holds': left_proper,
        'right_improper_crossing_holds': right_improper,
        'right_proper_crossing_holds': right_proper,
        'orientation_holds': orientation,
        'left_nonzero_holds': left_nonzero,
        'right_nonzero_holds': right_nonzero,
        'product_zero_holds': product_zero,
        'product_matches': product_matches,
        'zero_divisor_holds': bool(
            orientation and product_zero and left_nonzero and right_nonzero
        ),
    }


def check_improper_crossing_zero_divisor_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean improper zero-divisor witness in Python."""
    envelope = check_certificate(
        certificate, IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('improper zero-divisor inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _RATIONAL_IMPROPER_ZERO_DIVISOR_SPEC, errors
    )
    for field in _RATIONAL_IMPROPER_ZERO_DIVISOR_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the improper zero-divisor contract'
            )
    facts = improper_crossing_zero_divisor_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('left', 'right', 'product'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _RATIONAL_IMPROPER_ZERO_DIVISOR_SPEC['orientation_fields']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed crossing orientation'
            )
    for field in _RATIONAL_IMPROPER_ZERO_DIVISOR_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero-divisor fact'
            )
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['zero_divisor_holds'])
    )


def zero_free_product_nonzero_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the complementary zero-free product core in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('zero-free product inputs must be a dictionary',)
        }
    left = _rational_kaucher_pair(inputs.get('left'))
    right = _rational_kaucher_pair(inputs.get('right'))
    product = _rational_kaucher_pair(inputs.get('product'))
    errors: List[str] = []
    if left is None:
        errors.append('left interval has the wrong shape')
    if right is None:
        errors.append('right interval has the wrong shape')
    if product is None:
        errors.append('product interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None and product is not None

    left_zero_free = _rational_zero_free(left)
    right_zero_free = _rational_zero_free(right)
    recomputed = _kaucher_mul(left, right)
    product_nonzero = _kaucher_nonzero(recomputed)
    return {
        'errors': (),
        'left': left,
        'right': right,
        'product': product,
        'recomputed_product': recomputed,
        'left_zero_free_holds': left_zero_free,
        'right_zero_free_holds': right_zero_free,
        'product_recomputed': product == recomputed,
        'product_nonzero_holds': product_nonzero,
        'zero_divisor_absent_holds': bool(
            left_zero_free and right_zero_free and product_nonzero
        ),
    }


def check_zero_free_product_nonzero_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean complementary zero-divisor theorem in Python."""
    envelope = check_certificate(
        certificate, ZERO_FREE_PRODUCT_NONZERO_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('zero-free product inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _RATIONAL_ZERO_FREE_PRODUCT_NONZERO_SPEC, errors
    )
    for field in _RATIONAL_ZERO_FREE_PRODUCT_NONZERO_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the zero-free product contract'
            )
    facts = zero_free_product_nonzero_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('left', 'right', 'product'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _RATIONAL_ZERO_FREE_PRODUCT_NONZERO_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero-free product fact'
            )
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['zero_divisor_absent_holds'])
    )


def improper_touching_zero_divisor_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the Stage 2 touching-zero zero-divisor witness in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'improper touching zero-divisor inputs must be a dictionary',
            )
        }
    left = _rational_kaucher_pair(inputs.get('left'))
    right = _rational_kaucher_pair(inputs.get('right'))
    product = _rational_kaucher_pair(inputs.get('product'))
    errors: List[str] = []
    if left is None:
        errors.append('left interval has the wrong shape')
    if right is None:
        errors.append('right interval has the wrong shape')
    if product is None:
        errors.append('product interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None and product is not None

    left_improper = _kaucher_improper_touching(left)
    left_proper = _kaucher_proper_contains_zero(left)
    right_improper = _kaucher_improper_touching(right)
    right_proper = _kaucher_proper_contains_zero(right)
    orientation = (left_improper and right_proper) or (
        left_proper and right_improper
    )
    recomputed = _kaucher_mul(left, right)
    product_zero = _kaucher_zero(recomputed)
    product_matches = product == recomputed
    left_nonzero = _kaucher_nonzero(left)
    right_nonzero = _kaucher_nonzero(right)
    return {
        'errors': (),
        'left': left,
        'right': right,
        'product': product,
        'recomputed_product': recomputed,
        'left_improper_touching_holds': left_improper,
        'left_proper_contains_zero_holds': left_proper,
        'right_improper_touching_holds': right_improper,
        'right_proper_contains_zero_holds': right_proper,
        'orientation_holds': orientation,
        'left_nonzero_holds': left_nonzero,
        'right_nonzero_holds': right_nonzero,
        'product_zero_holds': product_zero,
        'product_matches': product_matches,
        'zero_divisor_holds': bool(
            orientation and product_zero and left_nonzero and right_nonzero
        ),
    }


def check_improper_touching_zero_divisor_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean touching-zero zero-divisor witness in Python."""
    envelope = check_certificate(
        certificate,
        IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            (
                'improper touching zero-divisor inputs must be a dictionary',
            ),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _RATIONAL_IMPROPER_TOUCHING_ZERO_SPEC, errors
    )
    for field in _RATIONAL_IMPROPER_TOUCHING_ZERO_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the improper touching zero-divisor '
                'contract'
            )
    facts = improper_touching_zero_divisor_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('left', 'right', 'product'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _RATIONAL_IMPROPER_TOUCHING_ZERO_SPEC['orientation_fields']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed touching orientation'
            )
    for field in _RATIONAL_IMPROPER_TOUCHING_ZERO_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero-divisor fact'
            )
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['zero_divisor_holds'])
    )


def improper_crossing_touching_zero_divisor_facts(
    inputs: Any,
) -> Dict[str, Any]:
    """Recompute the Stage 2 crossing-touching zero-divisor witness."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'improper crossing touching zero-divisor inputs must be a '
                'dictionary',
            )
        }
    left = _rational_kaucher_pair(inputs.get('left'))
    right = _rational_kaucher_pair(inputs.get('right'))
    product = _rational_kaucher_pair(inputs.get('product'))
    errors: List[str] = []
    if left is None:
        errors.append('left interval has the wrong shape')
    if right is None:
        errors.append('right interval has the wrong shape')
    if product is None:
        errors.append('product interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None and product is not None

    left_crossing = _kaucher_improper_crossing(left)
    left_touching = _kaucher_proper_touching_zero(left)
    right_crossing = _kaucher_improper_crossing(right)
    right_touching = _kaucher_proper_touching_zero(right)
    orientation = (left_crossing and right_touching) or (
        left_touching and right_crossing
    )
    recomputed = _kaucher_mul(left, right)
    product_zero = _kaucher_zero(recomputed)
    product_matches = product == recomputed
    left_nonzero = _kaucher_nonzero(left)
    right_nonzero = _kaucher_nonzero(right)
    return {
        'errors': (),
        'left': left,
        'right': right,
        'product': product,
        'recomputed_product': recomputed,
        'left_crossing_improper_holds': left_crossing,
        'left_proper_touching_zero_holds': left_touching,
        'right_crossing_improper_holds': right_crossing,
        'right_proper_touching_zero_holds': right_touching,
        'orientation_holds': orientation,
        'left_nonzero_holds': left_nonzero,
        'right_nonzero_holds': right_nonzero,
        'product_zero_holds': product_zero,
        'product_matches': product_matches,
        'zero_divisor_holds': bool(
            orientation and product_zero and left_nonzero and right_nonzero
        ),
    }


def check_improper_crossing_touching_zero_divisor_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean crossing-touching zero-divisor witness."""
    envelope = check_certificate(
        certificate,
        IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            (
                'improper crossing touching zero-divisor inputs must be a '
                'dictionary',
            ),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _RATIONAL_IMPROPER_CROSSING_TOUCHING_SPEC, errors
    )
    for field in _RATIONAL_IMPROPER_CROSSING_TOUCHING_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the improper crossing touching '
                'zero-divisor contract'
            )
    facts = improper_crossing_touching_zero_divisor_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('left', 'right', 'product'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _RATIONAL_IMPROPER_CROSSING_TOUCHING_SPEC[
        'orientation_fields'
    ]:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed crossing-touching '
                'orientation'
            )
    for field in _RATIONAL_IMPROPER_CROSSING_TOUCHING_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero-divisor fact'
            )
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['zero_divisor_holds'])
    )


def _bounded_nonnegative_integer(value: Any, upper_bound: int) -> Optional[int]:
    """Parse a bounded nonnegative integer proof input."""
    parsed = _outward_integer(value)
    if parsed is None or parsed < 0 or parsed > upper_bound:
        return None
    return parsed


def _kaucher_nonnegative_proper(value: Tuple[Fraction, Fraction]) -> bool:
    """Return whether a proper interval has a nonnegative lower endpoint."""
    return value[0] >= 0 and value[0] <= value[1]


def nonnegative_proper_natural_power_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the Stage 2 natural-power core in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'natural power inputs must be a dictionary',
            )
        }
    base = _rational_kaucher_pair(inputs.get('base'))
    result = _rational_kaucher_pair(inputs.get('result'))
    exponent = _bounded_nonnegative_integer(
        inputs.get('exponent'),
        _NONNEGATIVE_PROPER_NATURAL_POWER_MAX_EXPONENT,
    )
    errors: List[str] = []
    if base is None:
        errors.append('base interval has the wrong shape')
    if result is None:
        errors.append('result interval has the wrong shape')
    if exponent is None:
        errors.append('exponent must be a bounded nonnegative integer')
    if errors:
        return {'errors': tuple(errors)}
    assert base is not None and result is not None and exponent is not None

    base_nonnegative = _kaucher_nonnegative_proper(base)
    recomputed = (Fraction(1), Fraction(1))
    for _ in range(exponent):
        recomputed = _kaucher_mul(recomputed, base)
    expected_lower = base[0] ** exponent
    expected_upper = base[1] ** exponent
    result_nonnegative = _kaucher_nonnegative_proper(result)
    lower_holds = result[0] == expected_lower
    upper_holds = result[1] == expected_upper
    result_matches = result == recomputed
    return {
        'errors': (),
        'base': base,
        'exponent': exponent,
        'result': result,
        'recomputed_power': recomputed,
        'expected_lower': expected_lower,
        'expected_upper': expected_upper,
        'base_nonnegative_proper_holds': base_nonnegative,
        'exponent_in_range_holds': True,
        'result_nonnegative_proper_holds': result_nonnegative,
        'lower_endpoint_power_holds': lower_holds,
        'upper_endpoint_power_holds': upper_holds,
        'power_result_matches': result_matches,
        'natural_power_holds': bool(
            base_nonnegative
            and result_nonnegative
            and lower_holds
            and upper_holds
            and result_matches
        ),
    }


def check_nonnegative_proper_natural_power_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean natural-power core in Python."""
    envelope = check_certificate(
        certificate,
        NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('natural power inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _NONNEGATIVE_PROPER_NATURAL_POWER_SPEC, errors
    )
    for field in _NONNEGATIVE_PROPER_NATURAL_POWER_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the natural-power contract'
            )
    facts = nonnegative_proper_natural_power_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if inputs.get('exponent') != facts['exponent']:
        errors.append('exponent does not match the recomputed power input')
    for field in ('base', 'result'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _NONNEGATIVE_PROPER_NATURAL_POWER_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed natural-power fact'
            )
    return CertificateCheck(
        not errors, tuple(errors), bool(facts['natural_power_holds'])
    )


def _bounded_negative_integer(value: Any, upper_bound: int) -> Optional[int]:
    """Parse a bounded negative integer proof input."""
    parsed = _outward_integer(value)
    if parsed is None or parsed < -upper_bound or parsed >= 0:
        return None
    return parsed


def _kaucher_strictly_positive_proper(
    value: Tuple[Fraction, Fraction],
) -> bool:
    """Return whether a proper interval has a strictly positive lower endpoint."""
    return 0 < value[0] and value[0] <= value[1]


def positive_proper_negative_power_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the bounded negative-power core in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'negative power inputs must be a dictionary',
            )
        }
    base = _rational_kaucher_pair(inputs.get('base'))
    reciprocal = _rational_kaucher_pair(inputs.get('reciprocal'))
    result = _rational_kaucher_pair(inputs.get('result'))
    exponent = _bounded_negative_integer(
        inputs.get('exponent'),
        _POSITIVE_PROPER_NEGATIVE_POWER_MAX_MAGNITUDE,
    )
    errors: List[str] = []
    if base is None:
        errors.append('base interval has the wrong shape')
    if reciprocal is None:
        errors.append('reciprocal interval has the wrong shape')
    if result is None:
        errors.append('result interval has the wrong shape')
    if exponent is None:
        errors.append('exponent must be a bounded negative integer')
    if errors:
        return {'errors': tuple(errors)}
    assert base is not None and reciprocal is not None
    assert result is not None and exponent is not None

    base_positive = _kaucher_strictly_positive_proper(base)
    computed_reciprocal = _rational_reciprocal(base)
    if computed_reciprocal is None:
        errors.append('base is not strictly zero-free')
        return {'errors': tuple(errors)}
    magnitude = -exponent
    recomputed = (Fraction(1), Fraction(1))
    for _ in range(magnitude):
        recomputed = _kaucher_mul(recomputed, computed_reciprocal)
    expected_lower = computed_reciprocal[0] ** magnitude
    expected_upper = computed_reciprocal[1] ** magnitude
    result_positive = _kaucher_strictly_positive_proper(result)
    reciprocal_matches = reciprocal == computed_reciprocal
    lower_holds = result[0] == expected_lower
    upper_holds = result[1] == expected_upper
    result_matches = result == recomputed
    return {
        'errors': (),
        'base': base,
        'reciprocal': reciprocal,
        'result': result,
        'exponent': exponent,
        'magnitude': magnitude,
        'computed_reciprocal': computed_reciprocal,
        'recomputed_power': recomputed,
        'expected_lower': expected_lower,
        'expected_upper': expected_upper,
        'base_strictly_positive_proper_holds': base_positive,
        'exponent_in_range_holds': True,
        'reciprocal_matches': reciprocal_matches,
        'result_strictly_positive_proper_holds': result_positive,
        'lower_endpoint_power_holds': lower_holds,
        'upper_endpoint_power_holds': upper_holds,
        'negative_power_result_matches': result_matches,
        'positive_proper_negative_power_holds': bool(
            base_positive
            and reciprocal_matches
            and result_positive
            and lower_holds
            and upper_holds
            and result_matches
        ),
    }


def check_positive_proper_negative_power_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean bounded negative-power core in Python."""
    envelope = check_certificate(
        certificate,
        POSITIVE_PROPER_NEGATIVE_POWER_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('negative power inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _POSITIVE_PROPER_NEGATIVE_POWER_SPEC, errors
    )
    for field in _POSITIVE_PROPER_NEGATIVE_POWER_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the negative-power contract'
            )
    facts = positive_proper_negative_power_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if inputs.get('exponent') != facts['exponent']:
        errors.append('exponent does not match the recomputed power input')
    for field in ('base', 'reciprocal', 'result'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _POSITIVE_PROPER_NEGATIVE_POWER_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed negative-power fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['positive_proper_negative_power_holds']),
    )


def _kaucher_strictly_negative_proper(
    value: Tuple[Fraction, Fraction],
) -> bool:
    """Return whether a proper interval has a strictly negative upper endpoint."""
    return value[0] <= value[1] and value[1] < 0


def negative_proper_natural_power_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the negative-base natural-power core in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'negative proper natural power inputs must be a dictionary',
            )
        }
    base = _rational_kaucher_pair(inputs.get('base'))
    result = _rational_kaucher_pair(inputs.get('result'))
    exponent = _bounded_nonnegative_integer(
        inputs.get('exponent'),
        _NEGATIVE_PROPER_NATURAL_POWER_MAX_EXPONENT,
    )
    errors: List[str] = []
    if base is None:
        errors.append('base interval has the wrong shape')
    if result is None:
        errors.append('result interval has the wrong shape')
    if exponent is None:
        errors.append('exponent must be a bounded nonnegative integer')
    if errors:
        return {'errors': tuple(errors)}
    assert base is not None and result is not None and exponent is not None

    base_negative = _kaucher_strictly_negative_proper(base)
    recomputed = (Fraction(1), Fraction(1))
    for _ in range(exponent):
        recomputed = _kaucher_mul(recomputed, base)
    even = exponent % 2 == 0
    if even:
        expected_lower = base[1] ** exponent
        expected_upper = base[0] ** exponent
        result_sign = _kaucher_strictly_positive_proper(result)
    else:
        expected_lower = base[0] ** exponent
        expected_upper = base[1] ** exponent
        result_sign = _kaucher_strictly_negative_proper(result)
    lower_holds = result[0] == expected_lower
    upper_holds = result[1] == expected_upper
    result_matches = result == recomputed
    return {
        'errors': (),
        'base': base,
        'exponent': exponent,
        'result': result,
        'recomputed_power': recomputed,
        'expected_lower': expected_lower,
        'expected_upper': expected_upper,
        'exponent_even': even,
        'base_strictly_negative_proper_holds': base_negative,
        'exponent_in_range_holds': True,
        'result_sign_matches_parity_holds': result_sign,
        'lower_endpoint_power_holds': lower_holds,
        'upper_endpoint_power_holds': upper_holds,
        'power_result_matches': result_matches,
        'negative_proper_natural_power_holds': bool(
            base_negative
            and result_sign
            and lower_holds
            and upper_holds
            and result_matches
        ),
    }


def check_negative_proper_natural_power_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean negative-base natural-power core in Python."""
    envelope = check_certificate(
        certificate,
        NEGATIVE_PROPER_NATURAL_POWER_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('negative proper natural power inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _NEGATIVE_PROPER_NATURAL_POWER_SPEC, errors
    )
    for field in _NEGATIVE_PROPER_NATURAL_POWER_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the negative-power contract'
            )
    facts = negative_proper_natural_power_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if inputs.get('exponent') != facts['exponent']:
        errors.append('exponent does not match the recomputed power input')
    for field in ('base', 'result'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _NEGATIVE_PROPER_NATURAL_POWER_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed negative-power fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['negative_proper_natural_power_holds']),
    )


def _kaucher_positive_improper(
    value: Tuple[Fraction, Fraction],
) -> bool:
    """Return whether a reversed-order interval has positive endpoints."""
    return value[1] < value[0] and 0 < value[1]


def zero_free_improper_division_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the zero-free improper-denominator division core in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'zero-free improper division inputs must be a dictionary',
            )
        }
    inner_left = _rational_kaucher_pair(inputs.get('inner_left'))
    outer_left = _rational_kaucher_pair(inputs.get('outer_left'))
    inner_right = _rational_kaucher_pair(inputs.get('inner_right'))
    outer_right = _rational_kaucher_pair(inputs.get('outer_right'))
    inner_reciprocal = _rational_kaucher_pair(inputs.get('inner_reciprocal'))
    outer_reciprocal = _rational_kaucher_pair(inputs.get('outer_reciprocal'))
    errors: List[str] = []
    for name, value in (
        ('inner_left', inner_left),
        ('outer_left', outer_left),
        ('inner_right', inner_right),
        ('outer_right', outer_right),
        ('inner_reciprocal', inner_reciprocal),
        ('outer_reciprocal', outer_reciprocal),
    ):
        if value is None:
            errors.append(f'{name} interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert inner_left is not None and outer_left is not None
    assert inner_right is not None and outer_right is not None
    assert inner_reciprocal is not None and outer_reciprocal is not None
    computed_inner_reciprocal = _rational_reciprocal(inner_right)
    computed_outer_reciprocal = _rational_reciprocal(outer_right)
    if computed_inner_reciprocal is None:
        errors.append('inner_right denominator is not zero-free')
    if computed_outer_reciprocal is None:
        errors.append('outer_right denominator is not zero-free')
    if errors:
        return {'errors': tuple(errors)}
    assert computed_inner_reciprocal is not None
    assert computed_outer_reciprocal is not None
    inner_division = _kaucher_mul(inner_left, computed_inner_reciprocal)
    outer_division = _kaucher_mul(outer_left, computed_outer_reciprocal)
    return {
        'errors': (),
        'inner_left': inner_left,
        'outer_left': outer_left,
        'inner_right': inner_right,
        'outer_right': outer_right,
        'inner_reciprocal': inner_reciprocal,
        'outer_reciprocal': outer_reciprocal,
        'computed_inner_reciprocal': computed_inner_reciprocal,
        'computed_outer_reciprocal': computed_outer_reciprocal,
        'inner_division': inner_division,
        'outer_division': outer_division,
        'inner_left_nonnegative_proper_holds': _kaucher_nonnegative_proper(
            inner_left
        ),
        'outer_left_nonnegative_proper_holds': _kaucher_nonnegative_proper(
            outer_left
        ),
        'inner_right_positive_improper_holds': _kaucher_positive_improper(
            inner_right
        ),
        'outer_right_positive_improper_holds': _kaucher_positive_improper(
            outer_right
        ),
        'left_inclusion_holds': _rational_box_included(
            [inner_left], [outer_left]
        ),
        'right_inclusion_holds': _rational_box_included(
            [inner_right], [outer_right]
        ),
        'inner_reciprocal_recomputed': (
            inner_reciprocal == computed_inner_reciprocal
        ),
        'outer_reciprocal_recomputed': (
            outer_reciprocal == computed_outer_reciprocal
        ),
        'reciprocal_inclusion_holds': _rational_box_included(
            [inner_reciprocal], [outer_reciprocal]
        ),
        'inner_division_recomputed': (
            _rational_kaucher_pair(inputs.get('inner_division'))
            == inner_division
        ),
        'outer_division_recomputed': (
            _rational_kaucher_pair(inputs.get('outer_division'))
            == outer_division
        ),
        'division_inclusion_recomputed': _rational_box_included(
            [inner_division], [outer_division]
        ),
    }


def check_zero_free_improper_division_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean improper-denominator division core in Python."""
    envelope = check_certificate(
        certificate,
        ZERO_FREE_IMPROPER_DIVISION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('zero-free improper division inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _ZERO_FREE_IMPROPER_DIVISION_SPEC, errors
    )
    for field in _ZERO_FREE_IMPROPER_DIVISION_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the improper-division contract'
            )
    facts = zero_free_improper_division_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in (
        'inner_left',
        'outer_left',
        'inner_right',
        'outer_right',
        'inner_reciprocal',
        'outer_reciprocal',
        'inner_division',
        'outer_division',
    ):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _ZERO_FREE_IMPROPER_DIVISION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed improper-division fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['division_inclusion_recomputed']),
    )


def negative_proper_negative_power_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the negative-base bounded negative-power core in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'negative proper negative power inputs must be a dictionary',
            )
        }
    base = _rational_kaucher_pair(inputs.get('base'))
    reciprocal = _rational_kaucher_pair(inputs.get('reciprocal'))
    result = _rational_kaucher_pair(inputs.get('result'))
    exponent = _bounded_negative_integer(
        inputs.get('exponent'),
        _NEGATIVE_PROPER_NEGATIVE_POWER_MAX_MAGNITUDE,
    )
    errors: List[str] = []
    if base is None:
        errors.append('base interval has the wrong shape')
    if reciprocal is None:
        errors.append('reciprocal interval has the wrong shape')
    if result is None:
        errors.append('result interval has the wrong shape')
    if exponent is None:
        errors.append('exponent must be a bounded negative integer')
    if errors:
        return {'errors': tuple(errors)}
    assert base is not None and reciprocal is not None
    assert result is not None and exponent is not None

    base_negative = _kaucher_strictly_negative_proper(base)
    computed_reciprocal = _rational_reciprocal(base)
    if computed_reciprocal is None:
        errors.append('base is not strictly zero-free')
        return {'errors': tuple(errors)}
    magnitude = -exponent
    recomputed = (Fraction(1), Fraction(1))
    for _ in range(magnitude):
        recomputed = _kaucher_mul(recomputed, computed_reciprocal)
    even = magnitude % 2 == 0
    if even:
        expected_lower = computed_reciprocal[1] ** magnitude
        expected_upper = computed_reciprocal[0] ** magnitude
        result_sign = _kaucher_strictly_positive_proper(result)
    else:
        expected_lower = computed_reciprocal[0] ** magnitude
        expected_upper = computed_reciprocal[1] ** magnitude
        result_sign = _kaucher_strictly_negative_proper(result)
    reciprocal_matches = reciprocal == computed_reciprocal
    lower_holds = result[0] == expected_lower
    upper_holds = result[1] == expected_upper
    result_matches = result == recomputed
    return {
        'errors': (),
        'base': base,
        'reciprocal': reciprocal,
        'result': result,
        'exponent': exponent,
        'magnitude': magnitude,
        'computed_reciprocal': computed_reciprocal,
        'recomputed_power': recomputed,
        'expected_lower': expected_lower,
        'expected_upper': expected_upper,
        'exponent_even': even,
        'base_strictly_negative_proper_holds': base_negative,
        'exponent_in_range_holds': True,
        'reciprocal_matches': reciprocal_matches,
        'result_sign_matches_parity_holds': result_sign,
        'lower_endpoint_power_holds': lower_holds,
        'upper_endpoint_power_holds': upper_holds,
        'negative_power_result_matches': result_matches,
        'negative_proper_negative_power_holds': bool(
            base_negative
            and reciprocal_matches
            and result_sign
            and lower_holds
            and upper_holds
            and result_matches
        ),
    }


def check_negative_proper_negative_power_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean negative-base negative-power core in Python."""
    envelope = check_certificate(
        certificate,
        NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            (
                'negative proper negative power inputs must be a dictionary',
            ),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _NEGATIVE_PROPER_NEGATIVE_POWER_SPEC, errors
    )
    for field in _NEGATIVE_PROPER_NEGATIVE_POWER_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the negative-base negative-power '
                'contract'
            )
    facts = negative_proper_negative_power_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if inputs.get('exponent') != facts['exponent']:
        errors.append('exponent does not match the recomputed power input')
    for field in ('base', 'reciprocal', 'result'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed endpoints')
    for field in _NEGATIVE_PROPER_NEGATIVE_POWER_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed negative-power fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['negative_proper_negative_power_holds']),
    )


_DECORATION_RANKS = {'ILL': 0, 'TRV': 1, 'DEF': 2, 'DAC': 3, 'COM': 4}


def _parse_decorated_interval(value: Any) -> Optional[Tuple[Any, ...]]:
    """Parse a finite/empty/NaI decorated interval proof input."""
    if not isinstance(value, dict):
        return None
    kind = value.get('kind')
    decoration = value.get('decoration')
    if not isinstance(decoration, str) or decoration not in _DECORATION_RANKS:
        return None
    if kind == 'finite':
        endpoints = _rational_kaucher_pair(value.get('endpoints'))
        if endpoints is None:
            return None
        return ('finite', endpoints, decoration)
    if kind == 'empty':
        if decoration != 'TRV':
            return None
        return ('empty',)
    if kind == 'nai':
        if decoration != 'ILL':
            return None
        return ('nai',)
    return None


def _decorated_has_ill(state: Tuple[Any, ...]) -> bool:
    return state[0] == 'nai' or (state[0] == 'finite' and state[2] == 'ILL')


def _decoration_min(left: str, right: str) -> str:
    return left if _DECORATION_RANKS[left] <= _DECORATION_RANKS[right] else right


def _decorated_mul(
    left: Tuple[Any, ...], right: Tuple[Any, ...]
) -> Tuple[Any, ...]:
    """Apply the rational decorated-product boundary policy."""
    if _decorated_has_ill(left) or _decorated_has_ill(right):
        return ('nai',)
    if left[0] == 'empty' or right[0] == 'empty':
        return ('empty',)
    return (
        'finite',
        _kaucher_mul(left[1], right[1]),
        _decoration_min(left[2], right[2]),
    )


def _decorated_add(
    left: Tuple[Any, ...], right: Tuple[Any, ...]
) -> Tuple[Any, ...]:
    """Apply the rational decorated-sum boundary policy."""
    if _decorated_has_ill(left) or _decorated_has_ill(right):
        return ('nai',)
    if left[0] == 'empty' or right[0] == 'empty':
        return ('empty',)
    return (
        'finite',
        _kaucher_add(left[1], right[1]),
        _decoration_min(left[2], right[2]),
    )


def _parse_option_decorated_interval(value: Any) -> Optional[Tuple[Any, ...]]:
    """Parse an Option DecoratedInterval proof input.

    ``{"kind": "none"}`` is the explicit sentinel for the model-level
    unsupported branch. Malformed values return ``None`` and are never treated
    as that sentinel.
    """
    if isinstance(value, dict) and value.get('kind') == 'none':
        if set(value) == {'kind'}:
            return ('none',)
        return None
    return _parse_decorated_interval(value)


def _kaucher_projection_contains_zero(pair: Tuple[Fraction, Fraction]) -> bool:
    lower, upper = _kaucher_pro(pair)
    return lower <= 0 <= upper


def _kaucher_is_point_zero(pair: Tuple[Fraction, Fraction]) -> bool:
    return pair[0] == 0 and pair[1] == 0


def _decorated_div_proper_zero_boundary(
    left: Tuple[Any, ...], right: Tuple[Any, ...]
) -> Optional[Tuple[Any, ...]]:
    """Apply the WP-2 proper zero-divisor boundary policy."""
    if _decorated_has_ill(left) or _decorated_has_ill(right):
        return ('nai',)
    if left[0] == 'empty' or right[0] == 'empty':
        return ('empty',)
    if left[0] != 'finite' or right[0] != 'finite':
        return None
    if _kaucher_projection_contains_zero(right[1]):
        if _kaucher_projection_contains_zero(left[1]):
            return ('nai',)
        if _kaucher_is_point_zero(right[1]):
            return ('nai',)
        return ('none',)
    reciprocal = _rational_reciprocal(right[1])
    if reciprocal is None:
        return None
    return (
        'finite',
        _kaucher_mul(left[1], reciprocal),
        _decoration_min(left[2], right[2]),
    )


def proper_zero_divisor_boundary_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the WP-2 proper zero-divisor boundary policy in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('proper zero-divisor inputs must be a dictionary',)
        }
    left = _parse_decorated_interval(inputs.get('left'))
    right = _parse_decorated_interval(inputs.get('right'))
    result = _parse_option_decorated_interval(inputs.get('result'))
    errors: List[str] = []
    if left is None:
        errors.append('left decorated interval has the wrong shape')
    if right is None:
        errors.append('right decorated interval has the wrong shape')
    if result is None:
        errors.append('result decorated option has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None and result is not None
    if left[0] != 'finite' or right[0] != 'finite':
        errors.append('proper zero-divisor operands must be finite intervals')
        return {'errors': tuple(errors)}
    recomputed = _decorated_div_proper_zero_boundary(left, right)
    if recomputed is None:
        errors.append('proper zero-divisor inputs cannot be recomputed')
        return {'errors': tuple(errors)}
    left_finite = left[0] == 'finite'
    right_finite = right[0] == 'finite'
    left_proper = not left_finite or left[1][0] <= left[1][1]
    right_proper = not right_finite or right[1][0] <= right[1][1]
    left_zero = left_finite and _kaucher_projection_contains_zero(left[1])
    right_zero = right_finite and _kaucher_projection_contains_zero(right[1])
    right_point_zero = right_finite and _kaucher_is_point_zero(right[1])
    decorations_not_ill = not _decorated_has_ill(left) and not _decorated_has_ill(
        right
    )
    zero_over_zero_law = not (left_zero and right_zero) or result == ('nai',)
    point_zero_law = not (
        not left_zero and right_point_zero
    ) or result == ('nai',)
    nondegenerate_law = not (
        not left_zero and right_zero and not right_point_zero
    ) or result == ('none',)
    result_matches = result == recomputed
    return {
        'errors': (),
        'left_state': left,
        'right_state': right,
        'result_state': result,
        'recomputed_state': recomputed,
        'left_state_decoded': True,
        'right_state_decoded': True,
        'result_state_decoded': True,
        'left_proper_holds': left_proper,
        'right_proper_holds': right_proper,
        'decorations_not_ill_holds': decorations_not_ill,
        'zero_over_zero_law_holds': zero_over_zero_law,
        'point_zero_law_holds': point_zero_law,
        'nondegenerate_zero_divisor_law_holds': nondegenerate_law,
        'result_matches_recomputed': result_matches,
        'proper_zero_divisor_boundary_holds': bool(
            left_proper
            and right_proper
            and decorations_not_ill
            and zero_over_zero_law
            and point_zero_law
            and nondegenerate_law
            and result_matches
        ),
    }


def check_proper_zero_divisor_boundary_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean proper zero-divisor boundary core in Python."""
    envelope = check_certificate(
        certificate,
        PROPER_ZERO_DIVISOR_BOUNDARY_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('proper zero-divisor inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _PROPER_ZERO_DIVISOR_SPEC, errors
    )
    for field in _PROPER_ZERO_DIVISOR_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the proper zero-divisor contract'
            )
    facts = proper_zero_divisor_boundary_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field, parser in (
        ('left', _parse_decorated_interval),
        ('right', _parse_decorated_interval),
        ('result', _parse_option_decorated_interval),
    ):
        if parser(inputs.get(field)) != facts[field + '_state']:
            errors.append(
                f'{field} does not match the recomputed boundary state'
            )
    for field in _PROPER_ZERO_DIVISOR_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero-divisor fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['proper_zero_divisor_boundary_holds']),
    )


def _rational_inv(
    value: Tuple[Fraction, Fraction],
) -> Optional[Tuple[Fraction, Fraction]]:
    """Return exact Kaucher inverse endpoints ``(1/lower, 1/upper)``.

    This is deliberately not ``_rational_reciprocal``, which reverses the
    endpoints and belongs to ``krDiv``.
    """
    if not _rational_zero_free(value):
        return None
    return Fraction(1) / value[0], Fraction(1) / value[1]


def _decorated_inv_proper_zero_boundary(
    state: Tuple[Any, ...],
) -> Optional[Tuple[Any, ...]]:
    """Apply the WP-2 proper zero-inverse boundary policy."""
    if state[0] != 'finite':
        return None
    if _kaucher_projection_contains_zero(state[1]):
        if _kaucher_is_point_zero(state[1]):
            return ('nai',)
        return ('none',)
    inverse = _rational_inv(state[1])
    if inverse is None:
        return None
    return ('finite', inverse, state[2])


def proper_zero_inverse_boundary_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the WP-2 proper zero-inverse boundary policy in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('proper zero-inverse inputs must be a dictionary',)
        }
    operand = _parse_decorated_interval(inputs.get('operand'))
    result = _parse_option_decorated_interval(inputs.get('result'))
    errors: List[str] = []
    if operand is None:
        errors.append('operand decorated interval has the wrong shape')
    if result is None:
        errors.append('result decorated option has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert operand is not None and result is not None
    operand_finite = operand[0] == 'finite'
    operand_proper = not operand_finite or operand[1][0] <= operand[1][1]
    decoration_not_ill = not _decorated_has_ill(operand)
    point_zero = operand_finite and _kaucher_is_point_zero(operand[1])
    operand_zero = operand_finite and _kaucher_projection_contains_zero(
        operand[1]
    )
    recomputed = (
        _decorated_inv_proper_zero_boundary(operand)
        if operand_finite
        else None
    )
    if operand_finite and recomputed is None:
        errors.append('proper zero-inverse operand cannot be recomputed')
        return {'errors': tuple(errors)}
    expected_finite = (
        recomputed
        if recomputed is not None and recomputed[0] == 'finite'
        else None
    )
    point_zero_law = not point_zero or result == ('nai',)
    zero_divisor_law = not (
        operand_zero and not point_zero
    ) or result == ('none',)
    zero_free_law = not (
        operand_finite and not operand_zero
    ) or (expected_finite is not None and result == expected_finite)
    result_matches = operand_finite and result == recomputed
    return {
        'errors': (),
        'operand_state': operand,
        'result_state': result,
        'recomputed_state': recomputed,
        'operand_state_decoded': True,
        'result_state_decoded': True,
        'operand_finite_holds': operand_finite,
        'operand_proper_holds': operand_proper,
        'decoration_not_ill_holds': decoration_not_ill,
        'point_zero_law_holds': point_zero_law,
        'zero_divisor_law_holds': zero_divisor_law,
        'zero_free_law_holds': zero_free_law,
        'result_matches_recomputed': result_matches,
        'proper_zero_inverse_boundary_holds': bool(
            operand_finite
            and operand_proper
            and decoration_not_ill
            and point_zero_law
            and zero_divisor_law
            and zero_free_law
            and result_matches
        ),
    }


def check_proper_zero_inverse_boundary_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean proper zero-inverse boundary core in Python."""
    envelope = check_certificate(
        certificate,
        PROPER_ZERO_INVERSE_BOUNDARY_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('proper zero-inverse inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _PROPER_ZERO_INVERSE_SPEC, errors
    )
    for field in _PROPER_ZERO_INVERSE_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the proper zero-inverse contract'
            )
    facts = proper_zero_inverse_boundary_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field, parser in (
        ('operand', _parse_decorated_interval),
        ('result', _parse_option_decorated_interval),
    ):
        if parser(inputs.get(field)) != facts[field + '_state']:
            errors.append(
                f'{field} does not match the recomputed inverse boundary state'
            )
    for field in _PROPER_ZERO_INVERSE_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero-inverse fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['proper_zero_inverse_boundary_holds']),
    )


def true_zero_interval_division_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the WP-2 algebraic zero-interval division core in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('true zero-interval division inputs must be a dictionary',)
        }
    operand = _rational_kaucher_pair(inputs.get('operand'))
    result = _rational_kaucher_pair(inputs.get('result'))
    errors: List[str] = []
    if operand is None:
        errors.append('operand endpoint pair has the wrong shape')
    if result is None:
        errors.append('result endpoint pair has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert operand is not None and result is not None
    zero_interval = (Fraction(0), Fraction(0))
    reciprocal = _rational_reciprocal_total(operand)
    divided_by_zero = _kaucher_mul(operand, zero_interval)
    zero_divided = _kaucher_mul(zero_interval, reciprocal)
    result_is_zero = result == zero_interval
    division_by_zero_law = divided_by_zero == zero_interval
    zero_divided_law = zero_divided == zero_interval
    result_matches = result == divided_by_zero == zero_divided
    return {
        'errors': (),
        'operand': operand,
        'result': result,
        'recomputed_result': zero_interval,
        'operand_decoded': True,
        'result_decoded': True,
        'operand_rational_holds': True,
        'result_is_zero_interval': result_is_zero,
        'division_by_zero_law_holds': division_by_zero_law,
        'zero_divided_law_holds': zero_divided_law,
        'result_matches_recomputed': result_matches,
        'true_zero_interval_division_holds': bool(
            division_by_zero_law and zero_divided_law and result_matches
        ),
    }


def check_true_zero_interval_division_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean algebraic zero-interval division law in Python."""
    envelope = check_certificate(
        certificate,
        TRUE_ZERO_INTERVAL_DIVISION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('true zero-interval division inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _TRUE_ZERO_INTERVAL_DIVISION_SPEC, errors
    )
    for field in _TRUE_ZERO_INTERVAL_DIVISION_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the true zero-division contract'
            )
    facts = true_zero_interval_division_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('operand', 'result'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(
                f'{field} does not match the recomputed rational endpoints'
            )
    for field in _TRUE_ZERO_INTERVAL_DIVISION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero-division fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['true_zero_interval_division_holds']),
    )


def kaucher_zero_divisor_iff_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the unrestricted finite-rational zero-product iff in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('Kaucher zero-divisor inputs must be a dictionary',)
        }
    left = _rational_kaucher_pair(inputs.get('left'))
    right = _rational_kaucher_pair(inputs.get('right'))
    product = _rational_kaucher_pair(inputs.get('product'))
    errors: List[str] = []
    if left is None:
        errors.append('left endpoint pair has the wrong shape')
    if right is None:
        errors.append('right endpoint pair has the wrong shape')
    if product is None:
        errors.append('product endpoint pair has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None and product is not None
    lower_equation, upper_equation = (
        _kaucher_zero_divisor_endpoint_equations(left, right)
    )
    classification_holds = lower_equation and upper_equation
    recomputed_product = _kaucher_mul(left, right)
    product_matches = product == recomputed_product
    zero_interval = (Fraction(0), Fraction(0))
    zero_product = recomputed_product == zero_interval
    left_nonzero = left != zero_interval
    right_nonzero = right != zero_interval
    return {
        'errors': (),
        'left': left,
        'right': right,
        'product': product,
        'recomputed_product': recomputed_product,
        'left_decoded': True,
        'right_decoded': True,
        'product_decoded': True,
        'lower_endpoint_equation_holds': lower_equation,
        'upper_endpoint_equation_holds': upper_equation,
        'endpoint_classification_holds': classification_holds,
        'product_matches_recomputed': product_matches,
        'kaucher_zero_divisor_iff_holds': zero_product == classification_holds,
        'left_nonzero': left_nonzero,
        'right_nonzero': right_nonzero,
    }


def check_kaucher_zero_divisor_iff_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean Kaucher zero-divisor iff core in Python."""
    envelope = check_certificate(
        certificate,
        KAUCHER_ZERO_DIVISOR_IFF_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('Kaucher zero-divisor inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _KAUCHER_ZERO_DIVISOR_IFF_SPEC, errors
    )
    facts = kaucher_zero_divisor_iff_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('left', 'right', 'product'):
        if _rational_kaucher_pair(inputs.get(field)) != facts[field]:
            errors.append(
                f'{field} does not match the recomputed rational endpoints'
            )
    for field in _KAUCHER_ZERO_DIVISOR_IFF_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero-divisor fact'
            )
    if inputs.get('product_matches_recomputed') is not True:
        errors.append(
            'product_matches_recomputed must be true for a Kaucher '
            'zero-divisor certificate'
        )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['kaucher_zero_divisor_iff_holds']),
    )


def _binary64_exact_integer(value: Any) -> Optional[int]:
    """Parse an exact Python integer; booleans and floats are not integers."""
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _binary64_fraction_value(value: Any) -> Optional[Fraction]:
    """Parse the strict rational wire format used by slice 3a."""
    if not isinstance(value, dict):
        return None
    numerator = _binary64_exact_integer(value.get('numerator'))
    denominator = _binary64_exact_integer(value.get('denominator'))
    if numerator is None or denominator is None or denominator <= 0:
        return None
    return Fraction(numerator, denominator)


@_binary64_normalized_facts
def binary64_positive_normal_decode_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the exact binary64 positive-normal decode contract in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 positive-normal inputs must be a dictionary',
            )
        }
    sign = inputs.get('sign')
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    mantissa = _binary64_exact_integer(inputs.get('mantissa'))
    value = _binary64_fraction_value(inputs.get('value'))
    errors: List[str] = []
    if not isinstance(sign, bool):
        errors.append('sign must be a boolean')
    if exponent is None:
        errors.append('exponent must be an exact integer')
    if mantissa is None:
        errors.append('mantissa must be an exact integer')
    if value is None:
        errors.append('value must be an exact rational numerator/denominator')
    if errors:
        return {'errors': tuple(errors)}
    assert isinstance(sign, bool)
    assert exponent is not None and mantissa is not None and value is not None
    bits_decoded = True
    sign_positive_holds = sign is False
    exponent_normal_holds = 1 <= exponent <= 2046
    mantissa_field_holds = 0 <= mantissa < 2 ** 52
    value_rational_holds = True
    recomputed_value = (
        Fraction(2 ** 52 + mantissa) * Fraction(2) ** (exponent - 1075)
    )
    value_matches_recomputed = value == recomputed_value
    decode_encode_holds = (
        bits_decoded
        and sign_positive_holds
        and exponent_normal_holds
        and mantissa_field_holds
        and value_rational_holds
        and value_matches_recomputed
    )
    holds = (
        decode_encode_holds
        and value_matches_recomputed
    )
    return {
        'errors': (),
        'sign': sign,
        'exponent': exponent,
        'mantissa': mantissa,
        'value': value,
        'recomputed_value': recomputed_value,
        'bits_decoded': bits_decoded,
        'sign_positive_holds': sign_positive_holds,
        'exponent_normal_holds': exponent_normal_holds,
        'mantissa_field_holds': mantissa_field_holds,
        'value_rational_holds': value_rational_holds,
        'value_matches_recomputed': value_matches_recomputed,
        'decode_encode_holds': decode_encode_holds,
        'binary64_positive_normal_decode_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_positive_normal_decode_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean binary64 positive-normal decode core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_POSITIVE_NORMAL_DECODE_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 positive-normal inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_POSITIVE_NORMAL_DECODE_SPEC, errors
    )
    facts = binary64_positive_normal_decode_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if inputs.get('sign') is not facts['sign']:
        errors.append('sign does not match the recomputed binary64 field')
    if _binary64_exact_integer(inputs.get('exponent')) != facts['exponent']:
        errors.append('exponent does not match the recomputed integer field')
    if _binary64_exact_integer(inputs.get('mantissa')) != facts['mantissa']:
        errors.append('mantissa does not match the recomputed integer field')
    if _binary64_fraction_value(inputs.get('value')) != facts['value']:
        errors.append('value does not match the recomputed rational value')
    for field in _BINARY64_POSITIVE_NORMAL_DECODE_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed binary64 fact'
            )
    for field in (
        'bits_decoded',
        'value_rational_holds',
        'value_matches_recomputed',
        'decode_encode_holds',
        'binary64_positive_normal_decode_holds',
    ):
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 decode certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['binary64_positive_normal_decode_holds']),
    )


def _binary64_bits_shape(value: Any) -> Optional[Tuple[int, int]]:
    """Parse the strict positive-normal bit container wire shape."""
    if not isinstance(value, dict):
        return None
    if value.get('sign') is not False:
        return None
    exponent = _binary64_exact_integer(value.get('exponent'))
    mantissa = _binary64_exact_integer(value.get('mantissa'))
    if exponent is None or mantissa is None:
        return None
    return exponent, mantissa


def _binary64_rounding_components(
    exponent: int, value: Fraction
) -> Tuple[Fraction, Fraction, int, int]:
    """Return step, scaled significand and floor/ceil significand offsets."""
    step = Fraction(2) ** (exponent - 1075)
    scaled = value / step - Fraction(2 ** 52)
    return step, scaled, math.floor(scaled), math.ceil(scaled)


@_binary64_normalized_facts
def binary64_normal_outward_rounding_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the model-level outward binary64 rounding contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 outward-rounding inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    value = _binary64_fraction_value(inputs.get('value'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    if exponent is None:
        errors.append('exponent must be an exact integer')
    if value is None:
        errors.append('value must be an exact rational numerator/denominator')
    if down_bits is None:
        errors.append('down_bits has the wrong binary64 bit shape')
    if up_bits is None:
        errors.append('up_bits has the wrong binary64 bit shape')
    if down_value is None:
        errors.append('down_value must be an exact rational value')
    if up_value is None:
        errors.append('up_value must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None and value is not None
    assert down_bits is not None and up_bits is not None
    assert down_value is not None and up_value is not None
    exponent_normal_holds = 1 <= exponent <= 2045
    step, scaled, down_mantissa, up_mantissa = (
        _binary64_rounding_components(exponent, value)
    )
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa_valid = 0 <= down_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_mantissa < 2 ** 52
    bits_encoded = (
        down_bits == (exponent, down_mantissa)
        and up_bits == (exponent, up_mantissa)
    )
    down_decoded = Fraction(2 ** 52 + down_mantissa) * step
    up_decoded = Fraction(2 ** 52 + up_mantissa) * step
    down_decodes = down_value == down_decoded
    up_decodes = up_value == up_decoded
    down_le_value = down_decoded <= value
    value_le_up = value <= up_decoded
    holds = all(
        (
            bits_encoded,
            exponent_normal_holds,
            scaled_in_range,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_value,
            value_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'value': value,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'step': step,
        'scaled': scaled,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'bits_encoded': bits_encoded,
        'exponent_normal_holds': exponent_normal_holds,
        'value_rational_holds': True,
        'scaled_in_range': scaled_in_range,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_value': down_le_value,
        'value_le_up': value_le_up,
        'outward_rounding_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_normal_outward_rounding_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean binary64 outward-rounding core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 outward-rounding inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_NORMAL_OUTWARD_ROUNDING_SPEC, errors
    )
    facts = binary64_normal_outward_rounding_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _binary64_exact_integer(inputs.get('exponent')) != facts['exponent']:
        errors.append('exponent does not match the recomputed integer field')
    if _binary64_fraction_value(inputs.get('value')) != facts['value']:
        errors.append('value does not match the recomputed rational value')
    for field in ('down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field in ('down_value', 'up_value'):
        if _binary64_fraction_value(inputs.get(field)) != facts[
            field.replace('_value', '_decoded')
        ]:
            errors.append(f'{field} does not match the recomputed endpoint')
    for field in _BINARY64_NORMAL_OUTWARD_ROUNDING_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed outward fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 outward certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_rounding_holds']),
    )


def _binary64_decode_from_fields(
    exponent: int, mantissa: int
) -> Tuple[Fraction, Fraction]:
    """Return step and exact positive-normal decode for integer fields."""
    step = Fraction(2) ** (exponent - 1075)
    return step, Fraction(2 ** 52 + mantissa) * step


@_binary64_normalized_facts
def binary64_positive_normal_addition_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the same-binade positive-normal addition enclosure contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 addition inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    left_bits = _binary64_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    sum_value = _binary64_fraction_value(inputs.get('sum_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    if exponent is None:
        errors.append('exponent must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('sum_value', sum_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert sum_value is not None and down_value is not None and up_value is not None
    exponent_normal_holds = 1 <= exponent <= 2044
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_decoded = (
        _binary64_decode_from_fields(exponent, left_bits[1])
    )
    right_step, right_decoded = (
        _binary64_decode_from_fields(exponent, right_bits[1])
    )
    sum_recomputed = left_decoded + right_decoded
    out_exponent = exponent + 1
    out_step = Fraction(2) ** (out_exponent - 1075)
    scaled = sum_recomputed / out_step - Fraction(2 ** 52)
    scaled_average = Fraction(left_bits[1] + right_bits[1], 2)
    scaled_matches_average = scaled == scaled_average
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_mantissa_valid = 0 <= down_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (out_exponent, down_mantissa)
    up_bits_encoded = up_bits == (out_exponent, up_mantissa)
    _, down_decoded = _binary64_decode_from_fields(
        out_exponent, down_mantissa
    )
    _, up_decoded = _binary64_decode_from_fields(out_exponent, up_mantissa)
    left_decode_matches = left_value == left_decoded
    right_decode_matches = right_value == right_decoded
    sum_matches_recomputed = sum_value == sum_recomputed
    down_decodes = down_value == down_decoded
    up_decodes = up_value == up_decoded
    down_le_sum = down_decoded <= sum_recomputed
    sum_le_up = sum_recomputed <= up_decoded
    holds = all(
        (
            exponent_normal_holds,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            sum_matches_recomputed,
            scaled_matches_average,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_sum,
            sum_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_decoded': left_decoded,
        'right_decoded': right_decoded,
        'sum_recomputed': sum_recomputed,
        'out_exponent': out_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_average': scaled_average,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'exponent_normal_holds': exponent_normal_holds,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'sum_matches_recomputed': sum_matches_recomputed,
        'scaled_matches_average': scaled_matches_average,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_sum': down_le_sum,
        'sum_le_up': sum_le_up,
        'outward_addition_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_positive_normal_addition_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean positive-normal addition core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_POSITIVE_NORMAL_ADDITION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 addition inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_POSITIVE_NORMAL_ADDITION_SPEC, errors
    )
    facts = binary64_positive_normal_addition_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _binary64_exact_integer(inputs.get('exponent')) != facts['exponent']:
        errors.append('exponent does not match the recomputed integer field')
    for field in ('left_bits', 'right_bits', 'down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_decoded'),
        ('right_value', 'right_decoded'),
        ('sum_value', 'sum_recomputed'),
        ('down_value', 'down_decoded'),
        ('up_value', 'up_decoded'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_POSITIVE_NORMAL_ADDITION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed addition fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 addition certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_addition_holds']),
    )


# C4-strict slice 1: exact-sum enclosure for two same-binade negative normal
# bit patterns via negation symmetry. The checker recomputes the magnitude
# decodes, the signed decodes, the negated sum, the magnitude average and
# range, the swapped floor/ceil containers (down holds the magnitude ceil,
# up holds the magnitude floor) and both signed outward inequalities from
# exact built-in wire values. The Lean theorem reuses the accepted
# positive-normal rounding core; it is not mixed-sign arithmetic,
# subtraction, multiplication, division, cross-binade renormalization,
# IEEE rounding-mode conformance, overflow/underflow, subnormal,
# NaN/Infinity, fenv or compiled conformance.
_BINARY64_NEGATIVE_NORMAL_ADDITION_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'binary64_negative_subtraction',
        'binary64_negative_multiplication',
        'binary64_negative_division',
        'mixed_sign_binary64_arithmetic',
        'binary64_subtraction',
        'binary64_multiplication',
        'binary64_division',
        'cross_binade_renormalization',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_NEGATIVE_NORMAL_ADDITION_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_negative_normal_addition_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'left_sign_negative',
        'right_sign_negative',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'sum_matches_recomputed',
        'scaled_matches_average',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_sum',
        'sum_le_up',
        'outward_addition_holds',
    ),
    'excluded_claims': _BINARY64_NEGATIVE_NORMAL_ADDITION_NON_CLAIMS,
    'conclusion': (
        'exact_negative_sum_enclosed_by_binary64_negative_floor_ceil'
    ),
}


def binary64_negative_normal_addition_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 negative addition core."""
    return dict(_BINARY64_NEGATIVE_NORMAL_ADDITION_SPEC)


def _binary64_negative_bits_shape(value: Any) -> Optional[Tuple[int, int]]:
    """Parse the strict negative-normal bit container wire shape."""
    if not isinstance(value, dict):
        return None
    if value.get('sign') is not True:
        return None
    exponent = _binary64_exact_integer(value.get('exponent'))
    mantissa = _binary64_exact_integer(value.get('mantissa'))
    if exponent is None or mantissa is None:
        return None
    return exponent, mantissa


@_binary64_normalized_facts
def binary64_negative_normal_addition_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the same-binade negative-normal addition enclosure contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 negative addition inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    left_bits = _binary64_negative_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_negative_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_negative_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_negative_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    sum_value = _binary64_fraction_value(inputs.get('sum_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    if exponent is None:
        errors.append('exponent must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('sum_value', sum_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert sum_value is not None and down_value is not None and up_value is not None
    exponent_normal_holds = 1 <= exponent <= 2044
    left_sign_negative = True
    right_sign_negative = True
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_magnitude = (
        _binary64_decode_from_fields(exponent, left_bits[1])
    )
    right_step, right_magnitude = (
        _binary64_decode_from_fields(exponent, right_bits[1])
    )
    left_signed = -left_magnitude
    right_signed = -right_magnitude
    sum_recomputed = -(left_magnitude + right_magnitude)
    out_exponent = exponent + 1
    out_step = Fraction(2) ** (out_exponent - 1075)
    scaled = (left_magnitude + right_magnitude) / out_step - Fraction(2 ** 52)
    scaled_average = Fraction(left_bits[1] + right_bits[1], 2)
    scaled_matches_average = scaled == scaled_average
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    # Negation symmetry swaps the containers: the down container holds
    # the magnitude ceil, the up container holds the magnitude floor.
    down_container_mantissa = up_mantissa
    up_container_mantissa = down_mantissa
    down_mantissa_valid = 0 <= down_container_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_container_mantissa < 2 ** 52
    # Negation symmetry swaps the containers: down holds the magnitude
    # ceil, up holds the magnitude floor.
    down_bits_encoded = down_bits == (out_exponent, down_container_mantissa)
    up_bits_encoded = up_bits == (out_exponent, up_container_mantissa)
    _, down_magnitude = _binary64_decode_from_fields(
        out_exponent, down_container_mantissa
    )
    _, up_magnitude = _binary64_decode_from_fields(
        out_exponent, up_container_mantissa
    )
    left_decode_matches = left_value == left_signed
    right_decode_matches = right_value == right_signed
    sum_matches_recomputed = sum_value == sum_recomputed
    down_decodes = down_value == -down_magnitude
    up_decodes = up_value == -up_magnitude
    down_le_sum = -down_magnitude <= sum_recomputed
    sum_le_up = sum_recomputed <= -up_magnitude
    holds = all(
        (
            exponent_normal_holds,
            left_sign_negative,
            right_sign_negative,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            sum_matches_recomputed,
            scaled_matches_average,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_sum,
            sum_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_magnitude': left_magnitude,
        'right_magnitude': right_magnitude,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'sum_recomputed': sum_recomputed,
        'out_exponent': out_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_average': scaled_average,
        'down_mantissa': down_container_mantissa,
        'up_mantissa': up_container_mantissa,
        'down_magnitude': down_magnitude,
        'up_magnitude': up_magnitude,
        'exponent_normal_holds': exponent_normal_holds,
        'left_sign_negative': left_sign_negative,
        'right_sign_negative': right_sign_negative,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'sum_matches_recomputed': sum_matches_recomputed,
        'scaled_matches_average': scaled_matches_average,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_sum': down_le_sum,
        'sum_le_up': sum_le_up,
        'outward_addition_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_negative_normal_addition_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean negative-normal addition core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_NEGATIVE_NORMAL_ADDITION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 negative addition inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_NEGATIVE_NORMAL_ADDITION_SPEC, errors
    )
    facts = binary64_negative_normal_addition_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _binary64_exact_integer(inputs.get('exponent')) != facts['exponent']:
        errors.append('exponent does not match the recomputed integer field')
    for field in ('left_bits', 'right_bits', 'down_bits', 'up_bits'):
        if _binary64_negative_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_signed'),
        ('right_value', 'right_signed'),
        ('sum_value', 'sum_recomputed'),
        ('down_value', 'down_magnitude'),
        ('up_value', 'up_magnitude'),
    ):
        if recomputed in ('down_magnitude', 'up_magnitude'):
            expected = -facts[recomputed]
        else:
            expected = facts[recomputed]
        if _binary64_fraction_value(inputs.get(field)) != expected:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_NEGATIVE_NORMAL_ADDITION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed negative addition fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 negative addition certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_addition_holds']),
    )


@_binary64_normalized_facts
def binary64_positive_normal_subtraction_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the same-binade positive-normal subtraction enclosure contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 subtraction inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    output_exponent = _binary64_exact_integer(inputs.get('output_exponent'))
    shift = _binary64_exact_integer(inputs.get('shift'))
    left_bits = _binary64_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    difference_value = _binary64_fraction_value(inputs.get('difference_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    for name, value in (
        ('exponent', exponent),
        ('output_exponent', output_exponent),
        ('shift', shift),
    ):
        if value is None:
            errors.append(f'{name} must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('difference_value', difference_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert output_exponent is not None and shift is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert difference_value is not None
    assert down_value is not None and up_value is not None
    if shift > 2044:
        return {'errors': ('shift exceeds the declared binade range',)}
    exponent_normal_holds = 1 <= exponent <= 2044
    output_exponent_normal_holds = 1 <= output_exponent <= 2045
    shift_nonnegative_holds = shift >= 0
    exponent_relation_holds = exponent == output_exponent + shift
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_decoded = (
        _binary64_decode_from_fields(exponent, left_bits[1])
    )
    right_step, right_decoded = (
        _binary64_decode_from_fields(exponent, right_bits[1])
    )
    difference_recomputed = left_decoded - right_decoded
    mantissa_difference = left_bits[1] - right_bits[1]
    difference_nonnegative_holds = (
        right_bits[1] <= left_bits[1] and Fraction(0) <= difference_recomputed
    )
    shifted_difference = mantissa_difference * 2 ** shift
    shifted_difference_in_range = (
        2 ** 52 <= shifted_difference <= 2 ** 53 - 1
    )
    out_step = Fraction(2) ** (output_exponent - 1075)
    scaled = difference_recomputed / out_step - Fraction(2 ** 52)
    scaled_shifted = Fraction(shifted_difference) - Fraction(2 ** 52)
    scaled_matches_shifted_difference = scaled == scaled_shifted
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_mantissa_valid = 0 <= down_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (output_exponent, down_mantissa)
    up_bits_encoded = up_bits == (output_exponent, up_mantissa)
    _, down_decoded = _binary64_decode_from_fields(
        output_exponent, down_mantissa
    )
    _, up_decoded = _binary64_decode_from_fields(
        output_exponent, up_mantissa
    )
    left_decode_matches = left_value == left_decoded
    right_decode_matches = right_value == right_decoded
    difference_matches_recomputed = difference_value == difference_recomputed
    down_decodes = down_value == down_decoded
    up_decodes = up_value == up_decoded
    down_le_difference = down_decoded <= difference_recomputed
    difference_le_up = difference_recomputed <= up_decoded
    holds = all(
        (
            exponent_normal_holds,
            output_exponent_normal_holds,
            shift_nonnegative_holds,
            exponent_relation_holds,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            difference_matches_recomputed,
            difference_nonnegative_holds,
            shifted_difference_in_range,
            scaled_matches_shifted_difference,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_difference,
            difference_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_decoded': left_decoded,
        'right_decoded': right_decoded,
        'difference_recomputed': difference_recomputed,
        'mantissa_difference': mantissa_difference,
        'shifted_difference': shifted_difference,
        'out_exponent': output_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_shifted': scaled_shifted,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'exponent_normal_holds': exponent_normal_holds,
        'output_exponent_normal_holds': output_exponent_normal_holds,
        'shift_nonnegative_holds': shift_nonnegative_holds,
        'exponent_relation_holds': exponent_relation_holds,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'difference_matches_recomputed': difference_matches_recomputed,
        'difference_nonnegative_holds': difference_nonnegative_holds,
        'shifted_difference_in_range': shifted_difference_in_range,
        'scaled_matches_shifted_difference': scaled_matches_shifted_difference,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_difference': down_le_difference,
        'difference_le_up': difference_le_up,
        'outward_subtraction_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_positive_normal_subtraction_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean positive-normal subtraction core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_POSITIVE_NORMAL_SUBTRACTION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 subtraction inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_POSITIVE_NORMAL_SUBTRACTION_SPEC, errors
    )
    facts = binary64_positive_normal_subtraction_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('exponent', 'output_exponent', 'shift'):
        if _binary64_exact_integer(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed integer field')
    for field in ('left_bits', 'right_bits', 'down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_decoded'),
        ('right_value', 'right_decoded'),
        ('difference_value', 'difference_recomputed'),
        ('down_value', 'down_decoded'),
        ('up_value', 'up_decoded'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_POSITIVE_NORMAL_SUBTRACTION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed subtraction fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 subtraction certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_subtraction_holds']),
    )


# C4-strict slice 2: exact-difference enclosure for two same-binade negative
# normal bit patterns with a nonpositive result. The checker recomputes the
# magnitude decodes, the signed decodes, the negated magnitude difference,
# the output-binade witness, the shifted difference range, the swapped
# containers (down holds the magnitude ceil, up the magnitude floor) and both
# signed outward inequalities from exact built-in wire values. The Lean
# theorem reuses the accepted positive-normal subtraction core on the
# magnitude difference; the positive-result case (mL < mR) is a separate
# slice. This is not mixed-sign arithmetic, multiplication, division,
# cross-binade renormalization, IEEE rounding-mode conformance,
# overflow/underflow, subnormal, NaN/Infinity, fenv or compiled conformance.
_BINARY64_NEGATIVE_NORMAL_SUBTRACTION_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'binary64_negative_addition',
        'binary64_negative_multiplication',
        'binary64_negative_division',
        'binary64_positive_result_difference',
        'mixed_sign_binary64_arithmetic',
        'binary64_subtraction',
        'binary64_multiplication',
        'binary64_division',
        'cross_binade_renormalization',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_NEGATIVE_NORMAL_SUBTRACTION_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_negative_normal_subtraction_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'output_exponent_normal_holds',
        'shift_nonnegative_holds',
        'exponent_relation_holds',
        'left_sign_negative',
        'right_sign_negative',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'difference_matches_recomputed',
        'difference_nonpositive_holds',
        'shifted_difference_in_range',
        'scaled_matches_shifted_difference',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_difference',
        'difference_le_up',
        'outward_subtraction_holds',
    ),
    'excluded_claims': _BINARY64_NEGATIVE_NORMAL_SUBTRACTION_NON_CLAIMS,
    'conclusion': (
        'exact_negative_difference_enclosed_by_binary64_negative_floor_ceil'
    ),
}


def binary64_negative_normal_subtraction_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the binary64 negative subtraction core."""
    return dict(_BINARY64_NEGATIVE_NORMAL_SUBTRACTION_SPEC)


@_binary64_normalized_facts
def binary64_negative_normal_subtraction_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the same-binade negative-normal subtraction enclosure contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 negative subtraction inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    output_exponent = _binary64_exact_integer(inputs.get('output_exponent'))
    shift = _binary64_exact_integer(inputs.get('shift'))
    left_bits = _binary64_negative_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_negative_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_negative_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_negative_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    difference_value = _binary64_fraction_value(inputs.get('difference_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    for name, value in (
        ('exponent', exponent),
        ('output_exponent', output_exponent),
        ('shift', shift),
    ):
        if value is None:
            errors.append(f'{name} must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('difference_value', difference_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert output_exponent is not None and shift is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert difference_value is not None
    assert down_value is not None and up_value is not None
    if shift > 2044:
        return {'errors': ('shift exceeds the declared binade range',)}
    exponent_normal_holds = 1 <= exponent <= 2044
    output_exponent_normal_holds = 1 <= output_exponent <= 2045
    shift_nonnegative_holds = shift >= 0
    exponent_relation_holds = exponent == output_exponent + shift
    left_sign_negative = True
    right_sign_negative = True
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_magnitude = (
        _binary64_decode_from_fields(exponent, left_bits[1])
    )
    right_step, right_magnitude = (
        _binary64_decode_from_fields(exponent, right_bits[1])
    )
    left_signed = -left_magnitude
    right_signed = -right_magnitude
    difference_recomputed = -(left_magnitude - right_magnitude)
    mantissa_difference = left_bits[1] - right_bits[1]
    difference_nonpositive_holds = (
        right_bits[1] <= left_bits[1] and difference_recomputed <= Fraction(0)
    )
    shifted_difference = mantissa_difference * 2 ** shift
    shifted_difference_in_range = (
        2 ** 52 <= shifted_difference <= 2 ** 53 - 1
    )
    out_step = Fraction(2) ** (output_exponent - 1075)
    scaled = (left_magnitude - right_magnitude) / out_step - Fraction(2 ** 52)
    scaled_shifted = Fraction(shifted_difference) - Fraction(2 ** 52)
    scaled_matches_shifted_difference = scaled == scaled_shifted
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    mag_down_mantissa = math.floor(scaled)
    mag_up_mantissa = math.ceil(scaled)
    # Negation symmetry swaps the containers: the down container holds
    # the magnitude ceil, the up container holds the magnitude floor.
    down_container_mantissa = mag_up_mantissa
    up_container_mantissa = mag_down_mantissa
    down_mantissa_valid = 0 <= down_container_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_container_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (output_exponent, down_container_mantissa)
    up_bits_encoded = up_bits == (output_exponent, up_container_mantissa)
    _, down_magnitude = _binary64_decode_from_fields(
        output_exponent, down_container_mantissa
    )
    _, up_magnitude = _binary64_decode_from_fields(
        output_exponent, up_container_mantissa
    )
    left_decode_matches = left_value == left_signed
    right_decode_matches = right_value == right_signed
    difference_matches_recomputed = difference_value == difference_recomputed
    down_decodes = down_value == -down_magnitude
    up_decodes = up_value == -up_magnitude
    down_le_difference = -down_magnitude <= difference_recomputed
    difference_le_up = difference_recomputed <= -up_magnitude
    holds = all(
        (
            exponent_normal_holds,
            output_exponent_normal_holds,
            shift_nonnegative_holds,
            exponent_relation_holds,
            left_sign_negative,
            right_sign_negative,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            difference_matches_recomputed,
            difference_nonpositive_holds,
            shifted_difference_in_range,
            scaled_matches_shifted_difference,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_difference,
            difference_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_magnitude': left_magnitude,
        'right_magnitude': right_magnitude,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'difference_recomputed': difference_recomputed,
        'mantissa_difference': mantissa_difference,
        'shifted_difference': shifted_difference,
        'out_exponent': output_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_shifted': scaled_shifted,
        'down_mantissa': down_container_mantissa,
        'up_mantissa': up_container_mantissa,
        'down_magnitude': down_magnitude,
        'up_magnitude': up_magnitude,
        'exponent_normal_holds': exponent_normal_holds,
        'output_exponent_normal_holds': output_exponent_normal_holds,
        'shift_nonnegative_holds': shift_nonnegative_holds,
        'exponent_relation_holds': exponent_relation_holds,
        'left_sign_negative': left_sign_negative,
        'right_sign_negative': right_sign_negative,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'difference_matches_recomputed': difference_matches_recomputed,
        'difference_nonpositive_holds': difference_nonpositive_holds,
        'shifted_difference_in_range': shifted_difference_in_range,
        'scaled_matches_shifted_difference': scaled_matches_shifted_difference,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_difference': down_le_difference,
        'difference_le_up': difference_le_up,
        'outward_subtraction_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_negative_normal_subtraction_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean negative-normal subtraction core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_NEGATIVE_NORMAL_SUBTRACTION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 negative subtraction inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_NEGATIVE_NORMAL_SUBTRACTION_SPEC, errors
    )
    facts = binary64_negative_normal_subtraction_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('exponent', 'output_exponent', 'shift'):
        if _binary64_exact_integer(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed integer field')
    for field in ('left_bits', 'right_bits', 'down_bits', 'up_bits'):
        if _binary64_negative_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_signed'),
        ('right_value', 'right_signed'),
        ('difference_value', 'difference_recomputed'),
        ('down_value', 'down_magnitude'),
        ('up_value', 'up_magnitude'),
    ):
        if recomputed in ('down_magnitude', 'up_magnitude'):
            expected = -facts[recomputed]
        else:
            expected = facts[recomputed]
        if _binary64_fraction_value(inputs.get(field)) != expected:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_NEGATIVE_NORMAL_SUBTRACTION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed negative subtraction fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 negative subtraction certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_subtraction_holds']),
    )


# C4-strict slice 3: exact-difference enclosure for two same-binade negative
# normal bit patterns with a positive result. The checker recomputes the
# magnitude decodes, the signed decodes, the positive signed difference
# (mR - mL), the output-binade witness, the shifted difference range, the
# swapped-operand positive containers and both signed outward inequalities
# from exact built-in wire values. The Lean theorem swaps the operand roles and
# reuses the accepted positive-normal subtraction core without any negation;
# the nonpositive-result case (mR <= mL) belongs to slice 2. This is not
# zero-difference arithmetic, mixed-sign arithmetic, multiplication, division,
# cross-binade renormalization, IEEE rounding-mode conformance,
# overflow/underflow, subnormal, NaN/Infinity, fenv or compiled conformance.
_BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'binary64_negative_addition',
        'binary64_negative_multiplication',
        'binary64_negative_division',
        'binary64_negative_result_difference',
        'binary64_zero_difference',
        'mixed_sign_binary64_arithmetic',
        'binary64_subtraction',
        'binary64_multiplication',
        'binary64_division',
        'cross_binade_renormalization',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_negative_normal_subtraction_positive_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'output_exponent_normal_holds',
        'shift_nonnegative_holds',
        'exponent_relation_holds',
        'left_sign_negative',
        'right_sign_negative',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'difference_matches_recomputed',
        'difference_positive_holds',
        'shifted_difference_in_range',
        'scaled_matches_shifted_difference',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_difference',
        'difference_le_up',
        'outward_subtraction_holds',
    ),
    'excluded_claims': _BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_NON_CLAIMS,
    'conclusion': (
        'exact_positive_negative_operand_difference_enclosed_by_binary64_floor_ceil'
    ),
}


def binary64_negative_normal_subtraction_positive_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the positive-result negative subtraction core."""
    return dict(_BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_SPEC)


@_binary64_normalized_facts
def binary64_negative_normal_subtraction_positive_facts(
    inputs: Any,
) -> Dict[str, Any]:
    """Recompute the same-binade negative-normal positive-result subtraction contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 negative positive-result subtraction inputs '
                'must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    output_exponent = _binary64_exact_integer(inputs.get('output_exponent'))
    shift = _binary64_exact_integer(inputs.get('shift'))
    left_bits = _binary64_negative_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_negative_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    difference_value = _binary64_fraction_value(inputs.get('difference_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    for name, value in (
        ('exponent', exponent),
        ('output_exponent', output_exponent),
        ('shift', shift),
    ):
        if value is None:
            errors.append(f'{name} must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('difference_value', difference_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert output_exponent is not None and shift is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert difference_value is not None
    assert down_value is not None and up_value is not None
    if shift > 2044:
        return {'errors': ('shift exceeds the declared binade range',)}
    exponent_normal_holds = 1 <= exponent <= 2044
    output_exponent_normal_holds = 1 <= output_exponent <= 2045
    shift_nonnegative_holds = shift >= 0
    exponent_relation_holds = exponent == output_exponent + shift
    left_sign_negative = True
    right_sign_negative = True
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_magnitude = (
        _binary64_decode_from_fields(exponent, left_bits[1])
    )
    right_step, right_magnitude = (
        _binary64_decode_from_fields(exponent, right_bits[1])
    )
    left_signed = -left_magnitude
    right_signed = -right_magnitude
    difference_recomputed = right_magnitude - left_magnitude
    mantissa_difference = right_bits[1] - left_bits[1]
    difference_positive_holds = (
        left_bits[1] < right_bits[1] and Fraction(0) < difference_recomputed
    )
    shifted_difference = mantissa_difference * 2 ** shift
    shifted_difference_in_range = (
        2 ** 52 <= shifted_difference <= 2 ** 53 - 1
    )
    out_step = Fraction(2) ** (output_exponent - 1075)
    scaled = (right_magnitude - left_magnitude) / out_step - Fraction(2 ** 52)
    scaled_shifted = Fraction(shifted_difference) - Fraction(2 ** 52)
    scaled_matches_shifted_difference = scaled == scaled_shifted
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_mantissa_valid = 0 <= down_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (output_exponent, down_mantissa)
    up_bits_encoded = up_bits == (output_exponent, up_mantissa)
    _, down_magnitude = _binary64_decode_from_fields(
        output_exponent, down_mantissa
    )
    _, up_magnitude = _binary64_decode_from_fields(
        output_exponent, up_mantissa
    )
    left_decode_matches = left_value == left_signed
    right_decode_matches = right_value == right_signed
    difference_matches_recomputed = difference_value == difference_recomputed
    down_decodes = down_value == down_magnitude
    up_decodes = up_value == up_magnitude
    down_le_difference = down_magnitude <= difference_recomputed
    difference_le_up = difference_recomputed <= up_magnitude
    holds = all(
        (
            exponent_normal_holds,
            output_exponent_normal_holds,
            shift_nonnegative_holds,
            exponent_relation_holds,
            left_sign_negative,
            right_sign_negative,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            difference_matches_recomputed,
            difference_positive_holds,
            shifted_difference_in_range,
            scaled_matches_shifted_difference,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_difference,
            difference_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_magnitude': left_magnitude,
        'right_magnitude': right_magnitude,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'difference_recomputed': difference_recomputed,
        'mantissa_difference': mantissa_difference,
        'shifted_difference': shifted_difference,
        'out_exponent': output_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_shifted': scaled_shifted,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_magnitude': down_magnitude,
        'up_magnitude': up_magnitude,
        'exponent_normal_holds': exponent_normal_holds,
        'output_exponent_normal_holds': output_exponent_normal_holds,
        'shift_nonnegative_holds': shift_nonnegative_holds,
        'exponent_relation_holds': exponent_relation_holds,
        'left_sign_negative': left_sign_negative,
        'right_sign_negative': right_sign_negative,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'difference_matches_recomputed': difference_matches_recomputed,
        'difference_positive_holds': difference_positive_holds,
        'shifted_difference_in_range': shifted_difference_in_range,
        'scaled_matches_shifted_difference': scaled_matches_shifted_difference,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_difference': down_le_difference,
        'difference_le_up': difference_le_up,
        'outward_subtraction_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_negative_normal_subtraction_positive_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean positive-result negative-normal subtraction core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            (
                'binary64 negative positive-result subtraction inputs '
                'must be a dictionary',
            ),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_SPEC, errors
    )
    facts = binary64_negative_normal_subtraction_positive_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('exponent', 'output_exponent', 'shift'):
        if _binary64_exact_integer(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed integer field')
    for field in ('left_bits', 'right_bits'):
        if _binary64_negative_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field in ('down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_signed'),
        ('right_value', 'right_signed'),
        ('difference_value', 'difference_recomputed'),
        ('down_value', 'down_magnitude'),
        ('up_value', 'up_magnitude'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_SPEC[
        'checked_facts'
    ]:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed positive '
                'negative subtraction fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a positive negative subtraction '
                'certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_subtraction_holds']),
    )


# C4-strict slice 4: exact-product enclosure for two same-binade negative
# normal bit patterns. The checker recomputes the magnitude decodes, the
# signed decodes, the positive magnitude product, the output-binade witness,
# the shifted significand-product range, the positive floor/ceil containers of
# the magnitude product and both signed outward inequalities from exact
# built-in wire values. The Lean theorem uses the accepted positive-normal
# multiplication core unchanged because `(-mL) * (-mR) = mL * mR`. This is not
# mixed-sign multiplication, division, addition, subtraction, cross-binade
# renormalization, exact-product representability, IEEE rounding-mode
# conformance, overflow/underflow, subnormal, NaN/Infinity, fenv or compiled
# conformance.
_BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'full_binary64_multiplication',
        'binary64_negative_addition',
        'binary64_negative_subtraction',
        'binary64_negative_division',
        'mixed_sign_binary64_arithmetic',
        'binary64_division',
        'cross_binade_renormalization',
        'binary64_exact_product',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_negative_normal_multiplication_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'output_exponent_normal_holds',
        'shift_nonnegative_holds',
        'exponent_relation_holds',
        'left_sign_negative',
        'right_sign_negative',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'product_matches_recomputed',
        'shifted_product_in_range',
        'scaled_matches_shifted_product',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_product',
        'product_le_up',
        'outward_multiplication_holds',
    ),
    'excluded_claims': _BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_NON_CLAIMS,
    'conclusion': 'exact_negative_product_enclosed_by_binary64_floor_ceil',
}


def binary64_negative_normal_multiplication_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the negative multiplication core."""
    return dict(_BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_SPEC)


@_binary64_normalized_facts
def binary64_negative_normal_multiplication_facts(
    inputs: Any,
) -> Dict[str, Any]:
    """Recompute the same-binade negative-normal multiplication contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 negative multiplication inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    output_exponent = _binary64_exact_integer(inputs.get('output_exponent'))
    shift = _binary64_exact_integer(inputs.get('shift'))
    left_bits = _binary64_negative_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_negative_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    product_value = _binary64_fraction_value(inputs.get('product_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    for name, value in (
        ('exponent', exponent),
        ('output_exponent', output_exponent),
        ('shift', shift),
    ):
        if value is None:
            errors.append(f'{name} must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('product_value', product_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert output_exponent is not None and shift is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert product_value is not None
    assert down_value is not None and up_value is not None
    # Mirror the positive multiplication guard: the lower bound follows from
    # 1 <= E <= 2044 and 1 <= F <= 2045; the upper bound guards exponentiation.
    if shift < -3012 or shift > 1075:
        return {'errors': ('shift outside the declared binade range',)}
    exponent_normal_holds = 1 <= exponent <= 2044
    output_exponent_normal_holds = 1 <= output_exponent <= 2045
    shift_nonnegative_holds = shift >= 0
    exponent_relation_holds = output_exponent + 1075 == 2 * exponent + shift
    left_sign_negative = True
    right_sign_negative = True
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_magnitude = _binary64_decode_from_fields(
        exponent, left_bits[1]
    )
    right_step, right_magnitude = _binary64_decode_from_fields(
        exponent, right_bits[1]
    )
    left_signed = -left_magnitude
    right_signed = -right_magnitude
    product_recomputed = left_magnitude * right_magnitude
    significand_product = (2 ** 52 + left_bits[1]) * (
        2 ** 52 + right_bits[1]
    )
    shifted_product = Fraction(significand_product) / (Fraction(2) ** shift)
    shifted_product_in_range = (
        Fraction(2 ** 52) <= shifted_product <= Fraction(2 ** 53 - 1)
    )
    out_step = Fraction(2) ** (output_exponent - 1075)
    scaled = product_recomputed / out_step - Fraction(2 ** 52)
    scaled_shifted = shifted_product - Fraction(2 ** 52)
    scaled_matches_shifted_product = scaled == scaled_shifted
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_mantissa_valid = 0 <= down_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (output_exponent, down_mantissa)
    up_bits_encoded = up_bits == (output_exponent, up_mantissa)
    _, down_magnitude = _binary64_decode_from_fields(
        output_exponent, down_mantissa
    )
    _, up_magnitude = _binary64_decode_from_fields(
        output_exponent, up_mantissa
    )
    left_decode_matches = left_value == left_signed
    right_decode_matches = right_value == right_signed
    product_matches_recomputed = product_value == product_recomputed
    down_decodes = down_value == down_magnitude
    up_decodes = up_value == up_magnitude
    down_le_product = down_magnitude <= product_recomputed
    product_le_up = product_recomputed <= up_magnitude
    holds = all(
        (
            exponent_normal_holds,
            output_exponent_normal_holds,
            shift_nonnegative_holds,
            exponent_relation_holds,
            left_sign_negative,
            right_sign_negative,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            product_matches_recomputed,
            shifted_product_in_range,
            scaled_matches_shifted_product,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_product,
            product_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_magnitude': left_magnitude,
        'right_magnitude': right_magnitude,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'product_recomputed': product_recomputed,
        'significand_product': significand_product,
        'shifted_product': shifted_product,
        'out_exponent': output_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_shifted': scaled_shifted,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_magnitude': down_magnitude,
        'up_magnitude': up_magnitude,
        'exponent_normal_holds': exponent_normal_holds,
        'output_exponent_normal_holds': output_exponent_normal_holds,
        'shift_nonnegative_holds': shift_nonnegative_holds,
        'exponent_relation_holds': exponent_relation_holds,
        'left_sign_negative': left_sign_negative,
        'right_sign_negative': right_sign_negative,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'product_matches_recomputed': product_matches_recomputed,
        'shifted_product_in_range': shifted_product_in_range,
        'scaled_matches_shifted_product': scaled_matches_shifted_product,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_product': down_le_product,
        'product_le_up': product_le_up,
        'outward_multiplication_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_negative_normal_multiplication_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean negative-normal multiplication core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 negative multiplication inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_SPEC, errors
    )
    facts = binary64_negative_normal_multiplication_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('exponent', 'output_exponent', 'shift'):
        if _binary64_exact_integer(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed integer field')
    for field in ('left_bits', 'right_bits'):
        if _binary64_negative_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field in ('down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_signed'),
        ('right_value', 'right_signed'),
        ('product_value', 'product_recomputed'),
        ('down_value', 'down_magnitude'),
        ('up_value', 'up_magnitude'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_SPEC[
        'checked_facts'
    ]:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed negative '
                'multiplication fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a negative multiplication '
                'certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_multiplication_holds']),
    )


@_binary64_normalized_facts
def binary64_positive_normal_multiplication_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the same-binade positive-normal multiplication enclosure contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 multiplication inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    output_exponent = _binary64_exact_integer(inputs.get('output_exponent'))
    shift = _binary64_exact_integer(inputs.get('shift'))
    left_bits = _binary64_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    product_value = _binary64_fraction_value(inputs.get('product_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    for name, value in (
        ('exponent', exponent),
        ('output_exponent', output_exponent),
        ('shift', shift),
    ):
        if value is None:
            errors.append(f'{name} must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('product_value', product_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert output_exponent is not None and shift is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert product_value is not None
    assert down_value is not None and up_value is not None
    # The lower bound follows from 1 <= E <= 2044 and 1 <= F <= 2045, so this
    # guard cannot reject a binade witness inside the declared envelope. The
    # upper bound is the declared guard against uncontrolled exponentiation.
    if shift < -3012 or shift > 1075:
        return {'errors': ('shift outside the declared binade range',)}
    exponent_normal_holds = 1 <= exponent <= 2044
    output_exponent_normal_holds = 1 <= output_exponent <= 2045
    shift_nonnegative_holds = shift >= 0
    exponent_relation_holds = output_exponent + 1075 == 2 * exponent + shift
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_decoded = _binary64_decode_from_fields(
        exponent, left_bits[1]
    )
    right_step, right_decoded = _binary64_decode_from_fields(
        exponent, right_bits[1]
    )
    product_recomputed = left_decoded * right_decoded
    significand_product = (2 ** 52 + left_bits[1]) * (
        2 ** 52 + right_bits[1]
    )
    shifted_product = Fraction(significand_product) / (Fraction(2) ** shift)
    shifted_product_in_range = (
        Fraction(2 ** 52) <= shifted_product <= Fraction(2 ** 53 - 1)
    )
    out_step = Fraction(2) ** (output_exponent - 1075)
    scaled = product_recomputed / out_step - Fraction(2 ** 52)
    scaled_shifted = shifted_product - Fraction(2 ** 52)
    scaled_matches_shifted_product = scaled == scaled_shifted
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_mantissa_valid = 0 <= down_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (output_exponent, down_mantissa)
    up_bits_encoded = up_bits == (output_exponent, up_mantissa)
    _, down_decoded = _binary64_decode_from_fields(
        output_exponent, down_mantissa
    )
    _, up_decoded = _binary64_decode_from_fields(
        output_exponent, up_mantissa
    )
    left_decode_matches = left_value == left_decoded
    right_decode_matches = right_value == right_decoded
    product_matches_recomputed = product_value == product_recomputed
    down_decodes = down_value == down_decoded
    up_decodes = up_value == up_decoded
    down_le_product = down_decoded <= product_recomputed
    product_le_up = product_recomputed <= up_decoded
    holds = all(
        (
            exponent_normal_holds,
            output_exponent_normal_holds,
            shift_nonnegative_holds,
            exponent_relation_holds,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            product_matches_recomputed,
            shifted_product_in_range,
            scaled_matches_shifted_product,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_product,
            product_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_decoded': left_decoded,
        'right_decoded': right_decoded,
        'product_recomputed': product_recomputed,
        'significand_product': significand_product,
        'shifted_product': shifted_product,
        'out_exponent': output_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_shifted': scaled_shifted,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'exponent_normal_holds': exponent_normal_holds,
        'output_exponent_normal_holds': output_exponent_normal_holds,
        'shift_nonnegative_holds': shift_nonnegative_holds,
        'exponent_relation_holds': exponent_relation_holds,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'product_matches_recomputed': product_matches_recomputed,
        'shifted_product_in_range': shifted_product_in_range,
        'scaled_matches_shifted_product': scaled_matches_shifted_product,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_product': down_le_product,
        'product_le_up': product_le_up,
        'outward_multiplication_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_positive_normal_multiplication_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean positive-normal multiplication core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 multiplication inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_POSITIVE_NORMAL_MULTIPLICATION_SPEC, errors
    )
    facts = binary64_positive_normal_multiplication_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('exponent', 'output_exponent', 'shift'):
        if _binary64_exact_integer(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed integer field')
    for field in ('left_bits', 'right_bits', 'down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_decoded'),
        ('right_value', 'right_decoded'),
        ('product_value', 'product_recomputed'),
        ('down_value', 'down_decoded'),
        ('up_value', 'up_decoded'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_POSITIVE_NORMAL_MULTIPLICATION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed multiplication fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 multiplication certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_multiplication_holds']),
    )


# C4-strict slice 5: exact-quotient enclosure for two same-binade negative
# normal bit patterns. The checker recomputes the magnitude decodes, the signed
# decodes, the positive magnitude quotient, the output-binade witness, the
# shifted significand-quotient range, the positive floor/ceil containers of the
# magnitude quotient and both signed outward inequalities from exact built-in
# wire values. The Lean theorem uses the accepted positive-normal division core
# unchanged because `(-mL) / (-mR) = mL / mR`. This is not mixed-sign division,
# multiplication, addition, subtraction, division by zero, improper
# denominators, cross-binade renormalization, exact-quotient representability,
# IEEE rounding-mode conformance, overflow/underflow, subnormal, NaN/Infinity,
# fenv or compiled conformance.
_BINARY64_NEGATIVE_NORMAL_DIVISION_NON_CLAIMS: Tuple[str, ...] = (
    (
        'verified_compiled_kernel',
        'IEEE_754_rounding',
        'Cython_extension_conformance',
        'verified_libm_conformance',
        'compiled_fenv_conformance',
        'compiled_binary64_conformance',
        'transcendental_operations',
        'integer_power_support',
        'machine_checked_mean_value_theorem',
        'compiled_kernel_verification',
    )
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'full_binary64_multiplication',
        'binary64_negative_addition',
        'binary64_negative_subtraction',
        'binary64_negative_multiplication',
        'mixed_sign_binary64_arithmetic',
        'cross_binade_renormalization',
        'binary64_exact_product',
        'binary64_exact_quotient',
        'division_by_zero_enclosure',
        'improper_denominator_division',
        'binary64_zero_divisor',
        'full_binary64_division',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_NEGATIVE_NORMAL_DIVISION_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_negative_normal_division_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'output_exponent_normal_holds',
        'shift_nonnegative_holds',
        'exponent_relation_holds',
        'left_sign_negative',
        'right_sign_negative',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'quotient_matches_recomputed',
        'shifted_quotient_in_range',
        'scaled_matches_shifted_quotient',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_quotient',
        'quotient_le_up',
        'outward_division_holds',
    ),
    'excluded_claims': _BINARY64_NEGATIVE_NORMAL_DIVISION_NON_CLAIMS,
    'conclusion': 'exact_negative_quotient_enclosed_by_binary64_floor_ceil',
}


def binary64_negative_normal_division_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the negative division core."""
    return dict(_BINARY64_NEGATIVE_NORMAL_DIVISION_SPEC)


@_binary64_normalized_facts
def binary64_negative_normal_division_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the same-binade negative-normal division contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 negative division inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    output_exponent = _binary64_exact_integer(inputs.get('output_exponent'))
    shift = _binary64_exact_integer(inputs.get('shift'))
    left_bits = _binary64_negative_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_negative_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    quotient_value = _binary64_fraction_value(inputs.get('quotient_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    for name, value in (
        ('exponent', exponent),
        ('output_exponent', output_exponent),
        ('shift', shift),
    ):
        if value is None:
            errors.append(f'{name} must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('quotient_value', quotient_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert output_exponent is not None and shift is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert quotient_value is not None
    assert down_value is not None and up_value is not None
    # Reject out-of-range input significands before building the rational
    # quotient: an unchecked negative mantissa can otherwise make the exact
    # significand denominator zero and crash the checker instead of rejecting
    # the certificate.
    if not (
        0 <= left_bits[1] < 2 ** 52 and 0 <= right_bits[1] < 2 ** 52
    ):
        return {
            'errors': (
                'binary64 input mantissa outside the declared range',
            )
        }
    # F + k = 1023 with F >= 1 bounds every valid shift by 1022. The lower
    # bound is the declared guard against uncontrolled rational exponentiation.
    if shift < -3012 or shift > 1022:
        return {'errors': ('shift outside the declared binade range',)}
    exponent_normal_holds = 1 <= exponent <= 2044
    output_exponent_normal_holds = 1 <= output_exponent <= 2045
    shift_nonnegative_holds = shift >= 0
    exponent_relation_holds = output_exponent + shift == 1023
    left_sign_negative = True
    right_sign_negative = True
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_magnitude = _binary64_decode_from_fields(
        exponent, left_bits[1]
    )
    right_step, right_magnitude = _binary64_decode_from_fields(
        exponent, right_bits[1]
    )
    left_signed = -left_magnitude
    right_signed = -right_magnitude
    quotient_recomputed = left_magnitude / right_magnitude
    shifted_quotient = Fraction(2) ** (52 + shift) * Fraction(
        2 ** 52 + left_bits[1], 2 ** 52 + right_bits[1]
    )
    shifted_quotient_in_range = (
        Fraction(2 ** 52) <= shifted_quotient <= Fraction(2 ** 53 - 1)
    )
    out_step = Fraction(2) ** (output_exponent - 1075)
    scaled = quotient_recomputed / out_step - Fraction(2 ** 52)
    scaled_shifted = shifted_quotient - Fraction(2 ** 52)
    scaled_matches_shifted_quotient = scaled == scaled_shifted
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_mantissa_valid = 0 <= down_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (output_exponent, down_mantissa)
    up_bits_encoded = up_bits == (output_exponent, up_mantissa)
    _, down_magnitude = _binary64_decode_from_fields(
        output_exponent, down_mantissa
    )
    _, up_magnitude = _binary64_decode_from_fields(
        output_exponent, up_mantissa
    )
    left_decode_matches = left_value == left_signed
    right_decode_matches = right_value == right_signed
    quotient_matches_recomputed = quotient_value == quotient_recomputed
    down_decodes = down_value == down_magnitude
    up_decodes = up_value == up_magnitude
    down_le_quotient = down_magnitude <= quotient_recomputed
    quotient_le_up = quotient_recomputed <= up_magnitude
    holds = all(
        (
            exponent_normal_holds,
            output_exponent_normal_holds,
            shift_nonnegative_holds,
            exponent_relation_holds,
            left_sign_negative,
            right_sign_negative,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            quotient_matches_recomputed,
            shifted_quotient_in_range,
            scaled_matches_shifted_quotient,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_quotient,
            quotient_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_magnitude': left_magnitude,
        'right_magnitude': right_magnitude,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'quotient_recomputed': quotient_recomputed,
        'shifted_quotient': shifted_quotient,
        'out_exponent': output_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_shifted': scaled_shifted,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_magnitude': down_magnitude,
        'up_magnitude': up_magnitude,
        'exponent_normal_holds': exponent_normal_holds,
        'output_exponent_normal_holds': output_exponent_normal_holds,
        'shift_nonnegative_holds': shift_nonnegative_holds,
        'exponent_relation_holds': exponent_relation_holds,
        'left_sign_negative': left_sign_negative,
        'right_sign_negative': right_sign_negative,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'quotient_matches_recomputed': quotient_matches_recomputed,
        'shifted_quotient_in_range': shifted_quotient_in_range,
        'scaled_matches_shifted_quotient': scaled_matches_shifted_quotient,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_quotient': down_le_quotient,
        'quotient_le_up': quotient_le_up,
        'outward_division_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_negative_normal_division_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean negative-normal division core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_NEGATIVE_NORMAL_DIVISION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 negative division inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_NEGATIVE_NORMAL_DIVISION_SPEC, errors
    )
    facts = binary64_negative_normal_division_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('exponent', 'output_exponent', 'shift'):
        if _binary64_exact_integer(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed integer field')
    for field in ('left_bits', 'right_bits'):
        if _binary64_negative_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field in ('down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_signed'),
        ('right_value', 'right_signed'),
        ('quotient_value', 'quotient_recomputed'),
        ('down_value', 'down_magnitude'),
        ('up_value', 'up_magnitude'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_NEGATIVE_NORMAL_DIVISION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed negative '
                'division fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a negative division certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_division_holds']),
    )


# C4-strict slice 6: exact zero difference for two same-binade negative normal
# bit patterns with equal mantissas. The checker recomputes the signed decodes,
# the exact zero difference, the canonical positive zero container on the
# zero/subnormal grid and both enclosure inequalities from exact built-in wire
# values. The Lean theorem uses the accepted zero/subnormal decode for the
# canonical zero container because the normal containers cannot represent zero.
# This is not nonzero difference, mixed-sign arithmetic, signed-zero semantics,
# multiplication, division, cross-binade renormalization, IEEE rounding-mode
# conformance, overflow/underflow, subnormal arithmetic, NaN/Infinity, fenv or
# compiled conformance.
_BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_NON_CLAIMS: Tuple[str, ...] = (
    (
        'verified_compiled_kernel',
        'IEEE_754_rounding',
        'Cython_extension_conformance',
        'verified_libm_conformance',
        'compiled_fenv_conformance',
        'compiled_binary64_conformance',
        'transcendental_operations',
        'division_support',
        'integer_power_support',
        'machine_checked_mean_value_theorem',
        'compiled_kernel_verification',
    )
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'binary64_negative_addition',
        'binary64_negative_subtraction',
        'binary64_negative_multiplication',
        'binary64_negative_division',
        'mixed_sign_binary64_arithmetic',
        'binary64_subtraction',
        'binary64_multiplication',
        'binary64_division',
        'cross_binade_renormalization',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'binary64_exact_subnormal',
        'normal_subnormal_transition',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
        'binary64_positive_result_difference',
        'binary64_negative_result_difference',
        'signed_zero_semantics',
    )
)


_BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_negative_normal_zero_difference_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'left_sign_negative',
        'right_sign_negative',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'equal_mantissas_hold',
        'difference_matches_recomputed',
        'difference_zero_holds',
        'down_exponent_zero_holds',
        'up_exponent_zero_holds',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_kind_matches',
        'up_kind_matches',
        'down_decodes',
        'up_decodes',
        'down_le_difference',
        'difference_le_up',
        'zero_difference_enclosure_holds',
    ),
    'excluded_claims': _BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_NON_CLAIMS,
    'conclusion': 'exact_zero_difference_enclosed_by_binary64_zero_container',
}


def binary64_negative_normal_zero_difference_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the zero-difference core."""
    return dict(_BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_SPEC)


@_binary64_normalized_facts
def binary64_negative_normal_zero_difference_facts(
    inputs: Any,
) -> Dict[str, Any]:
    """Recompute the same-binade negative-normal zero-difference contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 zero-difference inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    left_bits = _binary64_negative_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_negative_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    difference_value = _binary64_fraction_value(
        inputs.get('difference_value')
    )
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    down_kind = inputs.get('down_kind')
    up_kind = inputs.get('up_kind')
    errors: List[str] = []
    if exponent is None:
        errors.append('exponent must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('difference_value', difference_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    for name, kind in (('down_kind', down_kind), ('up_kind', up_kind)):
        if not isinstance(kind, str):
            errors.append(f'{name} must be an exact string')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert difference_value is not None
    assert down_value is not None and up_value is not None
    assert isinstance(down_kind, str) and isinstance(up_kind, str)
    if not (
        0 <= left_bits[1] < 2 ** 52 and 0 <= right_bits[1] < 2 ** 52
    ):
        return {
            'errors': (
                'binary64 input mantissa outside the declared range',
            )
        }
    if not (0 <= down_bits[1] < 2 ** 52 and 0 <= up_bits[1] < 2 ** 52):
        return {
            'errors': (
                'binary64 zero container mantissa outside the declared range',
            )
        }
    exponent_normal_holds = 1 <= exponent <= 2044
    left_sign_negative = True
    right_sign_negative = True
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    _, left_magnitude = _binary64_decode_from_fields(
        exponent, left_bits[1]
    )
    _, right_magnitude = _binary64_decode_from_fields(
        exponent, right_bits[1]
    )
    left_signed = -left_magnitude
    right_signed = -right_magnitude
    difference_recomputed = left_signed - right_signed
    equal_mantissas_hold = left_bits[1] == right_bits[1]
    difference_matches_recomputed = (
        difference_value == difference_recomputed
    )
    difference_zero_holds = difference_recomputed == 0
    step0 = Fraction(1, 2 ** 1074)
    down_exponent_zero_holds = down_bits[0] == 0
    up_exponent_zero_holds = up_bits[0] == 0
    down_bits_encoded = down_bits == (0, 0)
    up_bits_encoded = up_bits == (0, 0)
    down_kind_expected = 'zero' if down_bits[1] == 0 else 'subnormal'
    up_kind_expected = 'zero' if up_bits[1] == 0 else 'subnormal'
    down_kind_matches = down_kind == down_kind_expected
    up_kind_matches = up_kind == up_kind_expected
    down_decoded = Fraction(down_bits[1]) * step0
    up_decoded = Fraction(up_bits[1]) * step0
    down_decodes = down_value == down_decoded
    up_decodes = up_value == up_decoded
    down_le_difference = down_decoded <= difference_recomputed
    difference_le_up = difference_recomputed <= up_decoded
    holds = all(
        (
            exponent_normal_holds,
            left_sign_negative,
            right_sign_negative,
            left_pattern_valid,
            right_pattern_valid,
            equal_mantissas_hold,
            difference_matches_recomputed,
            difference_zero_holds,
            down_exponent_zero_holds,
            up_exponent_zero_holds,
            down_bits_encoded,
            up_bits_encoded,
            down_kind_matches,
            up_kind_matches,
            down_decodes,
            up_decodes,
            down_le_difference,
            difference_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'difference_recomputed': difference_recomputed,
        'step0': step0,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'down_kind': down_kind,
        'up_kind': up_kind,
        'exponent_normal_holds': exponent_normal_holds,
        'left_sign_negative': left_sign_negative,
        'right_sign_negative': right_sign_negative,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_value == left_signed,
        'right_decode_matches': right_value == right_signed,
        'equal_mantissas_hold': equal_mantissas_hold,
        'difference_matches_recomputed': difference_matches_recomputed,
        'difference_zero_holds': difference_zero_holds,
        'down_exponent_zero_holds': down_exponent_zero_holds,
        'up_exponent_zero_holds': up_exponent_zero_holds,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_kind_matches': down_kind_matches,
        'up_kind_matches': up_kind_matches,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_difference': down_le_difference,
        'difference_le_up': difference_le_up,
        'zero_difference_enclosure_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_negative_normal_zero_difference_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean negative-normal zero-difference core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 zero-difference inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_SPEC, errors
    )
    facts = binary64_negative_normal_zero_difference_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _binary64_exact_integer(inputs.get('exponent')) != facts['exponent']:
        errors.append(
            'exponent does not match the recomputed integer field'
        )
    for field in ('left_bits', 'right_bits'):
        if _binary64_negative_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field in ('down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_signed'),
        ('right_value', 'right_signed'),
        ('difference_value', 'difference_recomputed'),
        ('down_value', 'down_decoded'),
        ('up_value', 'up_decoded'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in ('down_kind', 'up_kind'):
        if not isinstance(inputs.get(field), str):
            errors.append(f'{field} must be an exact string')
        elif inputs.get(field) != facts[field]:
            errors.append(
                f'{field} does not match the recomputed classification'
            )
    for field in _BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_SPEC[
        'checked_facts'
    ]:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero-difference fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a zero-difference certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['zero_difference_enclosure_holds']),
    )


# C4-strict slice 7: mixed-sign addition, positive result (left negative,
# right positive, left.mantissa < right.mantissa). The checker recomputes the
# signed decodes, the positive magnitude difference, the output-binade
# witness, the shifted difference range, the positive floor/ceil containers
# and both outward inequalities from exact built-in wire values. The Lean
# theorem reuses the accepted positive-normal subtraction core on the
# sign-stripped pair. This is not the nonpositive-result case, mixed-sign
# subtraction, multiplication, division, cross-binade renormalization, IEEE
# rounding-mode conformance, overflow/underflow, subnormal, NaN/Infinity,
# fenv or compiled conformance.
_BINARY64_MIXED_SIGN_ADDITION_POSITIVE_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'full_binary64_multiplication',
        'full_binary64_division',
        'binary64_negative_addition',
        'binary64_negative_subtraction',
        'binary64_negative_multiplication',
        'binary64_negative_division',
        'binary64_subtraction',
        'binary64_multiplication',
        'binary64_division',
        'mixed_sign_binary64_subtraction',
        'mixed_sign_binary64_multiplication',
        'mixed_sign_binary64_division',
        'cross_binade_renormalization',
        'binary64_negative_difference',
        'binary64_zero_difference',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_MIXED_SIGN_ADDITION_POSITIVE_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_mixed_sign_addition_positive_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'output_exponent_normal_holds',
        'shift_nonnegative_holds',
        'exponent_relation_holds',
        'left_sign_negative',
        'right_sign_positive',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'sum_matches_recomputed',
        'sum_positive_holds',
        'shifted_difference_in_range',
        'scaled_matches_shifted_difference',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_sum',
        'sum_le_up',
        'outward_addition_holds',
    ),
    'excluded_claims': _BINARY64_MIXED_SIGN_ADDITION_POSITIVE_NON_CLAIMS,
    'conclusion': 'exact_mixed_sign_sum_enclosed_by_binary64_floor_ceil',
}


def binary64_mixed_sign_addition_positive_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the mixed-sign addition core."""
    return dict(_BINARY64_MIXED_SIGN_ADDITION_POSITIVE_SPEC)


@_binary64_normalized_facts
def binary64_mixed_sign_addition_positive_facts(
    inputs: Any,
) -> Dict[str, Any]:
    """Recompute the mixed-sign addition (positive result) contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 mixed-sign addition inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    output_exponent = _binary64_exact_integer(inputs.get('output_exponent'))
    shift = _binary64_exact_integer(inputs.get('shift'))
    left_bits = _binary64_negative_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    sum_value = _binary64_fraction_value(inputs.get('sum_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    for name, value in (
        ('exponent', exponent),
        ('output_exponent', output_exponent),
        ('shift', shift),
    ):
        if value is None:
            errors.append(f'{name} must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('sum_value', sum_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert output_exponent is not None and shift is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert sum_value is not None
    assert down_value is not None and up_value is not None
    if shift > 2044:
        return {'errors': ('shift exceeds the declared binade range',)}
    exponent_normal_holds = 1 <= exponent <= 2044
    output_exponent_normal_holds = 1 <= output_exponent <= 2045
    shift_nonnegative_holds = shift >= 0
    exponent_relation_holds = exponent == output_exponent + shift
    left_sign_negative = True
    right_sign_positive = True
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_magnitude = _binary64_decode_from_fields(
        exponent, left_bits[1]
    )
    right_step, right_magnitude = _binary64_decode_from_fields(
        exponent, right_bits[1]
    )
    left_signed = -left_magnitude
    right_signed = right_magnitude
    sum_recomputed = left_signed + right_signed
    mantissa_difference = right_bits[1] - left_bits[1]
    sum_positive_holds = (
        left_bits[1] < right_bits[1] and Fraction(0) < sum_recomputed
    )
    shifted_difference = mantissa_difference * 2 ** shift
    shifted_difference_in_range = (
        2 ** 52 <= shifted_difference <= 2 ** 53 - 1
    )
    out_step = Fraction(2) ** (output_exponent - 1075)
    scaled = sum_recomputed / out_step - Fraction(2 ** 52)
    scaled_shifted = Fraction(shifted_difference) - Fraction(2 ** 52)
    scaled_matches_shifted_difference = scaled == scaled_shifted
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_mantissa_valid = 0 <= down_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (output_exponent, down_mantissa)
    up_bits_encoded = up_bits == (output_exponent, up_mantissa)
    _, down_decoded = _binary64_decode_from_fields(
        output_exponent, down_mantissa
    )
    _, up_decoded = _binary64_decode_from_fields(
        output_exponent, up_mantissa
    )
    left_decode_matches = left_value == left_signed
    right_decode_matches = right_value == right_signed
    sum_matches_recomputed = sum_value == sum_recomputed
    down_decodes = down_value == down_decoded
    up_decodes = up_value == up_decoded
    down_le_sum = down_decoded <= sum_recomputed
    sum_le_up = sum_recomputed <= up_decoded
    holds = all(
        (
            exponent_normal_holds,
            output_exponent_normal_holds,
            shift_nonnegative_holds,
            exponent_relation_holds,
            left_sign_negative,
            right_sign_positive,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            sum_matches_recomputed,
            sum_positive_holds,
            shifted_difference_in_range,
            scaled_matches_shifted_difference,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_sum,
            sum_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_magnitude': left_magnitude,
        'right_magnitude': right_magnitude,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'sum_recomputed': sum_recomputed,
        'mantissa_difference': mantissa_difference,
        'shifted_difference': shifted_difference,
        'out_exponent': output_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_shifted': scaled_shifted,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'exponent_normal_holds': exponent_normal_holds,
        'output_exponent_normal_holds': output_exponent_normal_holds,
        'shift_nonnegative_holds': shift_nonnegative_holds,
        'exponent_relation_holds': exponent_relation_holds,
        'left_sign_negative': left_sign_negative,
        'right_sign_positive': right_sign_positive,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'sum_matches_recomputed': sum_matches_recomputed,
        'sum_positive_holds': sum_positive_holds,
        'shifted_difference_in_range': shifted_difference_in_range,
        'scaled_matches_shifted_difference': scaled_matches_shifted_difference,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_sum': down_le_sum,
        'sum_le_up': sum_le_up,
        'outward_addition_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_mixed_sign_addition_positive_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean mixed-sign addition (positive result) core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_MIXED_SIGN_ADDITION_POSITIVE_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 mixed-sign addition inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_MIXED_SIGN_ADDITION_POSITIVE_SPEC, errors
    )
    facts = binary64_mixed_sign_addition_positive_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('exponent', 'output_exponent', 'shift'):
        if _binary64_exact_integer(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed integer field')
    if _binary64_negative_bits_shape(inputs.get('left_bits')) != facts['left_bits']:
        errors.append('left_bits does not match the recomputed bit pattern')
    if _binary64_bits_shape(inputs.get('right_bits')) != facts['right_bits']:
        errors.append('right_bits does not match the recomputed bit pattern')
    for field in ('down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_signed'),
        ('right_value', 'right_signed'),
        ('sum_value', 'sum_recomputed'),
        ('down_value', 'down_decoded'),
        ('up_value', 'up_decoded'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_MIXED_SIGN_ADDITION_POSITIVE_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed mixed-sign addition fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a mixed-sign addition certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_addition_holds']),
    )


# C4-strict slice 8: mixed-sign addition, nonpositive result (left negative,
# right positive, left.mantissa >= right.mantissa). The checker recomputes
# the signed decodes, the nonpositive sum, the output-binade witness, the
# shifted difference range, the sign-flipped (order-swapped) containers and
# both outward inequalities from exact built-in wire values. The Lean theorem
# reuses the accepted positive-normal subtraction core on (left, right).
_BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_NON_CLAIMS: Tuple[str, ...] = (
    _RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS
    + (
        'full_binary64_conformance',
        'binary64_arithmetic',
        'full_binary64_addition',
        'full_binary64_subtraction',
        'full_binary64_multiplication',
        'full_binary64_division',
        'binary64_negative_addition',
        'binary64_negative_subtraction',
        'binary64_negative_multiplication',
        'binary64_negative_division',
        'binary64_subtraction',
        'binary64_multiplication',
        'binary64_division',
        'mixed_sign_binary64_subtraction',
        'mixed_sign_binary64_multiplication',
        'mixed_sign_binary64_division',
        'cross_binade_renormalization',
        'binary64_negative_difference',
        'binary64_zero_difference',
        'full_binary64_outward_rounding',
        'rounding_mode_conformance',
        'fraction_to_binary64_conversion',
        'overflow_underflow_subnormal',
        'NaN_infinity_enclosure',
        'fenv_state',
        'observed_endpoints_produced_by_the_declared_binary',
        'compiler_flags_conformance',
        'observed_float_inputs',
    )
)


_BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_SPEC: Dict[str, Any] = {
    'theorem_name': 'binary64_mixed_sign_addition_nonpositive_outward',
    'external_hypotheses': (),
    'checked_facts': (
        'exponent_normal_holds',
        'output_exponent_normal_holds',
        'shift_nonnegative_holds',
        'exponent_relation_holds',
        'left_sign_negative',
        'right_sign_positive',
        'left_pattern_valid',
        'right_pattern_valid',
        'left_decode_matches',
        'right_decode_matches',
        'sum_matches_recomputed',
        'sum_nonpositive_holds',
        'shifted_difference_in_range',
        'scaled_matches_shifted_difference',
        'scaled_in_range',
        'down_bits_encoded',
        'up_bits_encoded',
        'down_mantissa_valid',
        'up_mantissa_valid',
        'down_decodes',
        'up_decodes',
        'down_le_sum',
        'sum_le_up',
        'outward_addition_holds',
    ),
    'excluded_claims': _BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_NON_CLAIMS,
    'conclusion': 'exact_mixed_sign_nonpositive_sum_enclosed_by_binary64_floor_ceil',
}


def binary64_mixed_sign_addition_nonpositive_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the mixed-sign nonpositive addition core."""
    return dict(_BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_SPEC)


@_binary64_normalized_facts
def binary64_mixed_sign_addition_nonpositive_facts(
    inputs: Any,
) -> Dict[str, Any]:
    """Recompute the mixed-sign addition (nonpositive result) contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 mixed-sign nonpositive addition inputs must be a '
                'dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    output_exponent = _binary64_exact_integer(inputs.get('output_exponent'))
    shift = _binary64_exact_integer(inputs.get('shift'))
    left_bits = _binary64_negative_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_negative_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_negative_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    sum_value = _binary64_fraction_value(inputs.get('sum_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    for name, value in (
        ('exponent', exponent),
        ('output_exponent', output_exponent),
        ('shift', shift),
    ):
        if value is None:
            errors.append(f'{name} must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('sum_value', sum_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert output_exponent is not None and shift is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert sum_value is not None
    assert down_value is not None and up_value is not None
    if shift > 2044:
        return {'errors': ('shift exceeds the declared binade range',)}
    exponent_normal_holds = 1 <= exponent <= 2044
    output_exponent_normal_holds = 1 <= output_exponent <= 2045
    shift_nonnegative_holds = shift >= 0
    exponent_relation_holds = exponent == output_exponent + shift
    left_sign_negative = True
    right_sign_positive = True
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_magnitude = _binary64_decode_from_fields(
        exponent, left_bits[1]
    )
    right_step, right_magnitude = _binary64_decode_from_fields(
        exponent, right_bits[1]
    )
    left_signed = -left_magnitude
    right_signed = right_magnitude
    sum_recomputed = left_signed + right_signed
    mantissa_difference = left_bits[1] - right_bits[1]
    sum_nonpositive_holds = (
        right_bits[1] <= left_bits[1] and sum_recomputed <= Fraction(0)
    )
    shifted_difference = mantissa_difference * 2 ** shift
    shifted_difference_in_range = (
        2 ** 52 <= shifted_difference <= 2 ** 53 - 1
    )
    out_step = Fraction(2) ** (output_exponent - 1075)
    scaled = (left_magnitude - right_magnitude) / out_step - Fraction(2 ** 52)
    scaled_shifted = Fraction(shifted_difference) - Fraction(2 ** 52)
    scaled_matches_shifted_difference = scaled == scaled_shifted
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    mag_down_mantissa = math.floor(scaled)
    mag_up_mantissa = math.ceil(scaled)
    # Negation symmetry swaps the containers.
    down_container_mantissa = mag_up_mantissa
    up_container_mantissa = mag_down_mantissa
    down_mantissa_valid = 0 <= down_container_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_container_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (output_exponent, down_container_mantissa)
    up_bits_encoded = up_bits == (output_exponent, up_container_mantissa)
    _, down_mag = _binary64_decode_from_fields(
        output_exponent, down_container_mantissa
    )
    _, up_mag = _binary64_decode_from_fields(
        output_exponent, up_container_mantissa
    )
    left_decode_matches = left_value == left_signed
    right_decode_matches = right_value == right_signed
    sum_matches_recomputed = sum_value == sum_recomputed
    down_decoded = -down_mag
    up_decoded = -up_mag
    down_decodes = down_value == down_decoded
    up_decodes = up_value == up_decoded
    down_le_sum = -down_mag <= sum_recomputed
    sum_le_up = sum_recomputed <= -up_mag
    holds = all(
        (
            exponent_normal_holds,
            output_exponent_normal_holds,
            shift_nonnegative_holds,
            exponent_relation_holds,
            left_sign_negative,
            right_sign_positive,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            sum_matches_recomputed,
            sum_nonpositive_holds,
            shifted_difference_in_range,
            scaled_matches_shifted_difference,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_sum,
            sum_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_magnitude': left_magnitude,
        'right_magnitude': right_magnitude,
        'left_signed': left_signed,
        'right_signed': right_signed,
        'sum_recomputed': sum_recomputed,
        'mantissa_difference': mantissa_difference,
        'shifted_difference': shifted_difference,
        'out_exponent': output_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_shifted': scaled_shifted,
        'down_mantissa': down_container_mantissa,
        'up_mantissa': up_container_mantissa,
        'down_magnitude': down_mag,
        'up_magnitude': up_mag,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'exponent_normal_holds': exponent_normal_holds,
        'output_exponent_normal_holds': output_exponent_normal_holds,
        'shift_nonnegative_holds': shift_nonnegative_holds,
        'exponent_relation_holds': exponent_relation_holds,
        'left_sign_negative': left_sign_negative,
        'right_sign_positive': right_sign_positive,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'sum_matches_recomputed': sum_matches_recomputed,
        'sum_nonpositive_holds': sum_nonpositive_holds,
        'shifted_difference_in_range': shifted_difference_in_range,
        'scaled_matches_shifted_difference': scaled_matches_shifted_difference,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_sum': down_le_sum,
        'sum_le_up': sum_le_up,
        'outward_addition_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_mixed_sign_addition_nonpositive_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean mixed-sign addition (nonpositive result) core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            (
                'binary64 mixed-sign nonpositive addition inputs must be a '
                'dictionary',
            ),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_SPEC, errors
    )
    facts = binary64_mixed_sign_addition_nonpositive_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('exponent', 'output_exponent', 'shift'):
        if _binary64_exact_integer(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed integer field')
    if _binary64_negative_bits_shape(inputs.get('left_bits')) != facts['left_bits']:
        errors.append('left_bits does not match the recomputed bit pattern')
    if _binary64_bits_shape(inputs.get('right_bits')) != facts['right_bits']:
        errors.append('right_bits does not match the recomputed bit pattern')
    for field in ('down_bits', 'up_bits'):
        if _binary64_negative_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_signed'),
        ('right_value', 'right_signed'),
        ('sum_value', 'sum_recomputed'),
        ('down_value', 'down_magnitude'),
        ('up_value', 'up_magnitude'),
    ):
        expected = facts[recomputed]
        if recomputed in ('down_magnitude', 'up_magnitude'):
            expected = -expected
        if _binary64_fraction_value(inputs.get(field)) != expected:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed mixed-sign '
                'nonpositive addition fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a mixed-sign nonpositive '
                'addition certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_addition_holds']),
    )


@_binary64_normalized_facts
def binary64_positive_normal_division_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the same-binade positive-normal division enclosure contract."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 division inputs must be a dictionary',
            )
        }
    exponent = _binary64_exact_integer(inputs.get('exponent'))
    output_exponent = _binary64_exact_integer(inputs.get('output_exponent'))
    shift = _binary64_exact_integer(inputs.get('shift'))
    left_bits = _binary64_bits_shape(inputs.get('left_bits'))
    right_bits = _binary64_bits_shape(inputs.get('right_bits'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    left_value = _binary64_fraction_value(inputs.get('left_value'))
    right_value = _binary64_fraction_value(inputs.get('right_value'))
    quotient_value = _binary64_fraction_value(inputs.get('quotient_value'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    errors: List[str] = []
    for name, value in (
        ('exponent', exponent),
        ('output_exponent', output_exponent),
        ('shift', shift),
    ):
        if value is None:
            errors.append(f'{name} must be an exact integer')
    for name, bits in (
        ('left_bits', left_bits),
        ('right_bits', right_bits),
        ('down_bits', down_bits),
        ('up_bits', up_bits),
    ):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, value in (
        ('left_value', left_value),
        ('right_value', right_value),
        ('quotient_value', quotient_value),
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if value is None:
            errors.append(f'{name} must be an exact rational value')
    if errors:
        return {'errors': tuple(errors)}
    assert exponent is not None
    assert output_exponent is not None and shift is not None
    assert left_bits is not None and right_bits is not None
    assert down_bits is not None and up_bits is not None
    assert left_value is not None and right_value is not None
    assert quotient_value is not None
    assert down_value is not None and up_value is not None
    # Reject out-of-range input significands before building the rational
    # quotient: an unchecked negative mantissa can otherwise make the exact
    # significand denominator zero and crash the checker instead of rejecting
    # the certificate.
    if not (
        0 <= left_bits[1] < 2 ** 52 and 0 <= right_bits[1] < 2 ** 52
    ):
        return {
            'errors': (
                'binary64 input mantissa outside the declared range',
            )
        }
    # F + k = 1023 with F >= 1 bounds every valid shift by 1022. The lower
    # bound is the declared guard against uncontrolled rational exponentiation.
    if shift < -3012 or shift > 1022:
        return {'errors': ('shift outside the declared binade range',)}
    exponent_normal_holds = 1 <= exponent <= 2044
    output_exponent_normal_holds = 1 <= output_exponent <= 2045
    shift_nonnegative_holds = shift >= 0
    exponent_relation_holds = output_exponent + shift == 1023
    left_pattern_valid = (
        left_bits[0] == exponent and 0 <= left_bits[1] < 2 ** 52
    )
    right_pattern_valid = (
        right_bits[0] == exponent and 0 <= right_bits[1] < 2 ** 52
    )
    left_step, left_decoded = _binary64_decode_from_fields(
        exponent, left_bits[1]
    )
    right_step, right_decoded = _binary64_decode_from_fields(
        exponent, right_bits[1]
    )
    quotient_recomputed = left_decoded / right_decoded
    shifted_quotient = Fraction(2) ** (52 + shift) * Fraction(
        2 ** 52 + left_bits[1], 2 ** 52 + right_bits[1]
    )
    shifted_quotient_in_range = (
        Fraction(2 ** 52) <= shifted_quotient <= Fraction(2 ** 53 - 1)
    )
    out_step = Fraction(2) ** (output_exponent - 1075)
    scaled = quotient_recomputed / out_step - Fraction(2 ** 52)
    scaled_shifted = shifted_quotient - Fraction(2 ** 52)
    scaled_matches_shifted_quotient = scaled == scaled_shifted
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_mantissa_valid = 0 <= down_mantissa < 2 ** 52
    up_mantissa_valid = 0 <= up_mantissa < 2 ** 52
    down_bits_encoded = down_bits == (output_exponent, down_mantissa)
    up_bits_encoded = up_bits == (output_exponent, up_mantissa)
    _, down_decoded = _binary64_decode_from_fields(
        output_exponent, down_mantissa
    )
    _, up_decoded = _binary64_decode_from_fields(
        output_exponent, up_mantissa
    )
    left_decode_matches = left_value == left_decoded
    right_decode_matches = right_value == right_decoded
    quotient_matches_recomputed = quotient_value == quotient_recomputed
    down_decodes = down_value == down_decoded
    up_decodes = up_value == up_decoded
    down_le_quotient = down_decoded <= quotient_recomputed
    quotient_le_up = quotient_recomputed <= up_decoded
    holds = all(
        (
            exponent_normal_holds,
            output_exponent_normal_holds,
            shift_nonnegative_holds,
            exponent_relation_holds,
            left_pattern_valid,
            right_pattern_valid,
            left_decode_matches,
            right_decode_matches,
            quotient_matches_recomputed,
            shifted_quotient_in_range,
            scaled_matches_shifted_quotient,
            scaled_in_range,
            down_bits_encoded,
            up_bits_encoded,
            down_mantissa_valid,
            up_mantissa_valid,
            down_decodes,
            up_decodes,
            down_le_quotient,
            quotient_le_up,
        )
    )
    return {
        'errors': (),
        'exponent': exponent,
        'output_exponent': output_exponent,
        'shift': shift,
        'left_bits': left_bits,
        'right_bits': right_bits,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'left_step': left_step,
        'right_step': right_step,
        'left_decoded': left_decoded,
        'right_decoded': right_decoded,
        'quotient_recomputed': quotient_recomputed,
        'shifted_quotient': shifted_quotient,
        'out_exponent': output_exponent,
        'out_step': out_step,
        'scaled': scaled,
        'scaled_shifted': scaled_shifted,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'exponent_normal_holds': exponent_normal_holds,
        'output_exponent_normal_holds': output_exponent_normal_holds,
        'shift_nonnegative_holds': shift_nonnegative_holds,
        'exponent_relation_holds': exponent_relation_holds,
        'left_pattern_valid': left_pattern_valid,
        'right_pattern_valid': right_pattern_valid,
        'left_decode_matches': left_decode_matches,
        'right_decode_matches': right_decode_matches,
        'quotient_matches_recomputed': quotient_matches_recomputed,
        'shifted_quotient_in_range': shifted_quotient_in_range,
        'scaled_matches_shifted_quotient': scaled_matches_shifted_quotient,
        'scaled_in_range': scaled_in_range,
        'down_bits_encoded': down_bits_encoded,
        'up_bits_encoded': up_bits_encoded,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_quotient': down_le_quotient,
        'quotient_le_up': quotient_le_up,
        'outward_division_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_positive_normal_division_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean positive-normal division core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_POSITIVE_NORMAL_DIVISION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 division inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_POSITIVE_NORMAL_DIVISION_SPEC, errors
    )
    facts = binary64_positive_normal_division_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('exponent', 'output_exponent', 'shift'):
        if _binary64_exact_integer(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed integer field')
    for field in ('left_bits', 'right_bits', 'down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('left_value', 'left_decoded'),
        ('right_value', 'right_decoded'),
        ('quotient_value', 'quotient_recomputed'),
        ('down_value', 'down_decoded'),
        ('up_value', 'up_decoded'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in _BINARY64_POSITIVE_NORMAL_DIVISION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed division fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 division certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_division_holds']),
    )


@_binary64_normalized_facts
def binary64_zero_subnormal_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the positive zero/subnormal enclosure contract in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 zero/subnormal inputs must be a dictionary',
            )
        }
    value = _binary64_fraction_value(inputs.get('value'))
    down_bits = _binary64_bits_shape(inputs.get('down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('up_bits'))
    down_value = _binary64_fraction_value(inputs.get('down_value'))
    up_value = _binary64_fraction_value(inputs.get('up_value'))
    down_kind = inputs.get('down_kind')
    up_kind = inputs.get('up_kind')
    errors: List[str] = []
    if value is None:
        errors.append('value must be an exact rational value')
    for name, bits in (('down_bits', down_bits), ('up_bits', up_bits)):
        if bits is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, parsed in (
        ('down_value', down_value),
        ('up_value', up_value),
    ):
        if parsed is None:
            errors.append(f'{name} must be an exact rational value')
    for name, kind in (('down_kind', down_kind), ('up_kind', up_kind)):
        if not isinstance(kind, str):
            errors.append(f'{name} must be an exact string')
    if errors:
        return {'errors': tuple(errors)}
    assert value is not None
    assert down_bits is not None and up_bits is not None
    assert down_value is not None and up_value is not None
    assert isinstance(down_kind, str) and isinstance(up_kind, str)
    step0 = Fraction(1, 2 ** 1074)
    scaled = value / step0
    value_rational_holds = True
    scaled_in_range = Fraction(0) <= scaled <= Fraction(2 ** 52 - 1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    down_exponent_zero_holds = down_bits[0] == 0
    up_exponent_zero_holds = up_bits[0] == 0
    down_mantissa_valid = 0 <= down_bits[1] < 2 ** 52
    up_mantissa_valid = 0 <= up_bits[1] < 2 ** 52
    bits_encoded = (
        down_bits == (0, down_mantissa) and up_bits == (0, up_mantissa)
    )
    down_kind_expected = 'zero' if down_bits[1] == 0 else 'subnormal'
    up_kind_expected = 'zero' if up_bits[1] == 0 else 'subnormal'
    down_kind_matches = down_kind == down_kind_expected
    up_kind_matches = up_kind == up_kind_expected
    down_decoded = Fraction(down_bits[1]) * step0
    up_decoded = Fraction(up_bits[1]) * step0
    down_decodes = down_value == down_decoded
    up_decodes = up_value == up_decoded
    down_le_value = down_decoded <= value
    value_le_up = value <= up_decoded
    holds = all(
        (
            down_exponent_zero_holds,
            up_exponent_zero_holds,
            value_rational_holds,
            scaled_in_range,
            down_mantissa_valid,
            up_mantissa_valid,
            bits_encoded,
            down_kind_matches,
            up_kind_matches,
            down_decodes,
            up_decodes,
            down_le_value,
            value_le_up,
        )
    )
    return {
        'errors': (),
        'value': value,
        'down_bits': down_bits,
        'up_bits': up_bits,
        'step0': step0,
        'scaled': scaled,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'down_kind': down_kind,
        'up_kind': up_kind,
        'down_exponent_zero_holds': down_exponent_zero_holds,
        'up_exponent_zero_holds': up_exponent_zero_holds,
        'value_rational_holds': value_rational_holds,
        'scaled_in_range': scaled_in_range,
        'down_mantissa_valid': down_mantissa_valid,
        'up_mantissa_valid': up_mantissa_valid,
        'bits_encoded': bits_encoded,
        'down_kind_matches': down_kind_matches,
        'up_kind_matches': up_kind_matches,
        'down_decodes': down_decodes,
        'up_decodes': up_decodes,
        'down_le_value': down_le_value,
        'value_le_up': value_le_up,
        'outward_zero_subnormal_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_zero_subnormal_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean positive zero/subnormal core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_ZERO_SUBNORMAL_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 zero/subnormal inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_ZERO_SUBNORMAL_SPEC, errors
    )
    facts = binary64_zero_subnormal_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _binary64_fraction_value(inputs.get('value')) != facts['value']:
        errors.append('value does not match the recomputed rational')
    for field in ('down_bits', 'up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('down_value', 'down_decoded'),
        ('up_value', 'up_decoded'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in ('down_kind', 'up_kind'):
        if not isinstance(inputs.get(field), str):
            errors.append(f'{field} must be an exact string')
        elif inputs.get(field) != facts[field]:
            errors.append(f'{field} does not match the recomputed classification')
    for field in _BINARY64_ZERO_SUBNORMAL_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed zero/subnormal fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 zero/subnormal certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['outward_zero_subnormal_holds']),
    )


@_binary64_normalized_facts
def binary64_out_of_range_boundary_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the binary64 finite-range boundary contract in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 out-of-range boundary inputs must be a dictionary',
            )
        }
    overflow_value = _binary64_fraction_value(inputs.get('overflow_value'))
    underflow_value = _binary64_fraction_value(inputs.get('underflow_value'))
    down_bits = _binary64_bits_shape(inputs.get('underflow_down_bits'))
    up_bits = _binary64_bits_shape(inputs.get('underflow_up_bits'))
    down_value = _binary64_fraction_value(inputs.get('underflow_down_value'))
    up_value = _binary64_fraction_value(inputs.get('underflow_up_value'))
    down_kind = inputs.get('underflow_down_kind')
    up_kind = inputs.get('underflow_up_kind')
    errors: List[str] = []
    for name, parsed in (
        ('overflow_value', overflow_value),
        ('underflow_value', underflow_value),
        ('underflow_down_value', down_value),
        ('underflow_up_value', up_value),
    ):
        if parsed is None:
            errors.append(f'{name} must be an exact rational value')
    for name, parsed in (
        ('underflow_down_bits', down_bits),
        ('underflow_up_bits', up_bits),
    ):
        if parsed is None:
            errors.append(f'{name} has the wrong binary64 bit shape')
    for name, kind in (
        ('underflow_down_kind', down_kind),
        ('underflow_up_kind', up_kind),
    ):
        if not isinstance(kind, str):
            errors.append(f'{name} must be an exact string')
    if errors:
        return {'errors': tuple(errors)}
    assert overflow_value is not None and underflow_value is not None
    assert down_bits is not None and up_bits is not None
    assert down_value is not None and up_value is not None
    assert isinstance(down_kind, str) and isinstance(up_kind, str)
    finite_upper_bound = Fraction(2) ** 1024
    step0 = Fraction(1, 2 ** 1074)
    scaled = underflow_value / step0
    overflow_value_rational_holds = True
    finite_upper_bound_computed = True
    overflow_condition_holds = finite_upper_bound <= overflow_value
    no_finite_enclosure_holds = overflow_condition_holds
    underflow_value_rational_holds = True
    subnormal_step_computed = True
    underflow_scaled_positive = Fraction(0) < scaled
    underflow_scaled_lt_one = scaled < Fraction(1)
    down_mantissa = math.floor(scaled)
    up_mantissa = math.ceil(scaled)
    underflow_down_exponent_zero_holds = down_bits[0] == 0
    underflow_up_exponent_zero_holds = up_bits[0] == 0
    underflow_down_mantissa_zero = down_bits[1] == 0
    underflow_up_mantissa_one = up_bits[1] == 1
    underflow_bits_encoded = (
        down_bits == (0, 0) and up_bits == (0, 1)
    )
    down_kind_expected = 'zero'
    up_kind_expected = 'subnormal'
    underflow_down_kind_matches = down_kind == down_kind_expected
    underflow_up_kind_matches = up_kind == up_kind_expected
    down_decoded = Fraction(0)
    up_decoded = step0
    underflow_endpoints_decode = (
        down_value == down_decoded and up_value == up_decoded
    )
    underflow_down_le_value = down_decoded <= underflow_value
    underflow_value_le_up = underflow_value <= up_decoded
    holds = all(
        (
            overflow_value_rational_holds,
            finite_upper_bound_computed,
            overflow_condition_holds,
            no_finite_enclosure_holds,
            underflow_value_rational_holds,
            subnormal_step_computed,
            underflow_scaled_positive,
            underflow_scaled_lt_one,
            underflow_down_exponent_zero_holds,
            underflow_up_exponent_zero_holds,
            underflow_down_mantissa_zero,
            underflow_up_mantissa_one,
            underflow_bits_encoded,
            underflow_down_kind_matches,
            underflow_up_kind_matches,
            underflow_endpoints_decode,
            underflow_down_le_value,
            underflow_value_le_up,
        )
    )
    return {
        'errors': (),
        'overflow_value': overflow_value,
        'underflow_value': underflow_value,
        'underflow_down_bits': down_bits,
        'underflow_up_bits': up_bits,
        'underflow_down_value': down_value,
        'underflow_up_value': up_value,
        'underflow_down_kind': down_kind,
        'underflow_up_kind': up_kind,
        'finite_upper_bound': finite_upper_bound,
        'step0': step0,
        'scaled': scaled,
        'down_mantissa': down_mantissa,
        'up_mantissa': up_mantissa,
        'down_decoded': down_decoded,
        'up_decoded': up_decoded,
        'overflow_value_rational_holds': overflow_value_rational_holds,
        'finite_upper_bound_computed': finite_upper_bound_computed,
        'overflow_condition_holds': overflow_condition_holds,
        'no_finite_enclosure_holds': no_finite_enclosure_holds,
        'underflow_value_rational_holds': underflow_value_rational_holds,
        'subnormal_step_computed': subnormal_step_computed,
        'underflow_scaled_positive': underflow_scaled_positive,
        'underflow_scaled_lt_one': underflow_scaled_lt_one,
        'underflow_down_exponent_zero_holds': underflow_down_exponent_zero_holds,
        'underflow_up_exponent_zero_holds': underflow_up_exponent_zero_holds,
        'underflow_down_mantissa_zero': underflow_down_mantissa_zero,
        'underflow_up_mantissa_one': underflow_up_mantissa_one,
        'underflow_bits_encoded': underflow_bits_encoded,
        'underflow_down_kind_matches': underflow_down_kind_matches,
        'underflow_up_kind_matches': underflow_up_kind_matches,
        'underflow_endpoints_decode': underflow_endpoints_decode,
        'underflow_down_le_value': underflow_down_le_value,
        'underflow_value_le_up': underflow_value_le_up,
        'out_of_range_boundary_policy_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_out_of_range_boundary_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean binary64 finite-boundary core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 out-of-range boundary inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_OUT_OF_RANGE_BOUNDARY_SPEC, errors
    )
    facts = binary64_out_of_range_boundary_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('overflow_value', 'underflow_value'):
        if _binary64_fraction_value(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in ('underflow_down_bits', 'underflow_up_bits'):
        if _binary64_bits_shape(inputs.get(field)) != facts[field]:
            errors.append(f'{field} does not match the recomputed bit pattern')
    for field, recomputed in (
        ('underflow_down_value', 'down_decoded'),
        ('underflow_up_value', 'up_decoded'),
    ):
        if _binary64_fraction_value(inputs.get(field)) != facts[recomputed]:
            errors.append(f'{field} does not match the recomputed rational')
    for field in ('underflow_down_kind', 'underflow_up_kind'):
        if not isinstance(inputs.get(field), str):
            errors.append(f'{field} must be an exact string')
        elif inputs.get(field) != facts[field]:
            errors.append(f'{field} does not match the recomputed classification')
    for field in _BINARY64_OUT_OF_RANGE_BOUNDARY_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed boundary fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 boundary certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['out_of_range_boundary_policy_holds']),
    )


@_binary64_normalized_facts
def binary64_infinity_nan_exclusion_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the binary64 reserved-pattern exclusion contract in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 infinity/NaN exclusion inputs must be a dictionary',
            )
        }
    bits_container = inputs.get('bits')
    reserved_bits = _binary64_bits_shape(bits_container)
    declared_tag = inputs.get('declared_tag')
    errors: List[str] = []
    if reserved_bits is None:
        errors.append('bits has the wrong binary64 bit shape')
    if not isinstance(declared_tag, str):
        errors.append('declared_tag must be an exact string')
    if errors:
        return {'errors': tuple(errors)}
    assert reserved_bits is not None and isinstance(declared_tag, str)
    exponent, mantissa = reserved_bits
    forbidden_decode_fields = (
        'value',
        'finite_value',
        'rational_value',
        'decode',
    )
    numeric_decode_fields = tuple(
        field for field in forbidden_decode_fields if field in inputs
    ) + tuple(
        'bits.' + field
        for field in forbidden_decode_fields
        if isinstance(bits_container, dict) and field in bits_container
    )
    reserved_bits_parsed = True
    sign_positive_holds = True
    exponent_reserved_holds = exponent == 2047
    mantissa_field_holds = 0 <= mantissa < 2 ** 52
    expected_tag = 'infinity' if mantissa == 0 else 'nan'
    non_finite_tag_matches = declared_tag == expected_tag
    finite_domain_excluded = (
        sign_positive_holds and exponent_reserved_holds and
        mantissa_field_holds
    )
    infinity_classification_holds = (
        (mantissa == 0) == (declared_tag == 'infinity')
    )
    nan_classification_holds = (
        (mantissa != 0) == (declared_tag == 'nan')
    )
    no_rational_decode_claim_holds = not numeric_decode_fields
    holds = all(
        (
            reserved_bits_parsed,
            sign_positive_holds,
            exponent_reserved_holds,
            mantissa_field_holds,
            non_finite_tag_matches,
            finite_domain_excluded,
            infinity_classification_holds,
            nan_classification_holds,
            no_rational_decode_claim_holds,
        )
    )
    return {
        'errors': (),
        'bits': reserved_bits,
        'declared_tag': declared_tag,
        'exponent': exponent,
        'mantissa': mantissa,
        'expected_tag': expected_tag,
        'numeric_decode_fields': numeric_decode_fields,
        'reserved_bits_parsed': reserved_bits_parsed,
        'sign_positive_holds': sign_positive_holds,
        'exponent_reserved_holds': exponent_reserved_holds,
        'mantissa_field_holds': mantissa_field_holds,
        'non_finite_tag_matches': non_finite_tag_matches,
        'finite_domain_excluded': finite_domain_excluded,
        'infinity_classification_holds': infinity_classification_holds,
        'nan_classification_holds': nan_classification_holds,
        'no_rational_decode_claim_holds': no_rational_decode_claim_holds,
        'binary64_infinity_nan_exclusion_holds': holds,
    }


@_binary64_normalized_checker
def check_binary64_infinity_nan_exclusion_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean binary64 reserved-pattern core in Python."""
    envelope = check_certificate(
        certificate,
        BINARY64_INFINITY_NAN_EXCLUSION_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            ('binary64 infinity/NaN exclusion inputs must be a dictionary',),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_INFINITY_NAN_EXCLUSION_SPEC, errors
    )
    facts = binary64_infinity_nan_exclusion_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _binary64_bits_shape(inputs.get('bits')) != facts['bits']:
        errors.append('bits does not match the recomputed reserved pattern')
    if inputs.get('declared_tag') != facts['declared_tag']:
        errors.append('declared_tag does not match the recomputed tag')
    for field in _BINARY64_INFINITY_NAN_EXCLUSION_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed exclusion fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 exclusion certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['binary64_infinity_nan_exclusion_holds']),
    )


def binary64_checker_fenv_independence_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the abstract checker-context independence contract."""
    try:
        inputs = _plain_binary64_checker_inputs(inputs)
    except ValueError as error:
        return {'errors': (str(error),)}
    if not isinstance(inputs, dict):
        return {
            'errors': (
                'binary64 checker fenv independence inputs must be a dictionary',
            )
        }
    bits_container = inputs.get('bits')
    parsed_bits = _binary64_bits_shape(bits_container)
    declared_verdict = inputs.get('declared_verdict')
    errors: List[str] = []
    if parsed_bits is None:
        errors.append(
            'bits must be a strict binary64 container with Nat exponent '
            'and 52-bit mantissa'
        )
    else:
        exponent, mantissa = parsed_bits
        if exponent < 0 or not 0 <= mantissa < 2 ** 52:
            errors.append(
                'bits must be a strict binary64 container with Nat exponent '
                'and 52-bit mantissa'
            )
    if (
        not isinstance(declared_verdict, str) or
        declared_verdict not in ('accept', 'reject')
    ):
        errors.append('declared_verdict must be an exact accept/reject string')
    if errors:
        return {'errors': tuple(errors)}
    assert parsed_bits is not None
    assert isinstance(declared_verdict, str)
    exponent, mantissa = parsed_bits

    def forbidden_present(allowed: frozenset) -> Tuple[str, ...]:
        found: List[str] = []
        for field in _BINARY64_CHECKER_FENV_FORBIDDEN_FIELDS:
            if field not in allowed:
                continue
            if field in inputs:
                found.append(field)
            if isinstance(bits_container, dict) and field in bits_container:
                found.append('bits.' + field)
        return tuple(found)

    fenv_fields = forbidden_present(_BINARY64_CHECKER_FENV_SIDE_FIELDS)
    compiled_context_fields = forbidden_present(
        _BINARY64_CHECKER_COMPILED_FIELDS
    )
    numeric_decode_fields = forbidden_present(
        _BINARY64_CHECKER_NUMERIC_DECODE_FIELDS
    )
    forbidden_fields = (
        fenv_fields + compiled_context_fields + numeric_decode_fields
    )
    expected_verdict = (
        'accept' if exponent == 2047 and mantissa < 2 ** 52 else 'reject'
    )
    bits_parsed = True
    declared_verdict_parsed = True
    pure_wire_fields_only = not forbidden_fields
    reserved_pattern_verdict_recomputed = True
    declared_verdict_matches = declared_verdict == expected_verdict
    no_fenv_fields = not fenv_fields
    no_compiled_context_fields = not compiled_context_fields
    no_numeric_decode_fields = not numeric_decode_fields
    context_independence_recorded = (
        pure_wire_fields_only and declared_verdict_matches
    )
    holds = all(
        (
            bits_parsed,
            declared_verdict_parsed,
            pure_wire_fields_only,
            reserved_pattern_verdict_recomputed,
            declared_verdict_matches,
            no_fenv_fields,
            no_compiled_context_fields,
            no_numeric_decode_fields,
            context_independence_recorded,
        )
    )
    return {
        'errors': (),
        'bits': parsed_bits,
        'declared_verdict': declared_verdict,
        'expected_verdict': expected_verdict,
        'forbidden_fields': forbidden_fields,
        'fenv_fields': fenv_fields,
        'compiled_context_fields': compiled_context_fields,
        'numeric_decode_fields': numeric_decode_fields,
        'bits_parsed': bits_parsed,
        'declared_verdict_parsed': declared_verdict_parsed,
        'pure_wire_fields_only': pure_wire_fields_only,
        'reserved_pattern_verdict_recomputed': (
            reserved_pattern_verdict_recomputed
        ),
        'declared_verdict_matches': declared_verdict_matches,
        'no_fenv_fields': no_fenv_fields,
        'no_compiled_context_fields': no_compiled_context_fields,
        'no_numeric_decode_fields': no_numeric_decode_fields,
        'context_independence_recorded': context_independence_recorded,
        'binary64_checker_fenv_independence_holds': holds,
    }


def check_binary64_checker_fenv_independence_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean checker-context independence core in Python."""
    (
        clean_certificate,
        clean_expected_hash,
        envelope_errors,
    ) = _plain_binary64_checker_envelope(certificate, expected_inputs_hash)
    if envelope_errors:
        return CertificateCheck(False, envelope_errors, False)
    assert clean_certificate is not None
    envelope = check_certificate(
        clean_certificate,
        BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM,
        clean_expected_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = clean_certificate.proof['inputs']
    try:
        inputs = _plain_binary64_checker_inputs(inputs)
    except ValueError as error:
        return CertificateCheck(False, (str(error),), False)
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False,
            (
                'binary64 checker fenv independence inputs must be a '
                'dictionary',
            ),
            False,
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _BINARY64_CHECKER_FENV_INDEPENDENCE_SPEC, errors
    )
    facts = binary64_checker_fenv_independence_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    if _binary64_bits_shape(inputs.get('bits')) != facts['bits']:
        errors.append('bits does not match the recomputed checker input')
    if inputs.get('declared_verdict') != facts['declared_verdict']:
        errors.append('declared_verdict does not match the recomputed verdict')
    for field in _BINARY64_CHECKER_FENV_INDEPENDENCE_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed independence fact'
            )
        if inputs.get(field) is not True:
            errors.append(
                f'{field} must be true for a binary64 independence '
                'certificate'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['binary64_checker_fenv_independence_holds']),
    )


def decorated_mul_boundary_policy_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the Stage 2 empty/NaI/decoration product policy in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('decorated product inputs must be a dictionary',)
        }
    left = _parse_decorated_interval(inputs.get('left'))
    right = _parse_decorated_interval(inputs.get('right'))
    result = _parse_decorated_interval(inputs.get('result'))
    errors: List[str] = []
    if left is None:
        errors.append('left decorated interval has the wrong shape')
    if right is None:
        errors.append('right decorated interval has the wrong shape')
    if result is None:
        errors.append('result decorated interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None and result is not None

    left_ill = _decorated_has_ill(left)
    right_ill = _decorated_has_ill(right)
    recomputed = _decorated_mul(left, right)
    finite_pair = (
        left[0] == 'finite'
        and right[0] == 'finite'
        and not left_ill
        and not right_ill
    )
    empty_case = (
        not left_ill
        and not right_ill
        and (left[0] == 'empty' or right[0] == 'empty')
    )
    nai_case = left[0] == 'nai' or right[0] == 'nai'
    ill_case = left_ill or right_ill
    expected_finite = None
    if finite_pair:
        expected_finite = (
            'finite',
            _kaucher_mul(left[1], right[1]),
            _decoration_min(left[2], right[2]),
        )
    empty_absorbing = not empty_case or result == ('empty',)
    nai_absorbing = not nai_case or result == ('nai',)
    ill_decoration = not ill_case or result == ('nai',)
    decoration_min_rule = not finite_pair or result == expected_finite
    product_matches = result == recomputed
    return {
        'errors': (),
        'left_state': left,
        'right_state': right,
        'result_state': result,
        'recomputed_result': recomputed,
        'expected_finite_result': expected_finite,
        'left_state_decoded': True,
        'right_state_decoded': True,
        'empty_absorbing_holds': empty_absorbing,
        'nai_absorbing_holds': nai_absorbing,
        'ill_decoration_holds': ill_decoration,
        'decoration_min_rule_holds': decoration_min_rule,
        'product_result_matches': product_matches,
        'decorated_mul_boundary_policy_holds': bool(
            empty_absorbing
            and nai_absorbing
            and ill_decoration
            and decoration_min_rule
            and product_matches
        ),
    }


def check_decorated_mul_boundary_policy_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean decorated-product boundary policy in Python."""
    envelope = check_certificate(
        certificate,
        DECORATED_MUL_BOUNDARY_POLICY_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('decorated product inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _DECORATED_MUL_BOUNDARY_SPEC, errors
    )
    for field in _DECORATED_MUL_BOUNDARY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the decorated boundary contract'
            )
    facts = decorated_mul_boundary_policy_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('left', 'right', 'result'):
        declared_state = _parse_decorated_interval(inputs.get(field))
        expected_state = facts[field + '_state']
        if declared_state != expected_state:
            errors.append(
                f'{field} does not match the recomputed decorated state'
            )
    for field in _DECORATED_MUL_BOUNDARY_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed decorated boundary fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['decorated_mul_boundary_policy_holds']),
    )


def decorated_add_boundary_policy_facts(inputs: Any) -> Dict[str, Any]:
    """Recompute the Stage 2 empty/NaI/decoration sum policy in Python."""
    if not isinstance(inputs, dict):
        return {
            'errors': ('decorated sum inputs must be a dictionary',)
        }
    left = _parse_decorated_interval(inputs.get('left'))
    right = _parse_decorated_interval(inputs.get('right'))
    result = _parse_decorated_interval(inputs.get('result'))
    errors: List[str] = []
    if left is None:
        errors.append('left decorated interval has the wrong shape')
    if right is None:
        errors.append('right decorated interval has the wrong shape')
    if result is None:
        errors.append('result decorated interval has the wrong shape')
    if errors:
        return {'errors': tuple(errors)}
    assert left is not None and right is not None and result is not None

    left_ill = _decorated_has_ill(left)
    right_ill = _decorated_has_ill(right)
    recomputed = _decorated_add(left, right)
    finite_pair = (
        left[0] == 'finite'
        and right[0] == 'finite'
        and not left_ill
        and not right_ill
    )
    empty_case = (
        not left_ill
        and not right_ill
        and (left[0] == 'empty' or right[0] == 'empty')
    )
    nai_case = left[0] == 'nai' or right[0] == 'nai'
    ill_case = left_ill or right_ill
    expected_finite = None
    if finite_pair:
        expected_finite = (
            'finite',
            _kaucher_add(left[1], right[1]),
            _decoration_min(left[2], right[2]),
        )
    empty_absorbing = not empty_case or result == ('empty',)
    nai_absorbing = not nai_case or result == ('nai',)
    ill_decoration = not ill_case or result == ('nai',)
    decoration_min_rule = not finite_pair or result == expected_finite
    sum_matches = result == recomputed
    return {
        'errors': (),
        'left_state': left,
        'right_state': right,
        'result_state': result,
        'recomputed_result': recomputed,
        'expected_finite_result': expected_finite,
        'left_state_decoded': True,
        'right_state_decoded': True,
        'empty_absorbing_holds': empty_absorbing,
        'nai_absorbing_holds': nai_absorbing,
        'ill_decoration_holds': ill_decoration,
        'decoration_min_rule_holds': decoration_min_rule,
        'sum_result_matches': sum_matches,
        'decorated_add_boundary_policy_holds': bool(
            empty_absorbing
            and nai_absorbing
            and ill_decoration
            and decoration_min_rule
            and sum_matches
        ),
    }


def check_decorated_add_boundary_policy_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute the Lean decorated-sum boundary policy in Python."""
    envelope = check_certificate(
        certificate,
        DECORATED_ADD_BOUNDARY_POLICY_CLAIM,
        expected_inputs_hash,
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)
    inputs = certificate.proof['inputs']
    if not isinstance(inputs, dict):
        return CertificateCheck(
            False, ('decorated sum inputs must be a dictionary',), False
        )
    errors: List[str] = []
    _check_declared_core_contract_fields(
        inputs, _DECORATED_ADD_BOUNDARY_SPEC, errors
    )
    for field in _DECORATED_ADD_BOUNDARY_SPEC['checked_facts']:
        if inputs.get(field) is not True:
            errors.append(
                f'{field} does not match the decorated boundary contract'
            )
    facts = decorated_add_boundary_policy_facts(inputs)
    errors.extend(str(item) for item in facts['errors'])
    if errors:
        return CertificateCheck(False, tuple(errors), False)
    for field in ('left', 'right', 'result'):
        declared_state = _parse_decorated_interval(inputs.get(field))
        expected_state = facts[field + '_state']
        if declared_state != expected_state:
            errors.append(
                f'{field} does not match the recomputed decorated state'
            )
    for field in _DECORATED_ADD_BOUNDARY_SPEC['checked_facts']:
        if inputs.get(field) is not facts[field]:
            errors.append(
                f'{field} does not match the recomputed decorated boundary fact'
            )
    return CertificateCheck(
        not errors,
        tuple(errors),
        bool(facts['decorated_add_boundary_policy_holds']),
    )


_END_TO_END_PIPELINE_SPEC = {
    'stage_claims': (
        EXPRESSION_INCLUSION_CLAIM,
        EXPRESSION_CENTERED_FORM_CLAIM,
        EXISTENCE_UNIQUENESS_CLAIM,
        EXISTENCE_THEOREM_CLAIM,
    ),
    'external_hypotheses': (
        'serialized_dag_represents_the_supplied_expression',
        'centered_form_mean_value_identity_for_the_supplied_expression',
        'supplied_jacobian_box_encloses_the_true_jacobian',
        'krawczyk_fixed_point_theorem',
    ),
    'checked_facts': (
        'all_stage_checkers_accepted',
        'expression_dag_hash_links_stages',
        'box_hash_links_form_and_solver',
        'center_links_form_and_solver',
        'jacobian_intervals_link_form_and_solver',
        'theorem_contract_links_base_proof',
    ),
    'excluded_claims': (
        'machine_checked_mean_value_theorem',
        'machine_checked_krawczyk_theorem',
        'compiled_kernel_verification',
        'global_uniqueness_outside_the_supplied_box',
        'lp_solver_verification',
        'correctness_of_lp_fe_solver',
        'correctness_of_the_legacy_pss_pps_implementation',
    ),
    'conclusion': 'expression_to_theorem_contract_chain_accepted',
}


def end_to_end_pipeline_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the end-to-end pipeline claim."""
    return dict(_END_TO_END_PIPELINE_SPEC)


def _normalized_interval_pairs(value: Any) -> Optional[List[List[str]]]:
    parsed = _rational_bounds(value)
    if parsed is None:
        return None
    return [[str(lower), str(upper)] for lower, upper in parsed]


def check_end_to_end_pipeline_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Check that every pipeline stage is accepted and linked by exact hashes."""
    envelope = check_certificate(
        certificate, END_TO_END_PIPELINE_CLAIM, expected_inputs_hash
    )
    errors: List[str] = list(envelope.errors)
    if not envelope.is_valid:
        return CertificateCheck(False, tuple(errors), False)

    specification = _END_TO_END_PIPELINE_SPEC
    for field in ('external_hypotheses', 'checked_facts', 'excluded_claims'):
        declared = getattr(certificate, field, None)
        expected = tuple(specification[field])
        if not isinstance(declared, (list, tuple)) or tuple(declared) != expected:
            errors.append(f'{field} does not match the pipeline specification')
    if getattr(certificate, 'conclusion', None) != specification['conclusion']:
        errors.append('conclusion does not match the pipeline specification')

    inputs = certificate.proof['inputs']
    stages = getattr(certificate, 'stage_certificates', None)
    if not isinstance(stages, (list, tuple)) or len(stages) != len(
        specification['stage_claims']
    ):
        errors.append('pipeline must contain one certificate per stage')
        return CertificateCheck(False, tuple(errors), False)

    stage_checkers = (
        check_expression_inclusion_proof,
        check_expression_form_proof,
        check_existence_proof,
        check_solver_theorem_contract_proof,
    )
    metadata = []
    for index, (stage, claim, checker) in enumerate(
        zip(stages, specification['stage_claims'], stage_checkers)
    ):
        if getattr(stage, 'claim', None) != claim:
            errors.append(f'stage {index} claim does not match the pipeline')
            continue
        report = checker(stage)
        if not report.is_valid or not report.claim_holds:
            errors.append(f'stage {index} checker rejected its proof')
        try:
            proof_digest = canonical_digest(getattr(stage, 'proof', None))
        except (TypeError, ValueError):
            errors.append(f'stage {index} proof cannot be canonicalized')
            continue
        metadata.append(
            {
                'claim': claim,
                'inputs_hash': getattr(stage, 'inputs_hash', None),
                'checker_version': getattr(stage, 'checker_version', None),
                'proof_digest': proof_digest,
            }
        )

    for field in ('stage_claims', 'stage_inputs_hashes', 'stage_proof_digests'):
        declared = inputs.get(field)
        if not isinstance(declared, (list, tuple)):
            errors.append(f'{field} is missing from the pipeline inputs')
    if not errors:
        expected_values = (
            tuple(specification['stage_claims']),
            tuple(item['inputs_hash'] for item in metadata),
            tuple(item['proof_digest'] for item in metadata),
        )
        declared_values = (
            tuple(inputs['stage_claims']),
            tuple(inputs['stage_inputs_hashes']),
            tuple(inputs['stage_proof_digests']),
        )
        for field, declared, expected in zip(
            ('stage_claims', 'stage_inputs_hashes', 'stage_proof_digests'),
            declared_values,
            expected_values,
        ):
            if declared != expected:
                errors.append(f'{field} do not match the stage certificates')

    def _stage_field(index: int, field: str) -> Any:
        """Return one stage proof input without ever raising on foreign stages."""
        proof = getattr(stages[index], 'proof', None)
        if not isinstance(proof, dict):
            return None
        stage_inputs = proof.get('inputs')
        if not isinstance(stage_inputs, dict):
            return None
        return stage_inputs.get(field)

    dag_digests = []
    for index in (0, 1):
        dag = _stage_field(index, 'dag')
        if not isinstance(dag, dict):
            errors.append(f'stage {index} has no expression DAG to link')
            dag_digests.append(None)
        else:
            dag_digests.append(canonical_digest(dag))
    if len(set(dag_digests)) != 1:
        errors.append('the expression DAG differs between the inclusion and form stages')
    declared_dag_digest = getattr(certificate, 'expression_dag_digest', None)
    if declared_dag_digest != inputs.get('expression_dag_digest'):
        errors.append('expression DAG digest does not match the pipeline inputs')
    elif declared_dag_digest not in dag_digests:
        errors.append('expression DAG digest does not match the stage certificates')

    box_pairs = (
        _normalized_interval_pairs(_stage_field(0, 'inner_box')),
        _normalized_interval_pairs(_stage_field(1, 'box')),
        _normalized_interval_pairs(_stage_field(2, 'box')),
    )
    if any(item is None for item in box_pairs) or len(set(map(str, box_pairs))) != 1:
        errors.append('the box differs between the inclusion, form and solver stages')
    else:
        box_digest = canonical_digest(box_pairs[0])
        if getattr(certificate, 'box_digest', None) != box_digest:
            errors.append('box digest does not match the stage certificates')
        elif inputs.get('box_digest') != box_digest:
            errors.append('box digest does not match the pipeline inputs')

    form_center = _rational_vector(_stage_field(1, 'center'))
    solver_center = _rational_vector(_stage_field(2, 'center'))
    # Both centers derive from the same box midpoint through different paths
    # (exact dyadic rationals vs float ``mid``). Comparing in float space is
    # exact for honest pipelines: float conversion and the midpoint sum are
    # both correctly rounded, so nearest(float-sum)/2 == nearest(exact-mid)
    # bit-for-bit, while a genuinely foreign center still mismatches.
    # Strict rational equality would false-reject honest extreme boxes whose
    # endpoint sum rounds (e.g. [1e16, 1e16+2]); float equality does not.
    try:
        # Fractions are always finite; float() may still overflow on
        # hostile hand-crafted centers, which must be an error, not a crash.
        form_floats = (
            [float(value) for value in form_center] if form_center else None
        )
        solver_floats = (
            [float(value) for value in solver_center] if solver_center else None
        )
    except (OverflowError, ValueError):
        form_floats = solver_floats = None
    if (
        form_floats is None
        or solver_floats is None
        or not form_floats
        or len(form_floats) != len(solver_floats)
        or any(exact != point for exact, point in zip(form_floats, solver_floats))
    ):
        errors.append('the center differs between the form and solver stages')
    else:
        center_digest = canonical_digest([repr(value) for value in form_floats])
        if getattr(certificate, 'center_digest', None) != center_digest:
            errors.append('center digest does not match the stage certificates')
        elif inputs.get('center_digest') != center_digest:
            errors.append('center digest does not match the pipeline inputs')

    form_jacobian = _rational_bounds(_stage_field(1, 'jacobian'))
    solver_matrix = _fraction_interval_matrix(
        _stage_field(2, 'jacobian_box')
    )
    solver_jacobian = (
        [pair for row in solver_matrix for pair in row]
        if solver_matrix is not None
        else None
    )
    encloses_jacobian = (
        form_jacobian is not None
        and solver_jacobian is not None
        and len(form_jacobian) == len(solver_jacobian)
        and all(
            solver[0] <= exact[0] and exact[1] <= solver[1]
            for exact, solver in zip(form_jacobian, solver_jacobian)
        )
    )
    if not encloses_jacobian:
        errors.append('the solver Jacobian does not enclose the form Jacobian')
    if not errors:
        jacobian_digest = canonical_digest(
            [[str(lower), str(upper)] for lower, upper in form_jacobian]
        )
        if getattr(certificate, 'jacobian_digest', None) != jacobian_digest:
            errors.append('Jacobian digest does not match the stage certificates')
        elif inputs.get('jacobian_digest') != jacobian_digest:
            errors.append('Jacobian digest does not match the pipeline inputs')

    base_fields = ('base_claim', 'base_inputs_hash', 'base_proof_digest')
    expected_base = (
        getattr(stages[2], 'claim', None),
        getattr(stages[2], 'inputs_hash', None),
        metadata[2]['proof_digest'] if len(metadata) > 2 else None,
    )
    for field, expected in zip(base_fields, expected_base):
        if getattr(stages[3], field, None) != expected:
            errors.append(f'theorem contract {field} does not link the solver stage')

    return CertificateCheck(not errors, tuple(errors), not errors)


_REGRESSION_BASELINE_SPEC: Dict[str, Any] = {
    'allowed_operations': ('point_division', 'addition'),
    'oracle_non_claims': (
        'cython_conformance',
        'compiled_binary64_conformance',
        'verified_kernel_implementation',
        'full_binary64_coverage',
        'out_of_range_enclosure',
    ),
    'checked_facts': (
        'recorded_reference_endpoints_recomputed_from_exact_rationals',
        'recorded_kernel_endpoints_finite_ordered_and_enclosed',
        'recorded_oracle_flags_are_true',
        'recorded_grid_flag_is_present_and_boolean',
        'clamped_endpoints_follow_the_finite_reference_format',
        'declared_non_claims_match_the_oracle_non_claims',
    ),
    'external_hypotheses': (
        'recorded_observations_were_produced_by_the_declared_arithmetic_class',
        'recorded_integer_inputs_fit_the_reference_entry_point_domain',
    ),
    'excluded_claims': (
        'cython_conformance',
        'compiled_binary64_conformance',
        'machine_checked_kernel',
        'full_binary64_coverage',
    ),
    'conclusion': (
        'recorded_regression_observations_agree_with_the_finite_rational_reference'
    ),
}


def regression_baseline_spec_facts() -> Dict[str, Any]:
    """Return the public specification of the regression-baseline audit claim."""
    return dict(_REGRESSION_BASELINE_SPEC)


def check_regression_baseline_proof(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
) -> CertificateCheck:
    """Recompute recorded oracle observations against the rational reference."""
    envelope = check_certificate(
        certificate, REGRESSION_BASELINE_CLAIM, expected_inputs_hash
    )
    if not envelope.is_valid:
        return CertificateCheck(False, envelope.errors, False)

    specification = _REGRESSION_BASELINE_SPEC
    inputs = certificate.proof['inputs']
    errors: List[str] = []
    observations = inputs.get('observations')
    if not isinstance(observations, list) or not observations:
        errors.append('the baseline must record at least one observation')
        return CertificateCheck(False, tuple(errors), False)
    if tuple(inputs.get('oracle_non_claims', ())) != tuple(
        specification['oracle_non_claims']
    ):
        errors.append('declared oracle non-claims do not match the specification')

    for index, observation in enumerate(observations):
        prefix = f'observation {index}'
        if not isinstance(observation, dict):
            errors.append(prefix + ' is not a dictionary')
            continue
        if observation.get('operation') not in specification['allowed_operations']:
            errors.append(prefix + ' has an unsupported operation')
        unit_den = _outward_integer(observation.get('unit_den'))
        steps = _outward_integer(observation.get('steps'))
        numerator = _outward_integer(observation.get('numerator'))
        denominator = _outward_integer(observation.get('denominator'))
        if (
            unit_den is None or unit_den <= 0
            or steps is None or steps <= 0
            or numerator is None
            or denominator is None or denominator <= 0
        ):
            errors.append(prefix + ' has invalid rational inputs')
            continue
        scaled = Fraction(numerator, denominator) * unit_den
        expected_down = Fraction(
            max(-steps, min(steps, floor(scaled))), unit_den
        )
        expected_up = Fraction(
            max(-steps, min(steps, ceil(scaled))), unit_den
        )
        declared_down = _fraction(observation.get('reference_down'))
        declared_up = _fraction(observation.get('reference_up'))
        kernel_down = _fraction(observation.get('kernel_down'))
        kernel_up = _fraction(observation.get('kernel_up'))
        if declared_down != expected_down or declared_up != expected_up:
            errors.append(prefix + ' reference endpoints do not match the mirror')
            continue
        if kernel_down is None or kernel_up is None:
            errors.append(prefix + ' kernel endpoints are not finite rationals')
            continue
        if kernel_down > kernel_up:
            errors.append(prefix + ' kernel endpoints are not ordered')
        if kernel_down < expected_down or kernel_up > expected_up:
            errors.append(prefix + ' kernel endpoints leave the reference enclosure')
        if observation.get('matches') is not True:
            errors.append(prefix + ' is not marked as matching')
        if observation.get('is_enclosed') is not True:
            errors.append(prefix + ' is not marked as enclosed')
        on_grid = observation.get('is_on_quantum_grid')
        if not isinstance(on_grid, bool):
            errors.append(prefix + ' grid flag is not a boolean')
        elif on_grid and (
            kernel_down != expected_down or kernel_up != expected_up
        ):
            errors.append(prefix + ' grid endpoints differ from the reference')

    return CertificateCheck(not errors, tuple(errors), not errors)


_TRUSTED_BASE_CHECKERS: Dict[str, Any] = {
    BRIDGE_CASE_CORE_CLAIM: check_bridge_case_core_proof,
    PRECONDITIONING_CLAIM: check_preconditioning_proof,
    EXISTENCE_UNIQUENESS_CLAIM: check_existence_proof,
    OETTLI_MEMBERSHIP_CLAIM: check_oettli_proof,
    ROHN_CELL_CLAIM: check_rohn_cell_proof,
    JANSSON_GUARANTEE_CLAIM: check_jansson_guarantee_proof,
    SUBDIVISION_GUARANTEE_CLAIM: check_subdivision_proof,
    FORMAL_AE_INNER_CLAIM: check_formal_ae_proof,
    FORMAL_AE_MAXIMALITY_CLAIM: check_formal_ae_proof,
    EXPRESSION_INCLUSION_CLAIM: check_expression_inclusion_proof,
    EXPRESSION_CENTERED_FORM_CLAIM: check_expression_form_proof,
    EXPRESSION_SLOPE_FORM_CLAIM: check_expression_form_proof,
    EXPRESSION_BICENTRIC_FORM_CLAIM: check_expression_form_proof,
    EXPRESSION_POLYNOMIAL_CORE_CLAIM: check_expression_polynomial_core_proof,
    INTERVAL_SUBDISTRIBUTIVITY_CLAIM: check_interval_subdistributivity_proof,
    POLYNOMIAL_DAG_WIDTH_CLAIM: check_polynomial_dag_width_proof,
    SPLIT_REFINEMENT_ENCLOSURE_CLAIM: check_split_refinement_enclosure_proof,
    MULTI_BOX_HULL_ENCLOSURE_CLAIM: check_multi_box_hull_enclosure_proof,
    INTERVAL_WIDTH_ADDITIVITY_CLAIM: check_interval_width_additivity_proof,
    FAMILY_HULL_MONOTONICITY_CLAIM: check_family_hull_monotonicity_proof,
    FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM: (
        check_family_hull_refinement_monotonicity_proof
    ),
    BOX_LATTICE_LAWS_CLAIM: check_box_lattice_laws_proof,
    POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM: (
        check_polynomial_dag_point_evaluation_proof
    ),
    SPLIT_HULL_EQUALITY_CLAIM: check_split_hull_equality_proof,
    SPLIT_WIDTH_ADDITIVITY_CLAIM: check_split_width_additivity_proof,
    FAMILY_HULL_JOIN_OF_TWO_CLAIM: check_family_hull_join_of_two_proof,
    SPLIT_TREE_HULL_EQUALITY_CLAIM: check_split_tree_hull_equality_proof,
    INTERVAL_INCLUSION_ORDER_LAWS_CLAIM: (
        check_interval_inclusion_order_laws_proof
    ),
    INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM: (
        check_interval_lattice_associativity_proof
    ),
    INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM: (
        check_interval_lattice_distributivity_proof
    ),
    INTERVAL_LATTICE_DUALITY_CLAIM: (
        check_interval_lattice_duality_proof
    ),
    INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM: (
        check_interval_subdistributivity_right_proof
    ),
    INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM: (
        check_interval_width_negation_subtraction_proof
    ),
    RATIONAL_MIDPOINT_BISECTION_CLAIM: (
        check_rational_midpoint_bisection_proof
    ),
    INTERVAL_WIDTH_MONO_CLAIM: check_interval_width_mono_proof,
    ADD_PROPER_CLAIM: check_add_proper_proof,
    FAMILY_HULL_CONTAINS_MEMBER_CLAIM: (
        check_family_hull_contains_member_proof
    ),
    SPLIT_BOXES_SUBSET_PARENT_CLAIM: (
        check_split_boxes_subset_parent_proof
    ),
    INCLUDED_TRANSITIVE_CLAIM: check_included_transitive_proof,
    RATIONAL_DIVISION_ZERO_FREE_CLAIM: (
        check_rational_division_zero_free_proof
    ),
    IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM: (
        check_improper_crossing_zero_divisor_proof
    ),
    ZERO_FREE_PRODUCT_NONZERO_CLAIM: check_zero_free_product_nonzero_proof,
    IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM: (
        check_improper_touching_zero_divisor_proof
    ),
    IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM: (
        check_improper_crossing_touching_zero_divisor_proof
    ),
    NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM: (
        check_nonnegative_proper_natural_power_proof
    ),
    POSITIVE_PROPER_NEGATIVE_POWER_CLAIM: (
        check_positive_proper_negative_power_proof
    ),
    NEGATIVE_PROPER_NATURAL_POWER_CLAIM: (
        check_negative_proper_natural_power_proof
    ),
    ZERO_FREE_IMPROPER_DIVISION_CLAIM: (
        check_zero_free_improper_division_proof
    ),
    NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM: (
        check_negative_proper_negative_power_proof
    ),
    PROPER_ZERO_DIVISOR_BOUNDARY_CLAIM: (
        check_proper_zero_divisor_boundary_proof
    ),
    PROPER_ZERO_INVERSE_BOUNDARY_CLAIM: (
        check_proper_zero_inverse_boundary_proof
    ),
    TRUE_ZERO_INTERVAL_DIVISION_CLAIM: (
        check_true_zero_interval_division_proof
    ),
    KAUCHER_ZERO_DIVISOR_IFF_CLAIM: (
        check_kaucher_zero_divisor_iff_proof
    ),
    BINARY64_POSITIVE_NORMAL_DECODE_CLAIM: (
        check_binary64_positive_normal_decode_proof
    ),
    BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM: (
        check_binary64_normal_outward_rounding_proof
    ),
    BINARY64_POSITIVE_NORMAL_ADDITION_CLAIM: (
        check_binary64_positive_normal_addition_proof
    ),
    BINARY64_NEGATIVE_NORMAL_ADDITION_CLAIM: (
        check_binary64_negative_normal_addition_proof
    ),
    BINARY64_POSITIVE_NORMAL_SUBTRACTION_CLAIM: (
        check_binary64_positive_normal_subtraction_proof
    ),
    BINARY64_NEGATIVE_NORMAL_SUBTRACTION_CLAIM: (
        check_binary64_negative_normal_subtraction_proof
    ),
    BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM: (
        check_binary64_negative_normal_subtraction_positive_proof
    ),
    BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM: (
        check_binary64_negative_normal_multiplication_proof
    ),
    BINARY64_NEGATIVE_NORMAL_DIVISION_CLAIM: (
        check_binary64_negative_normal_division_proof
    ),
    BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_CLAIM: (
        check_binary64_negative_normal_zero_difference_proof
    ),
    BINARY64_MIXED_SIGN_ADDITION_POSITIVE_CLAIM: (
        check_binary64_mixed_sign_addition_positive_proof
    ),
    BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM: (
        check_binary64_mixed_sign_addition_nonpositive_proof
    ),
    BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM: (
        check_binary64_positive_normal_multiplication_proof
    ),
    BINARY64_POSITIVE_NORMAL_DIVISION_CLAIM: (
        check_binary64_positive_normal_division_proof
    ),
    BINARY64_ZERO_SUBNORMAL_CLAIM: (
        check_binary64_zero_subnormal_proof
    ),
    BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM: (
        check_binary64_out_of_range_boundary_proof
    ),
    BINARY64_INFINITY_NAN_EXCLUSION_CLAIM: (
        check_binary64_infinity_nan_exclusion_proof
    ),
    BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM: (
        check_binary64_checker_fenv_independence_proof
    ),
    DECORATED_MUL_BOUNDARY_POLICY_CLAIM: (
        check_decorated_mul_boundary_policy_proof
    ),
    DECORATED_ADD_BOUNDARY_POLICY_CLAIM: (
        check_decorated_add_boundary_policy_proof
    ),
    END_TO_END_PIPELINE_CLAIM: check_end_to_end_pipeline_proof,
    REGRESSION_BASELINE_CLAIM: check_regression_baseline_proof,
    KERNEL_ARITHMETIC_CLAIM: check_kernel_arithmetic_proof,
    KERNEL_INCLUSION_CLAIM: check_kernel_arithmetic_proof,
    KERNEL_KAUCHER_LAW_CLAIM: check_kernel_kaucher_algebra_proof,
    KERNEL_ZERO_DIVISOR_CLAIM: check_kernel_kaucher_algebra_proof,
    KERNEL_LATTICE_LAW_CLAIM: check_kernel_kaucher_algebra_proof,
    KERNEL_OUTWARD_FUNCTION_CLAIM: check_outward_function_proof,
    SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM: (
        check_sqrt_rational_witness_enclosure_proof
    ),
    SQRT_OUTWARD_ROUNDING_CLAIM: check_sqrt_outward_rounding_proof,
    EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM: (
        check_exp_rational_witness_enclosure_proof
    ),
    EXP_OUTWARD_ROUNDING_CLAIM: check_exp_outward_rounding_proof,
    LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM: (
        check_log_artanh_tail_witness_enclosure_proof
    ),
    LOG_OUTWARD_ROUNDING_CLAIM: check_log_outward_rounding_proof,
    COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM: (
        check_cos_rational_witness_enclosure_proof
    ),
    COS_OUTWARD_ROUNDING_CLAIM: check_cos_outward_rounding_proof,
    SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM: (
        check_sin_rational_witness_enclosure_proof
    ),
    SIN_OUTWARD_ROUNDING_CLAIM: check_sin_outward_rounding_proof,
    SIN_COS_PERIOD_REDUCTION_CLAIM: check_sin_cos_period_reduction_proof,
    SIN_COS_SYMMETRY_REDUCTION_CLAIM: check_sin_cos_symmetry_reduction_proof,
    SIN_COS_PRIMARY_ENCLOSURE_CLAIM: check_sin_cos_primary_enclosure_proof,
    SIN_COS_FULL_OUTWARD_ENCLOSURE_CLAIM: (
        check_sin_cos_full_outward_enclosure_proof
    ),
    SIN_COS_MONOTONE_RING_CLAIM: check_sin_cos_monotone_ring_proof,
    SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM: (
        check_sin_cos_tight_full_outward_enclosure_proof
    ),
    EXP_FULL_OUTWARD_ENCLOSURE_CLAIM: (
        check_exp_full_outward_enclosure_proof
    ),
    LOG_FULL_OUTWARD_ENCLOSURE_CLAIM: (
        check_log_full_outward_enclosure_proof
    ),
    SQRT_FULL_OUTWARD_ENCLOSURE_CLAIM: (
        check_sqrt_full_outward_enclosure_proof
    ),
    KERNEL_OUTWARD_ARITHMETIC_CLAIM: check_outward_arithmetic_proof,
    KERNEL_ROUNDING_CONTEXT_CLAIM: check_rounding_context_proof,
    KERNEL_STAGE5_REFERENCE_CLAIM: check_stage5_reference_proof,
    KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM: (
        check_stage5_extracted_endpoint_order_proof
    ),
    KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM: (
        check_stage5_exported_endpoint_order_proof
    ),
    KERNEL_STAGE5_BRIDGE_ROLE_CLAIM: check_stage5_bridge_role_proof,
    KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM: (
        check_stage5_wire_serialization_proof
    ),
    KERNEL_RATIONAL_WITNESS_ROLE_CLAIM: check_rational_witness_role_proof,
    KERNEL_BRIDGE_CLAIM: check_kernel_bridge_proof,
    PRECONDITIONING_CORE_CLAIM: check_preconditioning_core_proof,
    PRECONDITIONING_ITERATE_CORE_CLAIM: check_preconditioning_iterate_core_proof,
    KRAWCZYK_ITERATION_CORE_CLAIM: check_krawczyk_iteration_core_proof,
    KRAWCZYK_NSTEP_CORE_CLAIM: check_krawczyk_nstep_core_proof,
    AFFINE_NSTEP_CORE_CLAIM: check_affine_nstep_core_proof,
    OETTLI_CORE_CLAIM: check_oettli_core_proof,
    OETTLI_BATCH_CORE_CLAIM: check_oettli_batch_core_proof,
    ORTHANT_ELIMINATION_CORE_CLAIM: check_orthant_elimination_core_proof,
    FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM: (
        check_fourier_motzkin_step_soundness_core_proof
    ),
    ELIMINATION_TRACE_CORE_CLAIM: check_elimination_trace_core_proof,
    SUBDIVISION_HULL_CORE_CLAIM: check_subdivision_hull_core_proof,
    FORMAL_AE_CORE_CLAIM: check_formal_ae_core_proof,
}
for _theorem_claim in SOLVER_THEOREM_CLAIMS:
    _TRUSTED_BASE_CHECKERS[_theorem_claim] = check_solver_theorem_contract_proof

_TRUSTED_BASE_BOUNDARY = {
    'checker_module': __name__,
    'decision_rule': (
        'every proof-carrying is_certified calls '
        'check_certificate_by_trusted_base'
    ),
    'external_hypotheses': (
        'legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path',
        'other_transcendental_paths_are_outside_machine_checked_kernel_scope',
    ),
    'excluded_claims': (
        'machine_checked_transcendental_theorems',
        'verified_compiled_kernel',
        'solver_decides_its_own_acceptance',
        'full_binary64_conformance',
        'compiled_fenv_conformance',
        'machine_checked_series_remainders',
        'verified_libm_conformance',
        'global_argument_reduction',
        'stage5_extracted_kernel_implementation',
        'extracted_c_binary_conformance',
    ),
    'stage5_native_attestation': {
        'source': (
            'intvalpy.kernel.stage5_reference.stage5_native_attestation'
        ),
        'channel': 'trusted harness observation outside proof.inputs',
        'observation': (
            'SHA-256 of the loaded library before and after calling both '
            'exported Int64 endpoints, with exact symbol and input/output '
            'binding'
        ),
        'pin': 'STAGE5_NATIVE_BUILD_PIN',
        'claim': KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
    },
}


def trusted_base_claims() -> Tuple[str, ...]:
    """Return every claim accepted by the proof-checker trusted base."""
    return tuple(sorted(_TRUSTED_BASE_CHECKERS))


def trusted_base_checkers() -> Dict[str, Any]:
    """Return a snapshot of the claim-to-checker mapping for inspection."""
    return dict(_TRUSTED_BASE_CHECKERS)


def trusted_base_boundary_facts() -> Dict[str, Any]:
    """Return what the trusted base checks and what it explicitly leaves open."""
    return dict(_TRUSTED_BASE_BOUNDARY)


def check_certificate_by_trusted_base(
    certificate: Certificate,
    expected_inputs_hash: Optional[str] = None,
    *,
    native_attestation: Optional[Stage5NativeAttestation] = None,
) -> CertificateCheck:
    """Decide a certificate only through the registered independent checker."""
    claim = getattr(certificate, 'claim', None)
    checker = _TRUSTED_BASE_CHECKERS.get(claim) if isinstance(claim, str) else None
    if checker is None:
        return CertificateCheck(
            False, ('claim has no trusted-base checker',), False
        )
    if (
        type(claim) is str
        and claim == KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM
    ):
        if expected_inputs_hash is None:
            return checker(certificate, native_attestation=native_attestation)
        return checker(
            certificate, expected_inputs_hash,
            native_attestation=native_attestation,
        )
    if expected_inputs_hash is None:
        return checker(certificate)
    return checker(certificate, expected_inputs_hash)
