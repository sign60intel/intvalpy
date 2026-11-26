"""Certificates for Shary §5.4 controlled solution sets."""

from dataclasses import dataclass
from typing import List, Sequence, Tuple

import numpy as np

from .ae_system_utils import (
    center_radius_system,
    interval_endpoints,
    point_array,
    rachek_chi,
    system_endpoints,
)
from .regularity import as_interval_matrix
from .solution_set_enumeration import as_interval_vector


@dataclass(frozen=True)
class LakeevNoskovResult:
    """Check of the decomposition characterization (5.31)."""

    candidate: np.ndarray
    positive_part: np.ndarray
    negative_part: np.ndarray
    decomposition_residual: float
    complementarity_residual: float
    lower_inclusion_margin: np.ndarray
    upper_inclusion_margin: np.ndarray
    is_certified: bool


@dataclass(frozen=True)
class ControlledMidpointResult:
    """Sufficient Rachek-narrowness criterion of theorem 5.4.2."""

    midpoint_solution: np.ndarray
    narrowness_margin: float
    minimum_row_margin: np.ndarray
    midpoint_controlled: bool
    is_certified: bool


@dataclass(frozen=True)
class ControlledOrthantEmptinessResult:
    """Orthants excluded by theorem 5.4.3."""

    excluded_orthants: List[Tuple[int, ...]]
    qualifying_rows: Tuple[int, ...]
    sampled_points_checked: int
    sampled_points_in_excluded_orthants: int
    is_certified: bool


@dataclass(frozen=True)
class FormalIntersectionResult:
    """Points common to controlled and tolerance sets via (5.36)."""

    midpoint_solutions: Tuple[np.ndarray, ...]
    formal_solutions: Tuple[np.ndarray, ...]
    maximum_endpoint_error: float
    is_certified: bool


def is_controlled_solution(
    matrix: object, right_hand_side: object, point: object, tolerance: float = 1e-12
) -> bool:
    """Check ``A · x ⊇ b``, the controlled-set characterization (5.30)."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(
        matrix, right_hand_side
    )
    dimension = lower_a.shape[0]
    candidate = point_array(point, dimension)
    product_lower = lower_a @ np.maximum(candidate, 0.0) - upper_a @ np.maximum(-candidate, 0.0)
    product_upper = upper_a @ np.maximum(candidate, 0.0) - lower_a @ np.maximum(-candidate, 0.0)
    return bool(
        np.all(product_lower <= lower_b + tolerance)
        and np.all(product_upper >= upper_b - tolerance)
    )


def lakeev_noskov_decomposition_certificate(
    matrix: object,
    right_hand_side: object,
    positive_part: object,
    negative_part: object,
    tolerance: float = 1e-12,
) -> LakeevNoskovResult:
    """Verify the complementarity decomposition of theorem 5.4.1."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(
        matrix, right_hand_side
    )
    dimension = lower_a.shape[0]
    first = point_array(positive_part, dimension, 'positive_part')
    second = point_array(negative_part, dimension, 'negative_part')
    candidate = first - second
    decomposition_residual = 0.0
    complementarity_residual = float(first @ second)
    product_lower = lower_a @ first - upper_a @ second
    product_upper = upper_a @ first - lower_a @ second
    lower_margin = lower_b - product_lower
    upper_margin = product_upper - upper_b
    is_certified = bool(
        np.all(first >= -tolerance)
        and np.all(second >= -tolerance)
        and complementarity_residual <= tolerance
        and np.all(lower_margin >= -tolerance)
        and np.all(upper_margin >= -tolerance)
        and decomposition_residual <= tolerance
    )
    return LakeevNoskovResult(
        candidate=candidate,
        positive_part=first,
        negative_part=second,
        decomposition_residual=decomposition_residual,
        complementarity_residual=complementarity_residual,
        lower_inclusion_margin=lower_margin,
        upper_inclusion_margin=upper_margin,
        is_certified=is_certified,
    )


