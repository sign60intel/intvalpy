"""Certificates for Shary chapter 8: verified nonlinear equation operators.

The operators are evaluated directly from interval enclosures of residuals and
slopes/Jacobians.  A result is marked certified only for the finite checks that
were actually performed: empty intersections exclude zeros, inclusions support
existence (and, under the book's regularity conditions, uniqueness), and
parameter or branch-and-prune witnesses are reported as such.  No general
convergence or global-completeness theorem is claimed.
"""

from dataclasses import dataclass
from typing import Callable, Optional, Sequence, Tuple

import numpy as np

from ..kernel.contracts import is_strict_subset
from ..kernel.extended_interval_arithmetics import (
    KahanInterval,
    KahanPiece,
    kahan_division_certificate,
)
from ..kernel.interval_expressions import jacobian_enclosure, natural_form
from ..kernel.preprocessing import asinterval, intersection
from ..kernel.real_intervals import ARITHMETICS, ArrayInterval, Interval
from ..kernel.utils import isnan, subset
from ..linear.Gauss_Seidel import Gauss_Seidel
from .existence_certificates import build_center_preconditioner, krawczyk_operator
from .globopt import split_interval_box


Piece = Tuple[float, float, bool, bool]
Point = Tuple[float, ...]


@dataclass(frozen=True)
class UnivariateNewtonCertificate:
    """A one-dimensional Newton step with explicit finite witnesses."""

    method: str
    center: float
    derivative_bounds: Tuple[float, float]
    operator_pieces: Tuple[Piece, ...]
    enclosure_pieces: Tuple[Piece, ...]
    status: str
    samples_checked: int
    samples_contained: int
    sample_residuals_containing_zero: int
    kahan_division_certified: bool
    is_certified: bool


@dataclass(frozen=True)
class MultivariateNewtonCertificate:
    """A multidimensional Newton step with an explicit outer estimate."""

    center: Point
    residual_center: Tuple[Tuple[float, float], ...]
    operator: object
    enclosure: object
    status: str
    samples_checked: int
    samples_contained: int
    sample_residuals_containing_zero: int
    enclosure_failed: bool
    is_certified: bool


@dataclass(frozen=True)
class KrawczykOperatorCertificate:
    """Krawczyk inclusion, exclusion and radius witnesses (§8.3)."""

    center: Point
    residual_center: Tuple[Tuple[float, float], ...]
    operator: object
    enclosure: object
    spectral_radius_bound: float
    status: str
    has_solution: bool
    is_unique: bool
    samples_checked: int
    samples_contained: int
    sample_residuals_containing_zero: int
    is_certified: bool


@dataclass(frozen=True)
class HansenSenguptaCertificate:
    """Hansen-Sengupta step with component narrowing witnesses (§8.4)."""

    center: Point
    residual_center: Tuple[Tuple[float, float], ...]
    operator: object
    enclosure: object
    narrowed_components: int
    strictly_interior: bool
    status: str
    has_solution: bool
    is_unique: bool
    samples_checked: int
    samples_contained: int
    sample_residuals_containing_zero: int
    enclosure_failed: bool
    is_certified: bool


@dataclass(frozen=True)
class ParametricKrawczykCertificate:
    """Parameter-relaxed Krawczyk enclosure with sampled root witnesses (§8.5)."""

    center: Point
    residual_center: Tuple[Tuple[float, float], ...]
    operator: object
    enclosure: object
    spectral_radius_bound: float
    status: str
    solutions_checked: int
    solutions_contained: int
    solution_residuals_containing_zero: int
    is_certified: bool


@dataclass(frozen=True)
class BranchBox:
    """A terminal box of a branch-and-prune run with its assigned status."""

    lower: Point
    upper: Point
    status: str


@dataclass(frozen=True)
class GlobalZeroBranchResult:
    """Finite branch-and-prune classification for a zero search (§8.6)."""

    sure_boxes: Tuple[BranchBox, ...]
    possible_boxes: Tuple[BranchBox, ...]
    unprocessed_boxes: Tuple[BranchBox, ...]
    pruned_boxes: int
    boxes_processed: int
    splits: int
    splits_verified: int
    solutions_checked: int
    solutions_covered: int
    coverage_verified: bool
    is_certified: bool


