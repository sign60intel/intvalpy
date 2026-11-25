"""Stationary interval splittings with certified convergence conditions."""

from dataclasses import dataclass
from typing import Callable, Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS
from ..kernel.utils import dist
from .regularity import as_interval_matrix, spectral_radius_upper_bound


DIAGONAL_SPLITTING = 'diagonal'
TRIANGULAR_SPLITTING = 'triangular'
SPLITTING_STRATEGIES = (DIAGONAL_SPLITTING, TRIANGULAR_SPLITTING)


@dataclass(frozen=True)
class SplittingResult:
    """Result of a stationary interval splitting with a convergence certificate."""

    solution: object
    iteration_matrix: np.ndarray
    iteration_matrix_bound: float
    is_convergence_certified: bool
    iterations: int
    residual_bound: float


def as_interval_vector(values: object) -> object:
    """Normalize a scalar interval or an interval array to a vector."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


def build_splitting_preconditioner(
    matrix: object,
    strategy: str,
    preconditioner: Optional[object] = None,
) -> np.ndarray:
    """Build the numeric preconditioner associated with a splitting strategy."""
    if strategy not in SPLITTING_STRATEGIES:
        raise ValueError(f'unknown splitting strategy: {strategy}')

    if preconditioner is None:
        center = np.asarray(matrix.mid, dtype=np.float64)
        if strategy == DIAGONAL_SPLITTING:
            diagonal = np.diag(center)
            if np.any(diagonal == 0.0):
                raise ValueError('the matrix diagonal contains zero')
            return np.diag(1.0 / diagonal)

        lower_center = np.tril(center)
        if np.linalg.matrix_rank(lower_center) < lower_center.shape[0]:
            raise ValueError('the lower triangular part is singular')
        return np.linalg.inv(lower_center)

    if isinstance(preconditioner, ARITHMETICS) or hasattr(preconditioner, 'mid'):
        center = np.asarray(preconditioner.mid, dtype=np.float64)
    else:
        center = np.asarray(preconditioner, dtype=np.float64)

    if center.ndim != 2 or center.shape[0] != center.shape[1]:
        raise ValueError('the preconditioner must be a square matrix')
    if np.linalg.matrix_rank(center) < center.shape[0]:
        raise ValueError('the preconditioner is singular')
    return center


def build_iteration_matrix_bound(matrix: object, preconditioner: np.ndarray) -> np.ndarray:
    """Build the nonnegative upper bound of the preconditioned iteration matrix."""
    identity = np.eye(matrix.shape[0])
    center = np.asarray(matrix.mid, dtype=np.float64)
    radius = np.asarray(matrix.rad, dtype=np.float64)
    return np.abs(identity - preconditioner @ center) + np.abs(preconditioner) @ radius


def jacobi_iteration(
    correction_matrix: object,
    preconditioned_rhs: object,
    current_solution: object,
) -> object:
    """Perform one simultaneous Jacobi step using the correction matrix."""
    return preconditioned_rhs + correction_matrix @ current_solution


def triangular_iteration(
    preconditioned_matrix: object,
    preconditioned_rhs: object,
    current_solution: object,
) -> object:
    """Perform one sequential Gauss-Seidel step on the preconditioned system."""
    updated_components = []
    for row in range(preconditioned_matrix.shape[0]):
        diagonal_element = preconditioned_matrix[row, row]
        if 0 in diagonal_element:
            raise ValueError('a diagonal element of the split matrix contains zero')
        previous_part = sum(preconditioned_matrix[row, :row] * updated_components)
        following_part = sum(
            preconditioned_matrix[row, row + 1:] * current_solution[row + 1:]
        )
        numerator = preconditioned_rhs[row] - previous_part - following_part
        updated_components.append(numerator / diagonal_element)
    return asinterval(updated_components)


def residual_magnitude(
    matrix: object,
    right_hand_side: object,
    solution: object,
) -> float:
    """Return the largest interval magnitude of the substituted residual."""
    residual = asinterval(right_hand_side - matrix @ solution)
    return float(np.max(np.asarray(residual.mag, dtype=np.float64)))


def solve_splitting_iterations(
    preconditioned_matrix: object,
    preconditioned_rhs: object,
    initial_solution: object,
    strategy: str,
    tolerance: float,
    maxiter: int,
) -> Tuple[object, int]:
    """Iterate a certified splitting until consecutive enclosures converge."""
    is_jacobi = strategy == DIAGONAL_SPLITTING
    iteration: Callable[[object, object, object], object] = (
        jacobi_iteration if is_jacobi else triangular_iteration
    )
    identity_matrix = asinterval(np.eye(preconditioned_matrix.shape[0]))
    operator = identity_matrix - preconditioned_matrix if is_jacobi else preconditioned_matrix
    current_solution = initial_solution.copy()
    for iteration_number in range(1, maxiter + 1):
        next_solution = iteration(operator, preconditioned_rhs, current_solution)
        separation = float(dist(next_solution, current_solution))
        current_solution = next_solution
        if separation <= tolerance:
            return current_solution, iteration_number
    return current_solution, maxiter


def stationary_splitting(
    matrix: object,
    right_hand_side: object,
    strategy: str = DIAGONAL_SPLITTING,
    preconditioner: Optional[object] = None,
    tolerance: float = 1e-12,
    maxiter: int = 500,
) -> SplittingResult:
    """Solve an interval linear system with a certified stationary splitting."""
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('stationary splitting requires a square interval matrix')
    if interval_rhs.shape[0] != interval_matrix.shape[0]:
        raise ValueError('right-hand side dimension must match the matrix order')

    splitting_preconditioner = build_splitting_preconditioner(
        interval_matrix, strategy, preconditioner
    )
    iteration_matrix = build_iteration_matrix_bound(
        interval_matrix, splitting_preconditioner
    )
    iteration_matrix_bound = spectral_radius_upper_bound(iteration_matrix)
    is_convergence_certified = iteration_matrix_bound < 1.0

    if not is_convergence_certified:
        return SplittingResult(
            solution=None,
            iteration_matrix=iteration_matrix,
            iteration_matrix_bound=iteration_matrix_bound,
            is_convergence_certified=False,
            iterations=0,
            residual_bound=float('inf'),
        )

    preconditioned_matrix = asinterval(
        np.array(splitting_preconditioner @ interval_matrix.data, dtype=object)
    )
    preconditioned_rhs = asinterval(
        splitting_preconditioner @ np.asarray(interval_rhs.mid, dtype=np.float64)
    )
    initial_solution = asinterval(np.zeros(interval_matrix.shape[0]))

    solution, iterations = solve_splitting_iterations(
        preconditioned_matrix,
        preconditioned_rhs,
        initial_solution,
        strategy,
        tolerance,
        maxiter,
    )
    residual_bound = residual_magnitude(interval_matrix, interval_rhs, solution)

    return SplittingResult(
        solution=solution,
        iteration_matrix=iteration_matrix,
        iteration_matrix_bound=iteration_matrix_bound,
        is_convergence_certified=True,
        iterations=iterations,
        residual_bound=residual_bound,
    )


def diagonal_splitting(
    matrix: object,
    right_hand_side: object,
    preconditioner: Optional[object] = None,
    tolerance: float = 1e-12,
    maxiter: int = 500,
) -> SplittingResult:
    """Solve with the Jacobi (diagonal) stationary splitting."""
    return stationary_splitting(
        matrix,
        right_hand_side,
        strategy=DIAGONAL_SPLITTING,
        preconditioner=preconditioner,
        tolerance=tolerance,
        maxiter=maxiter,
    )


def triangular_splitting(
    matrix: object,
    right_hand_side: object,
    preconditioner: Optional[object] = None,
    tolerance: float = 1e-12,
    maxiter: int = 500,
) -> SplittingResult:
    """Solve with the Gauss-Seidel (lower triangular) stationary splitting."""
    return stationary_splitting(
        matrix,
        right_hand_side,
        strategy=TRIANGULAR_SPLITTING,
        preconditioner=preconditioner,
        tolerance=tolerance,
        maxiter=maxiter,
    )
