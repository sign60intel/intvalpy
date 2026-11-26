"""Multimetrics and Lipschitz contracts for interval vectors and matrices
(Shary §2.4).

A multimetric applies the scalar endpoint distance componentwise.  The
algebraic metric ``dist(a, b) = ||a ⊖ b||`` uses Kaucher inner subtraction and
coincides with the Hausdorff endpoint metric for proper intervals.  The
Lipschitz certificates verify the finite-sample form of the inequalities
(2.22)--(2.24) for interval multiplication.

All checks are sample-based contracts; they do not assert the general
topological theorems of §2.4.
"""

from dataclasses import dataclass
from typing import Callable, Sequence

import numpy as np

from .preprocessing import asinterval
from .real_intervals import ARITHMETICS, Interval
from .utils import dist, mag


@dataclass(frozen=True)
class MultimetricLipschitzResult:
    """Sampled verification of a multimetric Lipschitz inequality."""

    maximum_left_distance: float
    maximum_right_distance: float
    inequality_holds: bool
    sampled_products: int
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether every sampled product satisfies the inequality."""
        return bool(self.inequality_holds)


@dataclass(frozen=True)
class PContractionResult:
    """Sampled verification of a P-contraction bound (2.24)."""

    contraction_matrix: np.ndarray
    spectral_radius_bound: float
    maximum_violation: float
    sampled_pairs: int
    is_certified: bool


def _as_interval_array(values: object) -> np.ndarray:
    """Return the object array of scalar interval entries."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        entries = np.empty(1, dtype=object)
        entries[0] = interval_values
        return entries
    return np.asarray(getattr(interval_values, 'data', interval_values), dtype=object)


def _as_magnitude_array(values: object) -> np.ndarray:
    """Return interval moduli as a floating-point array."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return np.asarray([float(mag(interval_values))], dtype=float)
    data = getattr(interval_values, 'data', interval_values)
    return np.asarray(np.vectorize(mag)(data), dtype=float)


def interval_multimetric(first: object, second: object) -> np.ndarray:
    """Compute the componentwise endpoint distance (2.19) or (2.21)."""
    first_entries = _as_interval_array(first)
    second_entries = _as_interval_array(second)
    if first_entries.shape != second_entries.shape:
        raise ValueError('multimetric operands must have matching shapes')
    return np.asarray(
        np.vectorize(lambda left, right: float(dist(left, right)))(
            first_entries, second_entries
        ),
        dtype=float,
    )


def interval_algebraic_metric(first: object, second: object) -> object:
    """Compute ``first ⊖ second`` componentwise (Kaucher inner subtraction)."""
    first_entries = _as_interval_array(first)
    second_entries = _as_interval_array(second)
    if first_entries.shape != second_entries.shape:
        raise ValueError('algebraic metric operands must have matching shapes')
    difference = np.vectorize(
        lambda left, right: left + right.opp
    )(first_entries, second_entries)
    return asinterval(difference)


def interval_multimetric_from_norm(first: object, second: object,
                                   order: object = np.inf,
                                   weights: object = None) -> float:
    """Compute ``||first ⊖ second||`` for proper interval vectors."""
    from .interval_norms import interval_vector_norm

    algebraic_difference = interval_algebraic_metric(first, second)
    return interval_vector_norm(algebraic_difference, order=order, weights=weights)


def interval_multimetric_convergence_certificate(sequence: Sequence[object],
                                                 tolerance: float = 1e-12) -> object:
    """Check proposition 2.4.1: endpoint convergence of a vector sequence.

    The returned limit is the interval vector formed from the limits of the
    endpoint sequences; the final distance measures convergence of the given
    finite initial segment to that limit.
    """
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    entries = tuple(sequence)
    if not entries:
        raise ValueError('convergence certificate requires a nonempty sequence')
    lower_sequences = []
    upper_sequences = []
    for value in entries:
        interval_entries = _as_interval_array(value).reshape(-1)
        lower_sequences.append(
            [float(entry.a) for entry in interval_entries]
        )
        upper_sequences.append(
            [float(entry.b) for entry in interval_entries]
        )
    lower_limit = np.array(lower_sequences[-1], dtype=float)
    upper_limit = np.array(upper_sequences[-1], dtype=float)
    lower_error = max(
        float(np.max(np.abs(np.asarray(lower, dtype=float) - lower_limit)))
        for lower in lower_sequences
    )
    upper_error = max(
        float(np.max(np.abs(np.asarray(upper, dtype=float) - upper_limit)))
        for upper in upper_sequences
    )
    is_nested = all(
        bool(np.all(np.asarray(lower_sequences[index + 1], dtype=float)
                    >= np.asarray(lower_sequences[index], dtype=float) - tolerance))
        and bool(np.all(np.asarray(upper_sequences[index + 1], dtype=float)
                        <= np.asarray(upper_sequences[index], dtype=float) + tolerance))
        for index in range(len(entries) - 1)
    )
    limit_entries = np.empty((1, lower_limit.size), dtype=object)
    for index, (lower, upper) in enumerate(zip(lower_limit, upper_limit)):
        limit_entries[0, index] = Interval(float(lower), float(upper))
    return asinterval(limit_entries), lower_error, upper_error, is_nested, (
        max(lower_error, upper_error) <= tolerance
    )


def _matrix_product(first: object, second: object) -> object:
    """Multiply two normalized interval matrices."""
    return asinterval(first) @ asinterval(second)


def multimetric_lipschitz_certificate(matrix: object,
                                      first: object,
                                      second: object,
                                      tolerance: float = 1e-10) -> MultimetricLipschitzResult:
    """Verify ``Dist(A B, A C) <= |A| Dist(B, C)`` (2.22)--(2.23)."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    left_product = _matrix_product(matrix, first)
    right_product = _matrix_product(matrix, second)
    left_distance = interval_multimetric(left_product, right_product)
    right_distance = interval_multimetric(first, second)
    bound = _as_magnitude_array(matrix) @ right_distance
    violation = float(np.max(left_distance - bound))
    return MultimetricLipschitzResult(
        maximum_left_distance=float(np.max(left_distance)),
        maximum_right_distance=float(np.max(right_distance)),
        inequality_holds=bool(violation <= tolerance),
        sampled_products=1,
        tolerance=tolerance,
    )


