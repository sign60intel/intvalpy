"""Certified preconditioning of interval linear systems (Shary §7.5).

A point preconditioner ``Λ`` transforms ``Ax = b`` into ``(ΛA)x = Λb`` (7.37).
For a point matrix the interval product is exact: its midpoint is ``Λ·mid A``
and its radius is ``|Λ|·rad A``. Hence the transformed system encloses every
solution of the original one, while the condition (7.38)

    ρ(|I − ΛA|) < 1

can be checked with a rigorous upper bound on the spectral radius. For a
nonsingular diagonal ``Λ`` the transformation is reversible and preserves the
united solution set exactly (7.42).

This module makes both facts explicit. ``precondition_system`` returns the
transformed system together with a ``PreconditioningCertificate`` containing
the upper bound, the applicability flag, and witness checks of the solution-set
inclusion (and of its reverse for diagonal preconditioners). Witness checks use
the Oettli characterization already available in the package; they can falsify
a claim but are not a substitute for the theorem.
"""

from dataclasses import dataclass
from itertools import product
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.proof_carrying import CERTIFICATE_CHECKER_VERSION
from ..kernel.proof_carrying import PRECONDITIONING_CLAIM
from ..kernel.proof_carrying import Certificate, canonical_digest
from ..kernel.proof_carrying import check_preconditioning_proof
from ..kernel.proof_carrying import check_certificate_by_trusted_base
from ..kernel.real_intervals import ARITHMETICS, Interval
from .regularity import as_interval_matrix, spectral_radius_upper_bound
from .solution_set_enumeration import is_united_solution


__all__ = [
    'INVERSE_MIDPOINT_PRECONDITIONING',
    'DIAGONAL_DEV_PRECONDITIONING',
    'IDENTITY_PRECONDITIONING',
    'CUSTOM_PRECONDITIONING',
    'PRECONDITIONING_STRATEGIES',
    'Certificate',
    'PRECONDITIONING_CLAIM',
    'CERTIFICATE_CHECKER_VERSION',
    'canonical_digest',
    'check_preconditioning_proof',
    'PreconditioningCertificate',
    'PreconditioningResult',
    'build_preconditioner',
    'precondition_system',
    'condition_matrix_bound',
    'solution_set_witnesses',
]


INVERSE_MIDPOINT_PRECONDITIONING = 'inverse_midpoint'
DIAGONAL_DEV_PRECONDITIONING = 'diagonal_dev'
IDENTITY_PRECONDITIONING = 'identity'
CUSTOM_PRECONDITIONING = 'custom'
PRECONDITIONING_STRATEGIES = (
    INVERSE_MIDPOINT_PRECONDITIONING,
    DIAGONAL_DEV_PRECONDITIONING,
    IDENTITY_PRECONDITIONING,
    CUSTOM_PRECONDITIONING,
)

MAX_WITNESS_VERTEX_SYSTEMS = 4096


