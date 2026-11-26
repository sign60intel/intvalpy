"""Inner estimation of interval linear solution sets via formal Kaucher equations."""

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS
from ..kernel.utils import dist
from .ae_uncertainty import AEUncertaintyDistribution
from .inner_maximality import (
    InnerMaximalityCertificate,
    characteristic_system,
    inner_maximality_certificate,
)
from .regularity import RegularityCertificate, as_interval_matrix, regularity_certificate


@dataclass(frozen=True)
class InnerEstimationResult:
    """An inner interval estimate together with its regularity certificate."""

    inner_box: object
    regularity_certificate: RegularityCertificate
    is_proven_inner: bool
    iterations: int
    maximality: Optional[InnerMaximalityCertificate] = None


def as_interval_vector(values: object) -> object:
    """Normalize a scalar interval or an interval array to a vector."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


def formal_gauss_seidel_step(
    dual_matrix: object,
    right_hand_side: object,
    current_solution: object,
) -> object:
    """Perform one Gauss-Seidel step on the formal equation ``dual(A) x = b``."""
    updated_components = []
    for row in range(dual_matrix.shape[0]):
        previous_part = sum(dual_matrix[row, :row] * updated_components)
        current_part = sum(dual_matrix[row, row + 1:] * current_solution[row + 1:])
        numerator = right_hand_side[row] - previous_part - current_part
        updated_components.append((numerator / dual_matrix[row, row]).pro)
    return asinterval(updated_components)


def solve_formal_system(
    dual_matrix: object,
    right_hand_side: object,
    initial_guess: object,
    tolerance: float,
    maxiter: int,
) -> Tuple[object, int]:
    """Iterate the formal system until consecutive interval vectors converge."""
    current_solution = initial_guess.copy()
    for iteration in range(1, maxiter + 1):
        next_solution = formal_gauss_seidel_step(
            dual_matrix, right_hand_side, current_solution
        )
        separation = float(dist(next_solution, current_solution))
        current_solution = next_solution
        if separation <= tolerance:
            return current_solution, iteration
    return current_solution, maxiter


def inner_estimation(
    matrix: object,
    right_hand_side: object,
    preconditioner: Optional[object] = None,
    tolerance: float = 1e-12,
    maxiter: int = 500,
    distribution: Optional[AEUncertaintyDistribution] = None,
) -> InnerEstimationResult:
    """Estimate an interval vector inside an AE solution set of ``A x = b``."""
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('inner estimation requires a square interval matrix')
    if interval_rhs.shape[0] != interval_matrix.shape[0]:
        raise ValueError('right-hand side dimension must match the matrix order')

    certificate = regularity_certificate(
        interval_matrix, preconditioner=preconditioner, tolerance=tolerance
    )
    condition_matrix = certificate.preconditioner

    characteristic, characteristic_rhs, _ = characteristic_system(
        interval_matrix, interval_rhs, distribution
    )
    dual_data = np.array(
        [[component for component in row] for row in characteristic.data],
        dtype=object,
    )
    preconditioned_dual = asinterval(
        np.array(condition_matrix @ dual_data, dtype=object)
    )
    preconditioned_rhs = asinterval(
        condition_matrix @ np.asarray(characteristic_rhs.mid, dtype=np.float64)
    )
    midpoint_solution = asinterval(
        np.linalg.solve(
            np.asarray(interval_matrix.mid, dtype=np.float64),
            np.asarray(interval_rhs.mid, dtype=np.float64),
        )
    )

    formal_solution, iterations = solve_formal_system(
        preconditioned_dual,
        preconditioned_rhs,
        midpoint_solution,
        tolerance,
        maxiter,
    )
    inner_box = formal_solution.pro
    is_proven_inner = bool(
        certificate.is_convergence_certified
        and inner_box.is_proper
        and np.isfinite(np.asarray(inner_box.a, dtype=np.float64)).all()
        and np.isfinite(np.asarray(inner_box.b, dtype=np.float64)).all()
    )

    maximality = inner_maximality_certificate(
        interval_matrix,
        interval_rhs,
        inner_box,
        distribution=distribution,
        tolerance=tolerance,
    )

    return InnerEstimationResult(
        inner_box=inner_box,
        regularity_certificate=certificate,
        is_proven_inner=is_proven_inner,
        iterations=iterations,
        maximality=maximality,
    )
