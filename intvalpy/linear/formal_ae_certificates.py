"""Finite certificates for Shary chapter 10 (external AE-set estimation).

The chapter studies outer estimation of the AE solution set of an interval
linear system.  Its constructive part is a family of contracts: the formal
Kaucher equation ``x = (I ⊖ Aᶜ) x + bᶜ``, optimality criteria, the generalized
interval Gauss-Seidel iteration, preconditioning of the characteristic pair,
nonlinear formal equations and orthant linear programs.

No general convergence or NP-hardness claim is proved here.  Every result
carries explicit witnesses and a conservative ``is_certified`` flag, and the
stronger ``is_finally_guaranteed`` flag is reserved for exhaustive finite
enumerations whose LP solutions were independently checked.  The nonlinear
formal-equation contract is different: it samples finitely many parameter and
solution points, so it reports ``is_sample_consistent`` and never sets
``is_certified``.
"""

from dataclasses import dataclass
from itertools import product
from typing import List, Optional, Sequence, Tuple

import numpy as np

from ..kernel.interval_arithmetics import KaucherArithmetic
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS, Interval, is_proper
from .ae_uncertainty import split_ae_parameters
from .ae_system_utils import center_radius_system, system_endpoints
from .formal_kaucher import (
    as_kaucher_interval,
    inner_division,
    inner_subtraction,
    zero_outside_projection,
)
from .inner_maximality import characteristic_system
from .kaucher_lattice import as_kaucher_array, kaucher_inclusion, kaucher_meet
from .matrix_type_certificates import (
    h_matrix_certificate,
    interval_m_matrix_certificate,
)
from .nonlinear_inner import _inspect_parameters, _scalar_intervals
from .recognition_functionals import ae_recognition_functional
from .regularity import as_interval_matrix, spectral_radius_upper_bound
from .solution_set_enumeration import (
    CONTROLLED_SOLUTION_SET,
    TOLERANCE_SOLUTION_SET,
    UNITED_SOLUTION_SET,
    solve_linear_objective,
)
from .subdivision_certificates import enclosure_bounds


__all__ = [
    'KaucherMembershipCertificate',
    'FormalEnclosureCertificate',
    'FormalHullCertificate',
    'GeneralizedGaussSeidelCertificate',
    'GaussSeidelBoundCertificate',
    'PreconditioningExtensionCertificate',
    'NaivePreconditioningCertificate',
    'NonlinearExternalCertificate',
    'AeOptimalBoundCertificate',
    'kaucher_membership_certificate',
    'formal_ae_enclosure_certificate',
    'formal_hull_optimality_certificate',
    'generalized_gauss_seidel_certificate',
    'gauss_seidel_bound_certificate',
    'preconditioning_extension_certificate',
    'naive_preconditioning_counterexample_certificate',
    'nonlinear_external_certificate',
    'ae_optimal_bound_certificate',
]


NONLINEAR_EXTERNAL_KINDS = (
    TOLERANCE_SOLUTION_SET,
    CONTROLLED_SOLUTION_SET,
    UNITED_SOLUTION_SET,
)


@dataclass(frozen=True)
class KaucherMembershipCertificate:
    """Theorem 10.1.1 equivalence checked at one point."""

    characteristic_matrix: object
    characteristic_rhs: object
    product_lower: np.ndarray
    product_upper: np.ndarray
    inclusion_margins: np.ndarray
    recognition_value: float
    is_kaucher_included: bool
    is_recognition_member: bool
    is_certified: bool


@dataclass(frozen=True)
class FormalEnclosureCertificate:
    """Theorems 10.1.2-10.1.3: contractive formal fixed point enclosure."""

    characteristic_matrix: object
    characteristic_rhs: object
    contraction_matrix: object
    spectral_upper_bound: float
    formal_solution: object
    proper_solution: object
    iterations: int
    converged: bool
    residual: float
    witness_count: int
    witness_failures: int
    is_proper: bool
    is_contraction_certified: bool
    is_certified: bool


@dataclass(frozen=True)
class FormalHullCertificate:
    """Theorems 10.2.1-10.2.2: formal fixed point equals the AE hull."""

    enumeration_complete: bool
    hull: Optional[object]
    formal_box: Optional[object]
    hull_gap: float
    spectral_upper_bound: float
    sign_definite_rhs: bool
    nonnegative_contraction: bool
    m_matrix_certified: bool
    witness_count: int
    witness_failures: int
    is_certified: bool
    is_finally_guaranteed: bool


@dataclass(frozen=True)
class GeneralizedGaussSeidelCertificate:
    """Table 10.1 iteration with explicit exclusion and refinement records."""

    initial_box: object
    refined_box: Optional[object]
    iterations: int
    excluded: bool
    exclusion_reason: str
    witness_count: int
    witness_failures: int
    denominator_failures: int
    converged: bool
    is_certified: bool
    is_exclusion_certified: bool


@dataclass(frozen=True)
class GaussSeidelBoundCertificate:
    """Theorem 10.4.1 comparison and inverse bounds, plus 10.4.2 optimality."""

    comparison_matrix: object
    comparison_margin: float
    inverse_bound_margin: float
    h_matrix_certified: bool
    m_matrix_certified: bool
    sign_definite_rhs: bool
    is_bound_certified: bool
    is_optimal_certified: bool
    is_certified: bool


@dataclass(frozen=True)
class PreconditioningExtensionCertificate:
    """Theorem 10.5.1-10.5.3 for a point preconditioner of the characteristic pair."""

    preconditioned_matrix: object
    preconditioned_rhs: object
    spectral_upper_bound: float
    witness_count: int
    witness_failures: int
    is_contraction_certified: bool
    is_inclusion_certified: bool
    is_certified: bool


@dataclass(frozen=True)
class NaivePreconditioningCertificate:
    """Failure witness for naive left multiplication of the original system."""

    point: np.ndarray
    original_member: bool
    preconditioned_member: bool
    is_counterexample: bool


