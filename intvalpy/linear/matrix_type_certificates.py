"""Interval M-matrix and H-matrix certificates (Shary §§2.8--2.9).

A point matrix is an M-matrix iff it is a Z-matrix and the Fan criterion
holds: there is a positive vector ``v`` with ``A v > 0``.  An interval matrix
is an M-matrix iff both endpoint matrices are M-matrices, and then its inverse
hull is exactly ``[lower_inverse, upper_inverse]`` (theorem 2.8.2).  An interval
H-matrix is characterized by its comparison matrix being an M-matrix; theorem
2.9.1 gives the inverse bound ``|A^{-1}| <= <A>^{-1}``.

The certificates verify these criteria for the supplied matrices and sample
point matrices from the interval matrix.  They are finite verifications, not
proofs of the general equivalences.
"""

from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.utils import compmat, mag

from .regularity import spectral_radius_upper_bound


@dataclass(frozen=True)
class MMatrixWitnessResult:
    """Fan criterion witness for a point M-matrix."""

    is_z_matrix: bool
    witness: np.ndarray
    margins: np.ndarray
    minimum_margin: float
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether the supplied witness certifies the M-matrix criteria."""
        return bool(
            self.is_z_matrix
            and np.all(self.witness > 0.0)
            and self.minimum_margin > self.tolerance
        )


@dataclass(frozen=True)
class IntervalMMatrixResult:
    """Theorem 2.8.2 check for an interval M-matrix."""

    lower_certificate: MMatrixWitnessResult
    upper_certificate: MMatrixWitnessResult
    inverse_lower: np.ndarray
    inverse_upper: np.ndarray
    sampled_matrices: int
    samples_enclosed: bool

    @property
    def is_certified(self) -> bool:
        """Whether endpoints and sampled inverses satisfy theorem 2.8.2."""
        return bool(
            self.lower_certificate.is_certified
            and self.upper_certificate.is_certified
            and self.samples_enclosed
        )


@dataclass(frozen=True)
class ComparisonMatrixPropertyResult:
    """Grid check of the comparison-matrix inequalities (2.50)--(2.54)."""

    lower_diagonal_bound: bool
    sum_bound: bool
    modulus_bound: bool
    product_bound: bool
    inclusion_bound: bool
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether all sampled comparison-matrix inequalities hold."""
        return bool(
            self.lower_diagonal_bound
            and self.sum_bound
            and self.modulus_bound
            and self.product_bound
            and self.inclusion_bound
        )


@dataclass(frozen=True)
class HMatrixCertificateResult:
    """H-matrix check via the comparison matrix and sampled inverse bound."""

    comparison_matrix: np.ndarray
    comparison_witness: MMatrixWitnessResult
    comparison_inverse_bound: np.ndarray
    spectral_bound: float
    sampled_matrices: int
    samples_enclosed: bool

    @property
    def is_certified(self) -> bool:
        """Whether the comparison witness and sampled inverse bound hold."""
        return bool(
            self.comparison_witness.is_certified
            and self.spectral_bound < 1.0
            and self.samples_enclosed
        )


def _as_numeric_matrix(matrix: object) -> np.ndarray:
    """Convert a numeric or point-interval matrix to floats."""
    interval_matrix = asinterval(matrix)
    data = getattr(interval_matrix, 'data', interval_matrix)
    numeric = np.asarray(
        np.vectorize(lambda entry: float(entry.a))(data), dtype=float
    )
    if numeric.ndim != 2 or numeric.shape[0] != numeric.shape[1]:
        raise ValueError('M-matrix and H-matrix certificates require square matrices')
    return numeric


def _as_interval_matrix(matrix: object) -> object:
    """Normalize a matrix of interval entries to an array interval."""
    interval_matrix = asinterval(matrix)
    data = getattr(interval_matrix, 'data', interval_matrix)
    if np.asarray(data).ndim != 2:
        raise ValueError('matrix type certificates require a 2-D matrix')
    return interval_matrix


def _endpoint_matrices(matrix: object) -> Tuple[np.ndarray, np.ndarray]:
    """Extract the lower and upper endpoint matrices of an interval matrix."""
    data = np.asarray(getattr(matrix, 'data', matrix), dtype=object)
    lower = np.vectorize(lambda entry: float(entry.a))(data)
    upper = np.vectorize(lambda entry: float(entry.b))(data)
    return np.asarray(lower, dtype=float), np.asarray(upper, dtype=float)


