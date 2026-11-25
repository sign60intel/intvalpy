"""Certificates for the subdifferential Newton method (Shary §12).

The module certifies both formal equations of §12.5: SubDiff2 for
``Cx = d`` (``Cx ⊖ d = 0``) and SubDiff1 for ``x = Cx + d``
(``Cx ⊖ x + d = 0``).  It uses the package's embedding of an interval vector
``[x^-, x^+]`` as the coordinate vector ``(x^-, x^+)``; the Kaucher residual
and the supergradient matrices are then built directly in those coordinates.
The certificate layer adds what the legacy :func:`intvalpy.linear.Subdiff`
does not expose:

* the row-homogeneity condition (12.35);
* an external enclosure for ``∂G`` from (12.49), the induced 2n×2n matrix
  from theorem 12.5.2, and a vertex check that it is nonsingular;
* the diagonal-dominance existence/uniqueness condition of theorem 12.4.1;
* the midpoint initial vector from §12.5b;
* a Kaucher residual certificate for the computed formal solution;
* the stopping status: exact finite convergence, tolerance convergence,
  a period-two oscillation, a singular subgradient, or an iteration cap.

For ``τ = 1`` the piecewise-affine structure of ``G`` (or ``F``) gives
finite convergence once the iterate reaches an affine piece containing the
root.  For point matrices the narrowness condition (12.59) of theorems
12.5.1-12.5.2 is certified explicitly; for wider matrices the solver still
returns the residual certificate, but does not claim theorem-level
convergence.
"""

from dataclasses import dataclass
from itertools import product
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS, Interval
from .formal_kaucher import as_interval_vector, as_kaucher_interval, inner_subtraction
from .regularity import as_interval_matrix, regularity_certificate


__all__ = [
    'SUBDIFF1_EXTERNAL',
    'SUBDIFF2_INTERNAL',
    'SUBDIFF_EQUATIONS',
    'EXACT_CONVERGENCE',
    'TOLERANCE_CONVERGENCE',
    'OSCILLATING_ITERATION',
    'SINGULAR_SUBGRADIENT',
    'ITERATION_LIMIT',
    'SUBDIFF_CONVERGENCE_STATUSES',
    'RowHomogeneityCertificate',
    'InducedNonsingularityCertificate',
    'FormalExistenceCertificate',
    'FormalResidualCertificate',
    'SubdiffApplicability',
    'SubdiffNewtonResult',
    'row_homogeneity_certificate',
    'induced_subdiff_matrix',
    'induced_external_matrix',
    'induced_nonsingularity_certificate',
    'formal_existence_certificate',
    'subdiff_midpoint_initial',
    'subdiff1_midpoint_initial',
    'formal_residual_certificate',
    'subdiff_applicability',
    'certified_subdiff_newton',
]


SUBDIFF1_EXTERNAL = 'x = Cx + d'
SUBDIFF2_INTERNAL = 'Cx = d'
SUBDIFF_EQUATIONS = (SUBDIFF1_EXTERNAL, SUBDIFF2_INTERNAL)

EXACT_CONVERGENCE = 'exact convergence'
TOLERANCE_CONVERGENCE = 'tolerance convergence'
OSCILLATING_ITERATION = 'oscillating iteration'
SINGULAR_SUBGRADIENT = 'singular subgradient'
ITERATION_LIMIT = 'iteration limit'
SUBDIFF_CONVERGENCE_STATUSES = (
    EXACT_CONVERGENCE,
    TOLERANCE_CONVERGENCE,
    OSCILLATING_ITERATION,
    SINGULAR_SUBGRADIENT,
    ITERATION_LIMIT,
)


def _validate_equation(equation: str) -> str:
    """Normalise and check the §12 formal equation selector."""
    if equation not in SUBDIFF_EQUATIONS:
        raise ValueError(f'unknown SubDiff equation: {equation}')
    return equation


@dataclass(frozen=True)
class RowHomogeneityCertificate:
    """The row-wise proper/improper structure required by (12.35)."""

    proper_rows: Tuple[int, ...]
    improper_rows: Tuple[int, ...]
    mixed_rows: Tuple[int, ...]
    is_point_matrix: bool

    @property
    def is_row_homogeneous(self) -> bool:
        return not self.mixed_rows