@dataclass(frozen=True)
class NonlinearExternalCertificate:
    """Finite formal-equation observations for the §10.6 approach.

    The finite samples can be checked, but Theorems 10.6.1--10.6.2 are not
    machine-checked here.  ``is_sample_consistent`` records the finite evidence;
    ``is_certified`` is always false and must not be read as a proof flag.
    """

    solution_set_kind: str
    parameter_occurrences: Tuple[int, ...]
    parameters_single_first_power: bool
    formal_solution: object
    proper_solution: object
    iterations: int
    converged: bool
    residual: float
    witness_count: int
    witness_failures: int
    contraction_sample_passed: bool
    is_formal_solution: bool
    is_sample_consistent: bool
    is_certified: bool = False

    def __post_init__(self):
        """Keep finite observations from being presented as a proof."""
        object.__setattr__(self, 'is_certified', False)


@dataclass(frozen=True)
class AeOptimalBoundCertificate:
    """Table 10.2 orthant LP enumeration for one coordinate."""

    component: int
    orthants_enumerated: int
    orthants_feasible: int
    orthants_unresolved: int
    lower_bound: float
    upper_bound: float
    hull: Optional[object]
    witness_count: int
    witness_failures: int
    is_finally_guaranteed: bool
    is_certified: bool


def _endpoint_pairs(value: object) -> np.ndarray:
    """Normalize an interval vector to ``(dimension, 2)`` endpoint pairs."""
    return enclosure_bounds(value).reshape(-1, 2)


def _interval_vector(lower: np.ndarray, upper: np.ndarray) -> object:
    """Assemble a proper interval vector from endpoint arrays."""
    lower_values = np.asarray(lower, dtype=np.float64).reshape(-1)
    upper_values = np.asarray(upper, dtype=np.float64).reshape(-1)
    if lower_values.shape != upper_values.shape:
        raise ValueError('endpoint arrays must have equal length')
    return asinterval([
        Interval(float(low), float(high), sortQ=False)
        for low, high in zip(lower_values, upper_values)
    ])


def _interval_matrix(lower: np.ndarray, upper: np.ndarray) -> object:
    """Assemble a proper interval matrix from endpoint arrays."""
    lower_values = np.asarray(lower, dtype=np.float64)
    upper_values = np.asarray(upper, dtype=np.float64)
    if lower_values.shape != upper_values.shape or lower_values.ndim != 2:
        raise ValueError('matrix endpoint arrays must be two-dimensional')
    rows = []
    for row in range(lower_values.shape[0]):
        rows.append([
            Interval(float(lower_values[row, column]), float(upper_values[row, column]), sortQ=False)
            for column in range(lower_values.shape[1])
        ])
    return asinterval(np.asarray(rows, dtype=object))


def _kaucher_vector(vector: Sequence[float]) -> object:
    """Convert a numeric vector to a Kaucher interval vector."""
    values = [KaucherArithmetic(float(value), float(value)) for value in vector]
    return asinterval(np.asarray(values, dtype=object))


def _kaucher_endpoints(value: object) -> np.ndarray:
    """Return ``(..., 2)`` endpoint pairs of a Kaucher interval array."""
    values = list(as_kaucher_array(value).data.reshape(-1))
    return np.array([[float(item.a), float(item.b)] for item in values], dtype=np.float64)


def _kauchy_product(matrix: object, vector: object) -> object:
    """Multiply a Kaucher interval matrix by a Kaucher interval vector."""
    dimension = matrix.shape[0]
    if vector.shape[0] != dimension:
        raise ValueError('matrix and vector dimensions must agree')
    products = []
    for row in range(dimension):
        total = KaucherArithmetic(0.0, 0.0)
        for column in range(dimension):
            total = total + matrix[row, column] * vector[column]
        products.append(KaucherArithmetic(float(total.a), float(total.b)))
    return asinterval(np.asarray(products, dtype=object))


def _endpoint_difference(left: object, right: object) -> float:
    """Largest endpoint separation between two Kaucher vectors."""
    return float(
        np.max(np.abs(_kaucher_endpoints(left) - _kaucher_endpoints(right)))
    )


def _point_in_box(point: np.ndarray, box: np.ndarray, tolerance: float) -> bool:
    """Whether a point lies componentwise inside endpoint pairs."""
    return bool(
        np.all(point >= box[:, 0] - tolerance)
        and np.all(point <= box[:, 1] + tolerance)
    )


def _characteristic_product(char_matrix: object, point: np.ndarray) -> object:
    """Evaluate ``Aᶜ·x`` in Kaucher arithmetic at a real point."""
    return _kauchy_product(
        as_kaucher_array(char_matrix), _kaucher_vector(point)
    )


def _characteristic_membership(
    char_matrix: object, char_rhs: object, point: np.ndarray, tolerance: float
) -> bool:
    """Check ``Aᶜ·x ⊆ bᶜ`` (theorem 5.2.3) at a real point."""
    return kaucher_inclusion(
        _characteristic_product(char_matrix, point),
        as_kaucher_array(char_rhs),
        tolerance,
    )


