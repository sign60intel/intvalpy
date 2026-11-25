"""Certified Hansen–Bliek–Rohn estimates (Shary §7.7).

Theorem 7.7.1 applies to an interval matrix ``A`` that is an H-matrix. With

    u = ⟨A⟩⁻¹ |b|,   d = diag(⟨A⟩⁻¹),
    α_i = ⟨a_ii⟩ − 1/d_i,   β_i = u_i/d_i − |b_i|,

the united solution set is enclosed by ``(b_i + β_i[-1,1])/(a_ii + α_i[-1,1])``.
When the midpoint matrix is diagonal, this enclosure is optimal. This module
returns the theorem's intermediate quantities, an explicit H-matrix witness,
the enclosure, and certificates for inclusion, optimality and the optional
Gauss–Seidel refinement recommended at the end of §7.7.
"""

from dataclasses import dataclass
from typing import Optional

import numpy as np

from ..interval_estimation import (
    EXCESS_WIDTH_METRIC,
    EXTERNAL_ESTIMATION,
    HAUSDORFF_METRIC,
    INTERNAL_ESTIMATION,
    estimation_error,
    estimation_holds,
    external_optimality_certificate,
)
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval
from ..kernel.utils import compmat
from .preconditioning import (
    PreconditioningCertificate,
    precondition_system,
    vertex_solutions,
)


__all__ = [
    'HBRParameters',
    'HBRResult',
    'HBROptimalityCertificate',
    'HBRRefinementResult',
    'h_matrix_witness',
    'hbr_parameters',
    'certified_hbr',
    'hbr_optimality_certificate',
    'refine_hbr_enclosure',
    'vertex_solution_hull',
]


@dataclass(frozen=True)
class HBRParameters:
    """Quantities (7.50)–(7.51) with the applicability tests of theorem 7.7.1."""

    comparison_matrix: np.ndarray
    comparison_inverse: np.ndarray
    positive_vector: np.ndarray
    h_matrix_margins: np.ndarray
    diagonal_magnitudes: np.ndarray
    u: np.ndarray
    d: np.ndarray
    alpha: np.ndarray
    beta: np.ndarray
    denominator_margins: np.ndarray
    is_h_matrix_certified: bool
    is_well_defined: bool

    def __post_init__(self):
        dimension = self.comparison_matrix.shape[0]
        expected_shapes = [
            self.comparison_matrix.shape,
            self.comparison_inverse.shape,
            self.positive_vector.shape,
            self.h_matrix_margins.shape,
            self.diagonal_magnitudes.shape,
            self.u.shape,
            self.d.shape,
            self.alpha.shape,
            self.beta.shape,
            self.denominator_margins.shape,
        ]
        if any(shape != (dimension,) and shape != (dimension, dimension)
               for shape in expected_shapes):
            raise ValueError('HBR parameter shapes are inconsistent')
        if not np.isfinite(self.alpha).all() or not np.isfinite(self.beta).all():
            raise ValueError('HBR corrections must be finite')


@dataclass(frozen=True)
class HBRResult:
    """Outcome of theorem 7.7.1 with explicit applicability and inclusion facts."""

    enclosure: Optional[object]
    parameters: HBRParameters
    preconditioned_matrix: object
    preconditioned_rhs: object
    preconditioning: PreconditioningCertificate
    is_midpoint_diagonal: bool
    witness_checks_enabled: bool
    inclusion_witnesses: int
    inclusion_failures: int
    is_inclusion_certified: bool

    def __post_init__(self):
        if self.is_inclusion_certified and self.enclosure is None:
            raise ValueError('a certified estimate must carry an enclosure')
        if self.enclosure is None and self.inclusion_witnesses:
            raise ValueError('an inapplicable theorem has no solution witnesses')
        if self.inclusion_failures > self.inclusion_witnesses:
            raise ValueError('inclusion failures cannot exceed the witness count')
        if self.inclusion_failures and self.is_inclusion_certified:
            raise ValueError('failing witnesses contradict the inclusion certificate')


@dataclass(frozen=True)
class HBROptimalityCertificate:
    """Optimality of an HBR enclosure against the exact restricted solution hull."""

    is_midpoint_diagonal: bool
    is_optimal: bool
    excess_width: float
    hausdorff_error: float
    tolerance: float

    def __post_init__(self):
        if self.tolerance < 0.0:
            raise ValueError('tolerance must be nonnegative')
        if self.is_optimal and not self.is_midpoint_diagonal:
            raise ValueError('optimality requires a diagonal midpoint matrix')


