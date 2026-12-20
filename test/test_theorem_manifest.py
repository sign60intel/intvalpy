"""Contracts for the formal theorem manifest, including the Stage 5 slice."""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

import intvalpy as ip

WORKSPACE = os.environ.get(
    'GITHUB_WORKSPACE', os.environ.get('INTVALPY_SOURCE_ROOT')
)
ROOT = Path(WORKSPACE) if WORKSPACE else Path(__file__).resolve().parents[1]
PROOFS_DIR = ROOT / 'proofs'
GENERATOR_PATH = PROOFS_DIR / 'manage_theorem_manifest.py'
MANIFEST_PATH = PROOFS_DIR / 'theorem_manifest.json'
REGISTRY_PATH = PROOFS_DIR / 'theorem_registry.json'

PINNED_FILES = (
    'lean-toolchain',
    'lakefile.toml',
    'lake-manifest.json',
    'toolchain.json',
    'theorem_registry.json',
    'theorem_manifest.json',
)

EXPECTED_CLAIMS = {
    'kernel.kr_multiplication_formula.v1': ip.KERNEL_ARITHMETIC_CLAIM,
    'kernel.inclusion_isotone.v1': ip.KERNEL_INCLUSION_CLAIM,
    'kernel.kaucher_identity_law.v1': ip.KERNEL_KAUCHER_LAW_CLAIM,
    'kernel.dual_mul.v1': ip.KERNEL_KAUCHER_LAW_CLAIM,
    'kernel.kaucher_zero_divisor.v1': ip.KERNEL_ZERO_DIVISOR_CLAIM,
    'kernel.kr_arithmetic_formulas.v1': ip.KERNEL_ARITHMETIC_CLAIM,
    'kernel.remaining_identity_laws.v1': ip.KERNEL_KAUCHER_LAW_CLAIM,
    'kernel.kaucher_lattice_laws.v1': ip.KERNEL_LATTICE_LAW_CLAIM,
    'kernel.directed_rounding_bounds.v1': ip.KERNEL_OUTWARD_ARITHMETIC_CLAIM,
    'kernel.outward_operation_endpoints.v1': ip.KERNEL_OUTWARD_ARITHMETIC_CLAIM,
    'kernel.rounding_context_restoration.v1': ip.KERNEL_ROUNDING_CONTEXT_CLAIM,
    'kernel.sqrt_outward_enclosure.v1': ip.KERNEL_OUTWARD_FUNCTION_CLAIM,
    'kernel.elementary_bound_transfer.v1': ip.KERNEL_OUTWARD_FUNCTION_CLAIM,
    'kernel.stage5_reference_rounding.v1': ip.KERNEL_STAGE5_REFERENCE_CLAIM,
    'solver.core.preconditioning_weighted.v1': ip.PRECONDITIONING_CORE_CLAIM,
    'solver.core.preconditioning_weighted_iterate.v1': (
        ip.PRECONDITIONING_ITERATE_CORE_CLAIM
    ),
    'solver.core.krawczyk_iteration.v1': ip.KRAWCZYK_ITERATION_CORE_CLAIM,
    'solver.core.krawczyk_iteration_nsteps.v1': (
        ip.KRAWCZYK_NSTEP_CORE_CLAIM
    ),
    'solver.core.affine_iteration_nsteps.v1': (
        ip.AFFINE_NSTEP_CORE_CLAIM
    ),
    'solver.core.oettli_united_residual.v1': ip.OETTLI_CORE_CLAIM,
    'solver.core.oettli_united_residual_batch.v1': (
        ip.OETTLI_BATCH_CORE_CLAIM
    ),
    'solver.core.orthant_elimination_contradiction.v1': (
        ip.ORTHANT_ELIMINATION_CORE_CLAIM
    ),
    'solver.core.fourier_motzkin_step_sound.v1': (
        ip.FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM
    ),
    'solver.core.elimination_trace_contradiction.v1': (
        ip.ELIMINATION_TRACE_CORE_CLAIM
    ),
    'solver.core.subdivision_hull_inclusion.v1': (
        ip.SUBDIVISION_HULL_CORE_CLAIM
    ),
    'solver.core.formal_ae_residual_columns.v1': (
        ip.FORMAL_AE_CORE_CLAIM
    ),
    'kernel.bridge_case_rational_enclosure.v1': (
        ip.BRIDGE_CASE_CORE_CLAIM
    ),
    'expression.rational_polynomial_dag_inclusion.v1': (
        ip.EXPRESSION_POLYNOMIAL_CORE_CLAIM
    ),
    'kernel.interval_subdistributivity_proper.v1': (
        ip.INTERVAL_SUBDISTRIBUTIVITY_CLAIM
    ),
    'expression.polynomial_dag_width_monotonicity.v1': (
        ip.POLYNOMIAL_DAG_WIDTH_CLAIM
    ),
    'expression.polynomial_dag_split_refinement_enclosure.v1': (
        ip.SPLIT_REFINEMENT_ENCLOSURE_CLAIM
    ),
    'expression.polynomial_dag_family_hull_enclosure.v1': (
        ip.MULTI_BOX_HULL_ENCLOSURE_CLAIM
    ),
    'kernel.interval_width_additivity.v1': (
        ip.INTERVAL_WIDTH_ADDITIVITY_CLAIM
    ),
    'kernel.family_hull_monotonicity.v1': (
        ip.FAMILY_HULL_MONOTONICITY_CLAIM
    ),
    'kernel.family_hull_refinement_monotonicity.v1': (
        ip.FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM
    ),
    'kernel.box_lattice_laws.v1': ip.BOX_LATTICE_LAWS_CLAIM,
    'expression.polynomial_dag_point_evaluation_exact.v1': (
        ip.POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM
    ),
    'solver.core.split_hull_equality.v1': ip.SPLIT_HULL_EQUALITY_CLAIM,
    'solver.core.split_width_additivity.v1': ip.SPLIT_WIDTH_ADDITIVITY_CLAIM,
    'kernel.family_hull_join_of_two.v1': ip.FAMILY_HULL_JOIN_OF_TWO_CLAIM,
    'solver.core.split_tree_hull_equality.v1': ip.SPLIT_TREE_HULL_EQUALITY_CLAIM,
    'kernel.interval_inclusion_order_laws.v1': (
        ip.INTERVAL_INCLUSION_ORDER_LAWS_CLAIM
    ),
    'kernel.interval_lattice_associativity.v1': (
        ip.INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM
    ),
    'kernel.interval_lattice_distributivity.v1': (
        ip.INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM
    ),
    'kernel.interval_lattice_duality.v1': (
        ip.INTERVAL_LATTICE_DUALITY_CLAIM
    ),
    'kernel.interval_subdistributivity_right.v1': (
        ip.INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM
    ),
    'kernel.interval_width_negation_subtraction.v1': (
        ip.INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM
    ),
    'kernel.rational_midpoint_bisection_identity.v1': (
        ip.RATIONAL_MIDPOINT_BISECTION_CLAIM
    ),
    'kernel.interval_width_mono.v1': (
        ip.INTERVAL_WIDTH_MONO_CLAIM
    ),
    'kernel.interval_norm_monotone.v1': (
        ip.INTERVAL_NORM_MONOTONE_CLAIM
    ),
    'kernel.interval_metric_axioms.v1': (
        ip.INTERVAL_METRIC_AXIOMS_CLAIM
    ),
    'kernel.neumann_regularity.v1': (
        ip.NEUMANN_REGULARITY_CLAIM
    ),
    'kernel.neumann_inverse_bound.v1': (
        ip.NEUMANN_INVERSE_BOUND_CLAIM
    ),
    'kernel.m_matrix_normalized_criterion.v1': (
        ip.M_MATRIX_NORMALIZED_CLAIM
    ),
    'kernel.h_matrix_regular.v1': (
        ip.H_MATRIX_REGULAR_CLAIM
    ),
    'kernel.strong_nonsingularity.v1': (
        ip.STRONG_NONSINGULARITY_CLAIM
    ),
    'kernel.tolerance_recognizing_functional.v1': (
        ip.TOLERANCE_RECOGNIZING_FUNCTIONAL_CLAIM
    ),
    'kernel.tolerance_inconsistency_criterion.v1': (
        ip.TOLERANCE_INCONSISTENCY_CLAIM
    ),
    'kernel.tolerance_row_vertex_description.v1': (
        ip.TOLERANCE_ROW_VERTEX_CLAIM
    ),
    'kernel.tolerance_rohn_representation.v1': (
        ip.TOLERANCE_ROHN_CLAIM
    ),
    'kernel.tolerance_correction_core.v1': (
        ip.TOLERANCE_CORRECTION_CLAIM
    ),
    'kernel.tolerance_box_radius.v1': (
        ip.TOLERANCE_BOX_RADIUS_CLAIM
    ),
    'kernel.gray_enumeration.v1': (
        ip.GRAY_ENUMERATION_CLAIM
    ),
    'kernel.branch_and_bound_bounds.v1': (
        ip.BRANCH_AND_BOUND_BOUNDS_CLAIM
    ),
    'kernel.ae_characterization.v1': (
        ip.AE_CHARACTERIZATION_CLAIM
    ),
    'kernel.ae_modulus_characterization.v1': (
        ip.AE_MODULUS_CLAIM
    ),
    'kernel.ae_orthant_convexity.v1': (
        ip.AE_ORTHANT_CLAIM
    ),
    'kernel.controllable_midpoint_member.v1': (
        ip.CONTROLLABLE_MIDPOINT_CLAIM
    ),
    'kernel.ae_kaucher_characteristic.v1': (
        ip.AE_KAUCHER_CLAIM
    ),
    'kernel.neumann_initial_estimate.v1': (
        ip.NEUMANN_INITIAL_ESTIMATE_CLAIM
    ),
    'kernel.lakaev_multiplication.v1': (
        ip.LAKAEV_MULTIPLICATION_CLAIM
    ),
    'kernel.lakeev_noskov_decomposition.v1': (
        ip.LAKEEV_NOSKOV_CLAIM
    ),
    'kernel.controllable_orthant_empty.v1': (
        ip.CONTROLLABLE_ORTHANT_CLAIM
    ),
    'kernel.kaucher_ordered_group.v1': (
        ip.KAUCHER_ORDERED_GROUP_CLAIM
    ),
    'kernel.formal_ae_inner_estimate.v1': (
        ip.FORMAL_AE_INNER_ESTIMATE_CLAIM
    ),
    'formal_ae.inner_maximality.v1': (
        ip.FORMAL_AE_MAXIMALITY_CLAIM
    ),
    'solver.core.oettli_united_residual_sufficient.v1': (
        ip.OETTLI_SUFFICIENT_CORE_CLAIM
    ),
    'solver.core.oettli_orthant_constraints.v1': (
        ip.OETTLI_ORTHANT_CORE_CLAIM
    ),
    'kernel.centered_form_enclosure.v1': (
        ip.CENTERED_FORM_ENCLOSURE_CLAIM
    ),
    'kernel.krawczyk_uniqueness_core.v1': (
        ip.KRAWCZYK_UNIQUENESS_CORE_CLAIM
    ),
    'kernel.rohn_extremal_core.v1': (
        ip.ROHN_EXTREMAL_CORE_CLAIM
    ),
    'kernel.absolute_regularity.v1': (
        ip.ABSOLUTE_REGULARITY_CLAIM
    ),
    'kernel.beck_characterization.v1': (
        ip.BECK_CHARACTERIZATION_CLAIM
    ),
    'kernel.tolerance_formal_inner.v1': (
        ip.TOLERANCE_FORMAL_INNER_CLAIM
    ),
    'kernel.nonnegative_solution_box.v1': (
        ip.NONNEGATIVE_SOLUTION_BOX_CLAIM
    ),
    'kernel.narrow_formal_solution.v1': (
        ip.NARROW_FORMAL_SOLUTION_CLAIM
    ),
    'kernel.krawczyk_metric_contraction.v1': (
        ip.KRAWCZYK_METRIC_CONTRACTION_CLAIM
    ),
    'expression.polynomial_dag_lipschitz.v1': (
        ip.POLYNOMIAL_DAG_LIPSCHITZ_CLAIM
    ),
    'kernel.complex_interval_main_theorem.v1': (
        ip.COMPLEX_INTERVAL_MAIN_CLAIM
    ),
    'kernel.parameter_correction.v1': (
        ip.PARAMETER_CORRECTION_CLAIM
    ),
    'kernel.mayer_warnke_core.v1': (
        ip.MAYER_WARNKE_CORE_CLAIM
    ),
    'kernel.hbr_parameters_core.v1': (
        ip.HBR_PARAMETERS_CORE_CLAIM
    ),
    'kernel.aleveld_schur_core.v1': (
        ip.ALEFELD_SCHUR_CLAIM
    ),
    'kernel.m_matrix_solution_sign.v1': (
        ip.M_MATRIX_SOLUTION_SIGN_CLAIM
    ),
    'kernel.stationary_splitting_contraction.v1': (
        ip.STATIONARY_SPLITTING_CLAIM
    ),
    'kernel.h_matrix_radius_core.v1': (
        ip.H_MATRIX_RADIUS_CLAIM
    ),
    'kernel.strong_h_matrix.v1': (
        ip.STRONG_H_MATRIX_CLAIM
    ),
    'kernel.beck_nonsingularity.v1': (
        ip.BECK_NONSINGULARITY_CLAIM
    ),
    'kernel.newton_zero_uniqueness.v1': (
        ip.NEWTON_ZERO_UNIQUENESS_CLAIM
    ),
    'kernel.hansen_sengupta_core.v1': (
        ip.HANSEN_SENGUPTA_CORE_CLAIM
    ),
    'kernel.baumann_vertex_sign.v1': (
        ip.BAUMANN_VERTEX_SIGN_CLAIM
    ),
    'kernel.zyuzin_formal_contraction.v1': (
        ip.ZYUZIN_FORMAL_CONTRACTION_CLAIM
    ),
    'kernel.centered_inner_core.v1': (
        ip.CENTERED_INNER_CLAIM
    ),
    'kernel.subdiff_cone_core.v1': (
        ip.SUBDIFF_CONE_CLAIM
    ),
    'kernel.gauss_seidel_limit_core.v1': (
        ip.GAUSS_SEIDEL_LIMIT_CLAIM
    ),
    'kernel.globopt_width_core.v1': (
        ip.GLOBOPT_WIDTH_CLAIM
    ),
    'kernel.globopt_value_convergence.v1': (
        ip.GLOBOPT_CONVERGENCE_CLAIM
    ),
    'kernel.formal_united_core.v1': (
        ip.FORMAL_UNITED_CLAIM
    ),
    'kernel.formal_newton_inclusion_core.v1': (
        ip.FORMAL_NEWTON_INCLUSION_CLAIM
    ),
    'kernel.formal_newton_fixed_point.v1': (
        ip.FORMAL_NEWTON_FIXED_POINT_CLAIM
    ),
    'kernel.krawczyk_existence_core.v1': (
        ip.KRAWCZYK_EXISTENCE_CORE_CLAIM
    ),
    'kernel.subdivision_solution_core.v1': (
        ip.SUBDIVISION_SOLUTION_CORE_CLAIM
    ),
    'kernel.nonnegative_hull_core.v1': (
        ip.NONNEGATIVE_HULL_CORE_CLAIM
    ),
    'kernel.interval_metric_properties.v1': (
        ip.INTERVAL_METRIC_PROPERTIES_CLAIM
    ),
    'kernel.krawczyk_strong_regularity.v1': (
        ip.KRAWCZYK_STRONG_REGULARITY_CLAIM
    ),
    'kernel.ae_orthant_vertex_equations.v1': (
        ip.AE_ORTHANT_VERTEX_CLAIM
    ),
    'kernel.rational_division_dag_inclusion.v1': (
        ip.RATIONAL_DIVISION_DAG_CLAIM
    ),
    'kernel.baumann_necessity.v1': (
        ip.BAUMANN_NECESSITY_CLAIM
    ),
    'kernel.hull_nonpositive_core.v1': (
        ip.HULL_NONPOSITIVE_CORE_CLAIM
    ),
    'kernel.formal_tolerance_nonlinear.v1': (
        ip.FORMAL_TOLERANCE_NONLINEAR_CLAIM
    ),
    'kernel.parameter_correction_general.v1': (
        ip.PARAMETER_CORRECTION_GENERAL_CLAIM
    ),
    'kernel.polyhedral_vertex_core.v1': (
        ip.POLYHEDRAL_VERTEX_CORE_CLAIM
    ),
    'kernel.kaucher_subdistributivity.v1': (
        ip.KAUCHER_SUBDISTRIBUTIVITY_CLAIM
    ),
    'kernel.baumann_center_core.v1': (
        ip.BAUMANN_CENTER_CORE_CLAIM
    ),
    'kernel.kaucher_strict_monotonicity.v1': (
        ip.KAUCHER_STRICT_MONOTONICITY_CLAIM
    ),
    'kernel.add_proper.v1': (
        ip.ADD_PROPER_CLAIM
    ),
    'kernel.family_hull_contains_member.v1': (
        ip.FAMILY_HULL_CONTAINS_MEMBER_CLAIM
    ),
    'kernel.split_boxes_subset_parent.v1': (
        ip.SPLIT_BOXES_SUBSET_PARENT_CLAIM
    ),
    'kernel.included_transitive.v1': (
        ip.INCLUDED_TRANSITIVE_CLAIM
    ),
    'kernel.rational_division_zero_free.v1': (
        ip.RATIONAL_DIVISION_ZERO_FREE_CLAIM
    ),
    'kernel.improper_crossing_zero_divisor.v1': (
        ip.IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM
    ),
    'kernel.zero_free_product_nonzero.v1': (
        ip.ZERO_FREE_PRODUCT_NONZERO_CLAIM
    ),
    'kernel.improper_touching_zero_zero_divisor.v1': (
        ip.IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM
    ),
    'kernel.nonnegative_proper_natural_power.v1': (
        ip.NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM
    ),
    'kernel.decorated_mul_boundary_policy.v1': (
        ip.DECORATED_MUL_BOUNDARY_POLICY_CLAIM
    ),
    'kernel.improper_crossing_touching_zero_divisor.v1': (
        ip.IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM
    ),
    'kernel.decorated_add_boundary_policy.v1': (
        ip.DECORATED_ADD_BOUNDARY_POLICY_CLAIM
    ),
    'kernel.positive_proper_negative_power.v1': (
        ip.POSITIVE_PROPER_NEGATIVE_POWER_CLAIM
    ),
    'kernel.negative_proper_natural_power.v1': (
        ip.NEGATIVE_PROPER_NATURAL_POWER_CLAIM
    ),
    'kernel.zero_free_improper_division.v1': (
        ip.ZERO_FREE_IMPROPER_DIVISION_CLAIM
    ),
    'kernel.negative_proper_negative_power.v1': (
        ip.NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM
    ),
    'kernel.proper_zero_divisor_boundary.v1': (
        ip.PROPER_ZERO_DIVISOR_BOUNDARY_CLAIM
    ),
    'kernel.proper_zero_inverse_boundary.v1': (
        ip.PROPER_ZERO_INVERSE_BOUNDARY_CLAIM
    ),
    'kernel.true_zero_interval_division.v1': (
        ip.TRUE_ZERO_INTERVAL_DIVISION_CLAIM
    ),
    'kernel.kaucher_zero_divisor_iff.v1': (
        ip.KAUCHER_ZERO_DIVISOR_IFF_CLAIM
    ),
    'kernel.binary64_positive_normal_decode.v1': (
        ip.BINARY64_POSITIVE_NORMAL_DECODE_CLAIM
    ),
    'kernel.binary64_normal_outward_rounding.v1': (
        ip.BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM
    ),
    'kernel.binary64_positive_normal_addition.v1': (
        ip.BINARY64_POSITIVE_NORMAL_ADDITION_CLAIM
    ),
    'kernel.binary64_negative_normal_addition.v1': (
        ip.BINARY64_NEGATIVE_NORMAL_ADDITION_CLAIM
    ),
    'kernel.binary64_positive_same_binade_addition.v1': (
        ip.BINARY64_POSITIVE_SAME_BINADE_ADDITION_CLAIM
    ),
    'kernel.binary64_negative_normal_subtraction.v1': (
        ip.BINARY64_NEGATIVE_NORMAL_SUBTRACTION_CLAIM
    ),
    'kernel.binary64_negative_normal_subtraction_positive.v1': (
        ip.BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM
    ),
    'kernel.binary64_positive_same_binade_subtraction_positive.v1': (
        ip.BINARY64_POSITIVE_SAME_BINADE_SUBTRACTION_POSITIVE_CLAIM
    ),
    'kernel.binary64_positive_normal_subtraction_negative.v1': (
        ip.BINARY64_POSITIVE_NORMAL_SUBTRACTION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_negative_normal_multiplication.v1': (
        ip.BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM
    ),
    'kernel.binary64_positive_same_binade_multiplication.v1': (
        ip.BINARY64_POSITIVE_SAME_BINADE_MULTIPLICATION_CLAIM
    ),
    'kernel.binary64_negative_normal_division.v1': (
        ip.BINARY64_NEGATIVE_NORMAL_DIVISION_CLAIM
    ),
    'kernel.binary64_positive_same_binade_division.v1': (
        ip.BINARY64_POSITIVE_SAME_BINADE_DIVISION_CLAIM
    ),
    'kernel.binary64_negative_normal_zero_difference.v1': (
        ip.BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_CLAIM
    ),
    'kernel.binary64_positive_normal_zero_difference.v1': (
        ip.BINARY64_POSITIVE_NORMAL_ZERO_DIFFERENCE_CLAIM
    ),
    'kernel.binary64_mixed_sign_zero_sum.v1': (
        ip.BINARY64_MIXED_SIGN_ZERO_SUM_CLAIM
    ),
    'kernel.binary64_mixed_sign_addition_positive.v1': (
        ip.BINARY64_MIXED_SIGN_ADDITION_POSITIVE_CLAIM
    ),
    'kernel.binary64_mixed_sign_addition_nonpositive.v1': (
        ip.BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM
    ),
    'kernel.binary64_mixed_sign_addition_reversed_positive.v1': (
        ip.BINARY64_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM
    ),
    'kernel.binary64_mixed_sign_addition_reversed_nonpositive.v1': (
        ip.BINARY64_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM
    ),
    'kernel.binary64_mixed_sign_multiplication_negative.v1': (
        ip.BINARY64_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_mixed_sign_multiplication_reversed_negative.v1': (
        ip.BINARY64_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM
    ),
    'kernel.binary64_mixed_sign_division_negative.v1': (
        ip.BINARY64_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_mixed_sign_division_reversed_negative.v1': (
        ip.BINARY64_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM
    ),
    'kernel.binary64_mixed_sign_subtraction_positive.v1': (
        ip.BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_addition.v1': (
        ip.BINARY64_CROSS_BINADE_ADDITION_CLAIM
    ),
    'kernel.binary64_cross_binade_negative_addition.v1': (
        ip.BINARY64_CROSS_BINADE_NEGATIVE_ADDITION_CLAIM
    ),
    'kernel.binary64_automatic_binade_negative_addition.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_ADDITION_CLAIM
    ),
    'kernel.binary64_cross_binade_subtraction_positive.v1': (
        ip.BINARY64_CROSS_BINADE_SUBTRACTION_POSITIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_negative_subtraction.v1': (
        ip.BINARY64_CROSS_BINADE_NEGATIVE_SUBTRACTION_CLAIM
    ),
    'kernel.binary64_automatic_binade_negative_subtraction.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_CLAIM
    ),
    'kernel.binary64_cross_binade_negative_normal_subtraction.v1': (
        ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM
    ),
    'kernel.binary64_automatic_binade_negative_normal_subtraction.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_addition_positive.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_POSITIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_addition.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_subtraction_negative.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_subtraction_negative.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_multiplication_negative.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_multiplication_negative.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_division_negative.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_division_negative.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_multiplication_reversed_negative.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_multiplication_reversed_negative.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_division_reversed_negative.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_division_reversed_negative.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_subtraction_reversed_positive.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_negative_subtraction_positive.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_POSITIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_negative_normal_subtraction_positive.v1': (
        ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_subtraction_reversed_positive.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_addition_reversed_positive.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_addition_reversed_positive.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_addition_nonpositive.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_addition_nonpositive.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_mixed_sign_addition_reversed_nonpositive.v1': (
        ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM
    ),
    'kernel.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM
    ),
    'kernel.binary64_cross_binade_multiplication.v1': (
        ip.BINARY64_CROSS_BINADE_MULTIPLICATION_CLAIM
    ),
    'kernel.binary64_cross_binade_negative_normal_multiplication.v1': (
        ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM
    ),
    'kernel.binary64_automatic_binade_negative_normal_multiplication.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM
    ),
    'kernel.binary64_cross_binade_division.v1': (
        ip.BINARY64_CROSS_BINADE_DIVISION_CLAIM
    ),
    'kernel.binary64_cross_binade_negative_normal_division.v1': (
        ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM
    ),
    'kernel.binary64_automatic_binade_negative_normal_division.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM
    ),
    'kernel.binary64_automatic_binade_selection.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_SELECTION_CLAIM
    ),
    'kernel.binary64_automatic_binade_selection_subtraction.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_CLAIM
    ),
    'kernel.binary64_automatic_binade_selection_multiplication.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_SELECTION_MULTIPLICATION_CLAIM
    ),
    'kernel.binary64_automatic_binade_selection_division.v1': (
        ip.BINARY64_AUTOMATIC_BINADE_SELECTION_DIVISION_CLAIM
    ),
    'kernel.binary64_mixed_sign_subtraction_negative.v1': (
        ip.BINARY64_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM
    ),
    'kernel.binary64_positive_normal_subtraction.v1': (
        ip.BINARY64_POSITIVE_NORMAL_SUBTRACTION_CLAIM
    ),
    'kernel.binary64_positive_normal_multiplication.v1': (
        ip.BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM
    ),
    'kernel.binary64_positive_normal_division.v1': (
        ip.BINARY64_POSITIVE_NORMAL_DIVISION_CLAIM
    ),
    'kernel.binary64_zero_subnormal.v1': (
        ip.BINARY64_ZERO_SUBNORMAL_CLAIM
    ),
    'kernel.binary64_out_of_range_boundary.v1': (
        ip.BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM
    ),
    'kernel.binary64_infinity_nan_exclusion.v1': (
        ip.BINARY64_INFINITY_NAN_EXCLUSION_CLAIM
    ),
    'kernel.binary64_checker_fenv_independence.v1': (
        ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM
    ),
    'kernel.sqrt_rational_witness_enclosure.v1': (
        ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM
    ),
    'kernel.sqrt_outward_rounding.v1': (
        ip.SQRT_OUTWARD_ROUNDING_CLAIM
    ),
    'kernel.exp_rational_witness_enclosure.v1': (
        ip.EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM
    ),
    'kernel.exp_outward_rounding.v1': (
        ip.EXP_OUTWARD_ROUNDING_CLAIM
    ),
    'kernel.log_artanh_tail_rational_witness_enclosure.v1': (
        ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM
    ),
    'kernel.log_outward_rounding.v1': (
        ip.LOG_OUTWARD_ROUNDING_CLAIM
    ),
    'kernel.cos_rational_witness_enclosure.v1': (
        ip.COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM
    ),
    'kernel.cos_outward_rounding.v1': (
        ip.COS_OUTWARD_ROUNDING_CLAIM
    ),
    'kernel.sin_rational_witness_enclosure.v1': (
        ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM
    ),
    'kernel.sin_outward_rounding.v1': (
        ip.SIN_OUTWARD_ROUNDING_CLAIM
    ),
    'kernel.sin_cos_period_reduction.v1': (
        ip.SIN_COS_PERIOD_REDUCTION_CLAIM
    ),
    'kernel.sin_cos_symmetry_reduction.v1': (
        ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM
    ),
    'kernel.sin_cos_primary_enclosure.v1': (
        ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM
    ),
    'kernel.sin_cos_full_outward_enclosure.v1': (
        ip.SIN_COS_FULL_OUTWARD_ENCLOSURE_CLAIM
    ),
    'kernel.sin_cos_monotone_ring.v1': (
        ip.SIN_COS_MONOTONE_RING_CLAIM
    ),
    'kernel.sin_cos_monotone_ring_q.v1': (
        ip.SIN_COS_MONOTONE_RING_Q_CLAIM
    ),
    'kernel.sin_cos_tight_full_outward_enclosure.v1': (
        ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM
    ),
    'kernel.sin_cos_tight_full_outward_enclosure_q.v1': (
        ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM
    ),
    'kernel.exp_full_outward_enclosure.v1': (
        ip.EXP_FULL_OUTWARD_ENCLOSURE_CLAIM
    ),
    'kernel.exp_tight_full_outward_enclosure.v1': (
        ip.EXP_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM
    ),
    'kernel.log_full_outward_enclosure.v1': (
        ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM
    ),
    'kernel.log_tight_full_outward_enclosure.v1': (
        ip.LOG_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM
    ),
    'kernel.sqrt_full_outward_enclosure.v1': (
        ip.SQRT_FULL_OUTWARD_ENCLOSURE_CLAIM
    ),
    'kernel.sqrt_tight_outward_enclosure.v1': (
        ip.SQRT_TIGHT_OUTWARD_ENCLOSURE_CLAIM
    ),
    'kernel.sqrt_tight_full_outward_enclosure.v1': (
        ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM
    ),
    'kernel.stage5_extracted_endpoint_order.v1': (
        ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM
    ),
    'kernel.stage5_exported_endpoint_order.v1': (
        ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM
    ),
    'kernel.stage5_pinned_native_conformance.v1': (
        ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM
    ),
    'kernel.stage5_bridge_role.v1': ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
    'kernel.stage5_wire_serialization.v1': (
        ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM
    ),
    'kernel.rational_witness_role.v1': (
        ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM
    ),
}
EXPECTED_PROOF_FILES = {
    'kernel/Basic.lean',
    'kernel/KernelMathlib.lean',
    'kernel/KRMultiplication.lean',
    'kernel/InclusionMonotonicity.lean',
    'kernel/IdentityLaws.lean',
    'kernel/DualityLaws.lean',
    'kernel/ZeroDivisorLaws.lean',
    'kernel/ArithmeticLaws.lean',
    'kernel/RemainingIdentityLaws.lean',
    'kernel/LatticeLaws.lean',
    'kernel/OutwardRounding.lean',
    'kernel/OutwardArithmetic.lean',
    'kernel/RoundingContext.lean',
    'kernel/SqrtOutward.lean',
    'kernel/SqrtRationalWitness.lean',
    'kernel/ExpRationalWitness.lean',
    'kernel/LogArtanhTailWitness.lean',
    'kernel/CosRationalWitness.lean',
    'kernel/SinRationalWitness.lean',
    'kernel/ElementaryTransfer.lean',
    'kernel/Stage5Mirror.lean',
    'kernel/Stage5Reference.lean',
    'kernel/Stage5EndpointOrder.lean',
    'kernel/Stage5ExportedOrder.lean',
    'kernel/Stage5BridgeRole.lean',
    'kernel/Stage5WireSerialization.lean',
    'kernel/RationalWitnessRole.lean',
    'kernel/SolverContractCore.lean',
    'kernel/OettliCore.lean',
    'kernel/OrthantEliminationCore.lean',
    'kernel/EliminationTraceCore.lean',
    'kernel/SubdivisionHullCore.lean',
    'kernel/FormalAECore.lean',
    'kernel/BridgeCaseCore.lean',
    'kernel/RationalExpressionCore.lean',
    'kernel/IntervalSubdistributivity.lean',
    'kernel/PolynomialDagWidthMonotonicity.lean',
    'kernel/SplitRefinementEnclosure.lean',
    'kernel/MultiBoxHullEnclosure.lean',
    'kernel/IntervalWidthAdditivity.lean',
    'kernel/FamilyHullMonotonicity.lean',
    'kernel/BoxLatticeLaws.lean',
    'kernel/PolynomialDagPointEvaluation.lean',
    'kernel/SplitHullEquality.lean',
    'kernel/SplitWidthAdditivity.lean',
    'kernel/FamilyHullJoinOfTwo.lean',
    'kernel/SplitTreeHullEquality.lean',
    'kernel/InclusionOrderLaws.lean',
    'kernel/LatticeAssociativity.lean',
    'kernel/LatticeDistributivity.lean',
    'kernel/LatticeDuality.lean',
    'kernel/IntervalSubdistributivityRight.lean',
    'kernel/IntervalWidthNegationSubtraction.lean',
    'kernel/RationalMidpointBisection.lean',
    'kernel/RationalDivisionZeroFree.lean',
    'kernel/ImproperZeroDivisors.lean',
    'kernel/ZeroFreeProductNonzero.lean',
    'kernel/ImproperTouchingZeroDivisors.lean',
    'kernel/NonnegativeProperNaturalPower.lean',
    'kernel/DecoratedMulBoundary.lean',
    'kernel/ImproperCrossingTouchingDivisors.lean',
    'kernel/DecoratedAddBoundary.lean',
    'kernel/PositiveProperNegativePower.lean',
    'kernel/NegativeProperNaturalPower.lean',
    'kernel/ZeroFreeImproperDivision.lean',
    'kernel/NegativeProperNegativePower.lean',
    'kernel/ProperZeroDivisorBoundary.lean',
    'kernel/ProperZeroInverseBoundary.lean',
    'kernel/TrueZeroIntervalDivision.lean',
    'kernel/KaucherZeroDivisorIff.lean',
    'kernel/Binary64PositiveNormal.lean',
    'kernel/Binary64OutwardRounding.lean',
    'kernel/Binary64PositiveNormalAddition.lean',
    'kernel/Binary64PositiveNormalSubtraction.lean',
    'kernel/Binary64PositiveNormalMultiplication.lean',
    'kernel/Binary64PositiveNormalDivision.lean',
    'kernel/Binary64ZeroSubnormal.lean',
    'kernel/Binary64OutOfRangeBoundary.lean',
    'kernel/Binary64InfinityNanExclusion.lean',
    'kernel/Binary64CheckerFenvIndependence.lean',
}


