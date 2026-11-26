"""Centered inner estimates for interval linear systems (Shary §11.7).

The centered approach starts from a known point of the united solution set and
looks for the largest cube around it that is still inside the set.  Theorem
11.7.1 reduces the radius to the minimum over equations of a maximum of a
fraction over the parameter box.  Section 11.7в observes that any feasible
point gives a lower bound for that maximum, so evaluating the fraction at the
box center, at a point minimizing the denominator and at a point maximizing
the numerator already yields a certified radius.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval, is_proper
from .nonnegative_systems import (
    PointMembershipCertificate,
    _endpoint_arrays,
    united_point_certificate,
)
from .regularity import as_interval_matrix
from .solution_set_enumeration import as_interval_vector


@dataclass(frozen=True)
class WeightedScalingCertificate:
    """Proposition 11.7.1 for a positive diagonal rescaling of variables."""

    weights: Tuple[float, ...]
    scaled_matrix: object
    weights_positive: bool
    scaled_widths_equal: bool
    width_ratios_preserved: bool
    tolerance: float
    is_equivalence_certified: bool

    def __post_init__(self):
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('tolerance must be finite and nonnegative')


@dataclass(frozen=True)
class QuasiconcavityCertificate:
    """Theorem 11.7.2: the fractional objective is quasiconcave on its level set."""

    rows_excluding_origin: Tuple[bool, ...]
    is_quasiconcave_certified: bool


@dataclass(frozen=True)
class CenteredRadiusCertificate:
    """A lower bound for theorem 11.7.1's radius formula (11.39)."""

    radius: float
    row_bounds: Tuple[float, ...]
    candidate_values: Tuple[Tuple[float, ...], ...]
    candidate_points: Tuple[Tuple[np.ndarray, ...], ...]
    center_certificate: PointMembershipCertificate
    quasiconcavity: QuasiconcavityCertificate
    tolerance: float
    is_bounded: bool
    is_inner_certified: bool

    def __post_init__(self):
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('tolerance must be finite and nonnegative')
        if np.isnan(self.radius):
            raise ValueError('radius cannot be NaN')


@dataclass(frozen=True)
class CenteredEstimationResult:
    """Centered inner box and the certificates that justify it."""

    radius: float
    lower: np.ndarray
    upper: np.ndarray
    center: np.ndarray
    weights: np.ndarray
    radius_certificate: CenteredRadiusCertificate
    center_certificate: PointMembershipCertificate
    scaling_certificate: Optional[WeightedScalingCertificate]
    is_inner_certified: bool

    @property
    def inner_box(self) -> object:
        """The centered interval vector obtained from the certified radius."""
        return asinterval(np.array([
            Interval(low, high) for low, high in zip(self.lower, self.upper)
        ], dtype=object))


