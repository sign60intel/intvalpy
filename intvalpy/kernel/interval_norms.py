"""Norms of interval vectors and matrices (Shary §2.3).

Shary defines an interval norm as an absolute point norm applied to interval
moduli, ``N(a) = N(|a|)``.  Such norms satisfy nonnegativity, absolute
homogeneity, the triangle inequality and inclusion monotonicity (BN1--BN4);
matrix norms additionally satisfy submultiplicativity (MN4) and consistency
with vector norms.  The helpers below construct the standard 1-, 2-, infinity-
and weighted infinity-norms and check their axioms on finite samples.

The certificates are *grid certificates*: they certify the axioms on the
supplied samples only.  They do not replace the general theorem that every
absolute point norm induces an interval norm.
"""

from dataclasses import dataclass
from typing import Callable, Optional, Sequence

import numpy as np

from .preprocessing import asinterval
from .real_intervals import ARITHMETICS
from .utils import mag


@dataclass(frozen=True)
class VectorNormAxiomResult:
    """Checks of the interval vector norm axioms BN1--BN4 on samples."""

    nonnegative: bool
    definite: bool
    homogeneous: bool
    triangle: bool
    inclusion_monotone: bool
    sampled_pairs: int
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether all sampled norm axioms hold."""
        return bool(
            self.nonnegative
            and self.definite
            and self.homogeneous
            and self.triangle
            and self.inclusion_monotone
        )


@dataclass(frozen=True)
class MatrixNormAxiomResult:
    """Checks of the interval matrix norm axioms MN1--MN5 on samples."""

    nonnegative: bool
    definite: bool
    homogeneous: bool
    triangle: bool
    submultiplicative: bool
    inclusion_monotone: bool
    consistent: bool
    sampled_pairs: int
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether all sampled matrix norm axioms hold."""
        return bool(
            self.nonnegative
            and self.definite
            and self.homogeneous
            and self.triangle
            and self.submultiplicative
            and self.inclusion_monotone
            and self.consistent
        )


def _as_numeric_array(values: object) -> np.ndarray:
    """Return interval moduli (or absolute values of point data) as floats."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return np.asarray([float(mag(interval_values))], dtype=float)
    data = getattr(interval_values, 'data', interval_values)
    return np.asarray(np.vectorize(mag)(data), dtype=float)


def _as_interval_entries(values: object) -> np.ndarray:
    """Return scalar interval entries of a vector or matrix."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        entries = np.empty(1, dtype=object)
        entries[0] = interval_values
        return entries
    return np.asarray(getattr(interval_values, 'data', interval_values), dtype=object)


def _validate_order(order: object) -> None:
    """Reject orders that have no interval norm construction here."""
    if order == np.inf:
        return
    if not np.isscalar(order) or not float(order) > 0.0:
        raise ValueError('norm order must be positive or infinity')


def interval_vector_norm(vector: object, order: object = np.inf,
                         weights: Optional[object] = None) -> float:
    """Compute ``N(|v|)`` for the standard vector norms (Shary (2.14)--(2.16)).

    Parameters
    ----------
    vector: interval vector or numeric sequence
        Components may be proper or improper intervals; ``mag`` implements
        ``|a| = |pro a|`` in both cases.
    order: 1, 2, infinity, or any positive real p-norm order
        The default is the Chebyshev (maximum) norm.
    weights: positive numeric sequence, optional
        Weighted Chebyshev norm ``max_i |v_i| / u_i``; only valid for the
        infinity norm.
    """
    _validate_order(order)
    moduli = _as_numeric_array(vector).reshape(-1)
    if moduli.size == 0:
        raise ValueError('interval vector norm requires at least one component')
    if weights is not None:
        if order != np.inf:
            raise ValueError('weights are supported only for the infinity norm')
        weight_array = np.asarray(weights, dtype=float)
        if weight_array.shape != moduli.shape or not np.all(np.isfinite(weight_array)):
            raise ValueError('weights must be finite and match the vector shape')
        if not np.all(weight_array > 0.0):
            raise ValueError('weights must be strictly positive')
        return float(np.max(moduli / weight_array))
    if order == np.inf:
        return float(np.max(moduli))
    return float(np.linalg.norm(moduli, ord=order))