@dataclass(frozen=True)
class ConstraintPropagationResult:
    """Finite componentwise constraint-propagation run (§8.7)."""

    box: object
    residual_bounds: Tuple[Tuple[float, float], ...]
    iterations: int
    narrowed_components: int
    inconsistent: bool
    monotone_widths: bool
    converged: bool
    is_certified: bool


def _interval_vector(values: object) -> object:
    """Return an interval vector even for a scalar interval input."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


def _is_empty_bar_exception(error: Exception) -> bool:
    """Recognize the Gauss-Seidel exception that proves an empty intersection."""
    return 'does not intersect the bar X' in str(error)


def _interval_matrix(values: object) -> object:
    """Return an interval matrix even for a scalar interval input."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([[interval_values]])
    if isinstance(interval_values, ArrayInterval) and interval_values.ndim == 1:
        return asinterval(interval_values.data.reshape(-1, 1))
    return interval_values


def _bounds(value: object) -> Tuple[float, float]:
    """Return the endpoint pair of a scalar interval."""
    interval_value = asinterval(value)
    return float(interval_value.a), float(interval_value.b)


def _bounds_tuple(values: object) -> Tuple[Tuple[float, float], ...]:
    """Return endpoint pairs of an interval vector."""
    return tuple(_bounds(component) for component in _interval_vector(values))


def _point(values: object) -> Point:
    """Convert a vector of real numbers or intervals to numeric endpoints."""
    return tuple(float(asinterval(value).mid) for value in values)


def _kahan_from_bounds(bounds: Tuple[float, float]) -> KahanInterval:
    """Build a closed Kahan interval from scalar endpoints."""
    return KahanInterval((KahanPiece(bounds[0], bounds[1]),))


def _kahan_shift(interval: KahanInterval, shift: float) -> KahanInterval:
    """Translate a Kahan interval by a real number."""
    return KahanInterval(
        tuple(
            KahanPiece(
                piece.low - shift,
                piece.high - shift,
                piece.left_open,
                piece.right_open,
            )
            for piece in interval.pieces
        )
    )


def _kahan_pieces(interval: KahanInterval) -> Tuple[Piece, ...]:
    """Expose Kahan pieces as inspectable endpoint tuples."""
    return tuple(
        (piece.low, piece.high, piece.left_open, piece.right_open)
        for piece in interval.pieces
    )


def _pieces_contain(pieces: Sequence[Piece], point: float) -> bool:
    """Check whether a finite point lies in any piece of an extended interval."""
    return any(
        (point > low if left_open else point >= low)
        and (point < high if right_open else point <= high)
        for low, high, left_open, right_open in pieces
    )


def _scalar_piece(bounds: Tuple[float, float]) -> Tuple[Piece, ...]:
    """Represent a finite closed interval as one Kahan-style piece."""
    if np.isnan(bounds[0]) or np.isnan(bounds[1]):
        return ()
    return ((bounds[0], bounds[1], False, False),)


def _scalar_residual_value(residual: Callable[[object], object], point: object) -> object:
    """Evaluate a scalar residual accepting either a scalar or a one-vector."""
    try:
        return asinterval(residual(point))
    except (TypeError, IndexError):
        return asinterval(residual((point,)))


def _residual_contains_zero(residual: Callable[[object], object], point: object) -> bool:
    """Check that a residual evaluated at a sampled point contains zero."""
    value = _scalar_residual_value(residual, point)
    lower = np.asarray(value.a, dtype=np.float64)
    upper = np.asarray(value.b, dtype=np.float64)
    return bool(np.all(lower <= 0.0) and np.all(upper >= 0.0))


def _vector_contains(box: object, point: Sequence[float]) -> bool:
    """Check componentwise containment of a sampled point in an interval vector."""
    return all(
        float(component.a) <= float(value) <= float(component.b)
        for component, value in zip(box, point)
    )