@dataclass(frozen=True)
class InducedNonsingularityCertificate:
    """Vertex check that the induced 2n×2n matrix from (12.58) is nonsingular."""

    vertex_count: int
    checked_vertices: int
    min_abs_determinant: Optional[float]
    tolerance: float

    @property
    def is_certified(self) -> bool:
        return bool(
            self.checked_vertices == self.vertex_count
            and self.min_abs_determinant is not None
            and self.min_abs_determinant > self.tolerance
        )


@dataclass(frozen=True)
class FormalExistenceCertificate:
    """Sufficient diagonal-dominance condition of theorem 12.4.1."""

    diagonal_margins: np.ndarray
    off_diagonal_sums: np.ndarray
    diagonal_excludes_zero: bool
    tolerance: float

    @property
    def is_diag_dominant(self) -> bool:
        return bool(np.all(self.diagonal_margins - self.off_diagonal_sums > self.tolerance))

    @property
    def is_existence_certified(self) -> bool:
        return bool(self.diagonal_excludes_zero and self.is_diag_dominant)


@dataclass(frozen=True)
class FormalResidualCertificate:
    """Kaucher residual of a candidate formal solution."""

    residual: object
    max_abs: float
    tolerance: float

    def __post_init__(self):
        if not np.isfinite(self.max_abs) or self.max_abs < 0.0:
            raise ValueError('the residual bound must be finite and nonnegative')
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('the tolerance must be finite and nonnegative')

    @property
    def is_zero(self) -> bool:
        return bool(self.max_abs <= self.tolerance)


@dataclass(frozen=True)
class SubdiffApplicability:
    """Theorem-level and structural data prepared for SubDiff1/SubDiff2."""

    matrix_order: int
    row_homogeneity: RowHomogeneityCertificate
    induced_matrix: object
    induced_regularity: object
    induced_nonsingularity: InducedNonsingularityCertificate
    existence: FormalExistenceCertificate
    midpoint_initial: np.ndarray
    narrowness_cone_certified: bool
    equation: str = SUBDIFF2_INTERNAL
    induced_external_matrix: Optional[object] = None
    induced_external_nonsingularity: Optional[InducedNonsingularityCertificate] = None

    @property
    def equation_nonsingularity(self) -> InducedNonsingularityCertificate:
        """Nonsingularity certificate for the selected equation's theorem."""
        if self.equation == SUBDIFF1_EXTERNAL:
            return self.induced_external_nonsingularity
        return self.induced_nonsingularity

    @property
    def is_convergence_certified(self) -> bool:
        return bool(
            self.row_homogeneity.is_row_homogeneous
            and self.equation_nonsingularity is not None
            and self.equation_nonsingularity.is_certified
            and self.narrowness_cone_certified
        )


@dataclass(frozen=True)
class SubdiffNewtonResult:
    """A formal-solution candidate together with its §12 certificates."""

    solution: Optional[object]
    applicability: SubdiffApplicability
    residual: Optional[FormalResidualCertificate]
    iterations: int
    status: str
    step_norm: float
    is_formal_solution: bool
    is_uniqueness_certified: bool
    is_certified: bool
    equation: str = SUBDIFF2_INTERNAL

    def __post_init__(self):
        _validate_equation(self.equation)
        if self.status not in SUBDIFF_CONVERGENCE_STATUSES:
            raise ValueError(f'unknown SubDiff status: {self.status}')
        if self.iterations < 0:
            raise ValueError('iteration count cannot be negative')
        if not np.isfinite(self.step_norm) or self.step_norm < 0.0:
            raise ValueError('the step norm must be finite and nonnegative')
        if self.is_formal_solution and self.residual is None:
            raise ValueError('a formal solution requires a residual certificate')
        if self.is_certified and not (
            self.is_formal_solution
            and self.status in (EXACT_CONVERGENCE, TOLERANCE_CONVERGENCE)
        ):
            raise ValueError('certification requires a solved stopping status')


def interval_bounds(value: object) -> np.ndarray:
    """Return an array of endpoint pairs without reordering Kaucher intervals."""
    if isinstance(value, ARITHMETICS):
        return np.array([[float(value.a), float(value.b)]])
    data = np.asarray(value.data, dtype=object)
    endpoints = np.array(
        [[float(component.a), float(component.b)] for component in data.reshape(-1)]
    )
    return endpoints.reshape(data.shape + (2,))


