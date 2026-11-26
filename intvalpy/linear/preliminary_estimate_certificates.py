"""Certificates for Shary §5.8 preliminary external solution estimates."""

from dataclasses import dataclass
from typing import Optional

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.utils import compmat
from .ae_system_utils import (
    center_radius_system,
    sample_uniform_matrix,
    sample_uniform_vector,
    system_endpoints,
)
from .matrix_type_certificates import m_matrix_witness
from .regularity import as_interval_matrix
from .solution_set_enumeration import as_interval_vector


@dataclass(frozen=True)
class NeumannBoxResult:
    """Box following from proposition 5.8.2."""

    preconditioner: np.ndarray
    residual_norm: float
    right_hand_side_norm: float
    box_radius: float
    sampled_solutions_checked: int
    sampled_solutions_contained: int
    is_certified: bool


@dataclass(frozen=True)
class HMatrixBoxResult:
    """Box following from the comparison-matrix inverse bound (2.55)."""

    comparison_matrix: np.ndarray
    comparison_is_m_matrix: bool
    box_radius: np.ndarray
    sampled_solutions_checked: int
    sampled_solutions_contained: int
    is_certified: bool


@dataclass(frozen=True)
class BeckBoxResult:
    """Beck's centered estimate (5.46) and its sampled enclosure."""

    midpoint_solution: np.ndarray
    delta: np.ndarray
    lower: np.ndarray
    upper: np.ndarray
    spectral_radius_bound: float
    infinity_radius_bound: np.ndarray
    sampled_solutions_checked: int
    sampled_solutions_contained: int
    is_certified: bool


def _maximum_absolute_endpoint(array: object) -> np.ndarray:
    lower, upper = np.asarray(array.a, dtype=np.float64), np.asarray(array.b, dtype=np.float64)
    return np.maximum(np.abs(lower), np.abs(upper))


def _sampled_point_solutions(
    matrix: object,
    right_hand_side: object,
    sample_count: int,
    seed: int,
):
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    generator = np.random.default_rng(seed)
    solutions = []
    for _ in range(sample_count):
        point_matrix = sample_uniform_matrix(lower_a, upper_a, generator)
        point_rhs = sample_uniform_vector(lower_b, upper_b, generator)
        if np.linalg.matrix_rank(point_matrix) != point_matrix.shape[0]:
            continue
        solutions.append(np.linalg.solve(point_matrix, point_rhs))
    return solutions


def neumann_solution_box_certificate(
    matrix: object,
    right_hand_side: object,
    preconditioner: Optional[object] = None,
    sample_count: int = 32,
    seed: int = 5701,
    tolerance: float = 1e-10,
) -> NeumannBoxResult:
    """Build the box of proposition 5.8.2 and test sampled point solutions."""
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    center_a, _, _, _ = center_radius_system(matrix, right_hand_side)
    if preconditioner is None:
        if np.linalg.matrix_rank(center_a) != center_a.shape[0]:
            raise ValueError('midpoint preconditioner is singular')
        preconditioner = np.linalg.inv(center_a)
    preconditioner = np.asarray(preconditioner, dtype=np.float64)
    dimension = center_a.shape[0]
    if preconditioner.shape != (dimension, dimension):
        raise ValueError('preconditioner shape must match the system order')

    identity = asinterval(np.eye(dimension))
    residual = identity - asinterval(preconditioner) @ interval_matrix
    residual_norm = float(np.max(np.sum(_maximum_absolute_endpoint(residual), axis=1)))
    if not residual_norm < 1.0:
        raise ValueError('Neumann condition ||I - Lambda A|| < 1 is not satisfied')

    rhs_product = asinterval(preconditioner) @ interval_rhs
    rhs_norm = float(np.max(np.sum(_maximum_absolute_endpoint(rhs_product), axis=1)))
    box_radius = rhs_norm / (1.0 - residual_norm)

    solutions = _sampled_point_solutions(matrix, right_hand_side, sample_count, seed)
    contained = sum(
        bool(np.all(np.abs(solution) <= box_radius + tolerance))
        for solution in solutions
    )
    return NeumannBoxResult(
        preconditioner=preconditioner,
        residual_norm=residual_norm,
        right_hand_side_norm=rhs_norm,
        box_radius=box_radius,
        sampled_solutions_checked=len(solutions),
        sampled_solutions_contained=contained,
        is_certified=bool(solutions and contained == len(solutions)),
    )


