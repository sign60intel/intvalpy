"""Regularity predicates based on upper bounds of the spectral radius."""

from dataclasses import dataclass
from typing import Optional

import numpy as np
from mpmath import mp, mpf

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS


@dataclass(frozen=True)
class RegularityCertificate:
    """Verifiable regularity and iteration-convergence facts for an interval matrix."""

    matrix: object
    preconditioner: np.ndarray
    residual_radius_bound: float
    is_regular: bool
    is_convergence_certified: bool


def as_interval_matrix(values: object) -> object:
    """Normalize a scalar interval or an interval array to a matrix."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([[interval_values]])
    return interval_values


def build_regularity_preconditioner(matrix: object, preconditioner: Optional[object]) -> np.ndarray:
    """Build a numeric preconditioner from the matrix midpoint."""
    if preconditioner is None:
        center = np.asarray(matrix.mid, dtype=np.float64)
    elif isinstance(preconditioner, ARITHMETICS):
        center = np.asarray(preconditioner.mid, dtype=np.float64)
    elif hasattr(preconditioner, 'mid'):
        center = np.asarray(preconditioner.mid, dtype=np.float64)
    else:
        center = np.asarray(preconditioner, dtype=np.float64)

    if center.ndim != 2 or center.shape[0] != center.shape[1]:
        raise ValueError('the preconditioner must be a square matrix')
    if np.linalg.matrix_rank(center) < center.shape[0]:
        raise ValueError('the preconditioner is singular')
    return np.linalg.inv(center)


def spectral_radius_upper_bound(matrix: object, tolerance: float = 1e-12) -> float:
    """Return a rigorous upper bound on the spectral radius of a nonnegative matrix."""
    nonnegative_matrix = np.asarray(matrix, dtype=np.float64)
    if nonnegative_matrix.ndim != 2 or nonnegative_matrix.shape[0] != nonnegative_matrix.shape[1]:
        raise ValueError('the spectral radius is defined only for square matrices')
    if not np.isfinite(nonnegative_matrix).all():
        raise ValueError('the matrix must contain only finite entries')
    if (nonnegative_matrix < 0).any():
        raise ValueError('the spectral radius bound requires a nonnegative matrix')
    if nonnegative_matrix.shape[0] == 0:
        raise ValueError('the matrix must contain at least one row')
    if not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError('tolerance must be a nonnegative finite number')

    dimension = nonnegative_matrix.shape[0]
    if not nonnegative_matrix.any():
        return 0.0

    try:
        eigenvalues, eigenvectors = np.linalg.eig(nonnegative_matrix)
        dominant_eigenvector = np.abs(np.real(eigenvectors[:, np.argmax(np.abs(eigenvalues))]))
    except np.linalg.LinAlgError:
        dominant_eigenvector = np.ones(dimension)

    positive_vector = np.maximum(dominant_eigenvector, np.finfo(np.float64).tiny)
    with mp.workdps(50):
        ratios = []
        for row in range(dimension):
            weighted_sum = sum(
                mpf(float(nonnegative_matrix[row, column]))
                * mpf(float(positive_vector[column]))
                for column in range(dimension)
            )
            ratios.append(weighted_sum / mpf(float(positive_vector[row])))
        upper_bound = max(ratios)
        upper_bound += mpf(float(tolerance)) * upper_bound + mpf('1e-30')

    return float(upper_bound)


def regularity_certificate(
    matrix: object,
    preconditioner: Optional[object] = None,
    tolerance: float = 1e-12,
) -> RegularityCertificate:
    """Certify strong regularity through the preconditioned residual radius."""
    interval_matrix = as_interval_matrix(matrix)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('regularity is defined only for square interval matrices')

    center_preconditioner = build_regularity_preconditioner(interval_matrix, preconditioner)
    identity = np.eye(interval_matrix.shape[0])
    residual_matrix = np.abs(
        identity - center_preconditioner @ np.asarray(interval_matrix.mid, dtype=np.float64)
    ) + np.abs(center_preconditioner) @ np.asarray(interval_matrix.rad, dtype=np.float64)

    residual_radius_bound = spectral_radius_upper_bound(residual_matrix, tolerance=tolerance)
    is_convergence_certified = residual_radius_bound < 1.0

    return RegularityCertificate(
        matrix=interval_matrix,
        preconditioner=center_preconditioner,
        residual_radius_bound=residual_radius_bound,
        is_regular=is_convergence_certified,
        is_convergence_certified=is_convergence_certified,
    )