def _interval_array(lower: np.ndarray, upper: np.ndarray) -> object:
    """Build an interval array from matching lower/upper endpoint arrays."""
    components = [
        Interval(float(lower[index]), float(upper[index]))
        for index in np.ndindex(lower.shape)
    ]
    return asinterval(np.array(components, dtype=object).reshape(lower.shape))


def row_homogeneity_certificate(matrix: object) -> RowHomogeneityCertificate:
    """Classify rows by (12.35): all entries proper or all entries improper."""
    bounds = interval_bounds(as_interval_matrix(matrix))
    proper = bounds[..., 0] <= bounds[..., 1]
    proper_rows = tuple(int(row) for row in range(proper.shape[0]) if proper[row].all())
    improper_rows = tuple(
        int(row) for row in range(proper.shape[0]) if not proper[row].any()
    )
    mixed_rows = tuple(
        int(row) for row in range(proper.shape[0])
        if proper[row].any() and not proper[row].all()
    )
    is_point_matrix = bool(np.all(bounds[..., 0] == bounds[..., 1]))
    return RowHomogeneityCertificate(
        proper_rows=proper_rows,
        improper_rows=improper_rows,
        mixed_rows=mixed_rows,
        is_point_matrix=is_point_matrix,
    )


def _proper_parts(bounds: np.ndarray):
    lower, upper = bounds[..., 0], bounds[..., 1]
    positive_lower = np.maximum(lower, 0.0)
    positive_upper = np.maximum(upper, 0.0)
    negative_lower = np.maximum(-upper, 0.0)
    negative_upper = np.maximum(-lower, 0.0)
    return (positive_lower, positive_upper), (negative_lower, negative_upper)


def induced_subdiff_matrix(matrix: object) -> object:
    """Build ``[[pro(C)^+, pro(C)^-], [pro(C)^-, pro(C)^+]]`` from (12.58)."""
    projected_bounds = interval_bounds(as_interval_matrix(matrix).pro)
    (positive_lower, positive_upper), (negative_lower, negative_upper) = _proper_parts(
        projected_bounds
    )
    lower = np.block([
        [positive_lower, negative_lower],
        [negative_lower, positive_lower],
    ])
    upper = np.block([
        [positive_upper, negative_upper],
        [negative_upper, positive_upper],
    ])
    return _interval_array(lower, upper)


def induced_external_matrix(matrix: object) -> object:
    """Build the theorem 12.5.1 matrix ``[[pro(C)^+, pro(C)^-], ...] - I``."""
    bounds = interval_bounds(induced_subdiff_matrix(matrix))
    lower = bounds[..., 0].copy()
    upper = bounds[..., 1].copy()
    diagonal = np.arange(bounds.shape[0])
    lower[diagonal, diagonal] -= 1.0
    upper[diagonal, diagonal] -= 1.0
    return _interval_array(lower, upper)


def induced_nonsingularity_certificate(
    matrix: object,
    tolerance: float = 1e-12,
    max_vertices: int = 4096,
) -> InducedNonsingularityCertificate:
    """Check every vertex determinant of the induced interval matrix."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    if max_vertices < 1:
        raise ValueError('max_vertices must be positive')
    bounds = interval_bounds(matrix)
    varying = [
        index for index in np.ndindex(bounds.shape[:2])
        if bounds[index[0], index[1], 0] != bounds[index[0], index[1], 1]
    ]
    count = 2 ** len(varying)
    if count > max_vertices:
        return InducedNonsingularityCertificate(count, 0, None, tolerance)

    base = bounds[..., 0].copy()
    determinants = []
    for choices in product(*[(pair[0], pair[1]) for pair in
                             (bounds[index[0], index[1]] for index in varying)]):
        candidate = base.copy()
        for index, value in zip(varying, choices):
            candidate[index] = value
        determinants.append(abs(float(np.linalg.det(candidate))))
    return InducedNonsingularityCertificate(
        vertex_count=count,
        checked_vertices=len(determinants),
        min_abs_determinant=min(determinants) if determinants else abs(float(np.linalg.det(base))),
        tolerance=tolerance,
    )


def formal_existence_certificate(
    matrix: object,
    tolerance: float = 1e-12,
) -> FormalExistenceCertificate:
    """Check strong diagonal dominance of the proper projection (theorem 12.4.1)."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    bounds = interval_bounds(as_interval_matrix(matrix).pro)
    dimension = bounds.shape[0]
    diagonal_excludes_zero = True
    margins = np.empty(dimension)
    off_diagonals = np.empty(dimension)
    for row in range(dimension):
        lower, upper = bounds[row, row]
        diagonal_excludes_zero &= bool(lower > 0.0 or upper < 0.0)
        margins[row] = min(abs(lower), abs(upper)) if lower * upper > 0.0 else 0.0
        off_diagonals[row] = float(np.max(np.abs(np.delete(bounds[row], row, axis=0))))
    return FormalExistenceCertificate(
        diagonal_margins=margins,
        off_diagonal_sums=off_diagonals,
        diagonal_excludes_zero=diagonal_excludes_zero,
        tolerance=tolerance,
    )


