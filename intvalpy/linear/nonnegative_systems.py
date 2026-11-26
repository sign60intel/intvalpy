"""Inner estimates for nonnegative interval linear systems (Shary §11.6).

A nonnegative interval matrix has a monotone solution-set configuration.  The
module implements the coordinate-section formulas (11.28)--(11.32), the
monotonicity criterion of proposition 11.6.1 / theorem 11.6.1, and the NonNeg
algorithm of table 11.1.  The resulting box is certified when the initial point
and the two endpoint points are united solutions; membership is checked both by
the Oettli residual and by the recognizing functional ``Uni`` of §11.6в.  For a
nonnegative matrix theorem 11.6.1 then puts the whole coordinatewise box inside
the solution set.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval, is_proper
from .regularity import as_interval_matrix
from .solution_set_enumeration import as_interval_vector
from .Uni import Uni


@dataclass(frozen=True)
class NonnegativeMatrixCertificate:
    """The endpoint condition ``a_ij >= 0`` for every matrix element."""

    min_lower_endpoint: float
    max_negative_violation: float
    tolerance: float
    is_nonnegative: bool

    def __post_init__(self):
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('tolerance must be finite and nonnegative')
        if not np.isfinite(self.max_negative_violation) or self.max_negative_violation < 0.0:
            raise ValueError('max_negative_violation must be finite and nonnegative')


@dataclass(frozen=True)
class PointMembershipCertificate:
    """Checkable Oettli residual for ``point ∈ Ξuni(A, b)``."""

    max_violation: float
    tolerance: float
    is_member: bool

    def __post_init__(self):
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('tolerance must be finite and nonnegative')
        if not np.isfinite(self.max_violation) or self.max_violation < 0.0:
            raise ValueError('max_violation must be finite and nonnegative')


@dataclass(frozen=True)
class UniMembershipCertificate:
    """The recognizing functional criterion ``min Uni_i(A, b, x) >= 0``."""

    min_constituent: float
    tolerance: float
    is_member: bool

    def __post_init__(self):
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('tolerance must be finite and nonnegative')
        if np.isnan(self.min_constituent):
            raise ValueError('min_constituent cannot be NaN')


@dataclass(frozen=True)
class CoordinateSection:
    """The exact coordinate section of the united solution set on one probe line."""

    coordinate: int
    lower: float
    upper: float
    row_sections: Tuple[Tuple[float, float], ...]
    clipped_by_box: bool
    is_nonempty: bool

    @property
    def is_unbounded(self) -> bool:
        return bool(not np.isfinite(self.lower) or not np.isfinite(self.upper))


@dataclass(frozen=True)
class MonotoneConfigurationCertificate:
    """Proposition 11.6.1 specialized to one nonnegative interval matrix."""

    matrix_certificate: NonnegativeMatrixCertificate
    is_monotone_certified: bool


@dataclass(frozen=True)
class NonNegInnerResult:
    """Result of the NonNeg algorithm and its theorem-backed certificate."""

    lower: np.ndarray
    upper: np.ndarray
    initial_point: np.ndarray
    lambda_parameter: float
    mu_parameter: float
    matrix_certificate: NonnegativeMatrixCertificate
    initial_point_certificate: PointMembershipCertificate
    initial_point_uni_certificate: UniMembershipCertificate
    lower_point_certificate: PointMembershipCertificate
    lower_point_uni_certificate: UniMembershipCertificate
    upper_point_certificate: PointMembershipCertificate
    upper_point_uni_certificate: UniMembershipCertificate
    used_upper_box: bool
    tolerance: float
    is_inner_certified: bool

    @property
    def inner_box(self) -> object:
        """The certified inner interval vector."""
        return asinterval(np.array([
            Interval(low, high) for low, high in zip(self.lower, self.upper)
        ], dtype=object))


def _endpoint_arrays(values: object) -> Tuple[np.ndarray, np.ndarray]:
    """Return endpoints as floats without dtype inference from the first element."""
    flattened = list(values.data.reshape(-1))
    lower = np.array([float(value.a) for value in flattened], dtype=np.float64)
    upper = np.array([float(value.b) for value in flattened], dtype=np.float64)
    return lower.reshape(np.shape(values.data)), upper.reshape(np.shape(values.data))


def _finite_real_point(point: object, dimension: int, name: str) -> np.ndarray:
    """Validate and flatten a finite real vector."""
    coordinates = np.asarray(point, dtype=np.float64).reshape(-1)
    if coordinates.shape[0] != dimension:
        raise ValueError(f'{name} dimension must match the number of columns')
    if not np.isfinite(coordinates).all():
        raise ValueError(f'{name} must have finite coordinates')
    return coordinates


def nonnegative_matrix_certificate(
    matrix: object, tolerance: float = 1e-12
) -> NonnegativeMatrixCertificate:
    """Verify that every element of the interval matrix is nonnegative."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    interval_matrix = as_interval_matrix(matrix)
    lower, _ = _endpoint_arrays(interval_matrix)
    violations = np.maximum(-lower, 0.0)
    max_violation = float(violations.max())
    return NonnegativeMatrixCertificate(
        min_lower_endpoint=float(lower.min()),
        max_negative_violation=max_violation,
        tolerance=float(tolerance),
        is_nonnegative=bool(max_violation <= tolerance),
    )