def multimetric_right_lipschitz_certificate(first_matrix: object,
                                            second_matrix: object,
                                            matrix: object,
                                            tolerance: float = 1e-10) -> MultimetricLipschitzResult:
    """Verify ``Dist(A C, B C) <= Dist(A, B) |C|`` (2.4.4)."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    left_product = _matrix_product(first_matrix, matrix)
    right_product = _matrix_product(second_matrix, matrix)
    left_distance = interval_multimetric(left_product, right_product)
    matrix_distance = interval_multimetric(first_matrix, second_matrix)
    bound = matrix_distance @ _as_magnitude_array(matrix)
    violation = float(np.max(left_distance - bound))
    return MultimetricLipschitzResult(
        maximum_left_distance=float(np.max(left_distance)),
        maximum_right_distance=float(np.max(matrix_distance)),
        inequality_holds=bool(violation <= tolerance),
        sampled_products=1,
        tolerance=tolerance,
    )


def p_contraction_certificate(mapping: Callable[[object], object],
                              samples: Sequence[Sequence[object]],
                              contraction_matrix: object,
                              spectral_radius_bound: float,
                              tolerance: float = 1e-10) -> PContractionResult:
    """Check ``D(f(x), f(y)) <= P D(x, y)`` on sampled pairs (2.24)."""
    if not np.isfinite(spectral_radius_bound) or spectral_radius_bound >= 1.0:
        raise ValueError('spectral radius bound must be finite and below one')
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    contraction = np.asarray(contraction_matrix, dtype=float)
    maximum_violation = 0.0
    sampled_pairs = 0
    for pair in samples:
        if len(pair) != 2:
            raise ValueError('contraction samples must be pairs')
        first = asinterval(pair[0])
        second = asinterval(pair[1])
        image_distance = interval_multimetric(mapping(first), mapping(second))
        argument_distance = interval_multimetric(first, second)
        bound = contraction @ argument_distance
        maximum_violation = max(
            maximum_violation, float(np.max(image_distance - bound))
        )
        sampled_pairs += 1
    return PContractionResult(
        contraction_matrix=contraction,
        spectral_radius_bound=float(spectral_radius_bound),
        maximum_violation=maximum_violation,
        sampled_pairs=sampled_pairs,
        is_certified=bool(maximum_violation <= tolerance),
    )
