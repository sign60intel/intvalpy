"""Inverse interval matrices and Schultz enclosures (Shary §2.7).

Shary defines the inverse interval matrix as the interval hull of all point
inverses inside a regular interval matrix.  For 2-by-2 matrices the hull is
computed exactly here by the vertex monotonicity argument from the book, using
rational arithmetic.  For larger matrices a Neumann-series enclosure is built
from a preconditioner with a contraction bound ``||I - C A|| < 1``.

The certificates verify enclosure of sampled point inverses.  They do not
claim that the general problem of computing the exact hull is tractable; the
book notes that it is NP-hard.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Optional, Sequence, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval
from ..kernel.utils import mag


@dataclass(frozen=True)
class InverseMatrixEnclosureResult:
    """Neumann-series enclosure of the inverse of an interval matrix."""

    preconditioner: np.ndarray
    residual_bound: float
    radius_bound: float
    enclosure: object
    is_certified: bool


@dataclass(frozen=True)
class InverseMatrixCertificate:
    """Certificate that sampled point inverses lie in an interval enclosure."""

    inverse_enclosure: object
    sampled_matrices: int
    maximum_lower_violation: float
    maximum_upper_violation: float
    is_certified: bool


@dataclass(frozen=True)
class SchultzIterationResult:
    """Residual bounds and sampled containment for interval Schultz steps."""

    residual_bounds: Tuple[float, ...]
    final_enclosure: object
    sampled_matrices: int
    samples_enclosed: bool
    is_contractive: bool

    @property
    def is_certified(self) -> bool:
        """Whether contraction and sampled enclosure both hold."""
        return bool(self.is_contractive and self.samples_enclosed)


def _as_interval_matrix(matrix: object) -> object:
    """Normalize input to a two-dimensional array interval."""
    interval_matrix = asinterval(matrix)
    numeric_entries = getattr(interval_matrix, 'data', interval_matrix)
    if np.asarray(numeric_entries).ndim != 2:
        raise ValueError('inverse matrix contracts require a 2-D interval matrix')
    return interval_matrix


def _interval_matrix_from_bounds(lower: np.ndarray, upper: np.ndarray) -> object:
    """Build an array interval from numerical lower and upper bounds."""
    lower_array = np.asarray(lower, dtype=float)
    upper_array = np.asarray(upper, dtype=float)
    if lower_array.shape != upper_array.shape:
        raise ValueError('lower and upper bounds must have matching shapes')
    entries = np.array(
        [
            [Interval(float(low), float(high)) for low, high in zip(lower_row, upper_row)]
            for lower_row, upper_row in zip(lower_array, upper_array)
        ],
        dtype=object,
    )
    return asinterval(entries)


def _outward_upper(value: Fraction) -> float:
    """Round a rational bound upward to the neighboring float."""
    return float(np.nextafter(float(value), np.inf))


def _outward_lower(value: Fraction) -> float:
    """Round a rational bound downward to the neighboring float."""
    return float(np.nextafter(float(value), -np.inf))


def _endpoint(interval_value: object, upper: bool) -> Fraction:
    """Convert an interval endpoint to an exact rational number."""
    endpoint = float(interval_value.b if upper else interval_value.a)
    if not np.isfinite(endpoint):
        raise ValueError('inverse contracts require finite interval endpoints')
    return Fraction(endpoint)


def inverse_interval_matrix_2x2(matrix: object) -> object:
    """Compute the exact interval hull of the inverse of a 2-by-2 matrix.

    Every entry of a 2-by-2 inverse is monotone in each of the four matrix
    entries on a nonsingular interval matrix, so the extrema are attained at
    the sixteen vertices.  Rational arithmetic avoids cancellation in the
    determinant; the final bounds are rounded outward.
    """
    interval_matrix = _as_interval_matrix(matrix)
    entries = np.asarray(getattr(interval_matrix, 'data', interval_matrix), dtype=object)
    if entries.shape != (2, 2):
        raise ValueError('exact inverse hull requires a 2-by-2 matrix')

    a_bounds = (_endpoint(entries[0, 0], False), _endpoint(entries[0, 0], True))
    b_bounds = (_endpoint(entries[0, 1], False), _endpoint(entries[0, 1], True))
    c_bounds = (_endpoint(entries[1, 0], False), _endpoint(entries[1, 0], True))
    d_bounds = (_endpoint(entries[1, 1], False), _endpoint(entries[1, 1], True))

    determinant_values = [
        first_a * first_d - first_b * first_c
        for first_a in a_bounds
        for first_b in b_bounds
        for first_c in c_bounds
        for first_d in d_bounds
    ]
    if min(determinant_values) <= 0 <= max(determinant_values):
        raise ValueError('interval matrix may be singular; inverse is undefined')

    component_values: Tuple[Tuple[Fraction, ...], ...] = tuple(
        [] for _ in range(4)
    )
    for first_a in a_bounds:
        for first_b in b_bounds:
            for first_c in c_bounds:
                for first_d in d_bounds:
                    determinant = first_a * first_d - first_b * first_c
                    point_inverse = (
                        first_d / determinant,
                        -first_b / determinant,
                        -first_c / determinant,
                        first_a / determinant,
                    )
                    for index, value in enumerate(point_inverse):
                        component_values[index].append(value)

    lower_bounds = np.array(
        [[min(component_values[0]), min(component_values[1])],
         [min(component_values[2]), min(component_values[3])]]
    )
    upper_bounds = np.array(
        [[max(component_values[0]), max(component_values[1])],
         [max(component_values[2]), max(component_values[3])]]
    )
    outward_lower = np.vectorize(_outward_lower)(lower_bounds)
    outward_upper = np.vectorize(_outward_upper)(upper_bounds)
    return _interval_matrix_from_bounds(outward_lower, outward_upper)


def inverse_matrix_enclosure(matrix: object,
                             preconditioner: Optional[object] = None) -> InverseMatrixEnclosureResult:
    """Build a Neumann-series enclosure from a preconditioner."""
    interval_matrix = _as_interval_matrix(matrix)
    entries = np.asarray(getattr(interval_matrix, 'data', interval_matrix), dtype=object)
    dimension = entries.shape[0]
    if entries.shape[1] != dimension:
        raise ValueError('inverse matrix enclosure requires a square matrix')

    if preconditioner is None:
        midpoint = np.asarray(
            np.vectorize(lambda entry: float((entry.a + entry.b) / 2.0))(entries),
            dtype=float,
        )
        if midpoint.shape != (dimension, dimension):
            raise ValueError('preconditioner shape must match the interval matrix')
        try:
            numeric_inverse = np.linalg.inv(midpoint)
        except np.linalg.LinAlgError as error:
            raise ValueError('midpoint preconditioner is singular') from error
    else:
        numeric_inverse = np.asarray(preconditioner, dtype=float)
        if numeric_inverse.shape != (dimension, dimension):
            raise ValueError('preconditioner shape must match the interval matrix')

    identity = asinterval(np.eye(dimension))
    residual = identity - asinterval(numeric_inverse) @ interval_matrix
    residual_moduli = np.asarray(
        np.vectorize(mag)(getattr(residual, 'data', residual)), dtype=float
    )
    residual_bound = float(np.max(np.sum(residual_moduli, axis=1)))
    residual_bound = float(np.nextafter(residual_bound, np.inf))
    if residual_bound >= 1.0:
        raise ValueError(
            'inverse enclosure requires ||I - C A|| < 1; '
            f'computed bound is {residual_bound}'
        )
    radius_scale = residual_bound / (1.0 - residual_bound)
    row_maxima = np.max(np.abs(numeric_inverse), axis=1, keepdims=True)
    radius = np.broadcast_to(radius_scale * row_maxima, numeric_inverse.shape)
    lower = numeric_inverse - radius
    upper = numeric_inverse + radius
    return InverseMatrixEnclosureResult(
        preconditioner=numeric_inverse,
        residual_bound=residual_bound,
        radius_bound=float(np.max(radius)),
        enclosure=_interval_matrix_from_bounds(lower, upper),
        is_certified=True,
    )


def _sample_point_matrix(interval_matrix: object, generator: np.random.Generator) -> np.ndarray:
    """Sample a point matrix uniformly from an interval matrix."""
    entries = np.asarray(getattr(interval_matrix, 'data', interval_matrix), dtype=object)
    lower = np.vectorize(lambda entry: float(entry.a))(entries)
    upper = np.vectorize(lambda entry: float(entry.b))(entries)
    return generator.uniform(lower, upper)


def _enclosure_violations(enclosure: object, point_inverse: np.ndarray) -> Tuple[float, float]:
    """Measure how far a point inverse lies outside an interval enclosure."""
    entries = np.asarray(getattr(enclosure, 'data', enclosure), dtype=object)
    lower = np.vectorize(lambda entry: float(entry.a))(entries)
    upper = np.vectorize(lambda entry: float(entry.b))(entries)
    lower_violation = float(np.max(np.maximum(lower - point_inverse, 0.0)))
    upper_violation = float(np.max(np.maximum(point_inverse - upper, 0.0)))
    return lower_violation, upper_violation


def inverse_interval_matrix_certificate(matrix: object,
                                        sample_count: int = 64,
                                        seed: int = 8123) -> InverseMatrixCertificate:
    """Check an inverse enclosure against sampled point matrices."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    interval_matrix = _as_interval_matrix(matrix)
    entries = np.asarray(getattr(interval_matrix, 'data', interval_matrix), dtype=object)
    if entries.shape[0] != entries.shape[1]:
        raise ValueError('inverse certificate requires a square matrix')
    if entries.shape == (2, 2):
        enclosure = inverse_interval_matrix_2x2(interval_matrix)
    else:
        enclosure = inverse_matrix_enclosure(interval_matrix).enclosure

    generator = np.random.default_rng(seed)
    maximum_lower = 0.0
    maximum_upper = 0.0
    checked = 0
    for _ in range(sample_count):
        point_matrix = _sample_point_matrix(interval_matrix, generator)
        determinant = np.linalg.det(point_matrix)
        if abs(determinant) < 1e-14:
            continue
        lower_violation, upper_violation = _enclosure_violations(
            enclosure, np.linalg.inv(point_matrix)
        )
        maximum_lower = max(maximum_lower, lower_violation)
        maximum_upper = max(maximum_upper, upper_violation)
        checked += 1
    return InverseMatrixCertificate(
        inverse_enclosure=enclosure,
        sampled_matrices=checked,
        maximum_lower_violation=maximum_lower,
        maximum_upper_violation=maximum_upper,
        is_certified=bool(checked > 0 and max(maximum_lower, maximum_upper) <= 1e-10),
    )