@dataclass(frozen=True)
class HBRRefinementResult:
    """Gauss–Seidel refinement of an HBR enclosure with inclusion checks."""

    enclosure: object
    steps: int
    is_subset: bool
    witness_failures: int
    is_refinement_certified: bool

    def __post_init__(self):
        if self.steps < 1:
            raise ValueError('refinement requires at least one step')
        if self.witness_failures < 0:
            raise ValueError('witness failures cannot be negative')
        if self.is_refinement_certified and (not self.is_subset or self.witness_failures):
            raise ValueError('refinement certificate requires subset and witness checks')


def _numeric_endpoints(box: object) -> np.ndarray:
    """Return endpoint pairs without relying on aggregated ArrayInterval dtypes."""
    pairs = []
    for index in range(len(box)):
        component = box[index]
        pairs.append([float(component.a), float(component.b)])
    return np.asarray(pairs, dtype=np.float64)


def _point_magnitudes(box: object) -> np.ndarray:
    endpoints = _numeric_endpoints(box)
    return np.max(np.abs(endpoints), axis=1)


def h_matrix_witness(matrix: object) -> tuple:
    """Return ``v > 0`` with ``⟨A⟩v > 0`` and the corresponding margins."""
    comparison = np.asarray(compmat(matrix), dtype=np.float64)
    dimension = comparison.shape[0]
    if comparison.shape != (dimension, dimension):
        raise ValueError('the comparison matrix must be square')
    try:
        inverse = np.linalg.inv(comparison)
    except np.linalg.LinAlgError as error:
        raise ValueError('the comparison matrix is singular') from error
    positive_vector = np.abs(inverse @ np.ones(dimension))
    margins = comparison @ positive_vector
    return comparison, inverse, positive_vector, margins


def hbr_parameters(
    matrix: object,
    right_hand_side: object,
    tolerance: float = 1e-12,
) -> HBRParameters:
    """Compute (7.50)–(7.51) for an already preconditioned interval system."""
    if tolerance < 0.0 or not np.isfinite(tolerance):
        raise ValueError('tolerance must be nonnegative and finite')
    comparison, inverse, positive_vector, margins = h_matrix_witness(matrix)
    dimension = comparison.shape[0]
    is_h_matrix_certified = bool(
        np.all(np.isfinite(margins)) and np.all(margins > tolerance)
    )

    diagonal_magnitudes = np.array(
        [float(matrix[index, index].mig) for index in range(dimension)]
    )
    rhs_magnitudes = _point_magnitudes(right_hand_side)
    u_inverse = inverse @ rhs_magnitudes
    inverse_diagonal = np.diag(inverse)
    alpha = diagonal_magnitudes - 1.0 / inverse_diagonal
    beta = u_inverse / inverse_diagonal - rhs_magnitudes
    denominator_margins = diagonal_magnitudes - np.abs(alpha)
    is_well_defined = bool(
        np.all(np.isfinite(inverse_diagonal))
        and np.all(inverse_diagonal > 0.0)
        and np.all(denominator_margins > tolerance)
    )
    return HBRParameters(
        comparison_matrix=comparison,
        comparison_inverse=inverse,
        positive_vector=positive_vector,
        h_matrix_margins=margins,
        diagonal_magnitudes=diagonal_magnitudes,
        u=u_inverse,
        d=inverse_diagonal,
        alpha=alpha,
        beta=beta,
        denominator_margins=denominator_margins,
        is_h_matrix_certified=is_h_matrix_certified,
        is_well_defined=is_well_defined,
    )


def _points_inside(points: np.ndarray, box: object, tolerance: float) -> bool:
    endpoints = _numeric_endpoints(box)
    return bool(
        np.all(points >= endpoints[:, 0] - tolerance)
        and np.all(points <= endpoints[:, 1] + tolerance)
    )


def _midpoint_is_diagonal(matrix: object, tolerance: float) -> bool:
    midpoint = np.asarray(matrix.mid, dtype=np.float64)
    return bool(
        np.allclose(
            midpoint, np.diag(np.diag(midpoint)), atol=tolerance, rtol=0.0
        )
    )