def _witness_points(
    matrix: object,
    right_hand_side: object,
    distribution: object,
    sample_count: int,
    seed: int,
    tolerance: float,
) -> List[np.ndarray]:
    """Construct verified AE point witnesses from endpoint matrices."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    decomposition = split_ae_parameters(matrix, right_hand_side, distribution)
    forall_lower, forall_upper, forall_b_lower, forall_b_upper = system_endpoints(
        decomposition.a_forall, decomposition.b_forall
    )
    exists_lower, exists_upper, exists_b_lower, exists_b_upper = system_endpoints(
        decomposition.a_exists, decomposition.b_exists
    )
    dimension = forall_lower.shape[0]
    generator = np.random.default_rng(seed)
    witnesses: List[np.ndarray] = []
    for _ in range(sample_count):
        forall_mask = generator.integers(0, 2, size=forall_lower.shape).astype(bool)
        exists_mask = generator.integers(0, 2, size=exists_lower.shape).astype(bool)
        point_matrix = np.where(forall_mask, forall_upper, forall_lower)
        point_matrix = point_matrix + np.where(exists_mask, exists_upper, exists_lower)
        rhs_variants = (
            forall_b_lower + exists_b_lower,
            forall_b_upper + exists_b_upper,
            forall_b_lower + exists_b_upper,
            forall_b_upper + exists_b_lower,
        )
        for rhs_values in rhs_variants:
            try:
                candidate = np.linalg.solve(point_matrix, rhs_values)
            except np.linalg.LinAlgError:
                continue
            value = ae_recognition_functional(
                matrix, right_hand_side, distribution, candidate
            )
            if value >= -tolerance:
                witnesses.append(np.asarray(candidate, dtype=np.float64))
                break
    return witnesses


def kaucher_membership_certificate(
    matrix: object,
    right_hand_side: object,
    point: object,
    distribution: Optional[object] = None,
    tolerance: float = 1e-10,
) -> KaucherMembershipCertificate:
    """Check theorem 10.1.1 in both its Kaucher and Rohn forms."""
    matrix = as_interval_matrix(matrix)
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    if distribution is None:
        from .ae_uncertainty import ae_distribution_from_kind
        distribution = ae_distribution_from_kind(
            UNITED_SOLUTION_SET, matrix.shape[1], matrix.shape[0]
        )
    char_matrix, char_rhs, _ = characteristic_system(
        matrix, right_hand_side, distribution
    )
    candidate = np.asarray(point, dtype=np.float64).reshape(-1)
    if candidate.shape[0] != char_matrix.shape[0]:
        raise ValueError('point dimension must match the matrix order')
    product = _characteristic_product(char_matrix, candidate)
    product_bounds = _kaucher_endpoints(product)
    rhs_bounds = _kaucher_endpoints(char_rhs).reshape(-1, 2)
    margins = np.minimum(
        product_bounds[:, 0] - rhs_bounds[:, 0],
        rhs_bounds[:, 1] - product_bounds[:, 1],
    )
    included = _characteristic_membership(
        char_matrix, char_rhs, candidate, tolerance
    )
    recognition_value = ae_recognition_functional(
        matrix, right_hand_side, distribution, candidate
    )
    member = recognition_value >= -tolerance
    return KaucherMembershipCertificate(
        characteristic_matrix=char_matrix,
        characteristic_rhs=char_rhs,
        product_lower=product_bounds[:, 0].copy(),
        product_upper=product_bounds[:, 1].copy(),
        inclusion_margins=margins,
        recognition_value=float(recognition_value),
        is_kaucher_included=bool(included),
        is_recognition_member=bool(member),
        is_certified=bool(included == member),
    )


def _formal_machinery(
    char_matrix: object, char_rhs: object
) -> Tuple[object, object, np.ndarray]:
    """Build ``I ⊖ Aᶜ``, the Kaucher right-hand side and its modulus matrix."""
    identity = KaucherArithmetic(1.0, 1.0)
    char_data = as_kaucher_array(char_matrix).data
    contraction_data = np.vectorize(
        lambda value: identity + value.opp
    )(char_data)
    contraction = asinterval(contraction_data)
    contraction_bounds = _kaucher_endpoints(contraction).reshape(
        char_matrix.shape + (2,)
    )
    modulus = np.maximum(
        np.abs(contraction_bounds[:, :, 0]), np.abs(contraction_bounds[:, :, 1])
    )
    return contraction, as_kaucher_array(char_rhs), modulus


def _iterate_formal_system(
    contraction: object,
    formal_rhs: object,
    initial_box: object,
    tolerance: float,
    maxiter: int,
) -> Tuple[object, int, bool, float]:
    """Run Kaucher fixed-point iterations and report the last residual."""
    current = as_kaucher_array(initial_box)
    converged = False
    iterations = 0
    separation = np.inf
    for iteration in range(1, maxiter + 1):
        updated = _kauchy_product(contraction, current) + formal_rhs
        separation = _endpoint_difference(updated, current)
        current = updated
        iterations = iteration
        if separation <= tolerance:
            converged = True
            break
    residual = _endpoint_difference(current, _kauchy_product(contraction, current) + formal_rhs)
    return current, iterations, converged, float(residual)


def formal_ae_enclosure_certificate(
    matrix: object,
    right_hand_side: object,
    distribution: Optional[object] = None,
    initial_box: Optional[object] = None,
    sample_count: int = 24,
    seed: int = 6201,
    tolerance: float = 1e-10,
    maxiter: int = 200,
) -> FormalEnclosureCertificate:
    """Build the contractive formal enclosure of theorem 10.1.3."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    if maxiter < 1:
        raise ValueError('maxiter must be positive')
    char_matrix, char_rhs, distribution = characteristic_system(
        matrix, right_hand_side, distribution
    )
    contraction, formal_rhs, modulus = _formal_machinery(char_matrix, char_rhs)
    spectral_upper_bound = spectral_radius_upper_bound(modulus, tolerance)
    is_contraction_certified = bool(spectral_upper_bound < 1.0 - tolerance)

    if initial_box is None:
        witnesses = _witness_points(
            matrix, right_hand_side, distribution, sample_count, seed, tolerance
        )
        if witnesses:
            stacked = np.stack(witnesses, axis=0)
            pad = 1.0 + np.max(np.abs(stacked))
            initial_box = _interval_vector(
                stacked.min(axis=0) - pad, stacked.max(axis=0) + pad
            )
        else:
            rhs_pairs = _endpoint_pairs(right_hand_side)
            pad = 1.0 + 2.0 * np.max(np.abs(rhs_pairs))
            initial_box = _interval_vector(
                rhs_pairs[:, 0] - pad, rhs_pairs[:, 1] + pad
            )
    else:
        witnesses = _witness_points(
            matrix, right_hand_side, distribution, sample_count, seed, tolerance
        )
    initial_pairs = _endpoint_pairs(initial_box)
    solution, iterations, converged, residual = _iterate_formal_system(
        contraction, formal_rhs, initial_box, tolerance, maxiter
    )
    solution_pairs = _kaucher_endpoints(solution).reshape(-1, 2)
    is_proper = bool(
        np.all(solution_pairs[:, 0] <= solution_pairs[:, 1] + tolerance)
        and np.isfinite(solution_pairs).all()
    )
    covered = 0
    failures = 0
    for point in witnesses:
        covered += 1
        if not _point_in_box(point, solution_pairs, tolerance):
            failures += 1
    proper_solution = None if not is_proper else _interval_vector(
        solution_pairs[:, 0], solution_pairs[:, 1]
    )
    return FormalEnclosureCertificate(
        characteristic_matrix=char_matrix,
        characteristic_rhs=char_rhs,
        contraction_matrix=contraction,
        spectral_upper_bound=float(spectral_upper_bound),
        formal_solution=solution,
        proper_solution=proper_solution,
        iterations=iterations,
        converged=converged,
        residual=residual,
        witness_count=covered,
        witness_failures=failures,
        is_proper=is_proper,
        is_contraction_certified=is_contraction_certified,
        is_certified=bool(
            is_contraction_certified and converged and residual <= tolerance
            and is_proper and covered > 0 and failures == 0
        ),
    )


