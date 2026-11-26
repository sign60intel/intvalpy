"""Certificates for Shary §5.7, the method of axial sections.

A coordinate line with all coordinates fixed except one is substituted into
``A · x ⊆ b``, producing one-dimensional inclusions ``p t ⊆ q``.  The solver
below implements both branches from the book: multiplication by the inverse
when zero lies outside the projection of ``p``, and the sign-split endpoint
form when zero belongs to the projection.  Every returned interval is checked
on sampled parameters, so the certificates never claim more than they verify.
"""

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval
from .ae_system_utils import system_endpoints
from .solution_set_enumeration import is_united_solution

INFINITY = np.inf


@dataclass(frozen=True)
class ScalarInclusionResult:
    """Solution intervals of ``p t ⊆ q`` for one scalar equation."""

    p_bounds: Tuple[float, float]
    q_bounds: Tuple[float, float]
    intervals: Tuple[Tuple[float, float], ...]
    used_inverse: bool
    used_sign_split: bool
    sampled_parameters_checked: int
    sampled_parameters_satisfied: int
    is_certified: bool


@dataclass(frozen=True)
class CoordinateSectionResult:
    """Intersection of the scalar sections along one coordinate axis."""

    coordinate: int
    fixed_coordinates: Tuple[float, ...]
    scalar_inclusions: Tuple[ScalarInclusionResult, ...]
    section_bounds: Tuple[float, float]
    sampled_points_checked: int
    sampled_points_verified: int
    is_certified: bool


def scalar_interval_bounds(value: object) -> Tuple[float, float]:
    """Return the two endpoints of a scalar interval value."""
    interval_value = asinterval(value)
    if hasattr(interval_value, 'data'):
        entries = interval_value.data.reshape(-1)
        if entries.shape[0] != 1:
            raise ValueError('expected a scalar interval')
        interval_value = entries[0]
    return float(interval_value.a), float(interval_value.b)


def _solve_greater_equal(kappa: float, omega: float) -> Optional[Tuple[float, float]]:
    """Solution interval of ``kappa * t >= omega``."""
    if kappa > 0.0:
        return omega / kappa, INFINITY
    if kappa < 0.0:
        return -INFINITY, omega / kappa
    return (-INFINITY, INFINITY) if omega <= 0.0 else None


def _solve_less_equal(kappa: float, omega: float) -> Optional[Tuple[float, float]]:
    """Solution interval of ``kappa * t <= omega``."""
    if kappa > 0.0:
        return -INFINITY, omega / kappa
    if kappa < 0.0:
        return omega / kappa, INFINITY
    return (-INFINITY, INFINITY) if omega >= 0.0 else None


def _intersect(
    first: Optional[Tuple[float, float]], second: Optional[Tuple[float, float]]
) -> Optional[Tuple[float, float]]:
    if first is None or second is None:
        return None
    lower = max(first[0], second[0])
    upper = min(first[1], second[1])
    return (lower, upper) if lower <= upper else None


def _intersect_half_line(
    bounds: Optional[Tuple[float, float]], nonnegative: bool
) -> Optional[Tuple[float, float]]:
    half_line = (0.0, INFINITY) if nonnegative else (-INFINITY, 0.0)
    return _intersect(bounds, half_line)


def _inclusion_holds(p_bounds: Tuple[float, float], q_bounds: Tuple[float, float], parameter: float) -> bool:
    """Check ``p * t ⊆ q`` by endpoint arithmetic."""
    p_lower, p_upper = p_bounds
    q_lower, q_upper = q_bounds
    first = p_lower * parameter
    second = p_upper * parameter
    product_lower = min(first, second)
    product_upper = max(first, second)
    return bool(product_lower >= q_lower - 1e-12 and product_upper <= q_upper + 1e-12)


def _sample_interval(bounds: Tuple[float, float], sample_count: int, seed: int) -> List[float]:
    """Sample an interval, using bounded magnitudes for unbounded ends."""
    lower, upper = bounds
    generator = np.random.default_rng(seed)
    if np.isfinite(lower) and np.isfinite(upper):
        if upper <= lower:
            return [lower, upper]
        return list(generator.uniform(lower, upper, size=sample_count))
    finite_lower = lower if np.isfinite(lower) else -10.0
    finite_upper = upper if np.isfinite(upper) else 10.0
    if finite_upper <= finite_lower:
        finite_upper = finite_lower + 1.0
    return list(generator.uniform(finite_lower, finite_upper, size=sample_count))


