"""Certificates for Shary §§6.4–6.6: tolerance solubility and correction.

The recognizing functional ``Tol`` of theorem 6.5.1 is evaluated on rectangular
systems.  Maximization uses ralgb5 and, for small dimensions, an exhaustive
enumeration of intersections of the affine pieces of ``Tol``.  A negative
computed maximum is reported as evidence, not as a proof of emptiness unless
an exhaustive enumeration was performed and its assumptions hold.
"""

from dataclasses import dataclass
from itertools import combinations, product
from typing import List, Optional, Sequence, Tuple

import numpy as np

from ..kernel.ralgb5 import ralgb5
from .ae_system_utils import point_array, rachek_chi
from .regularity import as_interval_matrix
from .solution_set_enumeration import as_interval_vector
from .tolerance_set_certificates import (
    is_tolerance_point,
    rectangular_endpoints,
    row_vertices,
)


@dataclass(frozen=True)
class CoarseEmptinessResult:
    """Contract for the sufficient emptiness condition of theorem 6.4.1."""

    witness_row: int
    chi_rhs: float
    maximum_chi_matrix: float
    incomparability_measure: float
    sampled_points_checked: int
    sampled_tolerance_points: int
    condition_holds: bool
    is_certified: bool


@dataclass(frozen=True)
class ToleranceFunctionalResult:
    """Maximization contract for the recognizing functional ``Tol``."""

    maximum_estimate: float
    maximizer: Tuple[float, ...]
    local_maximum: float
    enumeration_candidates: int
    enumeration_exhaustive: bool
    nonempty_witness: bool
    interior_witness: bool
    empty_evidence: bool
    is_certified: bool


@dataclass(frozen=True)
class RightHandSideCorrectionResult:
    """Uniform or scaled widening of the right-hand side (§6.6a)."""

    scaling: Tuple[float, ...]
    original_maximum: float
    required_radius: float
    applied_radius: float
    identity_checked_points: int
    identity_agreements: int
    corrected_point_verified: bool
    is_certified: bool


@dataclass(frozen=True)
class MatrixCorrectionResult:
    """Matrix narrowing certificate from (6.29)–(6.30)."""

    narrowing: Tuple[Tuple[float, ...], ...]
    row_weight_sums: Tuple[float, ...]
    maximum_narrowing: float
    allowed_narrowing: float
    functional_gain: float
    corrected_point_verified: bool
    is_certified: bool


def tolerance_functional(
    matrix: object, right_hand_side: object, point: object
) -> float:
    """Shary's recognizing functional ``Tol`` (theorem 6.5.1)."""
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    candidate = point_array(point, lower_a.shape[1])
    center_a = (lower_a + upper_a) / 2.0
    radius_a = (upper_a - lower_a) / 2.0
    center_b = (lower_b + upper_b) / 2.0
    radius_b = (upper_b - lower_b) / 2.0
    residual = (
        radius_b
        - radius_a @ np.abs(candidate)
        - np.abs(center_a @ candidate - center_b)
    )
    return float(np.min(residual))


def scaled_tolerance_functional(
    matrix: object, right_hand_side: object, point: object, scaling: Sequence[float]
) -> float:
    """The weighted recognizing functional (6.27)."""
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    candidate = point_array(point, lower_a.shape[1])
    weights = np.asarray(scaling, dtype=np.float64).reshape(-1)
    if weights.shape[0] != lower_a.shape[0] or np.any(weights <= 0.0):
        raise ValueError('scaling must contain one positive weight per row')
    center_a = (lower_a + upper_a) / 2.0
    radius_a = (upper_a - lower_a) / 2.0
    center_b = (lower_b + upper_b) / 2.0
    radius_b = (upper_b - lower_b) / 2.0
    residual = (
        radius_b - radius_a @ np.abs(candidate) - np.abs(center_a @ candidate - center_b)
    ) / weights
    return float(np.min(residual))