def interval_matrix_norm(matrix: object, order: object = np.inf) -> float:
    """Compute an induced interval matrix norm from the moduli of entries.

    The 1-norm is the maximum column sum, the infinity-norm the maximum row
    sum (proposition 2.3.1), and the 2-norm the largest singular value of the
    modulus matrix (proposition 2.3.2).
    """
    _validate_order(order)
    moduli = _as_numeric_array(matrix)
    if moduli.ndim != 2 or moduli.size == 0:
        raise ValueError('interval matrix norm requires a nonempty 2-D array')
    if order == np.inf:
        return float(np.max(np.sum(moduli, axis=1)))
    if order == 1:
        return float(np.max(np.sum(moduli, axis=0)))
    if order == 2:
        return float(np.linalg.svd(moduli, compute_uv=False)[0])
    return float(np.linalg.norm(moduli, ord=order))


def _included_pro(left: object, right: object) -> bool:
    """Check ``pro(left) ⊆ pro(right)`` for scalar intervals."""
    left_projection = left.pro
    right_projection = right.pro
    return bool(
        float(right_projection.a) <= float(left_projection.a)
        and float(left_projection.b) <= float(right_projection.b)
    )


def _all_zero(vector: object) -> bool:
    """Check that every entry of an interval vector has zero modulus."""
    return bool(np.all(_as_numeric_array(vector) == 0.0))


def interval_vector_norm_certificate(samples: Sequence[object],
                                     inclusion_pairs: Sequence[Sequence[object]],
                                     order: object = np.inf,
                                     weights: Optional[object] = None,
                                     tolerance: float = 1e-12,
                                     norm_function: Optional[Callable[[object], float]] = None) -> VectorNormAxiomResult:
    """Verify BN1--BN4 for a finite grid of interval vectors.

    ``norm_function`` can be supplied to test candidate norms; the default is
    ``interval_vector_norm`` with the given order and weights.
    """
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    sample_list = tuple(samples)
    if not sample_list:
        raise ValueError('norm certificate requires at least one sample')
    evaluate = norm_function if norm_function is not None else (
        lambda value: interval_vector_norm(value, order=order, weights=weights)
    )

    nonnegative = True
    definite = True
    homogeneous = True
    triangle = True
    for sample in sample_list:
        sample_norm = evaluate(sample)
        nonnegative = nonnegative and sample_norm >= 0.0
        definite = definite and ((sample_norm == 0.0) == _all_zero(sample))
        for scale in (-2.5, 0.0, 3.0):
            scaled_norm = evaluate(scale * asinterval(sample))
            homogeneous = homogeneous and abs(
                scaled_norm - abs(scale) * sample_norm
            ) <= tolerance * max(1.0, sample_norm)
    for index, first in enumerate(sample_list):
        for second in sample_list[index:]:
            sum_norm = evaluate(asinterval(first) + asinterval(second))
            triangle = triangle and sum_norm <= (
                evaluate(first) + evaluate(second) + tolerance
            )

    inclusion_monotone = True
    pair_list = tuple(inclusion_pairs)
    for pair in pair_list:
        if len(pair) != 2:
            raise ValueError('inclusion pairs must contain two interval vectors')
        smaller, larger = pair
        smaller_entries = _as_interval_entries(smaller).reshape(-1)
        larger_entries = _as_interval_entries(larger).reshape(-1)
        if smaller_entries.shape != larger_entries.shape:
            raise ValueError('inclusion pairs must have matching shapes')
        if not all(
            _included_pro(smaller_entries[i], larger_entries[i])
            for i in range(smaller_entries.size)
        ):
            continue
        inclusion_monotone = inclusion_monotone and (
            evaluate(smaller) <= evaluate(larger) + tolerance
        )

    return VectorNormAxiomResult(
        nonnegative=nonnegative,
        definite=definite,
        homogeneous=homogeneous,
        triangle=triangle,
        inclusion_monotone=inclusion_monotone,
        sampled_pairs=len(sample_list) * (len(sample_list) + 1) // 2,
        tolerance=tolerance,
    )