def _endpoint_matrix_variants(
    lower: np.ndarray, upper: np.ndarray, limit: int
) -> List[np.ndarray]:
    """Enumerate up to ``limit`` endpoint matrices of an interval matrix."""
    variants = []
    for mask in product((0, 1), repeat=lower.size):
        if len(variants) >= limit:
            break
        selection = np.asarray(mask, dtype=np.int8).reshape(lower.shape).astype(bool)
        variants.append(np.where(selection, upper, lower))
    return variants


def _is_sign_definite(bounds: np.ndarray, tolerance: float) -> bool:
    """Whether a vector of intervals is proper and has one definite sign."""
    if not np.all(bounds[:, 0] <= bounds[:, 1] + tolerance):
        return False
    all_positive = bool(np.all(bounds[:, 0] >= -tolerance))
    all_negative = bool(np.all(bounds[:, 1] <= tolerance))
    return all_positive or all_negative


def formal_hull_optimality_certificate(
    matrix: object,
    right_hand_side: object,
    distribution: Optional[object] = None,
    tolerance: float = 1e-9,
    max_endpoint_matrices: int = 64,
) -> FormalHullCertificate:
    """Check the optimality criteria and the extremal-point formula of §10.2."""
    if max_endpoint_matrices < 1:
        raise ValueError('max_endpoint_matrices must be positive')
    matrix = as_interval_matrix(matrix)
    if distribution is None:
        from .ae_uncertainty import ae_distribution_from_kind
        distribution = ae_distribution_from_kind(
            UNITED_SOLUTION_SET, matrix.shape[1], matrix.shape[0]
        )
    enclosure = formal_ae_enclosure_certificate(
        matrix, right_hand_side, distribution, tolerance=tolerance
    )
    contraction_bounds = _kaucher_endpoints(enclosure.contraction_matrix).reshape(
        matrix.shape + (2,)
    )
    nonnegative_contraction = bool(
        np.all(contraction_bounds[:, :, 0] >= -tolerance)
    )
    char_rhs_bounds = _kaucher_endpoints(enclosure.characteristic_rhs).reshape(-1, 2)
    sign_definite_rhs = _is_sign_definite(char_rhs_bounds, tolerance)
    m_result = interval_m_matrix_certificate(matrix)
    m_matrix_certified = bool(m_result.is_certified)

    decomposition = split_ae_parameters(matrix, right_hand_side, distribution)
    forall_lower, forall_upper, forall_b_lower, forall_b_upper = system_endpoints(
        decomposition.a_forall, decomposition.b_forall
    )
    exists_lower, exists_upper, exists_b_lower, exists_b_upper = system_endpoints(
        decomposition.a_exists, decomposition.b_exists
    )
    forall_variants = _endpoint_matrix_variants(
        forall_lower, forall_upper, max_endpoint_matrices
    )
    exists_variants = _endpoint_matrix_variants(
        exists_lower, exists_upper, max_endpoint_matrices
    )
    lower_candidates = []
    upper_candidates = []
    for forall_matrix in forall_variants:
        pair_lowers = []
        pair_uppers = []
        for exists_matrix in exists_variants:
            point_matrix = forall_matrix + exists_matrix
            try:
                inverse = np.linalg.inv(point_matrix)
            except np.linalg.LinAlgError:
                continue
            if np.any(inverse < -tolerance):
                continue
            lower_rhs = forall_b_upper + exists_b_lower
            upper_rhs = forall_b_lower + exists_b_upper
            low_point = inverse @ lower_rhs
            high_point = inverse @ upper_rhs
            if ae_recognition_functional(
                matrix, right_hand_side, distribution, low_point
            ) < -tolerance:
                continue
            if ae_recognition_functional(
                matrix, right_hand_side, distribution, high_point
            ) < -tolerance:
                continue
            pair_lowers.append(low_point)
            pair_uppers.append(high_point)
        if pair_lowers:
            lower_candidates.append(np.min(pair_lowers, axis=0))
            upper_candidates.append(np.max(pair_uppers, axis=0))

    enumeration_complete = (
        len(forall_variants) == 1 << forall_lower.size
        and len(exists_variants) == 1 << exists_lower.size
    )
    hull = None
    hull_gap = np.inf
    witness_count = 0
    witness_failures = 0
    if lower_candidates and upper_candidates:
        lower_hull = np.max(lower_candidates, axis=0)
        upper_hull = np.min(upper_candidates, axis=0)
        hull = _interval_vector(lower_hull, upper_hull)
        hull_pairs = _endpoint_pairs(hull)
        formal_pairs = (
            _endpoint_pairs(enclosure.proper_solution)
            if enclosure.proper_solution is not None
            else np.full((matrix.shape[0], 2), np.nan)
        )
        if np.isfinite(formal_pairs).all():
            hull_gap = float(np.max(np.abs(formal_pairs - hull_pairs)))
        for point in _witness_points(
            matrix, right_hand_side, distribution, 24, 6201, tolerance
        ):
            witness_count += 1
            if not _point_in_box(point, hull_pairs, tolerance):
                witness_failures += 1

    conditions = (
        enclosure.is_contraction_certified
        and sign_definite_rhs
        and (nonnegative_contraction or m_matrix_certified)
    )
    is_certified = bool(
        conditions and hull is not None and hull_gap <= tolerance
        and witness_count > 0 and witness_failures == 0
    )
    return FormalHullCertificate(
        enumeration_complete=bool(enumeration_complete),
        hull=hull,
        formal_box=enclosure.proper_solution,
        hull_gap=float(hull_gap),
        spectral_upper_bound=enclosure.spectral_upper_bound,
        sign_definite_rhs=bool(sign_definite_rhs),
        nonnegative_contraction=bool(nonnegative_contraction),
        m_matrix_certified=bool(m_matrix_certified),
        witness_count=witness_count,
        witness_failures=witness_failures,
        is_certified=is_certified,
        is_finally_guaranteed=bool(is_certified and enumeration_complete),
    )