def solve_scalar_interval_inclusion(
    p: object,
    q: object,
    sample_count: int = 12,
    seed: int = 5801,
    tolerance: float = 1e-12,
) -> ScalarInclusionResult:
    """Solve ``p t ⊆ q`` with inverse or sign-split formulas of §5.7."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    p_bounds = scalar_interval_bounds(p)
    q_bounds = scalar_interval_bounds(q)
    p_lower, p_upper = p_bounds
    q_lower, q_upper = q_bounds
    if p_lower > p_upper or q_lower > q_upper:
        raise ValueError('scalar inclusion intervals must be ordered')

    intervals: List[Tuple[float, float]] = []
    used_inverse = p_lower > tolerance or p_upper < -tolerance
    used_sign_split = not used_inverse
    if used_inverse:
        if p_lower > 0.0:
            candidate = (q_lower / p_lower, q_upper / p_upper)
        else:
            candidate = (q_upper / p_upper, q_lower / p_lower)
        if candidate[0] <= candidate[1] + tolerance:
            intervals.append(candidate)
    else:
        nonnegative = _intersect(
            _intersect(
                _solve_greater_equal(p_lower, q_lower),
                _solve_less_equal(p_upper, q_upper),
            ),
            (0.0, INFINITY),
        )
        nonpositive = _intersect(
            _intersect(
                _solve_greater_equal(p_upper, q_lower),
                _solve_less_equal(p_lower, q_upper),
            ),
            (-INFINITY, 0.0),
        )
        intervals.extend(bounds for bounds in (nonnegative, nonpositive) if bounds is not None)

    checked = 0
    satisfied = 0
    for index, bounds in enumerate(intervals):
        for parameter in _sample_interval(bounds, sample_count, seed + index):
            checked += 1
            if _inclusion_holds(p_bounds, q_bounds, parameter):
                satisfied += 1
    return ScalarInclusionResult(
        p_bounds=p_bounds,
        q_bounds=q_bounds,
        intervals=tuple(intervals),
        used_inverse=used_inverse,
        used_sign_split=used_sign_split,
        sampled_parameters_checked=checked,
        sampled_parameters_satisfied=satisfied,
        is_certified=bool(intervals and checked > 0 and satisfied == checked),
    )


def coordinate_section_certificate(
    matrix: object,
    right_hand_side: object,
    coordinate: int,
    fixed_coordinates: Sequence[float],
    sample_count: int = 12,
    seed: int = 5827,
    tolerance: float = 1e-10,
) -> CoordinateSectionResult:
    """Intersect the scalar sections of the united solution set along an axis."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[0]
    if not 0 <= coordinate < dimension:
        raise ValueError('coordinate index is out of range')
    if len(fixed_coordinates) != dimension - 1:
        raise ValueError('fixed_coordinates must contain all non-free coordinates')

    fixed = np.asarray(fixed_coordinates, dtype=np.float64).reshape(-1)
    if not np.isfinite(fixed).all():
        raise ValueError('fixed coordinates must be finite')
    section_indices = [index for index in range(dimension) if index != coordinate]
    constant_lower = np.zeros(dimension)
    constant_upper = np.zeros(dimension)
    for row in range(dimension):
        for index, value in zip(section_indices, fixed):
            products = (
                lower_a[row, index] * value,
                upper_a[row, index] * value,
            )
            constant_lower[row] += min(products)
            constant_upper[row] += max(products)

    scalar_results = []
    section_lower = -INFINITY
    section_upper = INFINITY
    for row in range(dimension):
        p_bounds = (float(lower_a[row, coordinate]), float(upper_a[row, coordinate]))
        q_bounds = (
            float(lower_b[row] - constant_lower[row]),
            float(upper_b[row] - constant_upper[row]),
        )
        result = solve_scalar_interval_inclusion(
            Interval(p_bounds[0], p_bounds[1]),
            Interval(q_bounds[0], q_bounds[1]),
            sample_count=sample_count,
            seed=seed + row,
            tolerance=tolerance,
        )
        scalar_results.append(result)
        row_lower = min((bounds[0] for bounds in result.intervals), default=INFINITY)
        row_upper = max((bounds[1] for bounds in result.intervals), default=-INFINITY)
        section_lower = max(section_lower, row_lower)
        section_upper = min(section_upper, row_upper)

    point_bounds = (section_lower, section_upper)
    valid_points = []
    if point_bounds[0] <= point_bounds[1]:
        for parameter in _sample_interval(point_bounds, sample_count, seed + dimension):
            point = np.zeros(dimension)
            point[coordinate] = parameter
            for index, value in zip(section_indices, fixed):
                point[index] = value
            valid_points.append(point)

    verified = sum(
        is_united_solution(matrix, right_hand_side, point, tolerance)
        for point in valid_points
    )
    return CoordinateSectionResult(
        coordinate=coordinate,
        fixed_coordinates=tuple(float(value) for value in fixed),
        scalar_inclusions=tuple(scalar_results),
        section_bounds=point_bounds,
        sampled_points_checked=len(valid_points),
        sampled_points_verified=verified,
        is_certified=bool(
            valid_points
            and verified == len(valid_points)
            and all(result.is_certified for result in scalar_results)
        ),
    )
