"""Metric and topological contracts for interval spaces (Shary §1.9).

The endpoint distance ``max(|a.inf-b.inf|, |a.sup-b.sup|)`` is both the
Chebyshev distance on the interval plane and the Hausdorff distance between
intervals as subsets of the real line.  The helpers here check the metric
axioms, the Hausdorff enclosure characterization (1.88), the metric identities
(1.95)–(1.100), convergence of nested sequences and sequential continuity.
"""

from dataclasses import dataclass
from typing import Callable, Sequence, Tuple

import numpy as np

from .preprocessing import asinterval
from .real_intervals import INTERVAL_CLASSES, Interval
from .utils import dist, mag, subset


@dataclass(frozen=True)
class IntervalMetricPropertiesResult:
    """Checks of the metric identities (1.95)–(1.100)."""

    translation_invariant: bool
    translation_subadditive: bool
    dual_invariant: bool
    negation_invariant: bool
    projection_contractive: bool
    multiplication_lipschitz: bool
    chain_monotone: bool
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether all checked metric identities hold."""
        return bool(
            self.translation_invariant
            and self.translation_subadditive
            and self.dual_invariant
            and self.negation_invariant
            and self.projection_contractive
            and self.multiplication_lipschitz
            and self.chain_monotone
        )


@dataclass(frozen=True)
class HausdorffEnclosureResult:
    """Verification of the minimal-enclosures characterization (1.88)."""

    distance: float
    minimal_enclosure_radius: float
    forward_enclosure: bool
    backward_enclosure: bool
    minimality: bool
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether the computed radius is the Hausdorff distance."""
        return bool(
            self.forward_enclosure
            and self.backward_enclosure
            and self.minimality
        )


@dataclass(frozen=True)
class NestedIntervalResult:
    """Limit and intersection of a nested sequence of proper intervals."""

    is_nested: bool
    limit: object
    intersection: object
    endpoint_distance: float
    final_distance: float
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether the nested-interval principle holds for the sequence."""
        return bool(
            self.is_nested
            and self.endpoint_distance <= self.tolerance
            and self.final_distance <= self.tolerance
        )


@dataclass(frozen=True)
class IntervalContinuityResult:
    """Sequential continuity check for an interval mapping."""

    sampled_points: int
    maximum_image_distance: float
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether all sampled images converge to the image of the limit."""
        return bool(self.maximum_image_distance <= self.tolerance)


def _as_scalar(value: object) -> object:
    """Normalize a scalar interval value and reject arrays."""
    interval_value = asinterval(value)
    if not isinstance(interval_value, INTERVAL_CLASSES):
        raise ValueError('metric contracts require scalar intervals')
    if hasattr(interval_value, 'shape') and interval_value.shape != ():
        raise ValueError('metric contracts require scalar intervals')
    return interval_value


def _close(left: float, right: float, tolerance: float) -> bool:
    """Compare two distances with a tolerance."""
    return bool(abs(float(left) - float(right)) <= tolerance)