def generalized_gauss_seidel_certificate(
    matrix: object,
    right_hand_side: object,
    distribution: Optional[object] = None,
    initial_box: Optional[object] = None,
    tolerance: float = 1e-10,
    maxiter: int = 100,
    sample_count: int = 20,
    seed: int = 6311,
) -> GeneralizedGaussSeidelCertificate:
    """Implement table 10.1 and report inclusion, exclusion and refinement."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    if maxiter < 1:
        raise ValueError('maxiter must be positive')
    char_matrix, char_rhs, distribution = characteristic_system(
        matrix, right_hand_side, distribution
    )
    kaucher_matrix = as_kaucher_array(char_matrix)
    kaucher_rhs = as_kaucher_array(char_rhs)
    witnesses = _witness_points(
        matrix, right_hand_side, distribution, sample_count, seed, tolerance
    )
    if initial_box is None:
        if witnesses:
            stacked = np.stack(witnesses, axis=0)
            pad = 1.0 + np.max(np.abs(stacked))
            initial_box = _interval_vector(
                stacked.min(axis=0) - pad, stacked.max(axis=0) + pad
            )
        else:
            rhs_pairs = _endpoint_pairs(right_hand_side)
            pad = 1.0 + 2.0 * np.max(np.abs(rhs_pairs))
            initial_box = _interval_vector(
                rhs_pairs[:, 0] - pad, rhs_pairs[:, 1] + pad
            )
    current_pairs = _endpoint_pairs(initial_box)
    dimension = current_pairs.shape[0]
    exclusion_reason = ''
    excluded = False
    denominator_failures = 0
    converged = False
    iterations = 0

    for iteration in range(1, maxiter + 1):
        iterations = iteration
        updated = current_pairs.copy()
        for row in range(dimension):
            if not zero_outside_projection(kaucher_matrix[row, row]):
                denominator_failures += 1
                excluded = True
                exclusion_reason = 'zero in the projected diagonal divisor'
                break
            numerator = kaucher_rhs[row]
            for column in range(dimension):
                if column == row:
                    continue
                source = updated[column] if column < row else current_pairs[column]
                source_value = KaucherArithmetic(
                    float(source[0]), float(source[1])
                )
                numerator = inner_subtraction(
                    numerator, kaucher_matrix[row, column] * source_value
                )
            try:
                candidate = inner_division(numerator, kaucher_matrix[row, row])
            except ValueError:
                denominator_failures += 1
                excluded = True
                exclusion_reason = 'inner division outside the divisor domain'
                break
            candidate_bounds = _kaucher_endpoints(candidate).reshape(-1)
            if candidate_bounds[0] > candidate_bounds[1] + tolerance:
                excluded = True
                exclusion_reason = 'improper Gauss-Seidel component'
                break
            meet = kaucher_meet(
                KaucherArithmetic(float(current_pairs[row, 0]), float(current_pairs[row, 1])),
                candidate,
            )
            meet_bounds = _kaucher_endpoints(meet).reshape(-1)
            if meet_bounds[0] > meet_bounds[1] + tolerance:
                excluded = True
                exclusion_reason = 'empty intersection with the starting box'
                break
            updated[row] = meet_bounds
        if excluded:
            break
        separation = float(np.max(np.abs(updated - current_pairs)))
        current_pairs = updated
        if separation <= tolerance:
            converged = True
            break

    refined_box = None if excluded else _interval_vector(
        current_pairs[:, 0], current_pairs[:, 1]
    )
    witness_count = 0
    witness_failures = 0
    for point in witnesses:
        if not _point_in_box(point, _endpoint_pairs(initial_box), tolerance):
            continue
        witness_count += 1
        if excluded or not _point_in_box(point, current_pairs, tolerance):
            witness_failures += 1
    return GeneralizedGaussSeidelCertificate(
        initial_box=initial_box,
        refined_box=refined_box,
        iterations=iterations,
        excluded=bool(excluded),
        exclusion_reason=exclusion_reason,
        witness_count=witness_count,
        witness_failures=witness_failures,
        denominator_failures=denominator_failures,
        converged=bool(converged),
        is_certified=bool(
            not excluded and converged and witness_count > 0 and witness_failures == 0
        ),
        is_exclusion_certified=bool(excluded and witness_failures == 0),
    )


def gauss_seidel_bound_certificate(
    matrix: object,
    right_hand_side: object,
    distribution: Optional[object] = None,
    refinement: Optional[GeneralizedGaussSeidelCertificate] = None,
    tolerance: float = 1e-9,
) -> GaussSeidelBoundCertificate:
    """Check theorem 10.4.1 bounds and the optimality setting of 10.4.2."""
    if refinement is None:
        refinement = generalized_gauss_seidel_certificate(
            matrix, right_hand_side, distribution, tolerance=tolerance
        )
    if refinement.refined_box is None:
        return GaussSeidelBoundCertificate(
            comparison_matrix=np.array([]),
            comparison_margin=np.inf,
            inverse_bound_margin=np.inf,
            h_matrix_certified=False,
            m_matrix_certified=False,
            sign_definite_rhs=False,
            is_bound_certified=False,
            is_optimal_certified=False,
            is_certified=False,
        )
    from ..kernel.utils import compmat
    comparison = compmat(matrix)
    box_pairs = _endpoint_pairs(refinement.refined_box)
    magnitudes = np.max(np.abs(box_pairs), axis=1)
    rhs_magnitudes = np.max(
        np.abs(_endpoint_pairs(right_hand_side)), axis=1
    )
    comparison_margin = float(
        np.min(rhs_magnitudes - comparison @ magnitudes)
    )
    h_result = h_matrix_certificate(matrix)
    inverse_bound_margin = np.inf
    if h_result.is_certified and comparison.shape[0] == comparison.shape[1]:
        try:
            inverse_bound = np.linalg.solve(comparison, rhs_magnitudes)
            inverse_bound_margin = float(np.min(inverse_bound - magnitudes))
        except np.linalg.LinAlgError:
            inverse_bound_margin = np.inf
    m_result = interval_m_matrix_certificate(matrix)
    rhs_bounds = _endpoint_pairs(right_hand_side)
    sign_definite_rhs = _is_sign_definite(rhs_bounds, tolerance)
    hull_result = formal_hull_optimality_certificate(
        matrix, right_hand_side, distribution, tolerance=tolerance
    )
    return GaussSeidelBoundCertificate(
        comparison_matrix=comparison,
        comparison_margin=comparison_margin,
        inverse_bound_margin=inverse_bound_margin,
        h_matrix_certified=bool(h_result.is_certified),
        m_matrix_certified=bool(m_result.is_certified),
        sign_definite_rhs=bool(sign_definite_rhs),
        is_bound_certified=bool(
            comparison_margin >= -tolerance
            and h_result.is_certified
            and inverse_bound_margin >= -tolerance
        ),
        is_optimal_certified=bool(
            m_result.is_certified and sign_definite_rhs
            and hull_result.is_certified
            and refinement.is_certified
        ),
        is_certified=bool(
            refinement.is_certified and comparison_margin >= -tolerance
        ),
    )


def _point_matrix_product(preconditioner: np.ndarray, bounds: np.ndarray):
    """Multiply a point matrix by interval endpoint pairs."""
    positive = np.maximum(preconditioner, 0.0)
    negative = np.minimum(preconditioner, 0.0)
    if bounds.ndim == 2:
        lower = positive @ bounds[:, 0] + negative @ bounds[:, 1]
        upper = positive @ bounds[:, 1] + negative @ bounds[:, 0]
    else:
        lower = positive @ bounds[:, :, 0] + negative @ bounds[:, :, 1]
        upper = positive @ bounds[:, :, 1] + negative @ bounds[:, :, 0]
    return lower, upper


def preconditioning_extension_certificate(
    matrix: object,
    right_hand_side: object,
    preconditioner: object,
    distribution: Optional[object] = None,
    tolerance: float = 1e-9,
    sample_count: int = 20,
    seed: int = 6421,
) -> PreconditioningExtensionCertificate:
    """Certify theorem 10.5.1 and the contractivity condition 10.5.3."""
    matrix = as_interval_matrix(matrix)
    lam = np.asarray(preconditioner, dtype=np.float64)
    if lam.ndim != 2 or lam.shape[0] != lam.shape[1]:
        raise ValueError('preconditioner must be a square point matrix')
    if lam.shape[0] != matrix.shape[0]:
        raise ValueError('preconditioner order must match the system')
    if abs(np.linalg.det(lam)) <= tolerance:
        raise ValueError('preconditioner must be nonsingular')
    char_matrix, char_rhs, distribution = characteristic_system(
        matrix, right_hand_side, distribution
    )
    char_bounds = _endpoint_pairs(char_matrix).reshape(matrix.shape + (2,))
    lower_matrix, upper_matrix = _point_matrix_product(lam, char_bounds)
    transformed_matrix = _interval_matrix(lower_matrix, upper_matrix)
    rhs_lower, rhs_upper = _point_matrix_product(lam, _endpoint_pairs(char_rhs))
    transformed_rhs = _interval_vector(rhs_lower, rhs_upper)

    _, _, transformed_modulus = _formal_machinery(
        transformed_matrix, transformed_rhs
    )
    spectral_upper_bound = spectral_radius_upper_bound(
        transformed_modulus, tolerance
    )
    witnesses = _witness_points(
        matrix, right_hand_side, distribution, sample_count, seed, tolerance
    )
    failures = 0
    for point in witnesses:
        if not _characteristic_membership(
            char_matrix, char_rhs, point, tolerance
        ):
            continue
        if not _characteristic_membership(
            transformed_matrix, transformed_rhs, point, tolerance
        ):
            failures += 1
    is_contraction = bool(spectral_upper_bound < 1.0 - tolerance)
    is_inclusion = bool(witnesses and failures == 0)
    return PreconditioningExtensionCertificate(
        preconditioned_matrix=transformed_matrix,
        preconditioned_rhs=transformed_rhs,
        spectral_upper_bound=float(spectral_upper_bound),
        witness_count=len(witnesses),
        witness_failures=failures,
        is_contraction_certified=is_contraction,
        is_inclusion_certified=is_inclusion,
        is_certified=bool(is_inclusion and _is_finite_nonsingular(lam)),
    )


def _is_finite_nonsingular(matrix: np.ndarray) -> bool:
    """Report a finite, nonsingular numeric matrix."""
    return bool(
        np.isfinite(matrix).all()
        and np.linalg.matrix_rank(matrix) == matrix.shape[0]
    )


def naive_preconditioning_counterexample_certificate(
    matrix: object,
    right_hand_side: object,
    preconditioner: object,
    point: object,
    distribution: Optional[object] = None,
    tolerance: float = 1e-10,
) -> NaivePreconditioningCertificate:
    """Check a point against the original and naively transformed systems."""
    if distribution is None:
        from .ae_uncertainty import ae_distribution_from_kind
        distribution = ae_distribution_from_kind(
            UNITED_SOLUTION_SET, matrix.shape[1], matrix.shape[0]
        )
    matrix = as_interval_matrix(matrix)
    lam = np.asarray(preconditioner, dtype=np.float64)
    candidate = np.asarray(point, dtype=np.float64).reshape(-1)
    original_value = ae_recognition_functional(
        matrix, right_hand_side, distribution, candidate
    )
    rhs_lower, rhs_upper = _point_matrix_product(
        lam, _endpoint_pairs(right_hand_side)
    )
    transformed_matrix = _transform_interval_matrix(lam, matrix)
    transformed_rhs = _interval_vector(rhs_lower, rhs_upper)
    transformed_value = ae_recognition_functional(
        transformed_matrix, transformed_rhs, distribution, candidate
    )
    original_member = bool(original_value >= -tolerance)
    transformed_member = bool(transformed_value >= -tolerance)
    return NaivePreconditioningCertificate(
        point=candidate.copy(),
        original_member=original_member,
        preconditioned_member=transformed_member,
        is_counterexample=bool(original_member and not transformed_member),
    )


def _transform_interval_matrix(preconditioner: np.ndarray, matrix: object) -> object:
    """Multiply an interval matrix on the left by a point matrix."""
    pairs = _endpoint_pairs(matrix).reshape(matrix.shape + (2,))
    lower, upper = _point_matrix_product(preconditioner, pairs)
    result = [
        [Interval(float(lower[row, column]), float(upper[row, column]))
         for column in range(matrix.shape[1])]
        for row in range(matrix.shape[0])
    ]
    return asinterval(np.asarray(result, dtype=object))


def _nonlinear_parameter_samples(bounds: np.ndarray) -> List[np.ndarray]:
    """Enumerate parameter endpoints and their midpoint for nonlinear tests."""
    choices = []
    for lower, upper in bounds:
        choices.append((float(lower), float(upper), 0.5 * (lower + upper)))
    return [np.asarray(values, dtype=np.float64) for values in product(*choices)]


def _nonlinear_membership(
    expressions: Sequence[object],
    parameter_samples: Sequence[np.ndarray],
    rhs_pairs: np.ndarray,
    point: np.ndarray,
    kind: str,
    tolerance: float,
) -> bool:
    """Check sampled point membership in a nonlinear solution set."""
    sample_results = []
    for sample in parameter_samples:
        bindings = tuple(
            Interval(float(value), float(value)) for value in sample
        ) + tuple(
            Interval(float(value), float(value)) for value in point
        )
        values = []
        for expression in expressions:
            value = asinterval(expression.value_at(bindings))
            values.append((float(value.a), float(value.b)))
        sample_holds = True
        for index, ((lower, upper), (rhs_lower, rhs_upper)) in enumerate(
            zip(values, rhs_pairs)
        ):
            if kind == TOLERANCE_SOLUTION_SET:
                sample_holds = bool(
                    lower >= rhs_lower - tolerance
                    and upper <= rhs_upper + tolerance
                )
            elif kind == CONTROLLED_SOLUTION_SET:
                sample_holds = bool(
                    lower <= rhs_lower + tolerance
                    and upper >= rhs_upper - tolerance
                )
            else:
                sample_holds = bool(
                    lower <= rhs_upper + tolerance
                    and rhs_lower <= upper + tolerance
                )
            if not sample_holds:
                break
        sample_results.append(sample_holds)
    if kind == TOLERANCE_SOLUTION_SET:
        return bool(sample_results and all(sample_results))
    return bool(any(sample_results))


def nonlinear_external_certificate(
    expressions: object,
    parameter_bounds: object,
    right_hand_side: object,
    solution_set_kind: str = TOLERANCE_SOLUTION_SET,
    initial_box: Optional[object] = None,
    tolerance: float = 1e-10,
    maxiter: int = 200,
    sample_count: int = 12,
    seed: int = 6531,
) -> NonlinearExternalCertificate:
    """Finite formal-equation contract for the §10.6 nonlinear approach."""
    if solution_set_kind not in NONLINEAR_EXTERNAL_KINDS:
        raise ValueError(f'unknown solution set kind: {solution_set_kind}')
    if maxiter < 1:
        raise ValueError('maxiter must be positive')
    if sample_count < 0:
        raise ValueError('sample_count must be nonnegative')
    component_expressions = (
        (expressions,) if hasattr(expressions, 'value_at') else tuple(expressions)
    )
    parameters = _scalar_intervals(parameter_bounds, 'parameter bounds')
    rhs = _scalar_intervals(right_hand_side, 'right-hand side')
    if len(component_expressions) != rhs.shape[0]:
        raise ValueError('expression count must match the right-hand side')
    occurrences = _inspect_parameters(
        component_expressions, parameters.shape[0], len(component_expressions)
    )
    single_first_power = all(count <= 1 for count in occurrences)

    if initial_box is None:
        rhs_pairs = _endpoint_pairs(rhs)
        pad = 1.0 + 2.0 * np.max(np.abs(rhs_pairs))
        initial_box = _interval_vector(
            rhs_pairs[:, 0] - pad, rhs_pairs[:, 1] + pad
        )
    current = as_kaucher_array(initial_box)
    parameter_values = list(parameters.data.reshape(-1))
    dual_parameters = tuple(
        value.dual if solution_set_kind == TOLERANCE_SOLUTION_SET else value
        for value in parameter_values
    )
    rhs_components = rhs.data.reshape(-1)
    if solution_set_kind == CONTROLLED_SOLUTION_SET:
        rhs_components = [value.dual for value in rhs_components]
    rhs_values = tuple(as_kaucher_interval(value) for value in rhs_components)
    converged = False
    iterations = 0
    for iteration in range(1, maxiter + 1):
        bindings = dual_parameters + tuple(current.data.reshape(-1))
        evaluated = []
        for expression in component_expressions:
            value = expression.value_at(bindings)
            evaluated.append(as_kaucher_interval(asinterval(value)))
        updated = asinterval(np.asarray([
            KaucherArithmetic(float(value.a), float(value.b))
            for value in (
                evaluated[index] + rhs_values[index]
                for index in range(len(evaluated))
            )
        ], dtype=object))
        separation = _endpoint_difference(updated, current)
        current = updated
        iterations = iteration
        if separation <= tolerance:
            converged = True
            break
    residual_components = []
    bindings = dual_parameters + tuple(current.data.reshape(-1))
    for index, expression in enumerate(component_expressions):
        value = as_kaucher_interval(asinterval(expression.value_at(bindings)))
        residual_components.append(
            KaucherArithmetic(float(value.a), float(value.b)) + rhs_values[index]
        )
    residual = _endpoint_difference(
        current,
        asinterval(np.asarray(residual_components, dtype=object)),
    )
    solution_pairs = _kaucher_endpoints(current).reshape(-1, 2)
    is_proper = bool(
        np.all(solution_pairs[:, 0] <= solution_pairs[:, 1] + tolerance)
        and np.isfinite(solution_pairs).all()
    )

    generator = np.random.default_rng(seed)
    initial_pairs = _endpoint_pairs(initial_box)
    parameter_samples = _nonlinear_parameter_samples(_endpoint_pairs(parameters))
    witness_count = 0
    witness_failures = 0
    contraction_sample_passed = True
    for _ in range(sample_count):
        point = generator.uniform(initial_pairs[:, 0], initial_pairs[:, 1])
        if not _nonlinear_membership(
            component_expressions, parameter_samples, _endpoint_pairs(rhs),
            point, solution_set_kind, tolerance,
        ):
            continue
        witness_count += 1
        if not _point_in_box(point, solution_pairs, tolerance):
            witness_failures += 1
    contraction_sample_passed = bool(
        np.all(
            (solution_pairs[:, 1] - solution_pairs[:, 0])
            <= (initial_pairs[:, 1] - initial_pairs[:, 0]) + tolerance
        )
    )
    formal_solution = current if is_proper else None
    proper_solution = (
        _interval_vector(solution_pairs[:, 0], solution_pairs[:, 1])
        if is_proper else None
    )
    is_formal_solution = bool(converged and residual <= tolerance and is_proper)
    return NonlinearExternalCertificate(
        solution_set_kind=solution_set_kind,
        parameter_occurrences=occurrences,
        parameters_single_first_power=bool(single_first_power),
        formal_solution=formal_solution,
        proper_solution=proper_solution,
        iterations=iterations,
        converged=bool(converged),
        residual=float(residual),
        witness_count=witness_count,
        witness_failures=witness_failures,
        contraction_sample_passed=contraction_sample_passed,
        is_formal_solution=is_formal_solution,
        is_sample_consistent=bool(
            is_formal_solution
            and (single_first_power or solution_set_kind != TOLERANCE_SOLUTION_SET)
            and contraction_sample_passed
            and witness_count > 0 and witness_failures == 0
        ),
        is_certified=False,
    )


def _is_infeasible_status(status: str) -> bool:
    """Whether an LP solver reports an infeasible orthant."""
    return 'infeasible' in str(status).lower()


def _is_unresolved_status(status: str) -> bool:
    """Whether an LP solver returned a non-optimal status."""
    return str(status).lower() != 'optimal'


def ae_optimal_bound_certificate(
    matrix: object,
    right_hand_side: object,
    component: int,
    distribution: Optional[object] = None,
    initial_box: Optional[object] = None,
    tolerance: float = 1e-7,
) -> AeOptimalBoundCertificate:
    """Enumerate the orthant LPs (10.38)-(10.39) for one coordinate."""
    from .ae_uncertainty import ae_distribution_from_kind
    matrix = as_interval_matrix(matrix)
    dimension = matrix.shape[0]
    if not 0 <= component < dimension:
        raise ValueError('component index is outside the solution vector')
    if dimension > 8:
        raise ValueError('orthant enumeration is limited to dimension eight')
    if distribution is None:
        distribution = ae_distribution_from_kind(
            UNITED_SOLUTION_SET, dimension, dimension
        )
    decomposition = split_ae_parameters(matrix, right_hand_side, distribution)
    forall_lower, forall_upper, forall_b_lower, forall_b_upper = system_endpoints(
        decomposition.a_forall, decomposition.b_forall
    )
    exists_lower, exists_upper, exists_b_lower, exists_b_upper = system_endpoints(
        decomposition.a_exists, decomposition.b_exists
    )
    center_matrix, _, center_rhs, _ = center_radius_system(matrix, right_hand_side)
    exists_radius = (exists_upper - exists_lower) / 2.0
    forall_radius = (forall_upper - forall_lower) / 2.0
    radius_difference = exists_radius - forall_radius
    rhs_difference = (exists_b_upper - exists_b_lower) / 2.0 - (
        forall_b_upper - forall_b_lower
    ) / 2.0
    upper_char_rhs = center_rhs + rhs_difference
    lower_char_rhs = -center_rhs + rhs_difference

    box_constraints = None
    if initial_box is not None:
        box_pairs = _endpoint_pairs(initial_box)
        box_constraints = (
            np.vstack([-np.eye(dimension), np.eye(dimension)]),
            np.concatenate([-box_pairs[:, 0], box_pairs[:, 1]]),
        )

    lower_objective = np.zeros(dimension, dtype=np.float64)
    lower_objective[component] = 1.0
    upper_objective = -lower_objective.copy()
    lower_bound = np.inf
    upper_bound = -np.inf
    orthants_enumerated = 0
    orthants_feasible = 0
    orthants_unresolved = 0
    minimizers: List[np.ndarray] = []

    for signs in product((-1, 1), repeat=dimension):
        orthants_enumerated += 1
        sign_diagonal = np.diag(np.asarray(signs, dtype=np.float64))
        constraint_matrix = np.vstack([
            center_matrix - radius_difference @ sign_diagonal,
            -center_matrix - radius_difference @ sign_diagonal,
            -sign_diagonal,
        ])
        constraint_rhs = np.concatenate([
            upper_char_rhs, lower_char_rhs, np.zeros(dimension)
        ])
        if box_constraints is not None:
            constraint_matrix = np.vstack([
                constraint_matrix, box_constraints[0]
            ])
            constraint_rhs = np.concatenate([
                constraint_rhs, box_constraints[1]
            ])
        status, minimizer = solve_linear_objective(
            constraint_matrix, constraint_rhs, lower_objective
        )
        upper_status, upper_minimizer = solve_linear_objective(
            constraint_matrix, constraint_rhs, upper_objective
        )
        if status == 'optimal' and upper_status == 'optimal':
            orthants_feasible += 1
            for candidate, candidate_status in (
                (minimizer, status), (upper_minimizer, upper_status)
            ):
                if candidate is None or candidate_status != 'optimal':
                    continue
                if ae_recognition_functional(
                    matrix, right_hand_side, distribution, candidate
                ) < -tolerance:
                    orthants_unresolved += 1
                    continue
                minimizers.append(np.asarray(candidate, dtype=np.float64))
                lower_bound = min(lower_bound, float(candidate[component]))
                upper_bound = max(upper_bound, float(candidate[component]))
        elif _is_unresolved_status(status) or _is_unresolved_status(upper_status):
            if _is_infeasible_status(status) and _is_infeasible_status(upper_status):
                continue
            orthants_unresolved += 1
        else:
            orthants_unresolved += 1

    hull = None
    if minimizers:
        stacked = np.stack(minimizers, axis=0)
        hull = _interval_vector(stacked.min(axis=0), stacked.max(axis=0))
    witness_count = len(minimizers)
    witness_failures = sum(
        1 for candidate in minimizers
        if not _point_in_box(candidate, _endpoint_pairs(hull), tolerance)
    ) if hull is not None else 0
    is_finally = bool(
        orthants_unresolved == 0 and orthants_feasible > 0
        and witness_failures == 0 and np.isfinite(lower_bound)
        and np.isfinite(upper_bound)
    )
    return AeOptimalBoundCertificate(
        component=component,
        orthants_enumerated=orthants_enumerated,
        orthants_feasible=orthants_feasible,
        orthants_unresolved=orthants_unresolved,
        lower_bound=float(lower_bound),
        upper_bound=float(upper_bound),
        hull=hull,
        witness_count=witness_count,
        witness_failures=witness_failures,
        is_finally_guaranteed=is_finally,
        is_certified=bool(
            orthants_feasible > 0 and witness_failures == 0
            and np.isfinite(lower_bound) and np.isfinite(upper_bound)
        ),
    )
