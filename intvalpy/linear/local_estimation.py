"""Local estimating procedures for interval linear systems (Shary §7.8).

Definition 7.8.1 requires a local estimating procedure ``LocEst(A, b, z)`` to

1. cover every point of the united solution set that lies in the box ``z``;
2. be monotone with respect to inclusion of the restricting box ``z``.

§7.8 builds such procedures from a global enclosure method. The simplest
construction intersects the final enclosure with ``z``; the propagated one
intersects every intermediate component with ``z`` before it is reused. This
module implements both constructions for the interval Gauss elimination of
§7.2 and returns certificates for the two defining conditions. Optimality is
measured against the exact interval hull of ``Xi(A, b) ∩ z``, which is
available in closed form for diagonal interval matrices.
"""

from dataclasses import dataclass
from itertools import product
from typing import Callable, Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval, intersection
from ..kernel.real_intervals import Interval
from ..interval_estimation import (
    EXCESS_WIDTH_METRIC,
    EXTERNAL_ESTIMATION,
    HAUSDORFF_METRIC,
    OptimalityCertificate,
    estimation_error,
    external_optimality_certificate,
)
from .Gauss import Gauss
from .regularity import as_interval_matrix


__all__ = [
    'SIMPLE_LOCAL_ESTIMATION',
    'PROPAGATED_LOCAL_ESTIMATION',
    'LOCAL_ESTIMATION_MODES',
    'LocEstResult',
    'LocalEstimationCertificate',
    'LocalOptimalityCertificate',
    'local_estimation_simple',
    'local_estimation_propagated',
    'local_estimation',
    'verify_local_estimation',
    'diagonal_local_hull',
    'local_optimality_certificate',
]

SIMPLE_LOCAL_ESTIMATION = 'simple'
PROPAGATED_LOCAL_ESTIMATION = 'propagated'
LOCAL_ESTIMATION_MODES = (SIMPLE_LOCAL_ESTIMATION, PROPAGATED_LOCAL_ESTIMATION)

MAX_SAMPLED_VERTEX_SYSTEMS = 4096


@dataclass(frozen=True)
class LocEstResult:
    """Outcome of a local estimating procedure on the restricting box."""

    enclosure: Optional[object]
    is_empty: bool
    mode: str
    empty_component: Optional[int] = None

    def __post_init__(self):
        if self.mode not in LOCAL_ESTIMATION_MODES:
            raise ValueError(f'unknown local estimation mode: {self.mode}')
        if self.is_empty and self.enclosure is not None:
            raise ValueError('an empty result cannot carry an enclosure')
        if not self.is_empty and self.enclosure is None:
            raise ValueError('a nonempty result must carry an enclosure')
        if self.empty_component is not None and not self.is_empty:
            raise ValueError('empty_component only applies to an empty result')


@dataclass(frozen=True)
class LocalEstimationCertificate:
    """Checks of the two conditions (7.64)--(7.65) of Definition 7.8.1."""

    mode: str
    is_inclusion_certified: bool
    is_monotone: bool
    sampled_solutions: int
    is_vacuous: bool

    def __post_init__(self):
        if self.mode not in LOCAL_ESTIMATION_MODES:
            raise ValueError(f'unknown local estimation mode: {self.mode}')
        if self.sampled_solutions < 0:
            raise ValueError('sample count cannot be negative')


@dataclass(frozen=True)
class LocalOptimalityCertificate:
    """Distance of a local enclosure from the exact restricted solution hull."""

    is_optimal: bool
    excess_width: float
    hausdorff_error: float
    tolerance: float

    def __post_init__(self):
        if self.tolerance < 0.0:
            raise ValueError('tolerance must be nonnegative')


def _as_box(values: object) -> object:
    """Normalize a scalar interval or an interval vector to a vector."""
    vector = asinterval(values)
    if vector.ndim == 0:
        return asinterval([vector])
    if vector.ndim != 1:
        raise ValueError('a local estimation box must be one-dimensional')
    return vector


def _endpoints(box: object) -> Tuple[np.ndarray, np.ndarray]:
    # Per-component access avoids the integer dtype that ``ArrayInterval.b``
    # inherits when every upper endpoint in the input is an integer.
    lower = np.array([float(box[index].a) for index in range(len(box))])
    upper = np.array([float(box[index].b) for index in range(len(box))])
    if lower.shape != upper.shape or lower.size == 0:
        raise ValueError('a local estimation box must be nonempty')
    if np.any(np.isnan(lower)) or np.any(np.isnan(upper)):
        raise ValueError('empty intervals cannot restrict a local estimate')
    if np.any(lower > upper):
        raise ValueError('a restricting box must contain only proper intervals')
    return lower, upper


def _is_empty(value: object) -> bool:
    endpoints = np.asarray(value.a, dtype=np.float64)
    return bool(np.any(np.isnan(endpoints)))