@dataclass(frozen=True)
class PreconditioningCertificate(Certificate):
    """Proof-carrying certificate for a preconditioned interval linear system."""

    strategy: str
    preconditioner: np.ndarray
    condition_matrix: np.ndarray
    spectral_radius_bound: float
    is_applicable: bool
    is_diagonal: bool
    witness_checks_enabled: bool
    inclusion_witnesses: int
    inclusion_failures: int
    is_inclusion_verified: bool
    reverse_witnesses: int
    reverse_failures: int
    preserves_solution_set: bool

    def __post_init__(self):
        if self.strategy not in PRECONDITIONING_STRATEGIES:
            raise ValueError(f'unknown preconditioning strategy: {self.strategy}')
        if not np.isfinite(self.spectral_radius_bound) or self.spectral_radius_bound < 0.0:
            raise ValueError('the spectral radius bound must be finite and nonnegative')
        if self.is_applicable != (self.spectral_radius_bound < 1.0):
            raise ValueError('applicability must match the condition (7.38)')
        if self.inclusion_witnesses < 0 or self.reverse_witnesses < 0:
            raise ValueError('witness counts cannot be negative')
        if self.inclusion_failures < 0 or self.reverse_failures < 0:
            raise ValueError('failure counts cannot be negative')
        if self.inclusion_failures > self.inclusion_witnesses:
            raise ValueError('inclusion failures cannot exceed witness count')
        if self.reverse_failures > self.reverse_witnesses:
            raise ValueError('reverse failures cannot exceed witness count')
        if self.is_inclusion_verified and self.inclusion_failures:
            raise ValueError('inclusion cannot be verified with failing witnesses')
        if self.preserves_solution_set and (not self.is_diagonal or self.reverse_failures):
            raise ValueError('solution-set preservation requires a verified diagonal map')

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts a proof of the claim."""
        report = check_certificate_by_trusted_base(self)
        return report.is_valid and report.claim_holds

    def check(self) -> object:
        """Return the full report of the independent proof checker."""
        return check_certificate_by_trusted_base(self)


@dataclass(frozen=True)
class PreconditioningResult:
    """The preconditioned system together with its certificate."""

    matrix: object
    right_hand_side: object
    certificate: PreconditioningCertificate

    @property
    def preconditioner(self) -> np.ndarray:
        return self.certificate.preconditioner


def _as_interval_vector(values: object) -> object:
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


def _validate_system(matrix: object, right_hand_side: object):
    interval_matrix = as_interval_matrix(matrix)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('preconditioning requires a square interval matrix')
    interval_rhs = _as_interval_vector(right_hand_side)
    dimension = interval_matrix.shape[0]
    if interval_rhs.shape[0] != dimension:
        raise ValueError('right-hand side dimension must match the matrix order')
    center = np.asarray(interval_matrix.mid, dtype=np.float64)
    radius = np.asarray(interval_matrix.rad, dtype=np.float64)
    rhs_center = np.array(
        [
            0.5 * (float(interval_rhs[index].a) + float(interval_rhs[index].b))
            for index in range(dimension)
        ]
    )
    rhs_radius = np.array(
        [
            0.5 * (float(interval_rhs[index].b) - float(interval_rhs[index].a))
            for index in range(dimension)
        ]
    )
    if not np.isfinite(center).all() or not np.isfinite(radius).all():
        raise ValueError('the interval matrix must have finite endpoints')
    if not np.isfinite(rhs_center).all() or not np.isfinite(rhs_radius).all():
        raise ValueError('the right-hand side must have finite endpoints')
    if (radius < 0.0).any() or (rhs_radius < 0.0).any():
        raise ValueError('interval radii must be nonnegative')
    return interval_matrix, interval_rhs, center, radius, rhs_center, rhs_radius


def _as_point_matrix(value: object, dimension: int) -> np.ndarray:
    if isinstance(value, ARITHMETICS) or hasattr(value, 'mid'):
        point_matrix = np.asarray(value.mid, dtype=np.float64)
    else:
        point_matrix = np.asarray(value, dtype=np.float64)
    if point_matrix.ndim == 1:
        point_matrix = np.diag(point_matrix)
    if point_matrix.shape != (dimension, dimension):
        raise ValueError('the preconditioner must match the matrix order')
    if not np.isfinite(point_matrix).all():
        raise ValueError('the preconditioner must contain only finite entries')
    if np.linalg.matrix_rank(point_matrix) < dimension:
        raise ValueError('the preconditioner must be nonsingular')
    return point_matrix


def build_preconditioner(
    matrix: object,
    strategy: str = INVERSE_MIDPOINT_PRECONDITIONING,
    preconditioner: Optional[object] = None,
) -> np.ndarray:
    """Build the point preconditioner ``Λ`` described by ``strategy`` (§7.5)."""
    if strategy not in PRECONDITIONING_STRATEGIES:
        raise ValueError(f'unknown preconditioning strategy: {strategy}')
    interval_matrix, _, center, _, _, _ = _validate_system(
        matrix, _zero_rhs(matrix)
    )

    if preconditioner is not None:
        return _as_point_matrix(preconditioner, interval_matrix.shape[0])
    if strategy == CUSTOM_PRECONDITIONING:
        raise ValueError('the custom strategy requires an explicit preconditioner')

    dimension = interval_matrix.shape[0]
    if strategy == IDENTITY_PRECONDITIONING:
        return np.eye(dimension)
    if strategy == INVERSE_MIDPOINT_PRECONDITIONING:
        if np.linalg.matrix_rank(center) < dimension:
            raise ValueError('the matrix midpoint is singular')
        return np.linalg.inv(center)

    diagonal_preconditioner = np.zeros((dimension, dimension))
    for index in range(dimension):
        deviation = max(
            abs(float(interval_matrix[index, index].a)),
            abs(float(interval_matrix[index, index].b)),
        )
        if deviation == 0.0:
            raise ValueError('a diagonal deviation is zero')
        diagonal_preconditioner[index, index] = 1.0 / deviation
    return diagonal_preconditioner


def _zero_rhs(matrix: object) -> object:
    dimension = as_interval_matrix(matrix).shape[0]
    return asinterval(np.zeros(dimension))


def interval_matrix_from_center_radius(center: np.ndarray, radius: np.ndarray) -> object:
    """Build a proper interval matrix from explicit midpoint and radius arrays."""
    rows = []
    for row in range(center.shape[0]):
        rows.append(
            [
                Interval(
                    float(center[row, column] - radius[row, column]),
                    float(center[row, column] + radius[row, column]),
                )
                for column in range(center.shape[1])
            ]
        )
    return asinterval(rows)


def interval_vector_from_center_radius(center: np.ndarray, radius: np.ndarray) -> object:
    """Build a proper interval vector from explicit midpoint and radius arrays."""
    return asinterval(
        [
            Interval(float(value - spread), float(value + spread))
            for value, spread in zip(center, radius)
        ]
    )


def condition_matrix_bound(
    matrix: object,
    preconditioner: np.ndarray,
    tolerance: float = 1e-12,
) -> Tuple[np.ndarray, float]:
    """Return the nonnegative upper bound of ``|I − ΛA|`` and its spectral bound."""
    interval_matrix, _, center, radius, _, _ = _validate_system(matrix, _zero_rhs(matrix))
    if preconditioner.shape != (interval_matrix.shape[0], interval_matrix.shape[0]):
        raise ValueError('the preconditioner must match the matrix order')
    condition = np.abs(np.eye(interval_matrix.shape[0]) - preconditioner @ center)
    condition += np.abs(preconditioner) @ radius
    return condition, spectral_radius_upper_bound(condition, tolerance=tolerance)


def vertex_solutions(matrix: object, right_hand_side: object) -> np.ndarray:
    """Enumerate solutions of all endpoint vertex systems of an ISLAU."""
    interval_matrix, _, center, radius, rhs_center, rhs_radius = _validate_system(
        matrix, right_hand_side
    )
    dimension = interval_matrix.shape[0]
    sample_count = 2 ** (dimension * dimension + dimension)
    if sample_count > MAX_WITNESS_VERTEX_SYSTEMS:
        raise ValueError('vertex witness sampling is limited to small systems')
    solutions = []
    for matrix_signs in product((-1.0, 1.0), repeat=dimension * dimension):
        point_matrix = center + np.asarray(matrix_signs).reshape(
            dimension, dimension
        ) * radius
        for rhs_signs in product((-1.0, 1.0), repeat=dimension):
            point_rhs = rhs_center + np.asarray(rhs_signs) * rhs_radius
            try:
                solutions.append(np.linalg.solve(point_matrix, point_rhs))
            except np.linalg.LinAlgError:
                continue
    return np.asarray(solutions, dtype=np.float64).reshape(-1, dimension)


def solution_set_witnesses(
    source_matrix: object,
    source_rhs: object,
    target_matrix: object,
    target_rhs: object,
    tolerance: float = 1e-12,
) -> Tuple[int, int]:
    """Count vertex witnesses of ``Ξ(source)`` that fail to belong to ``Ξ(target)``."""
    solutions = vertex_solutions(source_matrix, source_rhs)
    failures = sum(
        not is_united_solution(target_matrix, target_rhs, point, tolerance)
        for point in solutions
    )
    return len(solutions), int(failures)


def _collatz_witness(
    condition: np.ndarray,
    radius_bound: float,
) -> Tuple[np.ndarray, float]:
    """Build a positive vector witnessing ``condition @ v <= bound * v``."""
    dimension = condition.shape[0]
    try:
        eigenvalues, eigenvectors = np.linalg.eig(condition)
        dominant = int(np.argmax(np.abs(eigenvalues)))
        candidate = np.abs(np.real(eigenvectors[:, dominant]))
    except np.linalg.LinAlgError:
        candidate = np.ones(dimension)
    vector = np.maximum(candidate, np.finfo(np.float64).tiny)
    if not np.isfinite(vector).all() or (vector <= 0.0).any():
        vector = np.ones(dimension)
    ratios = (condition @ vector) / vector
    margin = 1e-12 * max(1.0, float(radius_bound)) + 1e-15
    proof_bound = max(float(radius_bound), float(np.max(ratios)) + margin)
    return vector, proof_bound


def _preconditioning_proof_inputs(
    center: np.ndarray,
    radius: np.ndarray,
    rhs_center: np.ndarray,
    rhs_radius: np.ndarray,
) -> dict:
    """Serialize the exact midpoint/radius data used by the checker."""
    return {
        'center': center.tolist(),
        'radius': radius.tolist(),
        'rhs_center': rhs_center.tolist(),
        'rhs_radius': rhs_radius.tolist(),
    }


def precondition_system(
    matrix: object,
    right_hand_side: object,
    strategy: str = INVERSE_MIDPOINT_PRECONDITIONING,
    preconditioner: Optional[object] = None,
    tolerance: float = 1e-12,
    check_witnesses: bool = True,
) -> PreconditioningResult:
    """Transform an ISLAU with ``Λ`` and certify the condition (7.38).

    With ``check_witnesses=False`` no point systems are solved: witness counts
    are zero and the inclusion rests solely on the interval multiplication
    theorem (7.37), while condition (7.38) is still evaluated rigorously.
    """
    (
        interval_matrix,
        interval_rhs,
        center,
        radius,
        rhs_center,
        rhs_radius,
    ) = _validate_system(matrix, right_hand_side)
    point_preconditioner = build_preconditioner(
        interval_matrix, strategy, preconditioner
    )
    effective_strategy = (
        CUSTOM_PRECONDITIONING if preconditioner is not None else strategy
    )

    preconditioned_center = point_preconditioner @ center
    preconditioned_radius = np.abs(point_preconditioner) @ radius
    preconditioned_rhs_center = point_preconditioner @ rhs_center
    preconditioned_rhs_radius = np.abs(point_preconditioner) @ rhs_radius
    preconditioned_matrix = interval_matrix_from_center_radius(
        preconditioned_center, preconditioned_radius
    )
    preconditioned_rhs = interval_vector_from_center_radius(
        preconditioned_rhs_center, preconditioned_rhs_radius
    )

    condition, spectral_bound = condition_matrix_bound(
        interval_matrix, point_preconditioner, tolerance
    )
    collatz_vector, radius_bound = _collatz_witness(condition, spectral_bound)
    is_diagonal = bool(
        np.array_equal(point_preconditioner, np.diag(np.diag(point_preconditioner)))
    )

    inclusion_witnesses, inclusion_failures = 0, 0
    reverse_witnesses, reverse_failures = 0, 0
    if check_witnesses:
        inclusion_witnesses, inclusion_failures = solution_set_witnesses(
            interval_matrix,
            interval_rhs,
            preconditioned_matrix,
            preconditioned_rhs,
            tolerance,
        )
        if is_diagonal:
            reverse_witnesses, reverse_failures = solution_set_witnesses(
                preconditioned_matrix,
                preconditioned_rhs,
                interval_matrix,
                interval_rhs,
                tolerance,
            )

    proof_inputs = _preconditioning_proof_inputs(
        center, radius, rhs_center, rhs_radius
    )
    proof = {
        'inputs': proof_inputs,
        'preconditioner': point_preconditioner.tolist(),
        'condition_matrix': condition.tolist(),
        'spectral_radius_bound': radius_bound,
        'collatz_vector': collatz_vector.tolist(),
        'is_diagonal': is_diagonal,
        'witness_checks_enabled': check_witnesses,
        'inclusion_witnesses': inclusion_witnesses,
        'inclusion_failures': inclusion_failures,
        'reverse_witnesses': reverse_witnesses,
        'reverse_failures': reverse_failures,
    }
    certificate = PreconditioningCertificate(
        claim=PRECONDITIONING_CLAIM,
        proof=proof,
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(proof_inputs),
        strategy=effective_strategy,
        preconditioner=point_preconditioner,
        condition_matrix=condition,
        spectral_radius_bound=radius_bound,
        is_applicable=radius_bound < 1.0,
        is_diagonal=is_diagonal,
        witness_checks_enabled=check_witnesses,
        inclusion_witnesses=inclusion_witnesses,
        inclusion_failures=inclusion_failures,
        is_inclusion_verified=inclusion_failures == 0,
        reverse_witnesses=reverse_witnesses,
        reverse_failures=reverse_failures,
        preserves_solution_set=bool(is_diagonal and reverse_failures == 0),
    )
    return PreconditioningResult(preconditioned_matrix, preconditioned_rhs, certificate)