def controlled_midpoint_certificate(
    matrix: object,
    right_hand_side: object,
    point: object,
    tolerance: float = 1e-12,
) -> ControlledMidpointResult:
    """Check the O(mn) sufficient condition of theorem 5.4.2."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(
        matrix, right_hand_side
    )
    dimension = lower_a.shape[0]
    candidate = point_array(point, dimension, 'midpoint_solution')
    center_a, radius_a, center_b, radius_b = center_radius_system(
        matrix, right_hand_side
    )
    midpoint_residual = center_a @ candidate - center_b
    if np.max(np.abs(midpoint_residual)) > tolerance:
        raise ValueError('the supplied point is not a solution of the midpoint system')

    row_margins = np.empty(dimension)
    maximum_coefficient_narrowness = np.empty(dimension)
    right_narrowness = np.empty(dimension)
    for row in range(dimension):
        coefficients = [
            rachek_chi(lower_a[row, column], upper_a[row, column], tolerance)
            for column in range(dimension)
            if abs(lower_a[row, column]) > tolerance
            or abs(upper_a[row, column]) > tolerance
        ]
        if not coefficients:
            raise ValueError('theorem 5.4.2 requires a nonzero coefficient in each row')
        coefficient_narrowness = max(coefficients)
        rhs_narrowness = rachek_chi(lower_b[row], upper_b[row], tolerance)
        maximum_coefficient_narrowness[row] = coefficient_narrowness
        right_narrowness[row] = rhs_narrowness
        row_margins[row] = rhs_narrowness - coefficient_narrowness

    midpoint_controlled = is_controlled_solution(
        matrix, right_hand_side, candidate, tolerance
    )
    is_certified = bool(
        np.all(np.isfinite(maximum_coefficient_narrowness))
        and np.all(np.isfinite(right_narrowness))
        and np.all(maximum_coefficient_narrowness > -1.0 + tolerance)
        and np.all(row_margins >= -tolerance)
        and midpoint_controlled
    )
    return ControlledMidpointResult(
        midpoint_solution=candidate,
        narrowness_margin=float(np.min(row_margins)),
        minimum_row_margin=row_margins,
        midpoint_controlled=midpoint_controlled,
        is_certified=is_certified,
    )


def controlled_orthant_emptiness_certificate(
    matrix: object,
    right_hand_side: object,
    sample_count: int = 48,
    seed: int = 5527,
    tolerance: float = 1e-12,
) -> ControlledOrthantEmptinessResult:
    """Verify theorem 5.4.3 and sample its excluded orthants."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    lower_a, upper_a, lower_b, upper_b = system_endpoints(
        matrix, right_hand_side
    )
    dimension = lower_a.shape[0]
    excluded: List[Tuple[int, ...]] = []
    qualifying_rows: List[int] = []
    for row in range(dimension):
        right_narrowness = rachek_chi(lower_b[row], upper_b[row], tolerance)
        if right_narrowness < 0.0 or not np.isfinite(right_narrowness):
            continue
        narrowness_values = []
        for column in range(dimension):
            if (
                abs(lower_a[row, column]) <= tolerance
                and abs(upper_a[row, column]) <= tolerance
            ):
                continue
            narrowness_values.append(
                rachek_chi(lower_a[row, column], upper_a[row, column], tolerance)
            )
        if not narrowness_values:
            continue
        if min(narrowness_values) > right_narrowness + tolerance:
            qualifying_rows.append(row)
            signs = tuple(
                1 if lower_a[row, column] + upper_a[row, column] > 0.0 else -1
                for column in range(dimension)
            )
            excluded.append(signs)
            excluded.append(tuple(-sign for sign in signs))

    generator = np.random.default_rng(seed)
    checked = 0
    found = 0
    for signs in excluded:
        for _ in range(sample_count):
            point = np.asarray(signs, dtype=float) * generator.uniform(
                0.05, 2.0, size=dimension
            )
            checked += 1
            if is_controlled_solution(matrix, right_hand_side, point, tolerance):
                found += 1

    return ControlledOrthantEmptinessResult(
        excluded_orthants=excluded,
        qualifying_rows=tuple(qualifying_rows),
        sampled_points_checked=checked,
        sampled_points_in_excluded_orthants=found,
        is_certified=bool(excluded and found == 0),
    )


def formal_intersection_certificate(
    matrix: object,
    right_hand_side: object,
    tolerance: float = 1e-12,
) -> FormalIntersectionResult:
    """Find points of the identity (5.36) through the midpoint system."""
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    center_a = np.asarray(interval_matrix.mid, dtype=np.float64)
    center_b = np.asarray(interval_rhs.mid, dtype=np.float64).reshape(-1)
    rows, columns = center_a.shape
    if rows < columns or np.linalg.matrix_rank(center_a) != columns:
        return FormalIntersectionResult((), (), np.inf, False)

    midpoint_solution = np.linalg.lstsq(center_a, center_b, rcond=None)[0]
    midpoint_residual = float(
        np.max(np.abs(center_a @ midpoint_solution - center_b))
    )
    if midpoint_residual > tolerance:
        return FormalIntersectionResult(
            (midpoint_solution,), (), midpoint_residual, False
        )

    product_lower, product_upper = interval_endpoints(
        interval_matrix @ midpoint_solution
    )
    rhs_lower, rhs_upper = interval_endpoints(interval_rhs)
    endpoint_error = max(
        float(np.max(np.abs(product_lower.reshape(-1) - rhs_lower.reshape(-1)))),
        float(np.max(np.abs(product_upper.reshape(-1) - rhs_upper.reshape(-1)))),
    )
    is_formal = endpoint_error <= tolerance
    return FormalIntersectionResult(
        midpoint_solutions=(midpoint_solution,),
        formal_solutions=(midpoint_solution,) if is_formal else (),
        maximum_endpoint_error=endpoint_error,
        is_certified=bool(is_formal),
    )
