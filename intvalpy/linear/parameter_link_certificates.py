"""Certificates for Shary §5.6 equations with linked interval parameters."""

from dataclasses import dataclass
from itertools import product
from typing import List, Optional, Sequence, Tuple

import numpy as np

from .ae_system_utils import interval_endpoints, system_endpoints
from .controlled_set_certificates import is_controlled_solution
from .regularity import as_interval_matrix
from .solution_set_enumeration import as_interval_vector, is_united_solution

SYMMETRIC_LINK = 'symmetric'
SKEW_SYMMETRIC_LINK = 'skew_symmetric'
PERSYMMETRIC_LINK = 'persymmetric'
TOEPLITZ_LINK = 'toeplitz'
AFFINE_LINK = 'affine'
LINK_KINDS = (
    SYMMETRIC_LINK,
    SKEW_SYMMETRIC_LINK,
    PERSYMMETRIC_LINK,
    TOEPLITZ_LINK,
    AFFINE_LINK,
)


@dataclass(frozen=True)
class LinkedSystemSampleResult:
    """Sampled linked systems and their unrestricted-set containment."""

    link_kind: str
    sampled_systems: int
    maximum_link_residual: float
    sampled_solutions_checked: int
    contained_in_unrestricted_set: int
    is_certified: bool


@dataclass(frozen=True)
class SymmetricEndpointResult:
    """Endpoint-right-hand-side extrema for symmetric linked systems."""

    sampled_symmetric_matrices: int
    sampled_endpoint_rhs: int
    sampled_interior_rhs: int
    endpoint_lower: np.ndarray
    endpoint_upper: np.ndarray
    maximum_interior_violation: float
    is_certified: bool


@dataclass(frozen=True)
class AffineLinkResult:
    """Verification of an explicit affine parameterization."""

    sampled_parameter_vectors: int
    maximum_parameter_violation: float
    maximum_system_violation: float
    sampled_solutions_checked: int
    contained_in_unrestricted_set: int
    is_certified: bool


def _intersect_interval(
    first_lower: float,
    first_upper: float,
    second_lower: float,
    second_upper: float,
    tolerance: float = 1e-12,
) -> Optional[Tuple[float, float]]:
    lower = max(float(first_lower), float(second_lower))
    upper = min(float(first_upper), float(second_upper))
    if lower > upper + tolerance:
        return None
    return lower, upper


def _sample_symmetric_matrix(
    lower_a: np.ndarray, upper_a: np.ndarray, generator: np.random.Generator
) -> Optional[np.ndarray]:
    dimension = lower_a.shape[0]
    matrix = np.zeros((dimension, dimension), dtype=np.float64)
    for row in range(dimension):
        for column in range(row, dimension):
            overlap = _intersect_interval(
                lower_a[row, column],
                upper_a[row, column],
                lower_a[column, row],
                upper_a[column, row],
            )
            if overlap is None:
                return None
            value = generator.uniform(overlap[0], overlap[1])
            matrix[row, column] = value
            matrix[column, row] = value
    return matrix


def _sample_skew_matrix(
    lower_a: np.ndarray, upper_a: np.ndarray, generator: np.random.Generator
) -> Optional[np.ndarray]:
    dimension = lower_a.shape[0]
    matrix = np.zeros((dimension, dimension), dtype=np.float64)
    for row in range(dimension):
        diagonal = _intersect_interval(lower_a[row, row], upper_a[row, row], 0.0, 0.0)
        if diagonal is None:
            return None
        matrix[row, row] = 0.0
        for column in range(row + 1, dimension):
            overlap = _intersect_interval(
                lower_a[row, column],
                upper_a[row, column],
                -upper_a[column, row],
                -lower_a[column, row],
            )
            if overlap is None:
                return None
            value = generator.uniform(overlap[0], overlap[1])
            matrix[row, column] = value
            matrix[column, row] = -value
    return matrix


def _sample_persymmetric_matrix(
    lower_a: np.ndarray, upper_a: np.ndarray, generator: np.random.Generator
) -> Optional[np.ndarray]:
    dimension = lower_a.shape[0]
    matrix = np.zeros((dimension, dimension), dtype=np.float64)
    used = np.zeros((dimension, dimension), dtype=bool)
    for row in range(dimension):
        for column in range(dimension):
            if used[row, column]:
                continue
            mirror_row = dimension - 1 - column
            mirror_column = dimension - 1 - row
            if (row, column) == (mirror_row, mirror_column):
                value = generator.uniform(lower_a[row, column], upper_a[row, column])
                matrix[row, column] = value
                used[row, column] = True
                continue
            overlap = _intersect_interval(
                lower_a[row, column],
                upper_a[row, column],
                lower_a[mirror_row, mirror_column],
                upper_a[mirror_row, mirror_column],
            )
            if overlap is None:
                return None
            value = generator.uniform(overlap[0], overlap[1])
            matrix[row, column] = value
            matrix[mirror_row, mirror_column] = value
            used[row, column] = True
            used[mirror_row, mirror_column] = True
    return matrix