def united_point_certificate(
    matrix: object,
    right_hand_side: object,
    point: object,
    tolerance: float = 1e-12,
) -> PointMembershipCertificate:
    """Check ``abs(mid A · x - mid b) <= rad A · abs(x) + rad b``."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    rows, columns = interval_matrix.shape
    if interval_rhs.shape[0] != rows:
        raise ValueError('right-hand side dimension must match the number of rows')

    coordinates = np.asarray(point, dtype=np.float64).reshape(-1)
    if coordinates.shape[0] != columns:
        raise ValueError('point dimension must match the number of columns')
    if not np.isfinite(coordinates).all():
        raise ValueError('point must have finite coordinates')

    center_matrix = np.asarray(interval_matrix.mid, dtype=np.float64)
    radius_matrix = np.asarray(interval_matrix.rad, dtype=np.float64)
    center_rhs = np.asarray(interval_rhs.mid, dtype=np.float64).reshape(-1)
    radius_rhs = np.asarray(interval_rhs.rad, dtype=np.float64).reshape(-1)
    left = np.abs(center_matrix @ coordinates - center_rhs)
    right = radius_matrix @ np.abs(coordinates) + radius_rhs
    raw_violation = float(np.max(left - right))
    return PointMembershipCertificate(
        max_violation=max(raw_violation, 0.0),
        tolerance=float(tolerance),
        is_member=bool(raw_violation <= tolerance),
    )


def uni_point_certificate(
    matrix: object,
    right_hand_side: object,
    point: object,
    tolerance: float = 1e-12,
) -> UniMembershipCertificate:
    """Check ``Uni(A, b, x) >= 0`` with the recognizing functional from §11.6в."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    rows, columns = interval_matrix.shape
    if interval_rhs.shape[0] != rows:
        raise ValueError('right-hand side dimension must match the number of rows')
    coordinates = _finite_real_point(point, columns, 'point')
    constituents = np.asarray(
        Uni.constituent(interval_matrix, interval_rhs, coordinates), dtype=np.float64
    ).reshape(-1)
    if constituents.shape[0] != rows:
        raise ValueError('Uni returned the wrong number of constituents')
    minimum = float(constituents.min())
    return UniMembershipCertificate(
        min_constituent=minimum,
        tolerance=float(tolerance),
        is_member=bool(minimum >= -tolerance),
    )


def monotone_configuration_certificate(
    matrix: object, tolerance: float = 1e-12
) -> MonotoneConfigurationCertificate:
    """Certify monotone upper and lower boundary functions of §11.6a."""
    matrix_certificate = nonnegative_matrix_certificate(matrix, tolerance)
    return MonotoneConfigurationCertificate(
        matrix_certificate=matrix_certificate,
        is_monotone_certified=matrix_certificate.is_nonnegative,
    )


def _fixed_coordinates(point: object, coordinate: int) -> np.ndarray:
    """Return a finite real point and validate the selected coordinate."""
    coordinates = np.asarray(point, dtype=np.float64).reshape(-1)
    if not np.isfinite(coordinates).all():
        raise ValueError('probe-line point must have finite coordinates')
    if coordinate < 0 or coordinate >= coordinates.shape[0]:
        raise ValueError('coordinate is outside the solution vector')
    return coordinates