def z_matrix_certificate(matrix: object, tolerance: float = 1e-12) -> bool:
    """Check that all off-diagonal entries are nonpositive."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    numeric = _as_numeric_matrix(matrix)
    off_diagonal = numeric - np.diag(np.diag(numeric))
    return bool(np.all(off_diagonal <= tolerance))


def m_matrix_witness(matrix: object,
                     witness: Optional[object] = None,
                     tolerance: float = 1e-10) -> MMatrixWitnessResult:
    """Verify the Fan positive-vector criterion for a point M-matrix."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    numeric = _as_numeric_matrix(matrix)
    dimension = numeric.shape[0]
    candidate = (
        np.asarray(witness, dtype=float)
        if witness is not None
        else np.ones(dimension, dtype=float)
    )
    if candidate.shape != (dimension,):
        raise ValueError('witness must have one entry per matrix row')
    if np.any(~np.isfinite(candidate)) or np.any(candidate <= 0.0):
        return MMatrixWitnessResult(
            is_z_matrix=z_matrix_certificate(numeric, tolerance),
            witness=candidate,
            margins=np.full(dimension, -np.inf),
            minimum_margin=-np.inf,
            tolerance=tolerance,
        )
    margins = numeric @ candidate
    if witness is None and np.any(margins <= tolerance):
        try:
            candidate = np.linalg.solve(numeric, np.ones(dimension))
        except np.linalg.LinAlgError:
            candidate = np.full(dimension, np.nan)
        if np.all(np.isfinite(candidate)) and np.all(candidate > 0.0):
            margins = numeric @ candidate
    return MMatrixWitnessResult(
        is_z_matrix=z_matrix_certificate(numeric, tolerance),
        witness=candidate,
        margins=margins,
        minimum_margin=float(np.min(margins)),
        tolerance=tolerance,
    )


def interval_m_matrix_certificate(matrix: object,
                                  sample_count: int = 48,
                                  seed: int = 4271) -> IntervalMMatrixResult:
    """Verify theorem 2.8.2 on endpoint matrices and sampled interior matrices."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    interval_matrix = _as_interval_matrix(matrix)
    lower_matrix, upper_matrix = _endpoint_matrices(interval_matrix)
    lower_certificate = m_matrix_witness(lower_matrix)
    upper_certificate = m_matrix_witness(upper_matrix)
    if not lower_certificate.is_certified or not upper_certificate.is_certified:
        return IntervalMMatrixResult(
            lower_certificate=lower_certificate,
            upper_certificate=upper_certificate,
            inverse_lower=np.array([]),
            inverse_upper=np.array([]),
            sampled_matrices=0,
            samples_enclosed=False,
        )
    inverse_lower = np.linalg.inv(lower_matrix)
    inverse_upper = np.linalg.inv(upper_matrix)

    generator = np.random.default_rng(seed)
    samples_enclosed = True
    checked = 0
    for _ in range(sample_count):
        point_matrix = generator.uniform(lower_matrix, upper_matrix)
        point_inverse = np.linalg.inv(point_matrix)
        samples_enclosed = samples_enclosed and bool(
            np.all(point_inverse >= inverse_lower - 1e-10)
            and np.all(point_inverse <= inverse_upper + 1e-10)
        )
        checked += 1
    return IntervalMMatrixResult(
        lower_certificate=lower_certificate,
        upper_certificate=upper_certificate,
        inverse_lower=inverse_lower,
        inverse_upper=inverse_upper,
        sampled_matrices=checked,
        samples_enclosed=samples_enclosed,
    )


def comparison_matrix_property_certificate(first_matrix: object,
                                           second_matrix: object,
                                           right_matrix: object,
                                           contained_matrix: object,
                                           tolerance: float = 1e-10) -> ComparisonMatrixPropertyResult:
    """Check the comparison-matrix inequalities (2.50)--(2.54) on samples."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    first = _as_interval_matrix(first_matrix)
    second = _as_interval_matrix(second_matrix)
    right = _as_interval_matrix(right_matrix)
    contained = _as_interval_matrix(contained_matrix)

    def magnitudes(value: object) -> np.ndarray:
        data = getattr(value, 'data', value)
        return np.asarray(np.vectorize(mag)(data), dtype=float)

    midpoint = np.vectorize(lambda entry: float((entry.a + entry.b) / 2.0))(
        np.asarray(getattr(first, 'data', first), dtype=object)
    )
    radius = np.vectorize(lambda entry: float((entry.b - entry.a) / 2.0))(
        np.asarray(getattr(first, 'data', first), dtype=object)
    )
    comparison = compmat(first)
    midpoint_comparison = compmat(asinterval(midpoint))
    lower_diagonal_bound = bool(
        np.all(comparison >= midpoint_comparison - radius - tolerance)
    )
    sum_comparison = compmat(asinterval(
        np.asarray(getattr(first, 'data', first), dtype=object)
        + np.asarray(getattr(second, 'data', second), dtype=object)
    ))
    sum_bound = bool(np.all(
        sum_comparison >= comparison - magnitudes(second) - tolerance
    ))
    modulus_bound = bool(np.all(
        magnitudes(asinterval(
            np.asarray(getattr(first, 'data', first), dtype=object)
            + np.asarray(getattr(second, 'data', second), dtype=object)
        )) >= comparison - compmat(second) - tolerance
    ))
    product_bound = bool(np.all(
        magnitudes(first @ right) >= comparison @ magnitudes(right) - tolerance
    ))
    contained_comparison = compmat(contained)
    inclusion_bound = bool(
        np.all(comparison >= contained_comparison - tolerance)
    )
    return ComparisonMatrixPropertyResult(
        lower_diagonal_bound=lower_diagonal_bound,
        sum_bound=sum_bound,
        modulus_bound=modulus_bound,
        product_bound=product_bound,
        inclusion_bound=inclusion_bound,
        tolerance=tolerance,
    )