def h_matrix_solution_box_certificate(
    matrix: object,
    right_hand_side: object,
    sample_count: int = 32,
    seed: int = 5717,
    tolerance: float = 1e-10,
) -> HMatrixBoxResult:
    """Build the box ``[-beta, beta]`` from ``⟨A⟩^{-1}|b|``."""
    comparison = compmat(as_interval_matrix(matrix))
    witness = m_matrix_witness(comparison)
    if not witness.is_certified:
        raise ValueError('comparison matrix is not a certified M-matrix')
    comparison_inverse = np.linalg.inv(comparison)
    lower_b, upper_b = system_endpoints(matrix, right_hand_side)[2:]
    rhs_moduli = np.maximum(np.abs(lower_b), np.abs(upper_b)).reshape(-1)
    box_radius = np.abs(comparison_inverse) @ rhs_moduli

    solutions = _sampled_point_solutions(matrix, right_hand_side, sample_count, seed)
    contained = sum(
        bool(np.all(np.abs(solution) <= box_radius + tolerance))
        for solution in solutions
    )
    return HMatrixBoxResult(
        comparison_matrix=comparison,
        comparison_is_m_matrix=bool(witness.is_certified),
        box_radius=box_radius,
        sampled_solutions_checked=len(solutions),
        sampled_solutions_contained=contained,
        is_certified=bool(solutions and contained == len(solutions)),
    )


def beck_solution_box_certificate(
    matrix: object,
    right_hand_side: object,
    sample_count: int = 32,
    seed: int = 5741,
    tolerance: float = 1e-10,
) -> BeckBoxResult:
    """Build Beck's centered enclosure (5.46) and its sampled check."""
    center_a, radius_a, center_b, radius_b = center_radius_system(
        matrix, right_hand_side
    )
    if np.linalg.matrix_rank(center_a) != center_a.shape[0]:
        raise ValueError('midpoint matrix is singular')
    center_inverse = np.linalg.inv(center_a)
    midpoint_solution = center_inverse @ center_b
    iteration_matrix = np.abs(center_inverse) @ radius_a
    correction_matrix = np.eye(center_a.shape[0]) - iteration_matrix
    eigenvalues = np.linalg.eigvals(correction_matrix)
    spectral_radius_bound = float(
        np.max(np.abs(1.0 - eigenvalues))
    )
    if np.any(np.abs(eigenvalues) <= tolerance):
        raise ValueError('Beck correction matrix is singular')

    numerator = np.abs(center_inverse) @ (radius_a * np.abs(midpoint_solution) + radius_b)
    delta = np.linalg.solve(correction_matrix, numerator)
    if np.any(delta < -tolerance):
        raise ValueError('Beck correction is not nonnegative')
    lower = midpoint_solution - delta
    upper = midpoint_solution + delta
    infinity_bound = numerator / np.maximum(
        1.0 - np.sum(iteration_matrix, axis=1), tolerance
    )

    solutions = _sampled_point_solutions(matrix, right_hand_side, sample_count, seed)
    contained = sum(
        bool(
            np.all(solution >= lower - tolerance)
            and np.all(solution <= upper + tolerance)
        )
        for solution in solutions
    )
    return BeckBoxResult(
        midpoint_solution=midpoint_solution,
        delta=delta,
        lower=lower,
        upper=upper,
        spectral_radius_bound=spectral_radius_bound,
        infinity_radius_bound=infinity_bound,
        sampled_solutions_checked=len(solutions),
        sampled_solutions_contained=contained,
        is_certified=bool(solutions and contained == len(solutions)),
    )