def _divide_by_nonnegative(numerator: object, denominator: object) -> Tuple[float, float]:
    """Kaucher-style division by a nonnegative interval, including zero divisors.

    When both numerator and denominator contain zero, choosing the zero
    denominator makes the equation ``denominator * t = numerator`` solvable for
    every real ``t``.  This is the convention used by the section formulas
    (11.28); ordinary classical interval division loses that branch.
    """
    lower = float(numerator.a)
    upper = float(numerator.b)
    divisor_lower = float(denominator.a)
    divisor_upper = float(denominator.b)
    if divisor_lower > 0.0:
        quotient = numerator / denominator
        return float(quotient.a), float(quotient.b)
    if divisor_upper <= 0.0:
        if lower <= 0.0 <= upper:
            return -np.inf, np.inf
        raise ValueError('an empty coordinate section was produced by a zero divisor')
    if lower > 0.0:
        return lower / divisor_upper, np.inf
    if upper < 0.0:
        return -np.inf, upper / divisor_upper
    return -np.inf, np.inf


def _intersect_intervals(lower: float, upper: float, section: Tuple[float, float]):
    """Intersect ``[lower, upper]`` with a scalar interval section."""
    return max(lower, section[0]), min(upper, section[1])


def coordinate_section(
    matrix: object,
    right_hand_side: object,
    coordinate: int,
    point: object,
    upper_box: Optional[object] = None,
) -> CoordinateSection:
    """Compute the lower and upper sections (11.28) along a probe line."""
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    rows, columns = interval_matrix.shape
    coordinates = _fixed_coordinates(point, coordinate)
    if coordinates.shape[0] != columns:
        raise ValueError('probe-line point dimension must match the number of columns')
    if interval_rhs.shape[0] != rows:
        raise ValueError('right-hand side dimension must match the number of rows')

    lower = -np.inf
    upper = np.inf
    clipped = False
    if upper_box is not None:
        box = as_interval_vector(upper_box)
        if box.shape[0] != columns:
            raise ValueError('upper box dimension must match the number of columns')
        if not is_proper(box):
            raise ValueError('upper box must contain only proper intervals')
        lower = float(box[coordinate].a)
        upper = float(box[coordinate].b)
        clipped = True

    row_sections = []
    for row in range(rows):
        numerator = interval_rhs[row]
        for column in range(columns):
            if column != coordinate:
                numerator = numerator - interval_matrix[row, column] * coordinates[column]
        section = _divide_by_nonnegative(numerator, interval_matrix[row, coordinate])
        lower, upper = _intersect_intervals(lower, upper, section)
        row_sections.append(section)

    return CoordinateSection(
        coordinate=coordinate,
        lower=lower,
        upper=upper,
        row_sections=tuple(row_sections),
        clipped_by_box=clipped,
        is_nonempty=bool(lower <= upper),
    )