def _kaucher_super_matrix(midpoint: np.ndarray) -> np.ndarray:
    """Build the point 2n×2n matrix ``(mid C)^e`` used in §12.5b."""
    positive = np.maximum(midpoint, 0.0)
    negative = np.maximum(-midpoint, 0.0)
    return np.block([[positive, negative], [negative, positive]])


def subdiff_midpoint_initial(
    matrix: object,
    right_hand_side: object,
    equation: str = SUBDIFF2_INTERNAL,
) -> np.ndarray:
    """Solve the special midpoint system chosen at the start of §12.5b."""
    equation = _validate_equation(equation)
    bounds = interval_bounds(as_interval_matrix(matrix))
    midpoint = 0.5 * (bounds[..., 0] + bounds[..., 1])
    rhs_bounds = interval_bounds(as_interval_vector(right_hand_side))
    if rhs_bounds.shape[0] != midpoint.shape[0]:
        raise ValueError('mismatch of matrix and vector dimensions')
    if equation == SUBDIFF1_EXTERNAL:
        positive = np.maximum(midpoint, 0.0)
        negative = np.maximum(-midpoint, 0.0)
        midpoint_map = np.block([
            [positive, -negative],
            [-negative, positive],
        ])
        system = np.eye(2 * bounds.shape[0]) - midpoint_map
    else:
        system = _kaucher_super_matrix(midpoint)
    try:
        initial = np.linalg.solve(system, rhs_bounds.reshape(-1))
    except np.linalg.LinAlgError as error:
        raise ValueError('the midpoint initial system is singular') from error
    if not np.isfinite(initial).all():
        raise ValueError('the midpoint initial system has no finite solution')
    return initial


def subdiff1_midpoint_initial(matrix: object, right_hand_side: object) -> np.ndarray:
    """Solve ``(I - (mid C)^e) x = sti(d)`` in the package's endpoint coordinates."""
    return subdiff_midpoint_initial(matrix, right_hand_side, SUBDIFF1_EXTERNAL)


def formal_residual_certificate(
    matrix: object,
    right_hand_side: object,
    candidate: object,
    tolerance: float = 1e-12,
    equation: str = SUBDIFF2_INTERNAL,
) -> FormalResidualCertificate:
    """Certify ``Cx ⊖ d = 0`` or ``Cx ⊖ x + d = 0`` in Kaucher arithmetic."""
    equation = _validate_equation(equation)
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    kaucher_rhs = as_kaucher_interval(right_hand_side)
    product = as_kaucher_interval(matrix) @ as_kaucher_interval(candidate)
    if equation == SUBDIFF1_EXTERNAL:
        residual = inner_subtraction(product, as_kaucher_interval(candidate)) + kaucher_rhs
    else:
        residual = inner_subtraction(product, kaucher_rhs)
    bounds = interval_bounds(residual)
    max_abs = float(np.max(np.abs(bounds)))
    return FormalResidualCertificate(residual, max_abs, tolerance)