def load_generator():
    """Load the manifest generator from its repository location."""
    specification = importlib.util.spec_from_file_location(
        'intvalpy_theorem_manifest_generator', GENERATOR_PATH
    )
    if specification is None or specification.loader is None:
        raise RuntimeError('cannot load the theorem manifest generator')
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def copy_proofs_into(destination):
    """Copy tracked proof inputs into a temporary root without build cache."""
    for name in PINNED_FILES:
        shutil.copy2(PROOFS_DIR / name, destination / name)
    shutil.copytree(PROOFS_DIR / 'kernel', destination / 'kernel')


def valid_theorem():
    """Return a structurally valid theorem declaration for negative tests."""
    return {
        'theorem_id': 'kernel.fake_theorem.v1',
        'bound_claim': 'kernel.operation_endpoint.v1',
        'formal_statement': 'finite interval multiplication endpoints agree',
        'proof_file': 'kernel/KRMultiplication.lean',
        'trusted_axioms': ['propext', 'quot.sound', 'Classical.choice'],
        'external_hypotheses': [],
        'excluded_claims': ['verified_compiled_kernel'],
    }


class TheoremManifestTests(unittest.TestCase):
    """Keep the formal theorem manifest honest and machine-checkable."""

    @classmethod
    def setUpClass(cls):
        cls.generator = load_generator()
        cls.manifest_text = MANIFEST_PATH.read_text(encoding='utf-8')
        cls.manifest = json.loads(cls.manifest_text)
        cls.registry = json.loads(REGISTRY_PATH.read_text(encoding='utf-8'))

    def _temporary_root(self):
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name)
        copy_proofs_into(root)
        return temporary, root

    def _write_registry(self, root, registry):
        (root / 'theorem_registry.json').write_text(
            json.dumps(registry, indent=2, sort_keys=True) + '\n',
            encoding='utf-8',
        )

    def test_generator_and_pinned_inputs_are_present(self):
        self.assertTrue(GENERATOR_PATH.is_file())
        for name in PINNED_FILES:
            self.assertTrue((PROOFS_DIR / name).is_file(), name)

    def test_lean_toolchain_is_pinned(self):
        pinned = (PROOFS_DIR / 'lean-toolchain').read_text(encoding='utf-8').strip()
        self.assertEqual(pinned, 'leanprover/lean4:v4.36.0')

    def test_formal_theorems_are_scoped_only(self):
        self.assertEqual(self.registry['stage'], 'stage6')
        declared_ids = {
            theorem['theorem_id'] for theorem in self.registry['theorems']
        }
        self.assertEqual(declared_ids, set(EXPECTED_CLAIMS))
        self.assertEqual(self.manifest['stage'], 'stage6')
        self.assertEqual(self.manifest['status'], 'scoped_only')
        self.assertEqual(
            {theorem['theorem_id'] for theorem in self.manifest['theorems']},
            set(EXPECTED_CLAIMS),
        )

    def test_theorem_ids_coincide_with_bound_claims(self):
        for theorem in self.registry['theorems']:
            with self.subTest(theorem_id=theorem['theorem_id']):
                self.assertEqual(
                    theorem['bound_claim'],
                    EXPECTED_CLAIMS[theorem['theorem_id']],
                )

    def test_stage_two_claim_bindings_are_explicit(self):
        by_id = {
            theorem['theorem_id']: theorem for theorem in self.registry['theorems']
        }
        self.assertEqual(
            by_id['kernel.dual_mul.v1']['bound_claim'],
            by_id['kernel.kaucher_identity_law.v1']['bound_claim'],
        )
        self.assertIn(
            'improper_zero_divisors',
            by_id['kernel.kaucher_zero_divisor.v1']['excluded_claims'],
        )
        self.assertEqual(
            by_id['kernel.kaucher_lattice_laws.v1']['bound_claim'],
            ip.KERNEL_LATTICE_LAW_CLAIM,
        )

    def test_stage_three_non_claims_are_explicit(self):
        by_id = {
            theorem['theorem_id']: theorem for theorem in self.registry['theorems']
        }
        self.assertEqual(
            by_id['kernel.directed_rounding_bounds.v1']['bound_claim'],
            ip.KERNEL_OUTWARD_ARITHMETIC_CLAIM,
        )
        self.assertEqual(
            by_id['kernel.outward_operation_endpoints.v1']['bound_claim'],
            ip.KERNEL_OUTWARD_ARITHMETIC_CLAIM,
        )
        self.assertEqual(
            by_id['kernel.rounding_context_restoration.v1']['bound_claim'],
            ip.KERNEL_ROUNDING_CONTEXT_CLAIM,
        )
        self.assertIn(
            'out_of_range_overflow_enclosure',
            by_id['kernel.outward_operation_endpoints.v1']['excluded_claims'],
        )
        self.assertIn(
            'compiled_fenv_conformance',
            by_id['kernel.rounding_context_restoration.v1']['excluded_claims'],
        )

    def test_stage_four_non_claims_are_explicit(self):
        by_id = {
            theorem['theorem_id']: theorem for theorem in self.registry['theorems']
        }
        for theorem_id in (
            'kernel.sqrt_outward_enclosure.v1',
            'kernel.elementary_bound_transfer.v1',
        ):
            with self.subTest(theorem_id=theorem_id):
                theorem = by_id[theorem_id]
                self.assertEqual(
                    theorem['bound_claim'], ip.KERNEL_OUTWARD_FUNCTION_CLAIM
                )
                self.assertEqual(theorem['external_hypotheses'], [])
                self.assertEqual(
                    theorem['trusted_axioms'],
                    ['Classical.choice', 'propext', 'quot.sound'],
                )
                for excluded in (
                    'machine_checked_series_remainders',
                    'verified_libm_conformance',
                    'global_argument_reduction',
                    'verified_compiled_kernel',
                ):
                    self.assertIn(excluded, theorem['excluded_claims'])

    def test_stage_five_non_claims_are_explicit(self):
        by_id = {
            theorem['theorem_id']: theorem for theorem in self.registry['theorems']
        }
        theorem = by_id['kernel.stage5_reference_rounding.v1']
        self.assertEqual(
            theorem['bound_claim'], ip.KERNEL_STAGE5_REFERENCE_CLAIM
        )
        self.assertEqual(theorem['external_hypotheses'], [])
        self.assertEqual(
            theorem['trusted_axioms'],
            ['Classical.choice', 'propext', 'quot.sound'],
        )
        for excluded in (
            'verified_compiled_kernel',
            'IEEE_754_rounding',
            'Cython_extension_conformance',
            'full_binary64_conformance',
            'compiled_fenv_conformance',
            'out_of_range_overflow_enclosure',
            'stage5_extracted_kernel_implementation',
            'extracted_c_binary_conformance',
        ):
            self.assertIn(excluded, theorem['excluded_claims'])
        order_theorem = by_id['kernel.stage5_extracted_endpoint_order.v1']
        self.assertEqual(
            order_theorem['bound_claim'],
            ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM,
        )
        self.assertEqual(order_theorem['external_hypotheses'], [])
        self.assertEqual(
            order_theorem['trusted_axioms'],
            ['Classical.choice', 'propext', 'quot.sound'],
        )
        self.assertEqual(
            tuple(order_theorem['excluded_claims']),
            tuple(
                ip.stage5_extracted_endpoint_order_spec_facts()[
                    'excluded_claims'
                ]
            ),
        )
        self.assertEqual(
            tuple(order_theorem['excluded_claims']),
            tuple(theorem['excluded_claims']),
        )
        exported_theorem = by_id['kernel.stage5_exported_endpoint_order.v1']
        self.assertEqual(
            exported_theorem['bound_claim'],
            ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
        )
        self.assertEqual(exported_theorem['external_hypotheses'], [])
        self.assertEqual(
            exported_theorem['trusted_axioms'],
            ['Classical.choice', 'propext', 'quot.sound'],
        )
        self.assertEqual(
            exported_theorem['proof_file'],
            'kernel/Stage5ExportedOrder.lean',
        )
        self.assertEqual(
            tuple(exported_theorem['excluded_claims']),
            tuple(
                ip.stage5_exported_endpoint_order_spec_facts()[
                    'excluded_claims'
                ]
            ),
        )
        self.assertEqual(
            tuple(exported_theorem['excluded_claims']),
            tuple(theorem['excluded_claims']),
        )
        bridge_theorem = by_id['kernel.stage5_bridge_role.v1']
        self.assertEqual(
            bridge_theorem['bound_claim'],
            ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM,
        )
        self.assertEqual(bridge_theorem['external_hypotheses'], [])
        self.assertEqual(bridge_theorem['trusted_axioms'], ['propext'])
        self.assertEqual(
            bridge_theorem['proof_file'], 'kernel/Stage5BridgeRole.lean'
        )
        self.assertEqual(
            tuple(bridge_theorem['excluded_claims']),
            tuple(ip.stage5_bridge_role_spec_facts()['excluded_claims']),
        )
        wire_theorem = by_id['kernel.stage5_wire_serialization.v1']
        self.assertEqual(
            wire_theorem['bound_claim'],
            ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM,
        )
        self.assertEqual(wire_theorem['external_hypotheses'], [])
        self.assertEqual(
            wire_theorem['trusted_axioms'], ['propext', 'quot.sound']
        )
        self.assertEqual(
            wire_theorem['proof_file'], 'kernel/Stage5WireSerialization.lean'
        )
        self.assertEqual(
            tuple(wire_theorem['excluded_claims']),
            tuple(
                ip.stage5_wire_serialization_spec_facts()['excluded_claims']
            ),
        )
        rational_theorem = by_id['kernel.rational_witness_role.v1']
        self.assertEqual(
            rational_theorem['bound_claim'],
            ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM,
        )
        self.assertEqual(rational_theorem['external_hypotheses'], [])
        self.assertEqual(rational_theorem['trusted_axioms'], ['propext'])
        self.assertEqual(
            rational_theorem['proof_file'], 'kernel/RationalWitnessRole.lean'
        )
        self.assertEqual(
            tuple(rational_theorem['excluded_claims']),
            tuple(ip.rational_witness_role_spec_facts()['excluded_claims']),
        )
        boundary = ip.trusted_base_boundary_facts()
        self.assertNotIn(
            'cython_conformance_is_a_regression_bridge_not_a_kernel_proof',
            boundary['external_hypotheses'],
        )
        for excluded in (
            'stage5_extracted_kernel_implementation',
            'extracted_c_binary_conformance',
        ):
            self.assertIn(excluded, boundary['excluded_claims'])

    def test_stage_six_core_non_claims_are_explicit(self):
        by_id = {
            theorem['theorem_id']: theorem for theorem in self.registry['theorems']
        }
        expected = {
            'solver.core.preconditioning_weighted.v1': (
                ip.PRECONDITIONING_CORE_CLAIM,
                'preconditioning_weighted_core',
                'kernel/SolverContractCore.lean',
                (
                    'collatz_wielandt_spectral_theorem',
                    'preconditioner_applicability',
                    'solution_set_preservation',
                ),
            ),
            'solver.core.preconditioning_weighted_iterate.v1': (
                ip.PRECONDITIONING_ITERATE_CORE_CLAIM,
                'preconditioning_weighted_iterate',
                'kernel/SolverContractCore.lean',
                (
                    'collatz_wielandt_spectral_theorem',
                    'gelfand_spectral_radius_formula',
                    'preconditioner_applicability',
                    'solution_set_preservation',
                ),
            ),
            'solver.core.krawczyk_iteration.v1': (
                ip.KRAWCZYK_ITERATION_CORE_CLAIM,
                'krawczyk_iteration_core',
                'kernel/SolverContractCore.lean',
                (
                    'fixed_point_existence',
                    'global_uniqueness_outside_the_box',
                    'true_jacobian_enclosure',
                ),
            ),
            'solver.core.krawczyk_iteration_nsteps.v1': (
                ip.KRAWCZYK_NSTEP_CORE_CLAIM,
                'krawczyk_iteration_nsteps',
                'kernel/SolverContractCore.lean',
                (
                    'fixed_point_existence',
                    'global_uniqueness_outside_the_box',
                    'true_jacobian_enclosure',
                    'iteration_convergence_rate',
                ),
            ),
            'solver.core.affine_iteration_nsteps.v1': (
                ip.AFFINE_NSTEP_CORE_CLAIM,
                'affine_iteration_nsteps',
                'kernel/SolverContractCore.lean',
                (
                    'fixed_point_existence',
                    'global_uniqueness_outside_the_box',
                    'true_jacobian_enclosure',
                    'iteration_convergence_rate',
                    'krawczyk_operator_instantiation',
                ),
            ),
            'solver.core.oettli_united_residual.v1': (
                ip.OETTLI_CORE_CLAIM,
                'oettli_united_residual_necessary',
                'kernel/OettliCore.lean',
                (
                    'full_oettli_equivalence',
                    'perturbed_system_witness_constructed',
                    'lp_solver_verification',
                    'nonzero_tolerance_membership',
                ),
            ),
            'solver.core.oettli_united_residual_batch.v1': (
                ip.OETTLI_BATCH_CORE_CLAIM,
                'oettli_united_residual_batch',
                'kernel/OettliCore.lean',
                (
                    'full_oettli_equivalence',
                    'perturbed_system_witness_constructed',
                    'lp_solver_verification',
                    'nonzero_tolerance_membership',
                    'candidate_enumeration_completeness',
                ),
            ),
            'solver.core.orthant_elimination_contradiction.v1': (
                ip.ORTHANT_ELIMINATION_CORE_CLAIM,
                'fourier_motzkin_one_step_contradiction_excludes_point',
                'kernel/OrthantEliminationCore.lean',
                (
                    'complete_orthant_enumeration',
                    'multi_step_elimination_trace_verification',
                    'full_subdivision_hull_guarantee',
                    'jansson_graph_guarantee',
                ),
            ),
            'solver.core.fourier_motzkin_step_sound.v1': (
                ip.FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
                'fourier_motzkin_elimination_step_sound',
                'kernel/OrthantEliminationCore.lean',
                (
                    'multi_step_elimination_trace_soundness',
                    'complete_orthant_enumeration',
                    'full_subdivision_hull_guarantee',
                    'jansson_graph_guarantee',
                ),
            ),
            'solver.core.elimination_trace_contradiction.v1': (
                ip.ELIMINATION_TRACE_CORE_CLAIM,
                'elimination_trace_contradiction_excludes_point',
                'kernel/EliminationTraceCore.lean',
                (
                    'complete_orthant_enumeration',
                    'full_subdivision_hull_guarantee',
                    'jansson_graph_guarantee',
                    'lp_solver_verification',
                ),
            ),
            'solver.core.subdivision_hull_inclusion.v1': (
                ip.SUBDIVISION_HULL_CORE_CLAIM,
                'subdivision_hull_inclusion_core',
                'kernel/SubdivisionHullCore.lean',
                (
                    'full_subdivision_hull_guarantee',
                    'solution_set_soundness_of_cells',
                    'pss_pps_width_optimality',
                    'convergence_rate',
                    'jansson_graph_guarantee',
                ),
            ),
            'solver.core.formal_ae_residual_columns.v1': (
                ip.FORMAL_AE_CORE_CLAIM,
                'formal_ae_inner_maximality_core',
                'kernel/FormalAECore.lean',
                (
                    'ae_solution_set_inclusion',
                    'maximal_inner_estimate_of_solution_set',
                    'shary_theorem_11_2_2',
                    'shary_theorem_11_4_2',
                    'coefficient_and_rhs_quantifier_semantics',
                    'nonzero_residual_tolerance',
                ),
            ),
            'kernel.bridge_case_rational_enclosure.v1': (
                ip.BRIDGE_CASE_CORE_CLAIM,
                'bridge_case_rational_enclosure_core',
                'kernel/BridgeCaseCore.lean',
                (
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
            ),
        }
        for theorem_id, (claim, theorem_name, proof_file, non_claims) in expected.items():
            with self.subTest(theorem_id=theorem_id):
                theorem = by_id[theorem_id]
                self.assertEqual(theorem['bound_claim'], claim)
                self.assertEqual(theorem['proof_file'], proof_file)
                self.assertEqual(theorem['external_hypotheses'], [])
                self.assertEqual(
                    theorem['trusted_axioms'],
                    ['Classical.choice', 'propext', 'quot.sound'],
                )
                self.assertIn(theorem_name, theorem['formal_statement'])
                for excluded in non_claims + ('verified_compiled_kernel',):
                    self.assertIn(excluded, theorem['excluded_claims'])

    def test_algebraic_core_spec_non_claims_match_registry(self):
        by_claim = {
            theorem['bound_claim']: theorem for theorem in self.registry['theorems']
        }
        specifications = {
            ip.EXPRESSION_POLYNOMIAL_CORE_CLAIM: (
                ip.expression_polynomial_core_spec_facts()
            ),
            ip.INTERVAL_SUBDISTRIBUTIVITY_CLAIM: (
                ip.interval_subdistributivity_spec_facts()
            ),
            ip.POLYNOMIAL_DAG_WIDTH_CLAIM: ip.polynomial_dag_width_spec_facts(),
            ip.SPLIT_REFINEMENT_ENCLOSURE_CLAIM: (
                ip.split_refinement_enclosure_spec_facts()
            ),
            ip.MULTI_BOX_HULL_ENCLOSURE_CLAIM: (
                ip.multi_box_hull_enclosure_spec_facts()
            ),
            ip.INTERVAL_WIDTH_ADDITIVITY_CLAIM: (
                ip.interval_width_additivity_spec_facts()
            ),
            ip.FAMILY_HULL_MONOTONICITY_CLAIM: (
                ip.family_hull_monotonicity_spec_facts()
            ),
            ip.FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM: (
                ip.family_hull_refinement_monotonicity_spec_facts()
            ),
            ip.BOX_LATTICE_LAWS_CLAIM: ip.box_lattice_laws_spec_facts(),
            ip.POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM: (
                ip.polynomial_dag_point_evaluation_spec_facts()
            ),
            ip.SPLIT_HULL_EQUALITY_CLAIM: ip.split_hull_equality_spec_facts(),
            ip.SPLIT_WIDTH_ADDITIVITY_CLAIM: (
                ip.split_width_additivity_spec_facts()
            ),
            ip.FAMILY_HULL_JOIN_OF_TWO_CLAIM: (
                ip.family_hull_join_of_two_spec_facts()
            ),
            ip.SPLIT_TREE_HULL_EQUALITY_CLAIM: (
                ip.split_tree_hull_equality_spec_facts()
            ),
            ip.INTERVAL_INCLUSION_ORDER_LAWS_CLAIM: (
                ip.interval_inclusion_order_laws_spec_facts()
            ),
            ip.INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM: (
                ip.interval_lattice_associativity_spec_facts()
            ),
            ip.INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM: (
                ip.interval_lattice_distributivity_spec_facts()
            ),
            ip.INTERVAL_LATTICE_DUALITY_CLAIM: (
                ip.interval_lattice_duality_spec_facts()
            ),
            ip.INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM: (
                ip.interval_subdistributivity_right_spec_facts()
            ),
            ip.INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM: (
                ip.interval_width_negation_subtraction_spec_facts()
            ),
            ip.RATIONAL_MIDPOINT_BISECTION_CLAIM: (
                ip.rational_midpoint_bisection_spec_facts()
            ),
            ip.INTERVAL_WIDTH_MONO_CLAIM: (
                ip.interval_width_mono_spec_facts()
            ),
            ip.ADD_PROPER_CLAIM: (
                ip.add_proper_spec_facts()
            ),
            ip.FAMILY_HULL_CONTAINS_MEMBER_CLAIM: (
                ip.family_hull_contains_member_spec_facts()
            ),
            ip.SPLIT_BOXES_SUBSET_PARENT_CLAIM: (
                ip.split_boxes_subset_parent_spec_facts()
            ),
            ip.INCLUDED_TRANSITIVE_CLAIM: (
                ip.included_transitive_spec_facts()
            ),
            ip.RATIONAL_DIVISION_ZERO_FREE_CLAIM: (
                ip.rational_division_zero_free_spec_facts()
            ),
            ip.IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM: (
                ip.improper_crossing_zero_divisor_spec_facts()
            ),
            ip.ZERO_FREE_PRODUCT_NONZERO_CLAIM: (
                ip.zero_free_product_nonzero_spec_facts()
            ),
            ip.IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM: (
                ip.improper_touching_zero_divisor_spec_facts()
            ),
            ip.NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM: (
                ip.nonnegative_proper_natural_power_spec_facts()
            ),
            ip.DECORATED_MUL_BOUNDARY_POLICY_CLAIM: (
                ip.decorated_mul_boundary_policy_spec_facts()
            ),
            ip.IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM: (
                ip.improper_crossing_touching_zero_divisor_spec_facts()
            ),
            ip.DECORATED_ADD_BOUNDARY_POLICY_CLAIM: (
                ip.decorated_add_boundary_policy_spec_facts()
            ),
            ip.POSITIVE_PROPER_NEGATIVE_POWER_CLAIM: (
                ip.positive_proper_negative_power_spec_facts()
            ),
            ip.NEGATIVE_PROPER_NATURAL_POWER_CLAIM: (
                ip.negative_proper_natural_power_spec_facts()
            ),
            ip.ZERO_FREE_IMPROPER_DIVISION_CLAIM: (
                ip.zero_free_improper_division_spec_facts()
            ),
            ip.NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM: (
                ip.negative_proper_negative_power_spec_facts()
            ),
            ip.PROPER_ZERO_DIVISOR_BOUNDARY_CLAIM: (
                ip.proper_zero_divisor_boundary_spec_facts()
            ),
            ip.PROPER_ZERO_INVERSE_BOUNDARY_CLAIM: (
                ip.proper_zero_inverse_boundary_spec_facts()
            ),
            ip.TRUE_ZERO_INTERVAL_DIVISION_CLAIM: (
                ip.true_zero_interval_division_spec_facts()
            ),
            ip.KAUCHER_ZERO_DIVISOR_IFF_CLAIM: (
                ip.kaucher_zero_divisor_iff_spec_facts()
            ),
            ip.BINARY64_POSITIVE_NORMAL_DECODE_CLAIM: (
                ip.binary64_positive_normal_decode_spec_facts()
            ),
            ip.BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM: (
                ip.binary64_normal_outward_rounding_spec_facts()
            ),
            ip.BINARY64_POSITIVE_NORMAL_ADDITION_CLAIM: (
                ip.binary64_positive_normal_addition_spec_facts()
            ),
            ip.BINARY64_NEGATIVE_NORMAL_ADDITION_CLAIM: (
                ip.binary64_negative_normal_addition_spec_facts()
            ),
            ip.BINARY64_POSITIVE_SAME_BINADE_ADDITION_CLAIM: (
                ip.binary64_positive_same_binade_addition_spec_facts()
            ),
            ip.BINARY64_NEGATIVE_NORMAL_SUBTRACTION_CLAIM: (
                ip.binary64_negative_normal_subtraction_spec_facts()
            ),
            ip.BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM: (
                ip.binary64_negative_normal_subtraction_positive_spec_facts()
            ),
            ip.BINARY64_POSITIVE_SAME_BINADE_SUBTRACTION_POSITIVE_CLAIM: (
                ip.binary64_positive_same_binade_subtraction_positive_spec_facts()
            ),
            ip.BINARY64_POSITIVE_NORMAL_SUBTRACTION_NEGATIVE_CLAIM: (
                ip.binary64_positive_normal_subtraction_negative_spec_facts()
            ),
            ip.BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM: (
                ip.binary64_negative_normal_multiplication_spec_facts()
            ),
            ip.BINARY64_POSITIVE_SAME_BINADE_MULTIPLICATION_CLAIM: (
                ip.binary64_positive_same_binade_multiplication_spec_facts()
            ),
            ip.BINARY64_NEGATIVE_NORMAL_DIVISION_CLAIM: (
                ip.binary64_negative_normal_division_spec_facts()
            ),
            ip.BINARY64_POSITIVE_SAME_BINADE_DIVISION_CLAIM: (
                ip.binary64_positive_same_binade_division_spec_facts()
            ),
            ip.BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_CLAIM: (
                ip.binary64_negative_normal_zero_difference_spec_facts()
            ),
            ip.BINARY64_POSITIVE_NORMAL_ZERO_DIFFERENCE_CLAIM: (
                ip.binary64_positive_normal_zero_difference_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_ZERO_SUM_CLAIM: (
                ip.binary64_mixed_sign_zero_sum_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_ADDITION_POSITIVE_CLAIM: (
                ip.binary64_mixed_sign_addition_positive_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM: (
                ip.binary64_mixed_sign_addition_nonpositive_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM: (
                ip.binary64_mixed_sign_addition_reversed_positive_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM: (
                ip.binary64_mixed_sign_addition_reversed_nonpositive_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM: (
                ip.binary64_mixed_sign_multiplication_negative_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM: (
                ip.binary64_mixed_sign_multiplication_reversed_negative_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM: (
                ip.binary64_mixed_sign_division_negative_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM: (
                ip.binary64_mixed_sign_division_reversed_negative_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_CLAIM: (
                ip.binary64_mixed_sign_subtraction_positive_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_ADDITION_CLAIM: (
                ip.binary64_cross_binade_addition_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_NEGATIVE_ADDITION_CLAIM: (
                ip.binary64_cross_binade_negative_addition_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_ADDITION_CLAIM: (
                ip.binary64_automatic_binade_negative_addition_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_SUBTRACTION_POSITIVE_CLAIM: (
                ip.binary64_cross_binade_subtraction_positive_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_NEGATIVE_SUBTRACTION_CLAIM: (
                ip.binary64_cross_binade_negative_subtraction_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_CLAIM: (
                ip.binary64_automatic_binade_negative_subtraction_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM: (
                ip.binary64_cross_binade_negative_normal_subtraction_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM: (
                ip.binary64_automatic_binade_negative_normal_subtraction_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_POSITIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_addition_positive_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_addition_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_subtraction_negative_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_subtraction_negative_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_multiplication_negative_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_multiplication_negative_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_division_negative_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_division_negative_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_multiplication_reversed_negative_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_multiplication_reversed_negative_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_division_reversed_negative_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_division_reversed_negative_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_subtraction_reversed_positive_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_POSITIVE_CLAIM: (
                ip.binary64_automatic_binade_negative_subtraction_positive_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM: (
                ip.binary64_cross_binade_negative_normal_subtraction_positive_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_subtraction_reversed_positive_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_addition_reversed_positive_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_addition_reversed_positive_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_addition_nonpositive_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_addition_nonpositive_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM: (
                ip.binary64_cross_binade_mixed_sign_addition_reversed_nonpositive_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM: (
                ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_MULTIPLICATION_CLAIM: (
                ip.binary64_cross_binade_multiplication_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM: (
                ip.binary64_cross_binade_negative_normal_multiplication_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM: (
                ip.binary64_automatic_binade_negative_normal_multiplication_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_DIVISION_CLAIM: (
                ip.binary64_cross_binade_division_spec_facts()
            ),
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM: (
                ip.binary64_cross_binade_negative_normal_division_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM: (
                ip.binary64_automatic_binade_negative_normal_division_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_CLAIM: (
                ip.binary64_automatic_binade_selection_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_CLAIM: (
                ip.binary64_automatic_binade_selection_subtraction_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_MULTIPLICATION_CLAIM: (
                ip.binary64_automatic_binade_selection_multiplication_spec_facts()
            ),
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_DIVISION_CLAIM: (
                ip.binary64_automatic_binade_selection_division_spec_facts()
            ),
            ip.BINARY64_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM: (
                ip.binary64_mixed_sign_subtraction_negative_spec_facts()
            ),
            ip.BINARY64_POSITIVE_NORMAL_SUBTRACTION_CLAIM: (
                ip.binary64_positive_normal_subtraction_spec_facts()
            ),
            ip.BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM: (
                ip.binary64_positive_normal_multiplication_spec_facts()
            ),
            ip.BINARY64_POSITIVE_NORMAL_DIVISION_CLAIM: (
                ip.binary64_positive_normal_division_spec_facts()
            ),
            ip.BINARY64_ZERO_SUBNORMAL_CLAIM: (
                ip.binary64_zero_subnormal_spec_facts()
            ),
            ip.BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM: (
                ip.binary64_out_of_range_boundary_spec_facts()
            ),
            ip.BINARY64_INFINITY_NAN_EXCLUSION_CLAIM: (
                ip.binary64_infinity_nan_exclusion_spec_facts()
            ),
            ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM: (
                ip.binary64_checker_fenv_independence_spec_facts()
            ),
            ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM: (
                ip.sqrt_rational_witness_enclosure_spec_facts()
            ),
            ip.EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM: (
                ip.exp_rational_witness_enclosure_spec_facts()
            ),
            ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM: (
                ip.log_artanh_tail_witness_enclosure_spec_facts()
            ),
            ip.COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM: (
                ip.cos_rational_witness_enclosure_spec_facts()
            ),
            ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM: (
                ip.sin_rational_witness_enclosure_spec_facts()
            ),
            ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM: (
                ip.stage5_extracted_endpoint_order_spec_facts()
            ),
            ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM: (
                ip.stage5_exported_endpoint_order_spec_facts()
            ),
            ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM: (
                ip.stage5_bridge_role_spec_facts()
            ),
            ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM: (
                ip.stage5_wire_serialization_spec_facts()
            ),
            ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM: (
                ip.rational_witness_role_spec_facts()
            ),
        }
        for claim, specification in specifications.items():
            with self.subTest(claim=claim):
                self.assertEqual(
                    set(specification['excluded_claims']),
                    set(by_claim[claim]['excluded_claims']),
                )

    def test_bridge_case_batch_theorem_is_registered(self):
        theorem = next(
            item
            for item in self.registry['theorems']
            if item['theorem_id'] == 'kernel.bridge_case_rational_enclosure.v1'
        )
        self.assertIn(
            'bridge_case_rational_enclosure_batch_core',
            theorem['formal_statement'],
        )
        self.assertIn('finite list', theorem['formal_statement'])

    def test_bound_claims_are_registered_in_python_trusted_base(self):
        registered = set(ip.trusted_base_checkers())
        for theorem in self.registry['theorems']:
            with self.subTest(theorem_id=theorem['theorem_id']):
                self.assertIn(theorem['bound_claim'], registered)

    def test_no_claim_or_theorem_name_uses_verified(self):
        for theorem in self.registry['theorems']:
            with self.subTest(theorem_id=theorem['theorem_id']):
                self.assertNotIn('verified', theorem['theorem_id'].lower())
                self.assertNotIn('verified', theorem['bound_claim'].lower())
                self.assertTrue(theorem['excluded_claims'])
                if (
                    theorem['theorem_id']
                    == 'kernel.stage5_pinned_native_conformance.v1'
                ):
                    # Strict C5 ADR: this claim is exactly the attested
                    # conformance statement for the pinned native build, so
                    # the generic token is dropped here only; the broader
                    # implementation and platform non-claims remain.
                    self.assertNotIn(
                        'verified_compiled_kernel',
                        theorem['excluded_claims'],
                    )
                    self.assertIn(
                        'stage5_extracted_kernel_implementation',
                        theorem['excluded_claims'],
                    )
                else:
                    self.assertIn(
                        'verified_compiled_kernel',
                        theorem['excluded_claims'],
                    )

    def test_declared_proof_files_are_tracked_and_hashed(self):
        for name in EXPECTED_PROOF_FILES:
            with self.subTest(proof_file=name):
                self.assertIn(name, self.manifest['proof_files'])
                self.assertEqual(
                    self.manifest['proof_files'][name],
                    self.generator.sha256_file(PROOFS_DIR / name),
                )
        for theorem in self.manifest['theorems']:
            with self.subTest(theorem_id=theorem['theorem_id']):
                self.assertEqual(
                    theorem['proof_sha256'],
                    self.manifest['proof_files'][theorem['proof_file']],
                )
                self.assertTrue(theorem['statement_sha256'])

    def test_skeleton_lean_file_credits_no_stage_one_theorem(self):
        source = (PROOFS_DIR / 'kernel' / 'Stage1Scope.lean').read_text(
            encoding='utf-8'
        )
        self.assertIn('not a Stage 1 theorem', source)
        self.assertIn('contained_refl_skeleton', source)

    def test_manifest_is_current(self):
        self.assertTrue(self.generator.check_manifest(PROOFS_DIR))
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            status = self.generator.main(['--check', '--root', str(PROOFS_DIR)])
        self.assertEqual(status, 0)
        self.assertIn('theorem manifest is current', stdout.getvalue())

    def test_check_rejects_tampered_manifest(self):
        temporary, root = self._temporary_root()
        with temporary:
            target = root / 'theorem_manifest.json'
            target.write_text(
                self.manifest_text.replace('"stage": "stage6"', '"stage": "tampered"'),
                encoding='utf-8',
            )
            self.assertFalse(self.generator.check_manifest(root))

    def test_check_rejects_tampered_statement_hash(self):
        temporary, root = self._temporary_root()
        with temporary:
            target = root / 'theorem_manifest.json'
            tampered = json.loads(self.manifest_text)
            first_theorem = tampered['theorems'][0]
            first_theorem['statement_sha256'] = '0' * 64
            target.write_text(
                self.generator.render_manifest(tampered), encoding='utf-8'
            )
            self.assertFalse(self.generator.check_manifest(root))

    def test_check_rejects_tampered_proof_file(self):
        temporary, root = self._temporary_root()
        with temporary:
            proof = root / 'kernel' / 'KRMultiplication.lean'
            proof.write_text(proof.read_text(encoding='utf-8') + '\n', encoding='utf-8')
            self.assertFalse(self.generator.check_manifest(root))

    def test_check_rejects_tampered_toolchain(self):
        temporary, root = self._temporary_root()
        with temporary:
            target = root / 'toolchain.json'
            tampered = json.loads(target.read_text(encoding='utf-8'))
            tampered['mathlib_rev'] = '0' * 40
            target.write_text(json.dumps(tampered, indent=2) + '\n', encoding='utf-8')
            self.assertFalse(self.generator.check_manifest(root))

    def test_generator_rejects_verified_in_bound_claim(self):
        temporary, root = self._temporary_root()
        with temporary:
            theorem = valid_theorem()
            theorem['bound_claim'] = 'kernel.verified_fake.v1'
            self._write_registry(
                root, {'manifest_version': '1.0.0', 'stage': 'stage1', 'theorems': [theorem]}
            )
            with self.assertRaisesRegex(ValueError, "must not contain 'verified'"):
                self.generator.build_manifest(root)

    def test_generator_rejects_unregistered_bound_claim(self):
        temporary, root = self._temporary_root()
        with temporary:
            theorem = valid_theorem()
            theorem['bound_claim'] = 'kernel.unregistered_claim.v1'
            self._write_registry(
                root, {'manifest_version': '1.0.0', 'stage': 'stage1', 'theorems': [theorem]}
            )
            with self.assertRaisesRegex(ValueError, 'not registered'):
                self.generator.build_manifest(root)

    def test_generator_rejects_external_hypotheses(self):
        temporary, root = self._temporary_root()
        with temporary:
            theorem = valid_theorem()
            theorem['external_hypotheses'] = ['unproved amide']
            self._write_registry(
                root, {'manifest_version': '1.0.0', 'stage': 'stage1', 'theorems': [theorem]}
            )
            with self.assertRaisesRegex(ValueError, 'external hypotheses'):
                self.generator.build_manifest(root)

    def test_generator_rejects_nonstandard_axiom(self):
        temporary, root = self._temporary_root()
        with temporary:
            theorem = valid_theorem()
            theorem['trusted_axioms'] = ['custom.unproved_axiom']
            self._write_registry(
                root, {'manifest_version': '1.0.0', 'stage': 'stage1', 'theorems': [theorem]}
            )
            with self.assertRaisesRegex(ValueError, 'non-standard entries'):
                self.generator.build_manifest(root)


if __name__ == '__main__':
    unittest.main()