def _sample_witnesses(
    residual: Callable[[object], object],
    pieces: Sequence[Piece],
    roots: Sequence[object],
    tolerance: float = 1e-12,
) -> Tuple[int, int, int]:
    """Count sampled roots and their residual/enclosure agreement."""
    contained = 0
    zero_residuals = 0
    for root in roots:
        point = float(asinterval(root).mid)
        value = _scalar_residual_value(residual, point)
        if float(value.a) <= tolerance and float(value.b) >= -tolerance:
            zero_residuals += 1
        if _pieces_contain(pieces, point):
            contained += 1
    return len(tuple(roots)), contained, zero_residuals


def _vector_sample_witnesses(
    residual: Callable[[object], object],
    enclosure: object,
    roots: Sequence[Sequence[float]],
) -> Tuple[int, int, int]:
    """Count sampled vector roots inside the enclosure and with zero residual."""
    contained = 0
    zero_residuals = 0
    for root in roots:
        point = tuple(float(value) for value in root)
        if _residual_contains_zero(residual, point):
            zero_residuals += 1
        if _vector_contains(enclosure, point):
            contained += 1
    return len(tuple(roots)), contained, zero_residuals


def _spectral_radius_bound(matrix: object) -> float:
    """Return the spectral radius of the nonnegative magnitude matrix."""
    magnitude = np.abs(np.asarray(matrix.mag, dtype=np.float64))
    if magnitude.shape[0] != magnitude.shape[1]:
        raise ValueError('the Krawczyk width matrix must be square')
    return float(np.max(np.abs(np.linalg.eigvals(magnitude))))


def _univariate_certificate(
    method: str,
    residual: Callable[[object], object],
    box: object,
    center: float,
    derivative: Tuple[float, float],
    sample_roots: Sequence[object],
    division_samples: Sequence[float],
) -> UnivariateNewtonCertificate:
    """Evaluate a univariate Newton step from a scalar derivative enclosure."""
    bounds = _bounds(box)
    numerator_bounds = _bounds(_scalar_residual_value(residual, center))
    lower, upper = bounds
    derivative_lower, derivative_upper = derivative
    numerator = (
        0.5 * (numerator_bounds[0] + numerator_bounds[1])
        if np.isfinite(numerator_bounds[0]) and np.isfinite(numerator_bounds[1])
        else numerator_bounds[0]
    )

    division_certified = False
    if derivative_lower > 0.0 or derivative_upper < 0.0:
        numerator_interval = asinterval(Interval(numerator_bounds[0], numerator_bounds[1]))
        quotient = numerator_interval / asinterval(
            Interval(derivative_lower, derivative_upper)
        )
        operator_bounds = _bounds(asinterval(center) - quotient)
        operator_interval = asinterval(Interval(operator_bounds[0], operator_bounds[1]))
        box_interval = asinterval(Interval(bounds[0], bounds[1]))
        enclosure_bounds = _bounds(intersection(box_interval, operator_interval))
        pieces = _scalar_piece(operator_bounds)
        enclosure_pieces = _scalar_piece(enclosure_bounds)
        if not enclosure_pieces:
            status = 'no_solution'
        elif subset(operator_interval, box_interval):
            status = 'unique_existence'
        else:
            status = 'inconclusive'
        is_certified = status in ('no_solution', 'unique_existence')
    else:
        denominator = _kahan_from_bounds(derivative)
        samples = tuple(float(value) for value in division_samples)
        if not samples:
            samples = (lower, center, upper, derivative_lower, derivative_upper)
        if not any(np.isclose(value, numerator) for value in samples):
            samples = samples + (numerator,)
        division = kahan_division_certificate(
            KahanInterval.point(numerator), denominator, samples
        )
        division_certified = bool(division.is_certified)
        quotient = KahanInterval.point(numerator) / denominator
        operator = _kahan_shift(quotient, center)
        pieces = _kahan_pieces(operator)
        enclosure_pieces = _kahan_pieces(operator.intersect(_kahan_from_bounds(bounds)))
        if not enclosure_pieces:
            status = 'no_solution'
        elif len(pieces) > 1:
            status = 'split'
        else:
            status = 'inconclusive'
        is_certified = False

    samples_checked, contained, zero_residuals = _sample_witnesses(
        residual, enclosure_pieces, sample_roots
    )
    return UnivariateNewtonCertificate(
        method=method,
        center=center,
        derivative_bounds=(derivative_lower, derivative_upper),
        operator_pieces=pieces,
        enclosure_pieces=enclosure_pieces,
        status=status,
        samples_checked=samples_checked,
        samples_contained=contained,
        sample_residuals_containing_zero=zero_residuals,
        kahan_division_certified=division_certified,
        is_certified=bool(is_certified),
    )