def subdiff_applicability(
    matrix: object,
    right_hand_side: object,
    tolerance: float = 1e-12,
    equation: str = SUBDIFF2_INTERNAL,
) -> SubdiffApplicability:
    """Collect the structural and theorem-level data for SubDiff1/SubDiff2."""
    equation = _validate_equation(equation)
    interval_matrix = as_interval_matrix(matrix)
    rhs = as_interval_vector(right_hand_side)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('the matrix must be square')
    if rhs.shape[0] != interval_matrix.shape[0]:
        raise ValueError('mismatch of matrix and vector dimensions')

    homogeneity = row_homogeneity_certificate(interval_matrix)
    induced = induced_subdiff_matrix(interval_matrix)
    external = induced_external_matrix(interval_matrix)
    regularity = regularity_certificate(induced, tolerance=tolerance)
    nonsingularity = induced_nonsingularity_certificate(induced, tolerance=tolerance)
    external_nonsingularity = induced_nonsingularity_certificate(
        external, tolerance=tolerance
    )
    existence = formal_existence_certificate(interval_matrix, tolerance=tolerance)
    initial = subdiff_midpoint_initial(interval_matrix, rhs, equation)

    return SubdiffApplicability(
        matrix_order=interval_matrix.shape[0],
        row_homogeneity=homogeneity,
        induced_matrix=induced,
        induced_regularity=regularity,
        induced_nonsingularity=nonsingularity,
        existence=existence,
        midpoint_initial=initial,
        narrowness_cone_certified=homogeneity.is_point_matrix,
        equation=equation,
        induced_external_matrix=external,
        induced_external_nonsingularity=external_nonsingularity,
    )


def _assign_product_subgradient(
    derivative: np.ndarray,
    row: int,
    column: int,
    coefficient_lower: float,
    coefficient_upper: float,
    variable_lower: float,
    variable_upper: float,
) -> np.ndarray:
    """Store one subgradient of a Kaucher interval product.

    This is the computational case split of (12.69)-(12.78), with a fixed
    admissible subgradient at the ties where the one-sided derivatives do not
    coincide.
    """
    order = derivative.shape[0] // 2
    if np.sign(coefficient_lower) * np.sign(coefficient_upper) > 0:
        first_case = 0 if np.sign(coefficient_lower) > 0 else 2
    else:
        first_case = 1 if coefficient_lower < coefficient_upper else 3
    if np.sign(variable_lower) * np.sign(variable_upper) > 0:
        second_case = 1 if np.sign(variable_lower) > 0 else 3
    else:
        second_case = 2 if variable_lower <= variable_upper else 4
    cause = 4 * first_case + second_case

    if cause == 1:
        derivative[row, column] = coefficient_lower
        derivative[row + order, column + order] = coefficient_upper
    elif cause == 2:
        derivative[row, column] = coefficient_upper
        derivative[row + order, column + order] = coefficient_upper
    elif cause == 3:
        derivative[row, column] = coefficient_upper
        derivative[row + order, column + order] = coefficient_lower
    elif cause == 4:
        derivative[row, column] = coefficient_lower
        derivative[row + order, column + order] = coefficient_lower
    elif cause == 5:
        derivative[row, column + order] = coefficient_lower
        derivative[row + order, column + order] = coefficient_upper
    elif cause == 6:
        if coefficient_lower * variable_upper < coefficient_upper * variable_lower:
            derivative[row, column + order] = coefficient_lower
        else:
            derivative[row, column] = coefficient_upper
        if coefficient_lower * variable_lower > coefficient_upper * variable_upper:
            derivative[row + order, column] = coefficient_lower
        else:
            derivative[row + order, column + order] = coefficient_upper
    elif cause == 7:
        derivative[row, column] = coefficient_upper
        derivative[row + order, column] = coefficient_lower
    elif cause == 9:
        derivative[row, column + order] = coefficient_lower
        derivative[row + order, column] = coefficient_upper
    elif cause == 10:
        derivative[row, column + order] = coefficient_lower
        derivative[row + order, column] = coefficient_lower
    elif cause == 11:
        derivative[row, column + order] = coefficient_upper
        derivative[row + order, column] = coefficient_lower
    elif cause == 12:
        derivative[row, column + order] = coefficient_upper
        derivative[row + order, column] = coefficient_upper
    elif cause == 13:
        derivative[row, column] = coefficient_lower
        derivative[row + order, column + order] = coefficient_upper
    elif cause == 15:
        derivative[row, column + order] = coefficient_upper
        derivative[row + order, column + order] = coefficient_lower
    elif cause == 16:
        if coefficient_lower * variable_lower > coefficient_upper * variable_upper:
            derivative[row, column] = coefficient_lower
        else:
            derivative[row, column + order] = -coefficient_upper
        if coefficient_lower * variable_upper < coefficient_upper * variable_lower:
            derivative[row + order, column + order] = coefficient_lower
        else:
            derivative[row + order, column] = coefficient_upper
    return derivative


