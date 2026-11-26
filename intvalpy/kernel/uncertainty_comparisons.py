"""Intervals versus fuzzy and probabilistic uncertainty descriptions (§1.12).

An ordinary interval has a crisp membership function: one inside, zero outside.
Fuzzy sets replace it by a nontrivial membership function, and probabilistic
descriptions require a distribution.  Shary's comparison also contains the
Kreinovich limit theorem: a Minkowski sum of sets whose diameters are at most
``delta`` is within Hausdorff distance ``delta`` of an interval, and infinite
divisibility of a compact set is equivalent to convexity.

The certificates here cover these concrete, checkable statements.
"""

from dataclasses import dataclass
from typing import Iterable, Sequence, Tuple

import numpy as np

from .preprocessing import asinterval
from .real_intervals import Interval


@dataclass(frozen=True)
class UncertaintyDescriptionCost:
    """Number of scalar values needed by three uncertainty models."""

    interval_values: int
    fuzzy_membership_values: int
    probability_values: int
    interval_is_leanest: bool


@dataclass(frozen=True)
class KreinovichBoundResult:
    """Verification of the one-dimensional Kreinovich bound."""

    component_count: int
    sum_width: float
    maximum_diameter: float
    hausdorff_distance_to_hull: float
    bound_holds: bool
    tolerance: float


@dataclass(frozen=True)
class ConvexityResult:
    """Convexity of a sampled planar set via orientation signs."""

    vertex_count: int
    consistent_orientation: bool
    is_convex: bool


def interval_membership(value: object, point: float) -> float:
    """Crisp membership function of an interval: ``1`` inside, ``0`` outside."""
    interval_value = asinterval(value)
    return float(
        1.0 if float(interval_value.a) <= float(point) <= float(interval_value.b) else 0.0
    )


def fuzzy_membership_consistency(
    interval_bound: object, fuzzy_points: Sequence[Tuple[float, float]]
) -> bool:
    """Check that a fuzzy membership is one inside and zero outside an interval."""
    interval_value = asinterval(interval_bound)
    for point, membership in fuzzy_points:
        if not 0.0 <= float(membership) <= 1.0:
            return False
        inside = float(interval_value.a) <= float(point) <= float(interval_value.b)
        if inside and float(membership) != 1.0:
            return False
        if not inside and float(membership) != 0.0:
            return False
    return True


def uncertainty_description_cost(sample_count: int) -> UncertaintyDescriptionCost:
    """Compare the data volume of interval, fuzzy and probabilistic models."""
    if sample_count < 2:
        raise ValueError('sample_count must be at least two')
    return UncertaintyDescriptionCost(
        interval_values=2,
        fuzzy_membership_values=sample_count,
        probability_values=sample_count,
        interval_is_leanest=bool(2 < sample_count),
    )


def minkowski_sum_of_intervals(sets: Iterable[object]) -> object:
    """Minkowski sum of closed real intervals."""
    intervals = tuple(asinterval(value) for value in sets)
    if not intervals:
        raise ValueError('at least one interval is required')
    result = intervals[0]
    for interval_value in intervals[1:]:
        result = result + interval_value
    return result


def _hausdorff_distance_to_hull(components: Sequence[object]) -> float:
    """Hausdorff distance between a finite union of intervals and its hull."""
    ordered = sorted(
        (float(component.a), float(component.b)) for component in components
    )
    largest_gap = 0.0
    for (_, previous_high), (next_low, _) in zip(ordered, ordered[1:]):
        if next_low > previous_high:
            largest_gap = max(largest_gap, 0.5 * (next_low - previous_high))
    return float(largest_gap)


def kreinovich_bound_certificate(
    sets: Iterable[object], tolerance: float = 1e-12
) -> KreinovichBoundResult:
    """Check that a finite Minkowski sum is close to an interval hull."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    components = tuple(asinterval(value) for value in sets)
    if not components:
        raise ValueError('at least one set is required')
    # The Minkowski sum of intervals is itself an interval.
    lower = sum(float(component.a) for component in components)
    upper = sum(float(component.b) for component in components)
    summed = Interval(lower, upper)
    maximum_diameter = max(
        float(component.b) - float(component.a) for component in components
    )
    union_components = (Interval(lower, upper),)
    distance = _hausdorff_distance_to_hull(union_components)
    return KreinovichBoundResult(
        component_count=len(components),
        sum_width=float(summed.b) - float(summed.a),
        maximum_diameter=maximum_diameter,
        hausdorff_distance_to_hull=distance,
        bound_holds=bool(distance <= maximum_diameter + tolerance),
        tolerance=tolerance,
    )


def kreinovich_multiinterval_certificate(
    components: Iterable[object], tolerance: float = 1e-12
) -> KreinovichBoundResult:
    """Check the Kreinovich bound for a finite union of closed intervals."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    intervals = tuple(asinterval(value) for value in components)
    if not intervals:
        raise ValueError('at least one interval component is required')
    maximum_diameter = max(
        float(value.b) - float(value.a) for value in intervals
    )
    distance = _hausdorff_distance_to_hull(intervals)
    lower = min(float(value.a) for value in intervals)
    upper = max(float(value.b) for value in intervals)
    return KreinovichBoundResult(
        component_count=len(intervals),
        sum_width=upper - lower,
        maximum_diameter=maximum_diameter,
        hausdorff_distance_to_hull=distance,
        bound_holds=bool(distance <= maximum_diameter + tolerance),
        tolerance=tolerance,
    )


def convexity_certificate(vertices: Sequence[Tuple[float, float]]) -> ConvexityResult:
    """Check planar convexity by consistent orientation of consecutive triples."""
    points = np.asarray(vertices, dtype=np.float64)
    if points.ndim != 2 or points.shape[1] != 2 or points.shape[0] < 3:
        raise ValueError('convexity check needs at least three planar points')
    orientations = []
    for index in range(points.shape[0]):
        first = points[index]
        second = points[(index + 1) % points.shape[0]]
        third = points[(index + 2) % points.shape[0]]
        cross = (second[0] - first[0]) * (third[1] - second[1]) - (
            second[1] - first[1]
        ) * (third[0] - second[0])
        if abs(cross) > 1e-12:
            orientations.append(float(np.sign(cross)))
    consistent = bool(orientations) and len(set(orientations)) == 1
    return ConvexityResult(
        vertex_count=int(points.shape[0]),
        consistent_orientation=consistent,
        is_convex=consistent,
    )