def newton_univariate_certificate(
    residual: Callable[[object], object],
    derivative: Callable[[object], object],
    box: object,
    center: Optional[float] = None,
    sample_roots: Sequence[float] = (),
    division_samples: Sequence[float] = (),
) -> UnivariateNewtonCertificate:
    """Certify the one-dimensional Newton step of (8.2)–(8.3).

    ``derivative`` must return an interval enclosure of ``f'`` on ``box``.
    When it excludes zero, an empty intersection is an exclusion witness and
    ``N(X, x̃) ⊆ X`` is the uniqueness condition of proposition 8.1.1.  A
    zero-containing derivative is processed with Kahan arithmetic but is never
    marked certified from finite samples alone.
    """
    interval_box = asinterval(box)
    lower, upper = _bounds(interval_box)
    center_value = float(interval_box.mid) if center is None else float(center)
    if not lower <= center_value <= upper:
        raise ValueError('the Newton center must lie in the box')
    derivative_bounds = _bounds(derivative(interval_box))
    return _univariate_certificate(
        'newton',
        residual,
        interval_box,
        center_value,
        derivative_bounds,
        sample_roots,
        division_samples,
    )


def slope_univariate_newton_certificate(
    expression: object,
    box: object,
    center: Optional[float] = None,
    sample_roots: Sequence[float] = (),
    division_samples: Sequence[float] = (),
) -> UnivariateNewtonCertificate:
    """Certify the slope-based univariate Newton operator of §8.1.

    The slope enclosure is the hull of the derivative enclosure and the exact
    endpoint divided difference, which also covers the notation ``f∠`` used in
    the book for slopes.
    """
    interval_box = asinterval(box)
    lower, upper = _bounds(interval_box)
    center_value = float(interval_box.mid) if center is None else float(center)
    if not lower <= center_value <= upper:
        raise ValueError('the Newton center must lie in the box')

    derivative = jacobian_enclosure(expression, (interval_box,))[0]
    derivative_bounds = _bounds(derivative)
    if upper == lower:
        slope_bounds = derivative_bounds
    else:
        left_value = asinterval(natural_form(expression, (asinterval(lower),)))
        right_value = asinterval(natural_form(expression, (asinterval(upper),)))
        endpoint_slope = (right_value - left_value) / (upper - lower)
        endpoint_bounds = _bounds(endpoint_slope)
        slope_bounds = (
            min(derivative_bounds[0], endpoint_bounds[0]),
            max(derivative_bounds[1], endpoint_bounds[1]),
        )

    def residual(point: object) -> object:
        return natural_form(expression, (asinterval(float(asinterval(point).mid)),))

    return _univariate_certificate(
        'slope_newton',
        residual,
        interval_box,
        center_value,
        slope_bounds,
        sample_roots,
        division_samples,
    )