def weighted_scaling_certificate(
    matrix: object,
    weights: object,
    box: object,
    tolerance: float = 1e-12,
) -> WeightedScalingCertificate:
    """Check that ``U = diag(w) Ũ`` preserves the desired width ratios."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    interval_matrix = as_interval_matrix(matrix)
    columns = interval_matrix.shape[1]
    weight_values = np.asarray(weights, dtype=np.float64).reshape(-1)
    if weight_values.shape[0] != columns:
        raise ValueError('one weight per matrix column is required')
    if not np.isfinite(weight_values).all() or np.any(weight_values <= 0.0):
        raise ValueError('weights must be finite and positive')

    interval_box = as_interval_vector(box)
    if interval_box.shape[0] != columns or not is_proper(interval_box):
        raise ValueError('box must contain one proper interval per column')
    lower, upper = _endpoint_arrays(interval_box)
    lower = lower.reshape(-1)
    upper = upper.reshape(-1)
    if not np.isfinite(lower).all() or not np.isfinite(upper).all():
        raise ValueError('box must have finite endpoints')

    scaled_data = np.empty((interval_matrix.shape[0], columns), dtype=object)
    for row in range(interval_matrix.shape[0]):
        for column in range(columns):
            scaled_data[row, column] = (
                interval_matrix[row, column] * weight_values[column]
            )
    scaled_matrix = asinterval(scaled_data)

    scaled_widths = (upper - lower) / weight_values
    width_differences = np.abs(
        scaled_widths[:, None] - scaled_widths[None, :]
    )
    scaled_widths_equal = bool(width_differences.max() <= tolerance)

    widths = upper - lower
    ratio_violations = np.abs(
        widths[:, None] * weight_values[None, :]
        - widths[None, :] * weight_values[:, None]
    )
    width_ratios_preserved = bool(ratio_violations.max() <= tolerance)
    weights_positive = bool(np.all(weight_values > 0.0))

    return WeightedScalingCertificate(
        weights=tuple(float(value) for value in weight_values),
        scaled_matrix=scaled_matrix,
        weights_positive=weights_positive,
        scaled_widths_equal=scaled_widths_equal,
        width_ratios_preserved=width_ratios_preserved,
        tolerance=float(tolerance),
        is_equivalence_certified=bool(
            weights_positive and scaled_widths_equal and width_ratios_preserved
        ),
    )


def quasiconcavity_certificate(matrix: object) -> QuasiconcavityCertificate:
    """Check that every row box of coefficients excludes the origin."""
    interval_matrix = as_interval_matrix(matrix)
    lower, upper = _endpoint_arrays(interval_matrix)
    rows_excluding_origin = tuple(
        bool(not np.all((lower[row] <= 0.0) & (0.0 <= upper[row])))
        for row in range(interval_matrix.shape[0])
    )
    return QuasiconcavityCertificate(
        rows_excluding_origin=rows_excluding_origin,
        is_quasiconcave_certified=all(rows_excluding_origin),
    )


def _finite_point(point: object, dimension: int, name: str) -> np.ndarray:
    """Validate and flatten a real vector."""
    values = np.asarray(point, dtype=np.float64).reshape(-1)
    if values.shape[0] != dimension:
        raise ValueError(f'{name} dimension must match the number of columns')
    if not np.isfinite(values).all():
        raise ValueError(f'{name} must have finite coordinates')
    return values


def _phi(point: np.ndarray, row_mid: float, row_rad: float, center: np.ndarray) -> float:
    """Evaluate the fractional objective Φ from (11.44)."""
    numerator = row_rad - row_mid - float(np.dot(point, center))
    denominator = float(np.sum(np.abs(point)))
    if denominator == 0.0:
        return np.inf if numerator >= 0.0 else -np.inf
    return numerator / denominator


def _row_candidate_points(lower: np.ndarray, upper: np.ndarray, center: np.ndarray):
    """Build the three candidate coefficient points recommended in §11.7в."""
    midpoint = 0.5 * (lower + upper)

    minimum_magnitude = np.where(
        (lower <= 0.0) & (0.0 <= upper),
        0.0,
        np.where(np.abs(lower) <= np.abs(upper), lower, upper),
    )
    maximum_numerator = np.where(center < 0.0, upper, lower)
    maximum_numerator = np.where(center == 0.0, minimum_magnitude, maximum_numerator)
    return midpoint, minimum_magnitude, maximum_numerator


def centered_radius_certificate(
    matrix: object,
    right_hand_side: object,
    center: object,
    tolerance: float = 1e-12,
) -> CenteredRadiusCertificate:
    """Certify a radius from the lower bounds of theorem 11.7.1's maxima."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    rows, columns = interval_matrix.shape
    if interval_rhs.shape[0] != rows:
        raise ValueError('right-hand side dimension must match the number of rows')
    center_point = _finite_point(center, columns, 'center')

    center_certificate = united_point_certificate(
        interval_matrix, interval_rhs, center_point, tolerance
    )
    row_bounds = []
    candidate_values = []
    candidate_points = []
    for row in range(rows):
        row_lower, row_upper = _endpoint_arrays(interval_matrix[row])
        row_lower = row_lower.reshape(-1)
        row_upper = row_upper.reshape(-1)
        row_mid = float(interval_rhs[row].mid)
        row_rad = float(interval_rhs[row].rad)
        candidates = _row_candidate_points(row_lower, row_upper, center_point)
        values = tuple(
            float(_phi(point, row_mid, row_rad, center_point)) for point in candidates
        )
        row_bounds.append(max(values))
        candidate_values.append(values)
        candidate_points.append(candidates)

    radius = min(row_bounds) if row_bounds else np.inf
    quasiconcavity = quasiconcavity_certificate(interval_matrix)
    return CenteredRadiusCertificate(
        radius=float(radius),
        row_bounds=tuple(float(value) for value in row_bounds),
        candidate_values=candidate_values,
        candidate_points=candidate_points,
        center_certificate=center_certificate,
        quasiconcavity=quasiconcavity,
        tolerance=float(tolerance),
        is_bounded=bool(np.isfinite(radius)),
        is_inner_certified=bool(center_certificate.is_member and radius >= 0.0),
    )


def centered_inner_estimate(
    matrix: object,
    right_hand_side: object,
    center: object,
    weights: Optional[object] = None,
    tolerance: float = 1e-12,
) -> CenteredEstimationResult:
    """Build a centered inner box, optionally with prescribed width ratios."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    interval_matrix = as_interval_matrix(matrix)
    columns = interval_matrix.shape[1]
    center_point = _finite_point(center, columns, 'center')

    if weights is None:
        weight_values = np.ones(columns, dtype=np.float64)
    else:
        weight_values = np.asarray(weights, dtype=np.float64).reshape(-1)
        if weight_values.shape[0] != columns:
            raise ValueError('one weight per matrix column is required')
        if not np.isfinite(weight_values).all() or np.any(weight_values <= 0.0):
            raise ValueError('weights must be finite and positive')

    scaled_data = np.empty(interval_matrix.shape, dtype=object)
    for row in range(interval_matrix.shape[0]):
        for column in range(columns):
            scaled_data[row, column] = (
                interval_matrix[row, column] * weight_values[column]
            )
    scaled_matrix = asinterval(scaled_data)
    scaled_center = center_point / weight_values

    radius_certificate = centered_radius_certificate(
        scaled_matrix, right_hand_side, scaled_center, tolerance
    )
    center_certificate = united_point_certificate(
        interval_matrix, right_hand_side, center_point, tolerance
    )
    radius = radius_certificate.radius
    lower = center_point - radius * weight_values
    upper = center_point + radius * weight_values

    scaling_certificate = None
    if weights is not None:
        trial_box = asinterval(np.array([
            Interval(low, high) for low, high in zip(lower, upper)
        ], dtype=object))
        scaling_certificate = weighted_scaling_certificate(
            interval_matrix, weight_values, trial_box, tolerance
        )

    is_inner_certified = bool(
        radius_certificate.is_inner_certified and center_certificate.is_member
    )
    return CenteredEstimationResult(
        radius=float(radius),
        lower=lower,
        upper=upper,
        center=center_point,
        weights=weight_values,
        radius_certificate=radius_certificate,
        center_certificate=center_certificate,
        scaling_certificate=scaling_certificate,
        is_inner_certified=is_inner_certified,
    )