def _validate_system(matrix: object, right_hand_side: object, box: object):
    interval_matrix = as_interval_matrix(matrix)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('local estimation requires a square interval matrix')
    rhs = _as_box(right_hand_side)
    restricting_box = _as_box(box)
    dimension = interval_matrix.shape[0]
    if rhs.shape[0] != dimension or restricting_box.shape[0] != dimension:
        raise ValueError('right-hand side and restricting box must match the matrix')
    _endpoints(rhs)
    lower, upper = _endpoints(restricting_box)
    return interval_matrix, rhs, restricting_box, lower, upper


def _gauss_forward_elimination(matrix: object, right_hand_side: object):
    """Forward step of the interval Gauss method from §7.2."""
    reduced_matrix = matrix.copy()
    reduced_rhs = right_hand_side.copy()
    dimension = reduced_matrix.shape[0]
    for column in range(dimension - 1):
        pivot_magnitude = reduced_matrix[column:, column].mig
        pivot = int(np.argmax(pivot_magnitude)) + column
        if float(pivot_magnitude[pivot - column]) <= 0.0:
            raise ValueError('all candidate pivots contain zero')
        if pivot != column:
            reduced_matrix[[column, pivot], column:] = reduced_matrix[
                [pivot, column], column:
            ]
            reduced_rhs[[column, pivot]] = reduced_rhs[[pivot, column]]
        factors = reduced_matrix[column + 1 :, column] / reduced_matrix[column, column]
        reduced_matrix[column + 1 :, column + 1 :] = (
            reduced_matrix[column + 1 :, column + 1 :]
            - factors * reduced_matrix[column, column + 1 :]
        )
        reduced_rhs[column + 1 :] = (
            reduced_rhs[column + 1 :] - factors * reduced_rhs[column]
        )
    return reduced_matrix, reduced_rhs


def local_estimation_simple(
    matrix: object,
    right_hand_side: object,
    box: object,
    enclosure: Callable = Gauss,
) -> LocEstResult:
    """Construction (7.66): intersect a global enclosure with ``z`` at the end."""
    interval_matrix, rhs, restricting_box, _, _ = _validate_system(
        matrix, right_hand_side, box
    )
    global_enclosure = _as_box(enclosure(interval_matrix, rhs))
    if global_enclosure.shape[0] != restricting_box.shape[0]:
        raise ValueError('enclosure dimension must match the restricting box')
    local_box = intersection(global_enclosure, restricting_box)
    if _is_empty(local_box):
        return LocEstResult(None, True, SIMPLE_LOCAL_ESTIMATION)
    return LocEstResult(local_box, False, SIMPLE_LOCAL_ESTIMATION)


def local_estimation_propagated(
    matrix: object,
    right_hand_side: object,
    box: object,
) -> LocEstResult:
    """Propagate each intersection with ``z`` through the Gauss back substitution."""
    interval_matrix, rhs, restricting_box, _, _ = _validate_system(
        matrix, right_hand_side, box
    )
    reduced_matrix, reduced_rhs = _gauss_forward_elimination(interval_matrix, rhs)
    dimension = interval_matrix.shape[0]
    estimate = asinterval([0.0] * dimension)
    for component in range(dimension - 1, -1, -1):
        tail = reduced_matrix[component, component:] * estimate[component:]
        numerator = reduced_rhs[component] - sum(tail)
        candidate = numerator / reduced_matrix[component, component]
        restricted = intersection(candidate, restricting_box[component])
        if _is_empty(restricted):
            return LocEstResult(
                None, True, PROPAGATED_LOCAL_ESTIMATION, component
            )
        estimate[component] = restricted
    return LocEstResult(estimate, False, PROPAGATED_LOCAL_ESTIMATION)


def local_estimation(
    matrix: object,
    right_hand_side: object,
    box: object,
    mode: str = PROPAGATED_LOCAL_ESTIMATION,
    enclosure: Callable = Gauss,
) -> LocEstResult:
    """Dispatch to the simple or propagated local estimating procedure."""
    if mode == SIMPLE_LOCAL_ESTIMATION:
        return local_estimation_simple(matrix, right_hand_side, box, enclosure)
    if mode == PROPAGATED_LOCAL_ESTIMATION:
        return local_estimation_propagated(matrix, right_hand_side, box)
    raise ValueError(f'unknown local estimation mode: {mode}')


def _vertex_solutions(matrix: object, rhs: object) -> np.ndarray:
    """Solve every point system obtained from interval matrix and rhs endpoints."""
    center_matrix = np.asarray(matrix.mid, dtype=np.float64)
    radius_matrix = np.asarray(matrix.rad, dtype=np.float64)
    center_rhs = np.asarray(rhs.mid, dtype=np.float64)
    radius_rhs = np.asarray(rhs.rad, dtype=np.float64)
    dimension = center_matrix.shape[0]
    sample_count = 2 ** (dimension * dimension + dimension)
    if sample_count > MAX_SAMPLED_VERTEX_SYSTEMS:
        raise ValueError('vertex sampling is limited to small systems')

    solutions = []
    for matrix_signs in product((-1.0, 1.0), repeat=dimension * dimension):
        point_matrix = center_matrix + np.asarray(matrix_signs).reshape(
            dimension, dimension
        ) * radius_matrix
        for rhs_signs in product((-1.0, 1.0), repeat=dimension):
            point_rhs = center_rhs + np.asarray(rhs_signs) * radius_rhs
            try:
                solutions.append(np.linalg.solve(point_matrix, point_rhs))
            except np.linalg.LinAlgError:
                continue
    return np.asarray(solutions, dtype=np.float64).reshape(-1, dimension)