def newton_multivariate_certificate(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    box: object,
    center: Optional[Sequence[float]] = None,
    enclosure: Optional[Callable[..., object]] = None,
    preconditioner: Optional[np.ndarray] = None,
    sample_roots: Sequence[Sequence[float]] = (),
) -> MultivariateNewtonCertificate:
    """Evaluate the multidimensional Newton operator (8.10) on a box.

    ``enclosure`` defaults to interval Gauss-Seidel and plays the role of
    ``Encl`` in the book.  The result reports empty intersections, inclusion and
    sampled-root witnesses; it does not prove that the enclosure procedure is
    globally optimal.
    """
    interval_box = _interval_vector(box)
    center_value = (
        _interval_vector(interval_box.mid)
        if center is None
        else _interval_vector(center)
    )
    jacobian_box = _interval_matrix(jacobian(tuple(interval_box)))
    residual_center = _interval_vector(residual(tuple(center_value)))
    if preconditioner is None:
        preconditioner = build_center_preconditioner(jacobian_box.mid)

    preconditioned_matrix = preconditioner @ jacobian_box
    preconditioned_rhs = -preconditioner @ residual_center
    enclosure_function = Gauss_Seidel if enclosure is None else enclosure
    enclosure_failed = False
    exclusion_witness = False
    try:
        correction = enclosure_function(
            preconditioned_matrix,
            preconditioned_rhs,
            x0=interval_box - center_value,
        )
    except Exception as error:
        exclusion_witness = _is_empty_bar_exception(error)
        enclosure_failed = not exclusion_witness
        correction = np.nan * np.ones(len(interval_box))

    operator = center_value + correction
    enclosed = intersection(interval_box, operator)
    if enclosure_failed:
        status = 'inconclusive'
    elif exclusion_witness or isnan(enclosed).any():
        status = 'no_solution'
    elif subset(operator, interval_box):
        status = 'unique_existence'
    else:
        status = 'inconclusive'

    roots = tuple(tuple(float(value) for value in root) for root in sample_roots)
    checked, contained, zero_residuals = _vector_sample_witnesses(
        lambda point: residual(tuple(asinterval(value) for value in point)),
        enclosed,
        roots,
    )
    return MultivariateNewtonCertificate(
        center=_point(center_value),
        residual_center=_bounds_tuple(residual_center),
        operator=operator,
        enclosure=enclosed,
        status=status,
        samples_checked=checked,
        samples_contained=contained,
        sample_residuals_containing_zero=zero_residuals,
        enclosure_failed=enclosure_failed,
        is_certified=status in ('no_solution', 'unique_existence'),
    )


def krawczyk_operator_certificate(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    box: object,
    center: Optional[Sequence[float]] = None,
    preconditioner: Optional[np.ndarray] = None,
    sample_roots: Sequence[Sequence[float]] = (),
) -> KrawczykOperatorCertificate:
    """Evaluate Krawczyk's operator with inclusion and radius witnesses (§8.3)."""
    interval_box = _interval_vector(box)
    center_value = (
        _interval_vector(interval_box.mid)
        if center is None
        else _interval_vector(center)
    )
    jacobian_box = _interval_matrix(jacobian(tuple(interval_box)))
    residual_center = _interval_vector(residual(tuple(center_value)))
    if preconditioner is None:
        preconditioner = build_center_preconditioner(jacobian_box.mid)

    operator = krawczyk_operator(
        residual, jacobian_box, interval_box, center_value, preconditioner
    )
    enclosed = intersection(interval_box, operator)
    width_matrix = np.eye(preconditioner.shape[0]) - preconditioner @ jacobian_box
    radius = _spectral_radius_bound(width_matrix)
    strictly_interior = is_strict_subset(operator, interval_box)

    if isnan(enclosed).any():
        status = 'no_solution'
    elif subset(operator, interval_box):
        status = 'unique_existence' if strictly_interior and radius < 1.0 else 'existence'
    else:
        status = 'inconclusive'

    roots = tuple(tuple(float(value) for value in root) for root in sample_roots)
    checked, contained, zero_residuals = _vector_sample_witnesses(
        lambda point: residual(tuple(asinterval(value) for value in point)),
        enclosed,
        roots,
    )
    has_solution = status in ('existence', 'unique_existence')
    return KrawczykOperatorCertificate(
        center=_point(center_value),
        residual_center=_bounds_tuple(residual_center),
        operator=operator,
        enclosure=enclosed,
        spectral_radius_bound=radius,
        status=status,
        has_solution=has_solution,
        is_unique=status == 'unique_existence',
        samples_checked=checked,
        samples_contained=contained,
        sample_residuals_containing_zero=zero_residuals,
        is_certified=status in ('no_solution', 'existence', 'unique_existence'),
    )


