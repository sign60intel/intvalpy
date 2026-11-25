"""Formal Kaucher infrastructure and generalized Gauss-Seidel for AE solution sets."""

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from ..kernel.interval_arithmetics import ClassicalArithmetic, KaucherArithmetic
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS
from ..kernel.utils import dist
from .regularity import as_interval_matrix, regularity_certificate
from .solution_set_enumeration import (
    AE_SOLUTION_SET,
    CONTROLLED_SOLUTION_SET,
    TOLERANCE_SOLUTION_SET,
    UNITED_SOLUTION_SET,
)


FORMAL_SOLUTION_SET_KINDS = (
    UNITED_SOLUTION_SET,
    TOLERANCE_SOLUTION_SET,
    CONTROLLED_SOLUTION_SET,
    AE_SOLUTION_SET,
)


@dataclass(frozen=True)
class FormalSolutionResult:
    """Formal Kaucher solution with its proper projection and AE certificate."""

    formal_solution: object
    proper_solution: object
    solution_set_kind: str
    is_proper: bool
    is_ae_certified: bool
    iterations: int


def is_kaucher_interval(value: object) -> bool:
    """Check whether a value is a Kaucher scalar or an array of Kaucher scalars."""
    if isinstance(value, KaucherArithmetic):
        return True
    if isinstance(value, ClassicalArithmetic):
        return False
    if hasattr(value, 'data'):
        return bool(
            np.vectorize(lambda element: isinstance(element, KaucherArithmetic))(
                value.data
            ).all()
        )
    return False


def as_kaucher_interval(value: object) -> object:
    """Convert an interval value to Kaucher form without reordering its bounds."""
    interval_value = asinterval(value)
    if isinstance(interval_value, ARITHMETICS):
        return KaucherArithmetic(interval_value.a, interval_value.b)
    kaucher_data = np.vectorize(
        lambda element: KaucherArithmetic(element.a, element.b)
    )(interval_value.data)
    return asinterval(kaucher_data)


def proper_projection(value: object) -> object:
    """Project a Kaucher interval value to its proper part."""
    return value.pro


def zero_outside_projection(value: object) -> bool:
    """Check that zero lies strictly outside the projection of a divisor."""
    projected = value.pro
    projected_data = (
        projected.data.reshape(-1) if hasattr(projected, 'data') else [projected]
    )
    return all(interval.a > 0 or interval.b < 0 for interval in projected_data)


def inner_division(numerator: object, denominator: object) -> object:
    """Kaucher inner division ``A ⊘ B = A / dual(B)`` for ``0 ∉ pro(B)``."""
    if not zero_outside_projection(denominator):
        raise ValueError('inner division requires zero outside pro(denominator)')
    return numerator / denominator.dual


def inner_subtraction(minuend: object, subtrahend: object) -> object:
    """Kaucher inner subtraction ``A ⊖ B = A + opp(B)``."""
    return minuend + subtrahend.opp


def as_interval_vector(values: object) -> object:
    """Normalize a scalar interval or an interval array to a vector."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


def formal_rhs_for_kind(right_hand_side: object, solution_set_kind: str) -> object:
    """Choose the right-hand-side dualization rule for a solution-set kind."""
    if solution_set_kind in (TOLERANCE_SOLUTION_SET, CONTROLLED_SOLUTION_SET):
        return right_hand_side.dual
    return right_hand_side


def generalized_gauss_seidel_step(
    formal_matrix: object,
    formal_rhs: object,
    current_solution: object,
) -> object:
    """Perform one generalized Gauss-Seidel step using ``opp`` and ``⊘``."""
    zero_vector = asinterval(np.zeros(formal_matrix.shape[0]))
    updated_components = list(zero_vector)
    for row in range(formal_matrix.shape[0]):
        prior_contribution = zero_vector[row]
        if row > 0:
            prior_contribution = sum(
                formal_matrix[row, :row] * updated_components[:row]
            )
        trailing_contribution = zero_vector[row]
        if row + 1 < formal_matrix.shape[0]:
            trailing_contribution = sum(
                formal_matrix[row, row + 1:] * current_solution[row + 1:]
            )
        off_diagonal = prior_contribution + trailing_contribution
        numerator = inner_subtraction(formal_rhs[row], off_diagonal)
        updated_components[row] = inner_division(
            numerator, formal_matrix[row, row]
        )
    return asinterval(updated_components)


def solve_formal_system(
    formal_matrix: object,
    formal_rhs: object,
    initial_guess: object,
    tolerance: float,
    maxiter: int,
) -> Tuple[object, int]:
    """Iterate the formal system until consecutive Kaucher vectors converge."""
    current_solution = initial_guess.copy()
    for iteration in range(1, maxiter + 1):
        next_solution = generalized_gauss_seidel_step(
            formal_matrix, formal_rhs, current_solution
        )
        separation = float(dist(next_solution.pro, current_solution.pro))
        current_solution = next_solution
        if separation <= tolerance:
            return current_solution, iteration
    return current_solution, maxiter


def formal_gauss_seidel(
    matrix: object,
    right_hand_side: object,
    solution_set_kind: str = AE_SOLUTION_SET,
    preconditioner: Optional[object] = None,
    tolerance: float = 1e-12,
    maxiter: int = 500,
) -> FormalSolutionResult:
    """Solve a formal Kaucher equation and certify its proper inner estimate."""
    if solution_set_kind not in FORMAL_SOLUTION_SET_KINDS:
        raise ValueError(f'unknown solution set kind: {solution_set_kind}')

    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('formal Gauss-Seidel requires a square interval matrix')
    if interval_rhs.shape[0] != interval_matrix.shape[0]:
        raise ValueError('right-hand side dimension must match the matrix order')

    certificate = regularity_certificate(
        interval_matrix, preconditioner=preconditioner, tolerance=tolerance
    )
    if not certificate.is_convergence_certified:
        return FormalSolutionResult(
            formal_solution=None,
            proper_solution=None,
            solution_set_kind=solution_set_kind,
            is_proper=False,
            is_ae_certified=False,
            iterations=0,
        )

    condition_matrix = certificate.preconditioner
    formal_rhs = formal_rhs_for_kind(interval_rhs, solution_set_kind)

    conditioned_data = np.array(
        condition_matrix @ np.asarray(interval_matrix.data, dtype=object),
        dtype=object,
    )
    conditioned_matrix = asinterval(conditioned_data)
    conditioned_rhs = asinterval(
        condition_matrix @ np.asarray(formal_rhs.mid, dtype=np.float64)
    )

    midpoint_solution = asinterval(
        np.linalg.solve(
            np.asarray(interval_matrix.mid, dtype=np.float64),
            np.asarray(interval_rhs.mid, dtype=np.float64),
        )
    )

    formal_solution, iterations = solve_formal_system(
        conditioned_matrix,
        conditioned_rhs,
        midpoint_solution,
        tolerance,
        maxiter,
    )
    proper_solution = formal_solution.pro
    is_proper = bool(formal_solution.is_proper)
    is_ae_certified = bool(
        certificate.is_convergence_certified
        and proper_solution.is_proper
        and np.isfinite(np.asarray(proper_solution.a, dtype=np.float64)).all()
        and np.isfinite(np.asarray(proper_solution.b, dtype=np.float64)).all()
    )

    return FormalSolutionResult(
        formal_solution=formal_solution,
        proper_solution=proper_solution,
        solution_set_kind=solution_set_kind,
        is_proper=is_proper,
        is_ae_certified=is_ae_certified,
        iterations=iterations,
    )