def _enlarged_box(lower: np.ndarray, upper: np.ndarray, amount: float) -> object:
    if amount < 0.0:
        raise ValueError('box enlargement must be nonnegative')
    return asinterval(
        [
            Interval(float(low - amount), float(high + amount))
            for low, high in zip(lower, upper)
        ]
    )


def _enclosure_covers(result: LocEstResult, points: np.ndarray, tolerance: float) -> bool:
    lower, upper = _endpoints(result.enclosure)
    return bool(
        np.all(lower <= points.min(axis=0) + tolerance)
        and np.all(upper >= points.max(axis=0) - tolerance)
    )


def _enclosure_subset(first: LocEstResult, second: LocEstResult, tolerance: float) -> bool:
    if first.is_empty:
        return True
    if second.is_empty:
        return False
    first_lower, first_upper = _endpoints(first.enclosure)
    second_lower, second_upper = _endpoints(second.enclosure)
    return bool(
        np.all(second_lower <= first_lower + tolerance)
        and np.all(second_upper >= first_upper - tolerance)
    )


def verify_local_estimation(
    matrix: object,
    right_hand_side: object,
    box: object,
    result: LocEstResult,
    tolerance: float = 1e-9,
    enlargement: float = 0.1,
    enclosure: Callable = Gauss,
) -> LocalEstimationCertificate:
    """Check (7.64) on vertex solutions and (7.65) on an enlarged box."""
    interval_matrix, rhs, restricting_box, lower, upper = _validate_system(
        matrix, right_hand_side, box
    )
    if tolerance < 0.0:
        raise ValueError('tolerance must be nonnegative')
    larger_box = _enlarged_box(lower, upper, enlargement)
    larger_result = local_estimation(
        interval_matrix, rhs, larger_box, result.mode, enclosure
    )
    is_monotone = _enclosure_subset(result, larger_result, tolerance)

    if result.is_empty:
        return LocalEstimationCertificate(
            result.mode, True, is_monotone, 0, False
        )

    solutions = _vertex_solutions(interval_matrix, rhs)
    inside = np.all(
        (solutions >= lower - tolerance) & (solutions <= upper + tolerance), axis=1
    )
    restricted_solutions = solutions[inside]
    is_inclusion_certified = True
    if restricted_solutions.size:
        is_inclusion_certified = _enclosure_covers(
            result, restricted_solutions, tolerance
        )
    return LocalEstimationCertificate(
        mode=result.mode,
        is_inclusion_certified=is_inclusion_certified,
        is_monotone=is_monotone,
        sampled_solutions=int(restricted_solutions.shape[0]),
        is_vacuous=restricted_solutions.size == 0,
    )


def diagonal_local_hull(matrix: object, rhs: object, box: object) -> object:
    """Exact hull of ``Xi(A, b) ∩ z`` for a diagonal interval matrix."""
    interval_matrix, interval_rhs, restricting_box, _, _ = _validate_system(
        matrix, rhs, box
    )
    dimension = interval_matrix.shape[0]
    solution_intervals = []
    for index in range(dimension):
        for other in range(dimension):
            if other == index:
                continue
            off_diagonal = interval_matrix[index, other]
            if (
                abs(float(off_diagonal.a)) > 1e-12
                or abs(float(off_diagonal.b)) > 1e-12
            ):
                raise ValueError('the exact hull is known only for diagonal matrices')
        diagonal = interval_matrix[index, index]
        if float(diagonal.a) <= 0.0 <= float(diagonal.b):
            raise ValueError('a diagonal interval contains zero')
        quotient = interval_rhs[index] / diagonal
        solution_intervals.append(intersection(quotient, restricting_box[index]))
    return asinterval(solution_intervals)


def local_optimality_certificate(
    matrix: object,
    rhs: object,
    box: object,
    result: LocEstResult,
    exact_hull: Optional[object] = None,
    tolerance: float = 1e-12,
) -> LocalOptimalityCertificate:
    """Compare a local enclosure with the exact restricted solution hull."""
    if result.is_empty:
        raise ValueError('an empty local estimate has no optimality certificate')
    if exact_hull is None:
        exact_hull = diagonal_local_hull(matrix, rhs, box)
    exact_hull = _as_box(exact_hull)
    optimality: OptimalityCertificate = external_optimality_certificate(
        exact_hull, result.enclosure, tolerance
    )
    excess_width = estimation_error(
        exact_hull,
        result.enclosure,
        EXCESS_WIDTH_METRIC,
        EXTERNAL_ESTIMATION,
    )
    hausdorff_error = estimation_error(
        exact_hull, result.enclosure, HAUSDORFF_METRIC
    )
    return LocalOptimalityCertificate(
        is_optimal=optimality.is_optimal,
        excess_width=excess_width,
        hausdorff_error=hausdorff_error,
        tolerance=tolerance,
    )