def hansen_sengupta_operator_certificate(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    box: object,
    center: Optional[Sequence[float]] = None,
    preconditioner: Optional[np.ndarray] = None,
    sample_roots: Sequence[Sequence[float]] = (),
) -> HansenSenguptaCertificate:
    """Evaluate a Gauss-Seidel Hansen-Sengupta step with component witnesses (§8.4).

    The preconditioned interval system is passed to ``Gauss_Seidel`` directly,
    without re-wrapping an interval matrix as endpoint pairs.
    """
    interval_box = _interval_vector(box)
    center_value = (
        _interval_vector(interval_box.mid)
        if center is None
        else _interval_vector(center)
    )
    jacobian_box = _interval_matrix(jacobian(tuple(interval_box)))
    residual_center = _interval_vector(residual(tuple(center_value)))
    if preconditioner is None:
        preconditioner = build_center_preconditioner(jacobian_box.mid)

    preconditioned_matrix = preconditioner @ jacobian_box
    preconditioned_rhs = -preconditioner @ residual_center
    enclosure_failed = False
    exclusion_witness = False
    try:
        correction = Gauss_Seidel(
            preconditioned_matrix,
            preconditioned_rhs,
            x0=interval_box - center_value,
        )
    except Exception as error:
        exclusion_witness = _is_empty_bar_exception(error)
        enclosure_failed = not exclusion_witness
        correction = np.nan * np.ones(len(interval_box))
    operator = center_value + correction
    enclosed = intersection(interval_box, operator)
    old_widths = np.asarray(interval_box.wid, dtype=np.float64)
    new_widths = np.asarray(operator.wid, dtype=np.float64)
    narrowed = int(np.sum(new_widths < old_widths))
    strictly_interior = is_strict_subset(operator, interval_box)

    if enclosure_failed:
        status = 'inconclusive'
    elif exclusion_witness or isnan(enclosed).any():
        status = 'no_solution'
    elif strictly_interior:
        status = 'unique_existence'
    elif subset(operator, interval_box):
        status = 'existence'
    else:
        status = 'inconclusive'

    roots = tuple(tuple(float(value) for value in root) for root in sample_roots)
    checked, contained, zero_residuals = _vector_sample_witnesses(
        lambda point: residual(tuple(asinterval(value) for value in point)),
        enclosed,
        roots,
    )
    has_solution = status in ('existence', 'unique_existence')
    return HansenSenguptaCertificate(
        center=_point(center_value),
        residual_center=_bounds_tuple(residual_center),
        operator=operator,
        enclosure=enclosed,
        narrowed_components=narrowed,
        strictly_interior=strictly_interior,
        status=status,
        has_solution=has_solution,
        is_unique=status == 'unique_existence',
        samples_checked=checked,
        samples_contained=contained,
        sample_residuals_containing_zero=zero_residuals,
        enclosure_failed=enclosure_failed,
        is_certified=status in ('no_solution', 'existence', 'unique_existence'),
    )


def parametric_krawczyk_certificate(
    residual: Callable[[object, object], object],
    jacobian: Callable[[object, object], object],
    box: object,
    parameter_box: object,
    center: Optional[Sequence[float]] = None,
    preconditioner: Optional[np.ndarray] = None,
    known_solutions: Sequence[Tuple[Sequence[float], Sequence[float]]] = (),
) -> ParametricKrawczykCertificate:
    """Enclose parameter-dependent solutions using §8.5's Krawczyk operator.

    ``residual`` and ``jacobian`` accept ``(parameter_bounds, point_bounds)``.
    The relaxed enclosure is computed over the whole parameter box, while
    ``known_solutions`` supplies explicit ``(a, x)`` witnesses that are checked
    for zero residual and containment.
    """
    interval_box = _interval_vector(box)
    parameter_interval = _interval_vector(parameter_box)
    center_value = (
        _interval_vector(interval_box.mid)
        if center is None
        else _interval_vector(center)
    )
    jacobian_box = _interval_matrix(
        jacobian(tuple(parameter_interval), tuple(interval_box))
    )
    residual_center = _interval_vector(
        residual(tuple(parameter_interval), tuple(center_value))
    )
    if preconditioner is None:
        preconditioner = build_center_preconditioner(jacobian_box.mid)

    width_matrix = np.eye(preconditioner.shape[0]) - preconditioner @ jacobian_box
    operator = (
        center_value
        - preconditioner @ residual_center
        + width_matrix @ (interval_box - center_value)
    )
    enclosed = intersection(interval_box, operator)
    radius = _spectral_radius_bound(width_matrix)
    if isnan(enclosed).any():
        status = 'no_solution'
    elif subset(operator, interval_box):
        status = 'unique_existence' if radius < 1.0 else 'existence'
    else:
        status = 'inconclusive'

    checked = 0
    contained = 0
    zero_residuals = 0
    for parameter_point, solution_point in known_solutions:
        checked += 1
        point = tuple(float(value) for value in solution_point)
        parameter = tuple(float(value) for value in parameter_point)
        sampled = residual(
            tuple(asinterval(value) for value in parameter),
            tuple(asinterval(value) for value in point),
        )
        if _residual_contains_zero(lambda _: sampled, point):
            zero_residuals += 1
        if _vector_contains(enclosed, point):
            contained += 1

    return ParametricKrawczykCertificate(
        center=_point(center_value),
        residual_center=_bounds_tuple(residual_center),
        operator=operator,
        enclosure=enclosed,
        spectral_radius_bound=radius,
        status=status,
        solutions_checked=checked,
        solutions_contained=contained,
        solution_residuals_containing_zero=zero_residuals,
        is_certified=status in ('no_solution', 'existence', 'unique_existence'),
    )