def _functional_and_subgradient(
    lower_a: np.ndarray,
    upper_a: np.ndarray,
    lower_b: np.ndarray,
    upper_b: np.ndarray,
    candidate: np.ndarray,
) -> Tuple[float, np.ndarray]:
    center_a = (lower_a + upper_a) / 2.0
    radius_a = (upper_a - lower_a) / 2.0
    center_b = (lower_b + upper_b) / 2.0
    radius_b = (upper_b - lower_b) / 2.0
    residual = (
        radius_b
        - radius_a @ np.abs(candidate)
        - np.abs(center_a @ candidate - center_b)
    )
    active = int(np.argmin(residual))
    deviation = center_a[active] @ candidate - center_b[active]
    sign_deviation = np.sign(deviation)
    if sign_deviation == 0.0:
        sign_deviation = 1.0
    gradient = (
        -sign_deviation * center_a[active]
        + radius_a[active] * np.sign(candidate)
    )
    return float(residual[active]), gradient


def _affine_pieces(
    lower_a: np.ndarray, upper_a: np.ndarray, lower_b: np.ndarray, upper_b: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """Affine functions whose pointwise minimum equals ``Tol``."""
    center_a = (lower_a + upper_a) / 2.0
    radius_a = (upper_a - lower_a) / 2.0
    center_b = (lower_b + upper_b) / 2.0
    radius_b = (upper_b - lower_b) / 2.0
    coefficient_rows: List[np.ndarray] = []
    constant_terms: List[float] = []
    vertices = row_vertices(lower_a, upper_a)
    for row in range(lower_a.shape[0]):
        for point_vertex in vertices[row]:
            for sign in (1.0, -1.0):
                coefficient_rows.append(sign * point_vertex)
                constant_terms.append(float(radius_b[row] - sign * center_b[row]))
    return np.asarray(coefficient_rows), np.asarray(constant_terms)


def _enumerate_functional_maximum(
    coefficients: np.ndarray, constants: np.ndarray, maximum_combinations: int
) -> Tuple[float, Optional[np.ndarray], int, bool]:
    from math import comb

    dimension = coefficients.shape[1]
    count = coefficients.shape[0]
    # The linear program is max t subject to t <= L_i(x).  Its vertices are
    # determined by dimension + 1 active affine pieces.
    requested = comb(count, dimension + 1)
    if requested > maximum_combinations:
        return -np.inf, None, 0, False
    best_value = -np.inf
    best_point: Optional[np.ndarray] = None
    examined = 0
    for indices in combinations(range(count), dimension + 1):
        index_list = list(indices)
        system = np.column_stack(
            (coefficients[index_list], -np.ones(dimension + 1))
        )
        if abs(np.linalg.det(system)) <= 1e-12:
            continue
        solution = np.linalg.solve(system, -constants[index_list])
        candidate = solution[:dimension]
        candidate_value = float(solution[dimension])
        attainable = float(np.min(coefficients @ candidate + constants))
        examined += 1
        if candidate_value <= attainable + 1e-9 and candidate_value > best_value:
            best_value = candidate_value
            best_point = candidate
    return best_value, best_point, examined, True


def coarse_emptiness_certificate(
    matrix: object,
    right_hand_side: object,
    sample_count: int = 8,
    seed: int = 6405,
    tolerance: float = 1e-12,
) -> CoarseEmptinessResult:
    """Check theorem 6.4.1's sufficient emptiness row condition."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    chi_b = np.asarray(
        [rachek_chi(lower_b[i], upper_b[i], tolerance) for i in range(lower_b.shape[0])]
    )
    row_conditions = []
    for row in range(lower_a.shape[0]):
        row_chi = [
            rachek_chi(lower_a[row, column], upper_a[row, column], tolerance)
            for column in range(lower_a.shape[1])
            if abs(upper_a[row, column] - lower_a[row, column]) > tolerance
        ]
        if row_chi:
            row_conditions.append((row, max(row_chi), chi_b[row]))
    witness_row = -1
    maximum_chi = -np.inf
    rhs_chi = -np.inf
    for row, matrix_chi, rhs_value in row_conditions:
        if rhs_value > 0.0 and matrix_chi < rhs_value:
            witness_row = row
            maximum_chi = matrix_chi
            rhs_chi = rhs_value
            break
    condition_holds = witness_row >= 0
    row_maxima = np.asarray(
        [
            max([value for r, value, _ in row_conditions if r == row], default=-np.inf)
            for row in range(lower_a.shape[0])
        ]
    )
    incomparability = float(np.min(chi_b - row_maxima)) if row_conditions else -np.inf
    generator = np.random.default_rng(seed)
    tolerance_points = 0
    for _ in range(sample_count):
        candidate = generator.uniform(-5.0, 5.0, size=lower_a.shape[1])
        if is_tolerance_point(matrix, right_hand_side, candidate, tolerance):
            tolerance_points += 1
    return CoarseEmptinessResult(
        witness_row=witness_row,
        chi_rhs=float(rhs_chi),
        maximum_chi_matrix=float(maximum_chi),
        incomparability_measure=incomparability,
        sampled_points_checked=sample_count,
        sampled_tolerance_points=tolerance_points,
        condition_holds=condition_holds,
        is_certified=bool(condition_holds and tolerance_points == 0),
    )


def tolerance_functional_certificate(
    matrix: object,
    right_hand_side: object,
    initial_guess: Optional[object] = None,
    maximum_combinations: int = 20000,
    maxiter: int = 600,
    tolerance: float = 1e-10,
) -> ToleranceFunctionalResult:
    """Maximize ``Tol`` and report the conclusions that are actually witnessed."""
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[1]
    start = (
        np.zeros(dimension, dtype=np.float64)
        if initial_guess is None
        else point_array(initial_guess, dimension)
    )

    def calcfg(candidate: np.ndarray) -> Tuple[float, np.ndarray]:
        value, gradient = _functional_and_subgradient(
            lower_a, upper_a, lower_b, upper_b, np.asarray(candidate)
        )
        return -value, -gradient

    refined_x, refined_f, _, _, _ = ralgb5(calcfg, start, maxiter=maxiter)
    local_point = np.asarray(refined_x, dtype=np.float64).reshape(-1)
    local_maximum = float(-refined_f)
    coefficients, constants = _affine_pieces(lower_a, upper_a, lower_b, upper_b)
    enumerated, enumerated_point, examined, exhaustive = _enumerate_functional_maximum(
        coefficients, constants, maximum_combinations
    )
    if enumerated_point is not None and enumerated > local_maximum:
        best_point = np.asarray(enumerated_point, dtype=np.float64).reshape(-1)
        best_value = enumerated
    else:
        best_point = local_point
        best_value = local_maximum
    verified = is_tolerance_point(matrix, right_hand_side, best_point, tolerance)
    return ToleranceFunctionalResult(
        maximum_estimate=float(best_value),
        maximizer=tuple(float(value) for value in best_point),
        local_maximum=float(local_maximum),
        enumeration_candidates=examined,
        enumeration_exhaustive=exhaustive,
        nonempty_witness=verified,
        interior_witness=bool(best_value > tolerance and verified),
        empty_evidence=bool(best_value < -tolerance and exhaustive),
        is_certified=bool(verified),
    )


def right_hand_side_correction_certificate(
    matrix: object,
    right_hand_side: object,
    maximizer: object,
    maximum: float,
    radius: Optional[float] = None,
    scaling: Optional[Sequence[float]] = None,
    tolerance: float = 1e-10,
) -> RightHandSideCorrectionResult:
    """Verify the shift identity for uniform or scaled right-hand widening."""
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    rows = lower_a.shape[0]
    if scaling is None:
        weights = np.ones(rows, dtype=np.float64)
    else:
        weights = np.asarray(scaling, dtype=np.float64).reshape(-1)
        if weights.shape[0] != rows or np.any(weights <= 0.0):
            raise ValueError('scaling must contain one positive weight per row')
    applied = abs(maximum) if radius is None else float(radius)
    if applied < 0.0:
        raise ValueError('radius must be nonnegative')
    from ..kernel.real_intervals import Interval

    corrected_b = Interval(
        np.column_stack((lower_b - applied * weights, upper_b + applied * weights))
    )
    candidate = point_array(maximizer, lower_a.shape[1])
    original_values = []
    corrected_values = []
    from ..kernel.real_intervals import Interval

    corrected_matrix = as_interval_matrix(
        np.frompyfunc(lambda low, high: Interval(low, high), 2, 1)(lower_a, upper_a)
    )
    for point in (candidate, candidate + 0.1, candidate - 0.25):
        if scaling is None:
            before = tolerance_functional(matrix, right_hand_side, point)
            after = tolerance_functional(corrected_matrix, corrected_b, point)
        else:
            before = scaled_tolerance_functional(matrix, right_hand_side, point, weights)
            after = scaled_tolerance_functional(corrected_matrix, corrected_b, point, weights)
        original_values.append(before)
        corrected_values.append(after)
    agreements = sum(
        abs(after - before - applied) <= 1e-9
        for before, after in zip(original_values, corrected_values)
    )
    verified = is_tolerance_point(corrected_matrix, corrected_b, candidate, tolerance)
    return RightHandSideCorrectionResult(
        scaling=tuple(float(value) for value in weights),
        original_maximum=float(maximum),
        required_radius=float(max(0.0, -maximum)),
        applied_radius=applied,
        identity_checked_points=len(original_values),
        identity_agreements=agreements,
        corrected_point_verified=bool(verified),
        is_certified=bool(
            agreements == len(original_values)
            and (maximum >= -tolerance or (applied >= -maximum and verified))
        ),
    )


def matrix_correction_certificate(
    matrix: object,
    right_hand_side: object,
    maximizer: object,
    maximum: float,
    narrowing: float,
    tolerance: float = 1e-10,
) -> MatrixCorrectionResult:
    """Check (6.29)–(6.30) and the resulting gain in ``Tol``."""
    if narrowing < 0.0:
        raise ValueError('narrowing must be nonnegative')
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    center = point_array(maximizer, lower_a.shape[1])
    radius_a = (upper_a - lower_a) / 2.0
    weights = np.abs(center)
    totals = radius_a @ weights
    allowed = float(np.min(totals))
    if narrowing > allowed + tolerance:
        raise ValueError('narrowing exceeds the weighted row capacity')
    e_matrix = np.zeros_like(center_a := (lower_a + upper_a) / 2.0)
    for row in range(lower_a.shape[0]):
        capacity = totals[row]
        if capacity <= tolerance:
            continue
        for column in range(lower_a.shape[1]):
            e_matrix[row, column] = (
                narrowing * radius_a[row, column] * weights[column] / capacity
            )
    row_sums = e_matrix @ weights
    maximum_narrowing = float(np.max(e_matrix)) if e_matrix.size else 0.0
    corrected_lower = lower_a + e_matrix
    corrected_upper = upper_a - e_matrix
    from ..kernel.real_intervals import Interval

    corrected_matrix = as_interval_matrix(
        np.frompyfunc(lambda low, high: Interval(low, high), 2, 1)(
            corrected_lower, corrected_upper
        )
    )
    before = tolerance_functional(matrix, right_hand_side, center)
    after = tolerance_functional(corrected_matrix, right_hand_side, center)
    gain = after - before
    verified = is_tolerance_point(
        corrected_matrix, right_hand_side, center, tolerance
    )
    return MatrixCorrectionResult(
        narrowing=tuple(tuple(float(value) for value in row) for row in e_matrix),
        row_weight_sums=tuple(float(value) for value in row_sums),
        maximum_narrowing=maximum_narrowing,
        allowed_narrowing=allowed,
        functional_gain=float(gain),
        corrected_point_verified=bool(verified),
        is_certified=bool(
            np.all(e_matrix <= radius_a + tolerance)
            and np.all(np.abs(row_sums - narrowing) <= 1e-9)
            and abs(gain - narrowing) <= 1e-9
            and (maximum >= -tolerance or (narrowing >= -maximum and verified))
        ),
    )