def interval_matrix_norm_certificate(matrix_samples: Sequence[object],
                                     vector_samples: Sequence[object],
                                     inclusion_pairs: Sequence[Sequence[object]],
                                     order: object = np.inf,
                                     tolerance: float = 1e-10) -> MatrixNormAxiomResult:
    """Verify MN1--MN5 and matrix/vector consistency on a finite grid."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    matrices = tuple(matrix_samples)
    vectors = tuple(vector_samples)
    if not matrices or not vectors:
        raise ValueError('matrix norm certificate requires matrix and vector samples')

    nonnegative = True
    definite = True
    homogeneous = True
    triangle = True
    for matrix in matrices:
        matrix_norm = interval_matrix_norm(matrix, order=order)
        nonnegative = nonnegative and matrix_norm >= 0.0
        definite = definite and ((matrix_norm == 0.0) == bool(
            np.all(_as_numeric_array(matrix) == 0.0)
        ))
        for scale in (-3.0, 0.0, 2.0):
            scaled_norm = interval_matrix_norm(
                scale * asinterval(matrix), order=order
            )
            homogeneous = homogeneous and abs(
                scaled_norm - abs(scale) * matrix_norm
            ) <= tolerance * max(1.0, matrix_norm)
    for index, first in enumerate(matrices):
        for second in matrices[index:]:
            sum_norm = interval_matrix_norm(
                asinterval(first) + asinterval(second), order=order
            )
            triangle = triangle and sum_norm <= (
                interval_matrix_norm(first, order=order)
                + interval_matrix_norm(second, order=order)
                + tolerance
            )

    submultiplicative = True
    for first in matrices:
        for second in matrices:
            if _as_numeric_array(first).shape[1] != _as_numeric_array(second).shape[0]:
                continue
            product_norm = interval_matrix_norm(
                asinterval(first) @ asinterval(second), order=order
            )
            submultiplicative = submultiplicative and product_norm <= (
                interval_matrix_norm(first, order=order)
                * interval_matrix_norm(second, order=order) + tolerance
            )

    consistent = True
    for matrix in matrices:
        for vector in vectors:
            if _as_numeric_array(matrix).shape[1] != _as_numeric_array(vector).size:
                continue
            product_norm = interval_vector_norm(
                asinterval(matrix) @ asinterval(vector), order=order
            )
            consistent = consistent and product_norm <= (
                interval_matrix_norm(matrix, order=order)
                * interval_vector_norm(vector, order=order) + tolerance
            )

    inclusion_monotone = True
    pair_list = tuple(inclusion_pairs)
    for pair in pair_list:
        if len(pair) != 2:
            raise ValueError('inclusion pairs must contain two interval matrices')
        smaller_entries = _as_interval_entries(pair[0])
        larger_entries = _as_interval_entries(pair[1])
        if smaller_entries.shape != larger_entries.shape:
            raise ValueError('inclusion pairs must have matching shapes')
        flat_smaller = smaller_entries.reshape(-1)
        flat_larger = larger_entries.reshape(-1)
        if not all(
            _included_pro(flat_smaller[i], flat_larger[i])
            for i in range(flat_smaller.size)
        ):
            continue
        inclusion_monotone = inclusion_monotone and (
            interval_matrix_norm(pair[0], order=order)
            <= interval_matrix_norm(pair[1], order=order) + tolerance
        )

    return MatrixNormAxiomResult(
        nonnegative=nonnegative,
        definite=definite,
        homogeneous=homogeneous,
        triangle=triangle,
        submultiplicative=submultiplicative,
        inclusion_monotone=inclusion_monotone,
        consistent=consistent,
        sampled_pairs=len(matrices) * (len(matrices) + 1) // 2,
        tolerance=tolerance,
    )