def natural_range_zero_status(
    residual: Callable[[object], object],
    tolerance: float = 1e-12,
) -> Callable[[object], str]:
    """Build an exclusion test from an interval extension of ``F`` (§8.6)."""
    def classify(box: object) -> str:
        values = _interval_vector(residual(tuple(_interval_vector(box))))
        if any(float(value.a) > tolerance or float(value.b) < -tolerance for value in values):
            return 'empty'
        return 'unknown'

    return classify


def verified_zero_status(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    method: str = 'krawczyk',
) -> Callable[[object], str]:
    """Build a box test from a verified nonlinear operator (§8.6)."""
    if method not in ('krawczyk', 'newton'):
        raise ValueError("method must be 'krawczyk' or 'newton'")

    def classify(box: object) -> str:
        if method == 'krawczyk':
            certificate = krawczyk_operator_certificate(residual, jacobian, box)
        else:
            certificate = newton_multivariate_certificate(residual, jacobian, box)
        if certificate.status == 'no_solution':
            return 'empty'
        if certificate.has_solution:
            return 'sure'
        return 'unknown'

    return classify


def global_zero_branch_certificate(
    box: object,
    status: Callable[[object], str],
    delta: float,
    maxiter: int = 1000,
    known_solutions: Sequence[Sequence[float]] = (),
) -> GlobalZeroBranchResult:
    """Run table 8.1's branch-and-prune loop on a finite budget.

    ``status`` must return ``'empty'``, ``'sure'`` or ``'unknown'``.  Children of
    every split are checked to cover the parent exactly, and all sampled roots
    must lie in one of the returned boxes for ``coverage_verified`` to hold.
    Terminal boxes of width at most ``delta`` are classified as sure or
    possible; larger boxes remaining when the budget runs out are unprocessed.
    """
    if delta <= 0.0:
        raise ValueError('delta must be positive')
    if maxiter < 0:
        raise ValueError('maxiter must be non-negative')

    initial = _interval_vector(box)
    queue = [initial]
    sure: list[BranchBox] = []
    possible: list[BranchBox] = []
    unprocessed: list[BranchBox] = []
    processed = 0
    pruned = 0
    splits = 0
    splits_verified = 0

    def as_branch(current: object, label: str) -> BranchBox:
        return BranchBox(
            lower=tuple(float(value) for value in current.a),
            upper=tuple(float(value) for value in current.b),
            status=label,
        )

    while queue and processed < maxiter:
        current = queue.pop(0)
        processed += 1
        verdict = status(current)
        if verdict not in ('empty', 'sure', 'unknown'):
            raise ValueError(f'unknown branch status: {verdict}')
        if verdict == 'empty':
            pruned += 1
            continue
        if float(np.max(current.wid)) <= delta:
            (sure if verdict == 'sure' else possible).append(as_branch(current, verdict))
            continue

        coordinate = int(np.argmax(np.asarray(current.wid, dtype=np.float64)))
        lower_half, upper_half = split_interval_box(current, coordinate)
        parent = current[coordinate]
        parent_lower = float(parent.a)
        parent_upper = float(parent.b)
        midpoint = float(parent.mid)
        splits += 1
        if (
            float(lower_half[coordinate].a) == parent_lower
            and float(lower_half[coordinate].b) == midpoint
            and float(upper_half[coordinate].a) == midpoint
            and float(upper_half[coordinate].b) == parent_upper
        ):
            splits_verified += 1
        queue.extend((lower_half, upper_half))

    unprocessed.extend(as_branch(current, 'unprocessed') for current in queue)
    terminal = sure + possible + unprocessed
    solutions = tuple(tuple(float(value) for value in root) for root in known_solutions)
    covered = sum(
        1
        for root in solutions
        if any(
            all(
                branch.lower[index] <= value <= branch.upper[index]
                for index, value in enumerate(root)
            )
            for branch in terminal
        )
    )
    coverage_verified = splits_verified == splits and covered == len(solutions)
    return GlobalZeroBranchResult(
        sure_boxes=tuple(sure),
        possible_boxes=tuple(possible),
        unprocessed_boxes=tuple(unprocessed),
        pruned_boxes=pruned,
        boxes_processed=processed,
        splits=splits,
        splits_verified=splits_verified,
        solutions_checked=len(solutions),
        solutions_covered=covered,
        coverage_verified=bool(coverage_verified),
        is_certified=bool(coverage_verified and not possible and not unprocessed),
    )