def _sample_toeplitz_matrix(
    lower_a: np.ndarray, upper_a: np.ndarray, generator: np.random.Generator
) -> Optional[np.ndarray]:
    dimension = lower_a.shape[0]
    matrix = np.zeros((dimension, dimension), dtype=np.float64)
    for offset in range(-(dimension - 1), dimension):
        overlap = None
        for row in range(dimension):
            column = row - offset
            if 0 <= column < dimension:
                pair = _intersect_interval(
                    lower_a[row, column], upper_a[row, column],
                    -np.inf if overlap is None else overlap[0],
                    np.inf if overlap is None else overlap[1],
                )
                if pair is None:
                    return None
                overlap = pair
        if overlap is None:
            return None
        value = generator.uniform(overlap[0], overlap[1])
        for row in range(dimension):
            column = row - offset
            if 0 <= column < dimension:
                matrix[row, column] = value
    return matrix


def sample_linked_system(
    matrix: object,
    right_hand_side: object,
    link_kind: str = SYMMETRIC_LINK,
    sample_count: int = 32,
    seed: int = 5609,
    tolerance: float = 1e-12,
) -> Tuple[List[np.ndarray], List[np.ndarray], float]:
    """Sample point systems obeying a symmetric, skew or persymmetric link."""
    if link_kind not in LINK_KINDS:
        raise ValueError(f'unsupported link kind: {link_kind}')
    if link_kind == AFFINE_LINK:
        raise ValueError('affine links use affine_link_certificate instead')
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    generator = np.random.default_rng(seed)
    samplers = {
        SYMMETRIC_LINK: _sample_symmetric_matrix,
        SKEW_SYMMETRIC_LINK: _sample_skew_matrix,
        PERSYMMETRIC_LINK: _sample_persymmetric_matrix,
        TOEPLITZ_LINK: _sample_toeplitz_matrix,
    }
    matrices: List[np.ndarray] = []
    right_hand_sides: List[np.ndarray] = []
    maximum_residual = 0.0
    for _ in range(sample_count):
        point_matrix = samplers[link_kind](lower_a, upper_a, generator)
        if point_matrix is None:
            continue
        if link_kind == SYMMETRIC_LINK:
            residual = float(np.max(np.abs(point_matrix - point_matrix.T)))
        elif link_kind == SKEW_SYMMETRIC_LINK:
            residual = float(np.max(np.abs(point_matrix + point_matrix.T)))
        elif link_kind == PERSYMMETRIC_LINK:
            reflected = np.flip(np.flip(point_matrix, axis=0), axis=1).T
            residual = float(np.max(np.abs(point_matrix - reflected)))
        else:
            residual = float(
                max(
                    abs(
                        point_matrix[row, column]
                        - point_matrix[row + 1, column + 1]
                    )
                    for row in range(point_matrix.shape[0] - 1)
                    for column in range(point_matrix.shape[1] - 1)
                )
            )
        maximum_residual = max(maximum_residual, residual)
        matrices.append(point_matrix)
        right_hand_sides.append(
            generator.uniform(lower_b, upper_b).reshape(-1)
        )
    if not matrices:
        raise ValueError(f'no point system satisfies the {link_kind} link')
    return matrices, right_hand_sides, maximum_residual


def linked_system_certificate(
    matrix: object,
    right_hand_side: object,
    link_kind: str = SYMMETRIC_LINK,
    sample_count: int = 32,
    seed: int = 5609,
    tolerance: float = 1e-10,
) -> LinkedSystemSampleResult:
    """Verify sampled linked systems against the unrestricted united set."""
    matrices, right_hand_sides, residual = sample_linked_system(
        matrix, right_hand_side, link_kind, sample_count, seed, tolerance
    )
    checked = 0
    contained = 0
    for point_matrix, point_rhs in zip(matrices, right_hand_sides):
        if np.linalg.matrix_rank(point_matrix) != point_matrix.shape[0]:
            continue
        solution = np.linalg.solve(point_matrix, point_rhs)
        checked += 1
        if is_united_solution(matrix, right_hand_side, solution, tolerance):
            contained += 1
    return LinkedSystemSampleResult(
        link_kind=link_kind,
        sampled_systems=len(matrices),
        maximum_link_residual=residual,
        sampled_solutions_checked=checked,
        contained_in_unrestricted_set=contained,
        is_certified=bool(
            checked > 0 and contained == checked and residual <= tolerance
        ),
    )