def certified_hbr(
    matrix: object,
    right_hand_side: object,
    preconditioner: Optional[object] = None,
    check_witnesses: bool = True,
    tolerance: float = 1e-12,
) -> HBRResult:
    """Apply theorem 7.7.1 and report applicability and inclusion explicitly."""
    preconditioned = precondition_system(
        matrix,
        right_hand_side,
        preconditioner=preconditioner,
        check_witnesses=False,
        tolerance=tolerance,
    )
    parameters = hbr_parameters(
        preconditioned.matrix, preconditioned.right_hand_side, tolerance
    )
    is_applicable = (
        parameters.is_h_matrix_certified and parameters.is_well_defined
    )
    is_midpoint_diagonal = _midpoint_is_diagonal(
        preconditioned.matrix, tolerance
    )

    enclosure = None
    if is_applicable:
        components = []
        for index in range(preconditioned.matrix.shape[0]):
            numerator = preconditioned.right_hand_side[index] + Interval(
                -float(parameters.beta[index]), float(parameters.beta[index])
            )
            denominator = preconditioned.matrix[index, index] + Interval(
                -float(parameters.alpha[index]), float(parameters.alpha[index])
            )
            components.append(numerator / denominator)
        enclosure = asinterval(components)

    witnesses, failures = 0, 0
    if is_applicable and check_witnesses:
        try:
            points = vertex_solutions(
                preconditioned.matrix, preconditioned.right_hand_side
            )
        except ValueError:
            points = None
        if points is not None:
            witnesses = len(points)
            failures = sum(
                not _points_inside(np.asarray([point]), enclosure, tolerance)
                for point in points
            )

    return HBRResult(
        enclosure=enclosure,
        parameters=parameters,
        preconditioned_matrix=preconditioned.matrix,
        preconditioned_rhs=preconditioned.right_hand_side,
        preconditioning=preconditioned.certificate,
        is_midpoint_diagonal=is_midpoint_diagonal,
        witness_checks_enabled=witnesses > 0,
        inclusion_witnesses=witnesses,
        inclusion_failures=int(failures),
        is_inclusion_certified=bool(is_applicable and failures == 0),
    )


def vertex_solution_hull(matrix: object, right_hand_side: object) -> object:
    """Exact interval hull of the united solution set for small point-vertex systems."""
    points = vertex_solutions(matrix, right_hand_side)
    if not len(points):
        raise ValueError('no nonsingular vertex system is available')
    return asinterval(
        [
            Interval(float(points[:, index].min()), float(points[:, index].max()))
            for index in range(points.shape[1])
        ]
    )


def hbr_optimality_certificate(
    matrix: object,
    right_hand_side: object,
    result: Optional[HBRResult] = None,
    exact_hull: Optional[object] = None,
    tolerance: float = 1e-12,
) -> HBROptimalityCertificate:
    """Check the optimality claim of theorem 7.7.1 against the exact hull."""
    if result is None:
        result = certified_hbr(matrix, right_hand_side, tolerance=tolerance)
    if result.enclosure is None:
        raise ValueError('an inapplicable HBR estimate has no optimality certificate')
    if exact_hull is None:
        exact_hull = vertex_solution_hull(
            result.preconditioned_matrix, result.preconditioned_rhs
        )
    measured = external_optimality_certificate(
        exact_hull, result.enclosure, tolerance
    )
    excess_width = estimation_error(
        exact_hull,
        result.enclosure,
        EXCESS_WIDTH_METRIC,
        EXTERNAL_ESTIMATION,
    )
    hausdorff_error = estimation_error(
        exact_hull, result.enclosure, HAUSDORFF_METRIC
    )
    return HBROptimalityCertificate(
        is_midpoint_diagonal=result.is_midpoint_diagonal,
        is_optimal=bool(result.is_midpoint_diagonal and measured.is_optimal),
        excess_width=excess_width,
        hausdorff_error=hausdorff_error,
        tolerance=tolerance,
    )


def refine_hbr_enclosure(
    result: HBRResult,
    steps: int = 2,
    tolerance: float = 1e-12,
) -> HBRRefinementResult:
    """Improve HBR by interval Gauss–Seidel steps as suggested in §7.7."""
    if steps < 1:
        raise ValueError('refinement requires at least one step')
    if result.enclosure is None:
        raise ValueError('an inapplicable HBR estimate cannot be refined')
    matrix = result.preconditioned_matrix
    right_hand_side = result.preconditioned_rhs
    dimension = matrix.shape[0]
    for index in range(dimension):
        if 0 in matrix[index, index]:
            raise ValueError('a diagonal element of the split matrix contains zero')

    current = result.enclosure.copy()
    for _ in range(steps):
        updated = []
        for row in range(dimension):
            numerator = right_hand_side[row].copy()
            if row:
                numerator = numerator - sum(
                    matrix[row, :row] * updated
                )
            if row + 1 < dimension:
                numerator = numerator - sum(
                    matrix[row, row + 1:] * current[row + 1:]
                )
            updated.append(numerator / matrix[row, row])
        current = asinterval(updated)

    is_subset = estimation_holds(
        result.enclosure, current, INTERNAL_ESTIMATION
    )
    failures = 0
    try:
        points = vertex_solutions(matrix, right_hand_side)
    except ValueError:
        points = None
    if points is not None:
        failures = sum(
            not _points_inside(np.asarray([point]), current, tolerance)
            for point in points
        )
    return HBRRefinementResult(
        enclosure=current,
        steps=steps,
        is_subset=is_subset,
        witness_failures=int(failures),
        is_refinement_certified=bool(is_subset and failures == 0),
    )