def schultz_interval_iteration(matrix: object,
                               initial_enclosure: object,
                               iterations: int = 3) -> object:
    """Run the interval Schultz iteration (2.44) on an inverse enclosure."""
    if iterations < 1:
        raise ValueError('iterations must be positive')
    interval_matrix = _as_interval_matrix(matrix)
    enclosure = _as_interval_matrix(initial_enclosure)
    entries = np.asarray(getattr(interval_matrix, 'data', interval_matrix), dtype=object)
    dimension = entries.shape[0]
    if entries.shape[1] != dimension:
        raise ValueError('Schultz iteration requires a square matrix')
    identity = asinterval(np.eye(dimension))
    current = enclosure
    for _ in range(iterations):
        midpoint = np.asarray(
            np.vectorize(lambda entry: float((entry.a + entry.b) / 2.0))(
                np.asarray(getattr(current, 'data', current), dtype=object)
            ),
            dtype=float,
        )
        midpoint_interval = asinterval(midpoint)
        current = midpoint_interval + current @ (identity - interval_matrix @ midpoint_interval)
    return current


def schultz_contraction_certificate(matrix: object,
                                    initial_inverse: object,
                                    iterations: int = 3,
                                    sample_count: int = 32,
                                    seed: int = 9137) -> SchultzIterationResult:
    """Check residual contraction and enclosure of sampled inverse matrices."""
    interval_matrix = _as_interval_matrix(matrix)
    entries = np.asarray(getattr(interval_matrix, 'data', interval_matrix), dtype=object)
    dimension = entries.shape[0]
    if entries.shape[1] != dimension:
        raise ValueError('Schultz certificate requires a square matrix')
    numeric_inverse = np.asarray(initial_inverse, dtype=float)
    if numeric_inverse.shape != (dimension, dimension):
        raise ValueError('initial inverse shape must match the interval matrix')

    residual_bounds = []
    current_inverse = numeric_inverse.copy()
    for _ in range(iterations):
        residual = np.eye(dimension) - current_inverse @ np.asarray(
            np.vectorize(lambda entry: float((entry.a + entry.b) / 2.0))(entries),
            dtype=float,
        )
        residual_bounds.append(float(np.max(np.sum(np.abs(residual), axis=1))))
        current_inverse = current_inverse + current_inverse @ residual

    radius = 0.05 * np.abs(numeric_inverse) + 1e-6
    initial_enclosure = _interval_matrix_from_bounds(
        numeric_inverse - radius, numeric_inverse + radius
    )
    final_enclosure = schultz_interval_iteration(
        interval_matrix, initial_enclosure, iterations=iterations
    )
    generator = np.random.default_rng(seed)
    samples_enclosed = True
    checked = 0
    for _ in range(sample_count):
        point_matrix = _sample_point_matrix(interval_matrix, generator)
        if abs(np.linalg.det(point_matrix)) < 1e-14:
            continue
        lower_violation, upper_violation = _enclosure_violations(
            final_enclosure, np.linalg.inv(point_matrix)
        )
        samples_enclosed = samples_enclosed and max(
            lower_violation, upper_violation
        ) <= 1e-8
        checked += 1
    is_contractive = all(
        later <= earlier for earlier, later in zip(residual_bounds, residual_bounds[1:])
    )
    return SchultzIterationResult(
        residual_bounds=tuple(residual_bounds),
        final_enclosure=final_enclosure,
        sampled_matrices=checked,
        samples_enclosed=bool(checked > 0 and samples_enclosed),
        is_contractive=bool(is_contractive and residual_bounds[-1] < 1.0),
    )