def _subgradient_matrix(matrix_bounds: np.ndarray, coordinates: np.ndarray) -> np.ndarray:
    """Build a subgradient of the induced map ``G`` at one coordinate vector."""
    order = matrix_bounds.shape[0]
    derivative = np.zeros((2 * order, 2 * order))
    for row in range(order):
        for column in range(order):
            _assign_product_subgradient(
                derivative,
                row,
                column,
                float(matrix_bounds[row, column, 0]),
                float(matrix_bounds[row, column, 1]),
                float(coordinates[column]),
                float(coordinates[column + order]),
            )
    return derivative


def _subgradient_matrix_for_equation(
    matrix_bounds: np.ndarray,
    coordinates: np.ndarray,
    equation: str,
) -> np.ndarray:
    """Return a subgradient of the induced map for the selected equation."""
    derivative = _subgradient_matrix(matrix_bounds, coordinates)
    if equation == SUBDIFF1_EXTERNAL:
        derivative -= np.eye(derivative.shape[0])
    return derivative


def certified_subdiff_newton(
    matrix: object,
    right_hand_side: object,
    tau: float = 1.0,
    tolerance: float = 1e-12,
    maxiter: int = 500,
    initial: Optional[object] = None,
    equation: str = SUBDIFF2_INTERNAL,
) -> SubdiffNewtonResult:
    """Run SubDiff1 or SubDiff2 and certify its residual and stopping status."""
    equation = _validate_equation(equation)
    if not 0.0 < tau <= 1.0:
        raise ValueError('tau must lie in (0, 1]')
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    if maxiter < 1:
        raise ValueError('maxiter must be positive')

    interval_matrix = as_interval_matrix(matrix)
    rhs = as_interval_vector(right_hand_side)
    applicability = subdiff_applicability(interval_matrix, rhs, tolerance, equation)
    order = applicability.matrix_order
    matrix_bounds = interval_bounds(interval_matrix)

    if initial is None:
        coordinates = applicability.midpoint_initial.copy()
    else:
        coordinates = np.asarray(initial, dtype=np.float64).reshape(-1)
        if coordinates.shape != (2 * order,):
            raise ValueError('the initial vector must have 2n coordinates')
        coordinates = coordinates.copy()

    def residual_at(current: np.ndarray):
        candidate = asinterval([
            Interval(float(current[row]), float(current[row + order]), sortQ=False)
            for row in range(order)
        ])
        certificate = formal_residual_certificate(
            interval_matrix, rhs, candidate, tolerance, equation
        )
        residual_bounds = interval_bounds(certificate.residual)
        residual_vector = np.concatenate([
            residual_bounds[:, 0], residual_bounds[:, 1]
        ])
        return certificate, residual_vector

    status = ITERATION_LIMIT
    iterations = 0
    step_norm = 0.0
    history = [coordinates.copy()]
    for iteration in range(1, maxiter + 1):
        current_residual, residual_vector = residual_at(coordinates)
        if current_residual.is_zero:
            status = EXACT_CONVERGENCE
            break

        derivative = _subgradient_matrix_for_equation(
            matrix_bounds, coordinates, equation
        )
        try:
            step = np.linalg.solve(derivative, residual_vector)
        except np.linalg.LinAlgError:
            status = SINGULAR_SUBGRADIENT
            break

        updated = coordinates - tau * step
        step_norm = float(np.linalg.norm(updated - coordinates, 1))
        coordinates = updated
        iterations = iteration
        history.append(coordinates.copy())

        updated_residual, _ = residual_at(coordinates)
        if updated_residual.is_zero:
            status = EXACT_CONVERGENCE
            break
        if step_norm <= tolerance:
            status = TOLERANCE_CONVERGENCE
            break
        if iteration >= 3 and np.linalg.norm(
            coordinates - history[-3], ord=1
        ) <= tolerance:
            status = OSCILLATING_ITERATION
            break

    solution = asinterval([
        Interval(float(coordinates[row]), float(coordinates[row + order]), sortQ=False)
        for row in range(order)
    ])
    residual, _ = residual_at(coordinates)
    return SubdiffNewtonResult(
        solution=solution,
        applicability=applicability,
        residual=residual,
        iterations=iterations,
        status=status,
        step_norm=step_norm,
        is_formal_solution=residual.is_zero,
        is_uniqueness_certified=applicability.existence.is_existence_certified,
        is_certified=bool(
            residual.is_zero
            and status in (EXACT_CONVERGENCE, TOLERANCE_CONVERGENCE)
        ),
        equation=equation,
    )