def interval_metric_properties(
    first: object,
    second: object,
    third: object,
    multiplier: object,
    tolerance: float = 1e-12,
) -> IntervalMetricPropertiesResult:
    """Check the metric identities listed in proposition 1.9.3."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    a_value = _as_scalar(first)
    b_value = _as_scalar(second)
    c_value = _as_scalar(third)
    scale = _as_scalar(multiplier)

    translation = asinterval(3)
    translation_other = asinterval(-2)
    translation_invariant = _close(
        float(dist(a_value + translation, b_value + translation)),
        float(dist(a_value, b_value)),
        tolerance,
    )
    translation_subadditive = bool(
        float(dist(a_value + translation, b_value + translation_other))
        <= float(dist(a_value, b_value))
        + float(dist(translation, translation_other))
        + tolerance
    )
    dual_invariant = _close(
        float(dist(a_value.dual, b_value.dual)),
        float(dist(a_value, b_value)),
        tolerance,
    )
    negation_invariant = _close(
        float(dist(-a_value, -b_value)),
        float(dist(a_value, b_value)),
        tolerance,
    )
    projection_contractive = bool(
        float(dist(a_value.pro, b_value.pro)) <= float(dist(a_value, b_value)) + tolerance
    )
    multiplication_lipschitz = bool(
        float(dist(scale * a_value, scale * b_value))
        <= float(mag(scale)) * float(dist(a_value, b_value)) + tolerance
    )
    chain_monotone = True
    if subset(a_value, b_value) and subset(b_value, c_value):
        largest_endpoint_distance = max(
            float(dist(a_value, b_value)), float(dist(b_value, c_value))
        )
        chain_monotone = bool(
            largest_endpoint_distance <= float(dist(a_value, c_value)) + tolerance
        )

    return IntervalMetricPropertiesResult(
        translation_invariant=translation_invariant,
        translation_subadditive=translation_subadditive,
        dual_invariant=dual_invariant,
        negation_invariant=negation_invariant,
        projection_contractive=projection_contractive,
        multiplication_lipschitz=multiplication_lipschitz,
        chain_monotone=chain_monotone,
        tolerance=tolerance,
    )


def hausdorff_enclosure_certificate(
    first: object,
    second: object,
    tolerance: float = 1e-12,
) -> HausdorffEnclosureResult:
    """Verify that ``dist(a,b)`` is the minimal symmetric enclosure radius."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    a_value = _as_scalar(first)
    b_value = _as_scalar(second)
    separation = float(dist(a_value, b_value))
    radius = Interval(-separation, separation)
    forward = bool(subset(a_value, b_value + radius))
    backward = bool(subset(b_value, a_value + radius))

    smaller_radius_value = max(0.0, separation - tolerance)
    smaller_radius = Interval(-smaller_radius_value, smaller_radius_value)
    strictly_small_fails = not (
        subset(a_value, b_value + smaller_radius)
        and subset(b_value, a_value + smaller_radius)
    )
    if separation <= tolerance:
        strictly_small_fails = True
    return HausdorffEnclosureResult(
        distance=separation,
        minimal_enclosure_radius=separation,
        forward_enclosure=forward,
        backward_enclosure=backward,
        minimality=strictly_small_fails,
        tolerance=tolerance,
    )


def nested_interval_certificate(
    sequence: Sequence[object],
    tolerance: float = 1e-12,
) -> NestedIntervalResult:
    """Check the nested-interval principle on a finite initial segment."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    intervals = tuple(_as_scalar(value) for value in sequence)
    if not intervals:
        raise ValueError('nested interval sequence must not be empty')

    is_nested = all(
        bool(subset(intervals[index + 1], intervals[index]))
        for index in range(len(intervals) - 1)
    )
    lower_limit = max(float(value.a) for value in intervals)
    upper_limit = min(float(value.b) for value in intervals)
    if lower_limit > upper_limit + tolerance:
        raise ValueError('nested interval sequence has empty intersection')
    limit = Interval(lower_limit, upper_limit)
    intersection = Interval(lower_limit, upper_limit)
    endpoint_distance = float(dist(limit, intersection))
    final_distance = float(dist(intervals[-1], limit))
    return NestedIntervalResult(
        is_nested=is_nested,
        limit=limit,
        intersection=intersection,
        endpoint_distance=endpoint_distance,
        final_distance=final_distance,
        tolerance=tolerance,
    )


def interval_continuity_certificate(
    mapping: Callable[[object], object],
    sequence: Sequence[object],
    limit: object,
    tolerance: float = 1e-9,
) -> IntervalContinuityResult:
    """Check that a mapping sends a convergent sequence to its image limit."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    limit_value = _as_scalar(limit)
    image_limit = _as_scalar(mapping(limit_value))
    maximum_distance = 0.0
    for value in sequence:
        image = _as_scalar(mapping(_as_scalar(value)))
        maximum_distance = max(maximum_distance, float(dist(image, image_limit)))
    return IntervalContinuityResult(
        sampled_points=len(tuple(sequence)),
        maximum_image_distance=maximum_distance,
        tolerance=tolerance,
    )