def h_matrix_certificate(matrix: object,
                         sample_count: int = 48,
                         seed: int = 5317) -> HMatrixCertificateResult:
    """Verify the comparison-matrix H-criterion and the inverse bound (2.55)."""
    interval_matrix = _as_interval_matrix(matrix)
    comparison = compmat(interval_matrix)
    comparison_witness = m_matrix_witness(comparison)
    if not comparison_witness.is_certified:
        return HMatrixCertificateResult(
            comparison_matrix=comparison,
            comparison_witness=comparison_witness,
            comparison_inverse_bound=np.full(comparison.shape, np.nan),
            spectral_bound=np.inf,
            sampled_matrices=0,
            samples_enclosed=False,
        )
    comparison_inverse = np.linalg.inv(comparison)
    lower_matrix, upper_matrix = _endpoint_matrices(interval_matrix)
    radius = (upper_matrix - lower_matrix) / 2.0
    spectral_bound = float(
        np.max(np.sum(np.maximum(comparison_inverse, 0.0) @ radius, axis=1))
    )
    generator = np.random.default_rng(seed)
    samples_enclosed = True
    checked = 0
    for _ in range(sample_count):
        point_matrix = generator.uniform(lower_matrix, upper_matrix)
        try:
            point_inverse = np.linalg.inv(point_matrix)
        except np.linalg.LinAlgError:
            samples_enclosed = False
            continue
        samples_enclosed = samples_enclosed and bool(
            np.all(np.abs(point_inverse) <= comparison_inverse + 1e-8)
        )
        checked += 1
    return HMatrixCertificateResult(
        comparison_matrix=comparison,
        comparison_witness=comparison_witness,
        comparison_inverse_bound=comparison_inverse,
        spectral_bound=spectral_bound,
        sampled_matrices=checked,
        samples_enclosed=bool(checked > 0 and samples_enclosed),
    )


def h_matrix_radius_certificate(matrix: object,
                                tolerance: float = 1e-10) -> Tuple[bool, float]:
    """Check theorem 2.9.2: midpoint is H and the radius bound is below one."""
    interval_matrix = _as_interval_matrix(matrix)
    lower_matrix, upper_matrix = _endpoint_matrices(interval_matrix)
    midpoint = (lower_matrix + upper_matrix) / 2.0
    radius = (upper_matrix - lower_matrix) / 2.0
    midpoint_witness = m_matrix_witness(compmat(asinterval(midpoint)), tolerance=tolerance)
    if not midpoint_witness.is_certified:
        return False, np.inf
    midpoint_comparison_inverse = np.linalg.inv(compmat(asinterval(midpoint)))
    spectral_bound = spectral_radius_upper_bound(
        np.maximum(midpoint_comparison_inverse, 0.0) @ radius
    )
    return bool(spectral_bound < 1.0), float(spectral_bound)