def symmetric_endpoint_rhs_certificate(
    matrix: object,
    right_hand_side: object,
    sample_count: int = 48,
    seed: int = 5641,
    tolerance: float = 1e-10,
) -> SymmetricEndpointResult:
    """Check theorem 5.6.3: extrema occur at endpoint right-hand sides."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[0]
    generator = np.random.default_rng(seed)
    matrices: List[np.ndarray] = []
    for _ in range(sample_count):
        point_matrix = _sample_symmetric_matrix(lower_a, upper_a, generator)
        if point_matrix is not None and np.linalg.matrix_rank(point_matrix) == dimension:
            matrices.append(point_matrix)
    if not matrices:
        raise ValueError('no nonsingular symmetric sample was found')

    endpoint_rhs = [
        np.asarray(values, dtype=np.float64)
        for values in product(*zip(lower_b, upper_b))
    ]
    endpoint_solutions = []
    for point_matrix in matrices:
        for rhs in endpoint_rhs:
            endpoint_solutions.append(np.linalg.solve(point_matrix, rhs))
    endpoint_array = np.asarray(endpoint_solutions)
    endpoint_lower = endpoint_array.min(axis=0)
    endpoint_upper = endpoint_array.max(axis=0)

    interior_violation = 0.0
    interior_count = 0
    for point_matrix in matrices:
        for _ in range(sample_count):
            rhs = generator.uniform(lower_b, upper_b)
            solution = np.linalg.solve(point_matrix, rhs)
            interior_count += 1
            interior_violation = max(
                interior_violation,
                float(np.max(endpoint_lower - solution)),
                float(np.max(solution - endpoint_upper)),
            )

    return SymmetricEndpointResult(
        sampled_symmetric_matrices=len(matrices),
        sampled_endpoint_rhs=len(endpoint_rhs),
        sampled_interior_rhs=interior_count,
        endpoint_lower=endpoint_lower,
        endpoint_upper=endpoint_upper,
        maximum_interior_violation=interior_violation,
        is_certified=bool(interior_violation <= tolerance),
    )


def affine_link_certificate(
    matrix: object,
    right_hand_side: object,
    center_matrix: np.ndarray,
    coefficient_matrices: Sequence[np.ndarray],
    center_rhs: np.ndarray,
    coefficient_rhs: np.ndarray,
    parameter_intervals: Sequence[Sequence[float]],
    sample_count: int = 32,
    seed: int = 5669,
    tolerance: float = 1e-10,
) -> AffineLinkResult:
    """Verify the affine links ``a_ij = ã_ij + Σ a_ijk f_k`` on samples."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    coefficients = [np.asarray(value, dtype=np.float64) for value in coefficient_matrices]
    parameter_lower = np.asarray([float(pair[0]) for pair in parameter_intervals])
    parameter_upper = np.asarray([float(pair[1]) for pair in parameter_intervals])
    center_a = np.asarray(center_matrix, dtype=np.float64)
    center_b = np.asarray(center_rhs, dtype=np.float64).reshape(-1)
    rhs_coefficients = np.asarray(coefficient_rhs, dtype=np.float64)
    if coefficients and coefficients[0].shape != lower_a.shape:
        raise ValueError('affine coefficient matrices must match the system matrix')
    if rhs_coefficients.shape != (lower_b.shape[0], parameter_lower.shape[0]):
        raise ValueError('affine right-hand-side coefficients have the wrong shape')

    generator = np.random.default_rng(seed)
    parameter_violation = 0.0
    system_violation = 0.0
    checked = 0
    contained = 0
    for _ in range(sample_count):
        parameters = generator.uniform(parameter_lower, parameter_upper)
        point_matrix = center_a.copy()
        for value, coefficient in zip(parameters, coefficients):
            point_matrix = point_matrix + value * coefficient
        point_rhs = center_b + rhs_coefficients @ parameters
        parameter_violation = max(
            parameter_violation,
            float(np.max(parameters - parameter_upper)),
            float(np.max(parameter_lower - parameters)),
        )
        system_violation = max(
            system_violation,
            float(np.max(lower_a - point_matrix)),
            float(np.max(point_matrix - upper_a)),
            float(np.max(lower_b - point_rhs)),
            float(np.max(point_rhs - upper_b)),
        )
        if np.linalg.matrix_rank(point_matrix) != point_matrix.shape[0]:
            continue
        solution = np.linalg.solve(point_matrix, point_rhs)
        checked += 1
        if is_united_solution(matrix, right_hand_side, solution, tolerance):
            contained += 1

    return AffineLinkResult(
        sampled_parameter_vectors=sample_count,
        maximum_parameter_violation=parameter_violation,
        maximum_system_violation=system_violation,
        sampled_solutions_checked=checked,
        contained_in_unrestricted_set=contained,
        is_certified=bool(
            system_violation <= tolerance
            and checked > 0
            and contained == checked
        ),
    )