def _validate_nonneg_parameters(
    lambda_parameter: float, mu_parameter: float, tolerance: float
) -> None:
    """Validate the two dimensionless NonNeg parameters."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    for name, value in (('lambda', lambda_parameter), ('mu', mu_parameter)):
        if not np.isfinite(value) or not 0.0 < value <= 1.0:
            raise ValueError(f'{name} parameter must lie in (0, 1]')


def nonneg_inner_estimate(
    matrix: object,
    right_hand_side: object,
    initial_point: object,
    lambda_parameter: float = 0.5,
    mu_parameter: float = 0.5,
    upper_box: Optional[object] = None,
    tolerance: float = 1e-12,
) -> NonNegInnerResult:
    """Run the NonNeg algorithm and certify the resulting inner box."""
    _validate_nonneg_parameters(lambda_parameter, mu_parameter, tolerance)
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    rows, columns = interval_matrix.shape
    if interval_rhs.shape[0] != rows:
        raise ValueError('right-hand side dimension must match the number of rows')

    matrix_certificate = nonnegative_matrix_certificate(interval_matrix, tolerance)
    if not matrix_certificate.is_nonnegative:
        raise ValueError('NonNeg requires a nonnegative interval matrix')

    center = np.asarray(initial_point, dtype=np.float64).reshape(-1)
    if center.shape[0] != columns or not np.isfinite(center).all():
        raise ValueError('initial point must have one finite coordinate per column')
    initial_certificate = united_point_certificate(
        interval_matrix, interval_rhs, center, tolerance
    )
    initial_uni_certificate = uni_point_certificate(
        interval_matrix, interval_rhs, center, tolerance
    )
    if not initial_certificate.is_member or not initial_uni_certificate.is_member:
        raise ValueError('initial point is not in the united solution set')

    box = None
    if upper_box is not None:
        box = as_interval_vector(upper_box)
        if box.shape[0] != columns or not is_proper(box):
            raise ValueError('upper box must have one proper interval per column')
        if any(not (float(box[k].a) <= center[k] <= float(box[k].b)) for k in range(columns)):
            raise ValueError('initial point must lie inside the upper box')

    lower_point = center.copy()
    upper_point = center.copy()
    for coordinate in range(columns):
        lower_bound = -np.inf if box is None else float(box[coordinate].a)
        upper_bound = np.inf if box is None else float(box[coordinate].b)
        for row in range(rows):
            lower_numerator = interval_rhs[row]
            upper_numerator = interval_rhs[row]
            for column in range(columns):
                if column == coordinate:
                    continue
                lower_numerator = (
                    lower_numerator - interval_matrix[row, column] * lower_point[column]
                )
                upper_numerator = (
                    upper_numerator - interval_matrix[row, column] * upper_point[column]
                )
            lower_section = _divide_by_nonnegative(
                lower_numerator, interval_matrix[row, coordinate]
            )
            upper_section = _divide_by_nonnegative(
                upper_numerator, interval_matrix[row, coordinate]
            )
            lower_bound, upper_bound = _intersect_intervals(
                lower_bound, upper_bound, lower_section
            )
            lower_bound, upper_bound = _intersect_intervals(
                lower_bound, upper_bound, upper_section
            )

        if coordinate < columns - 1:
            lower_point[coordinate] = (
                lambda_parameter * lower_bound
                + (1.0 - lambda_parameter) * center[coordinate]
            )
            upper_point[coordinate] = (
                (1.0 - mu_parameter) * center[coordinate]
                + mu_parameter * upper_bound
            )
        else:
            lower_point[coordinate] = lower_bound
            upper_point[coordinate] = upper_bound
        if not np.isfinite(lower_point[coordinate]) or not np.isfinite(upper_point[coordinate]):
            raise ValueError('NonNeg produced an unbounded coordinate')

    if any(lower_point > upper_point):
        raise ValueError('NonNeg produced an empty interval vector')

    lower_certificate = united_point_certificate(
        interval_matrix, interval_rhs, lower_point, tolerance
    )
    upper_certificate = united_point_certificate(
        interval_matrix, interval_rhs, upper_point, tolerance
    )
    lower_uni_certificate = uni_point_certificate(
        interval_matrix, interval_rhs, lower_point, tolerance
    )
    upper_uni_certificate = uni_point_certificate(
        interval_matrix, interval_rhs, upper_point, tolerance
    )
    is_inner_certified = bool(
        initial_certificate.is_member
        and initial_uni_certificate.is_member
        and lower_certificate.is_member
        and lower_uni_certificate.is_member
        and upper_certificate.is_member
        and upper_uni_certificate.is_member
        and np.all(lower_point <= upper_point)
    )

    return NonNegInnerResult(
        lower=lower_point,
        upper=upper_point,
        initial_point=center,
        lambda_parameter=float(lambda_parameter),
        mu_parameter=float(mu_parameter),
        matrix_certificate=matrix_certificate,
        initial_point_certificate=initial_certificate,
        initial_point_uni_certificate=initial_uni_certificate,
        lower_point_certificate=lower_certificate,
        lower_point_uni_certificate=lower_uni_certificate,
        upper_point_certificate=upper_certificate,
        upper_point_uni_certificate=upper_uni_certificate,
        used_upper_box=box is not None,
        tolerance=float(tolerance),
        is_inner_certified=is_inner_certified,
    )