def constraint_propagation_certificate(
    expressions: Sequence[object],
    box: object,
    tolerance: float = 1e-12,
    maxiter: int = 100,
) -> ConstraintPropagationResult:
    """Propagate scalar equations by componentwise Newton corrections (§8.7).

    Each equation with a zero-free derivative enclosure narrows every variable
    by the componentwise Newton correction ``x_j - F_i(c)/F'_ij(X)`` at the
    current center ``c``; a residual band excluding zero proves inconsistency.
    ``is_certified`` means either an inconsistency was proven or the iteration
    reached a monotone fixed box; it does not claim existence or uniqueness.
    """
    if not expressions:
        raise ValueError('at least one equation is required')
    if tolerance <= 0.0:
        raise ValueError('tolerance must be positive')
    if maxiter < 0:
        raise ValueError('maxiter must be non-negative')

    current = _interval_vector(box)
    narrowed_total = 0
    monotone = True
    previous_widths = np.asarray(current.wid, dtype=np.float64)
    residual_bounds: Tuple[Tuple[float, float], ...] = ()
    inconsistent = False
    converged = False
    iterations = 0

    for iteration in range(1, maxiter + 1):
        iterations = iteration
        residuals = tuple(
            asinterval(natural_form(expression, tuple(current)))
            for expression in expressions
        )
        residual_bounds = _bounds_tuple(residuals)
        if any(value.a > 0.0 or value.b < 0.0 for value in residuals):
            inconsistent = True
            break

        iteration_narrowings = 0
        center_point = tuple(asinterval(value) for value in current.mid)
        for expression, residual in zip(expressions, residuals):
            derivatives = _interval_vector(jacobian_enclosure(expression, tuple(current)))
            centered_residual = asinterval(natural_form(expression, center_point))
            for index, derivative in enumerate(derivatives):
                if not (float(derivative.a) > 0.0 or float(derivative.b) < 0.0):
                    continue
                candidate = current[index] - centered_residual / derivative
                candidate = intersection(current[index], candidate)
                if isnan(candidate):
                    inconsistent = True
                    break
                if float(candidate.wid) < float(current[index].wid) - tolerance:
                    iteration_narrowings += 1
                current[index] = candidate
            if inconsistent:
                break

        narrowed_total += iteration_narrowings
        new_widths = np.asarray(current.wid, dtype=np.float64)
        monotone = bool(monotone and np.all(new_widths <= previous_widths + tolerance))
        if np.max(np.abs(new_widths - previous_widths)) <= tolerance:
            previous_widths = new_widths
            converged = True
            break
        previous_widths = new_widths

    return ConstraintPropagationResult(
        box=current,
        residual_bounds=residual_bounds,
        iterations=iterations,
        narrowed_components=narrowed_total,
        inconsistent=inconsistent,
        monotone_widths=monotone,
        converged=converged,
        is_certified=bool(inconsistent or (converged and monotone)),
    )
