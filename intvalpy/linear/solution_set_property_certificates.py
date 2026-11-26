"""Certificates for Shary §5.3 properties of interval solution sets."""

from dataclasses import dataclass
from itertools import product
from typing import Sequence, Tuple

import numpy as np

from .ae_system_utils import (
    interval_endpoints,
    point_array,
    sample_uniform_matrix,
    sample_uniform_vector,
)
from .regularity import as_interval_matrix
from .solution_set_enumeration import (
    as_interval_vector,
    is_united_solution,
    oettli_residuals,
)


@dataclass(frozen=True)
class BeckNickelVertexResult:
    """Extrema obtained from sampled or exhaustive vertex systems."""

    dimension: int
    sampled_vertices: int
    sampled_point_systems: int
    vertex_lower: np.ndarray
    vertex_upper: np.ndarray
    maximum_enclosure_violation: float
    exhaustive: bool
    is_certified: bool


@dataclass(frozen=True)
class JanssonAlternativeResult:
    """Finite witnesses for the two branches of Jansson's alternative."""

    nonsingular_samples: int
    singular_samples: int
    sampled_solution_lower: np.ndarray
    sampled_solution_upper: np.ndarray
    compact_branch_witness: bool
    unbounded_branch_witness: bool
    is_certified: bool


@dataclass(frozen=True)
class UnboundedDirectionResult:
    """A null-space direction that keeps sampled point systems solvable."""

    singular_matrix: np.ndarray
    base_solution: np.ndarray
    null_direction: np.ndarray
    sampled_scales: Tuple[float, ...]
    sampled_solutions_verified: int
    is_certified: bool


@dataclass(frozen=True)
class ConnectedSolutionSamplesResult:
    """Path checks between supplied united-solution samples."""

    sampled_points: int
    verified_endpoints: int
    verified_path_segments: int
    maximum_residual_violation: float
    is_connected_on_samples: bool
    is_certified: bool


@dataclass(frozen=True)
class FullRankBoundResult:
    """Solution bound induced by sampled full-rank rectangular systems."""

    sampled_matrices: int
    full_rank_samples: int
    minimum_singular_value: float
    solution_bound: float
    maximum_sampled_norm: float
    is_certified: bool


def _square_endpoints(matrix: object, right_hand_side: object):
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    lower_a, upper_a = interval_endpoints(interval_matrix)
    lower_b, upper_b = interval_endpoints(interval_rhs)
    if lower_a.ndim != 2 or lower_a.shape[0] != lower_a.shape[1]:
        raise ValueError('this certificate requires a square interval matrix')
    dimension = lower_a.shape[0]
    return lower_a, upper_a, lower_b.reshape(-1), upper_b.reshape(-1), dimension


def _solve_point_system(
    lower_a: np.ndarray,
    upper_a: np.ndarray,
    lower_b: np.ndarray,
    upper_b: np.ndarray,
    matrix: np.ndarray,
    rhs: np.ndarray,
    tolerance: float,
) -> np.ndarray | None:
    if rhs.ndim > 1:
        rhs = rhs.reshape(-1)
    if np.any(matrix < lower_a - tolerance) or np.any(matrix > upper_a + tolerance):
        return None
    if np.any(rhs < lower_b - tolerance) or np.any(rhs > upper_b + tolerance):
        return None
    if np.linalg.matrix_rank(matrix) < matrix.shape[0]:
        return None
    try:
        return np.linalg.solve(matrix, rhs)
    except np.linalg.LinAlgError:
        return None


def beck_nickel_vertex_certificate(
    matrix: object,
    right_hand_side: object,
    sample_count: int = 32,
    seed: int = 5341,
    tolerance: float = 1e-10,
) -> BeckNickelVertexResult:
    """Check theorem 5.3.3 on vertex systems and sampled point systems.

    Exhaustive enumeration is used up to order three; larger systems use
    sampled vertices and are reported as non-exhaustive.
    """
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    lower_a, upper_a, lower_b, upper_b, dimension = _square_endpoints(
        matrix, right_hand_side
    )
    exhaustive = dimension <= 3
    if exhaustive:
        vertex_count = 2 ** (dimension * dimension + dimension)
        vertex_iter = product((0, 1), repeat=dimension * dimension + dimension)
    else:
        generator = np.random.default_rng(seed)
        vertex_count = sample_count
        vertex_iter = (
            tuple(int(value) for value in generator.integers(0, 2, size=dimension**2 + dimension))
            for _ in range(sample_count)
        )

    solutions = []
    for flags in vertex_iter:
        choices = np.asarray(flags, dtype=np.int8)
        matrix_flags = choices[: dimension * dimension].reshape(dimension, dimension)
        rhs_flags = choices[dimension * dimension :]
        vertex_matrix = np.where(matrix_flags == 1, upper_a, lower_a)
        vertex_rhs = np.where(rhs_flags == 1, upper_b, lower_b)
        solution = _solve_point_system(
            lower_a, upper_a, lower_b, upper_b, vertex_matrix, vertex_rhs, tolerance
        )
        if solution is not None:
            solutions.append(solution)
    if not solutions:
        raise ValueError('no nonsingular vertex system was found')

    vertex_solutions = np.asarray(solutions)
    vertex_lower = vertex_solutions.min(axis=0)
    vertex_upper = vertex_solutions.max(axis=0)

    generator = np.random.default_rng(seed + 1)
    maximum_violation = 0.0
    sampled_point_systems = 0
    for _ in range(sample_count):
        point_matrix = sample_uniform_matrix(lower_a, upper_a, generator)
        point_rhs = sample_uniform_vector(lower_b, upper_b, generator)
        solution = _solve_point_system(
            lower_a, upper_a, lower_b, upper_b, point_matrix, point_rhs, tolerance
        )
        if solution is None:
            continue
        sampled_point_systems += 1
        maximum_violation = max(
            maximum_violation,
            float(np.max(vertex_lower - solution)),
            float(np.max(solution - vertex_upper)),
        )

    return BeckNickelVertexResult(
        dimension=dimension,
        sampled_vertices=len(solutions),
        sampled_point_systems=sampled_point_systems,
        vertex_lower=vertex_lower,
        vertex_upper=vertex_upper,
        maximum_enclosure_violation=maximum_violation,
        exhaustive=exhaustive,
        is_certified=bool(maximum_violation <= tolerance and sampled_point_systems > 0),
    )


def unbounded_direction_certificate(
    matrix: object,
    right_hand_side: object,
    singular_matrix: np.ndarray,
    rhs_point: np.ndarray,
    scales: Sequence[float] = (-5.0, -1.0, 0.0, 1.0, 5.0),
    tolerance: float = 1e-9,
) -> UnboundedDirectionResult:
    """Witness unboundedness of the united set from a singular point matrix."""
    lower_a, upper_a, lower_b, upper_b, dimension = _square_endpoints(
        matrix, right_hand_side
    )
    point_matrix = np.asarray(singular_matrix, dtype=np.float64)
    point_rhs = np.asarray(rhs_point, dtype=np.float64).reshape(-1)
    if point_matrix.shape != (dimension, dimension) or point_rhs.shape[0] != dimension:
        raise ValueError('singular witness has incompatible shape')
    if np.linalg.matrix_rank(point_matrix, tol=1e-10) != dimension - 1:
        raise ValueError('singular witness must have nullity one')
    _, singular_values, right_vectors = np.linalg.svd(point_matrix)
    if singular_values[-1] > tolerance:
        raise ValueError('supplied matrix is not singular within tolerance')
    direction = right_vectors[-1]
    base_solution = np.linalg.lstsq(point_matrix, point_rhs, rcond=None)[0]
    residual = np.linalg.norm(point_matrix @ base_solution - point_rhs)
    if residual > tolerance:
        raise ValueError('singular witness system must be consistent')

    verified = 0
    for scale in scales:
        candidate = base_solution + float(scale) * direction
        if is_united_solution(matrix, right_hand_side, candidate, tolerance=tolerance):
            verified += 1
    return UnboundedDirectionResult(
        singular_matrix=point_matrix,
        base_solution=base_solution,
        null_direction=direction,
        sampled_scales=tuple(float(scale) for scale in scales),
        sampled_solutions_verified=verified,
        is_certified=bool(verified == len(tuple(scales))),
    )


def jansson_alternative_certificate(
    matrix: object,
    right_hand_side: object,
    sample_count: int = 64,
    seed: int = 5437,
    tolerance: float = 1e-10,
) -> JanssonAlternativeResult:
    """Sample both branches of the Jansson alternative without claiming generality."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    lower_a, upper_a, lower_b, upper_b, dimension = _square_endpoints(
        matrix, right_hand_side
    )
    generator = np.random.default_rng(seed)
    regular_solutions = []
    singular_witnesses = 0
    for _ in range(sample_count):
        point_matrix = sample_uniform_matrix(lower_a, upper_a, generator)
        point_rhs = sample_uniform_vector(lower_b, upper_b, generator)
        if np.linalg.matrix_rank(point_matrix) < dimension:
            singular_witnesses += 1
            continue
        try:
            regular_solutions.append(np.linalg.solve(point_matrix, point_rhs))
        except np.linalg.LinAlgError:
            singular_witnesses += 1

    if regular_solutions:
        solution_array = np.asarray(regular_solutions)
        solution_lower = solution_array.min(axis=0)
        solution_upper = solution_array.max(axis=0)
    else:
        solution_lower = np.full(dimension, np.nan)
        solution_upper = np.full(dimension, np.nan)

    compact_witness = bool(regular_solutions)
    unbounded_witness = False
    if singular_witnesses:
        midpoint_matrix = (lower_a + upper_a) / 2.0
        if np.linalg.matrix_rank(midpoint_matrix) == dimension - 1:
            midpoint_rhs = (lower_b + upper_b) / 2.0
            try:
                unbounded_witness = unbounded_direction_certificate(
                    matrix,
                    right_hand_side,
                    midpoint_matrix,
                    midpoint_rhs,
                    tolerance=tolerance,
                ).is_certified
            except ValueError:
                unbounded_witness = False

    return JanssonAlternativeResult(
        nonsingular_samples=len(regular_solutions),
        singular_samples=singular_witnesses,
        sampled_solution_lower=solution_lower,
        sampled_solution_upper=solution_upper,
        compact_branch_witness=compact_witness,
        unbounded_branch_witness=unbounded_witness,
        is_certified=bool(compact_witness != unbounded_witness),
    )


def connected_solution_samples_certificate(
    matrix: object,
    right_hand_side: object,
    points: Sequence[object],
    samples_per_segment: int = 16,
    tolerance: float = 1e-10,
) -> ConnectedSolutionSamplesResult:
    """Verify that sampled paths between supplied points stay in the united set."""
    if len(points) < 2:
        raise ValueError('at least two solution samples are required')
    if samples_per_segment < 1:
        raise ValueError('samples_per_segment must be positive')
    dimension = as_interval_matrix(matrix).shape[0]
    normalized = [point_array(point, dimension) for point in points]
    verified_endpoints = sum(
        is_united_solution(matrix, right_hand_side, point, tolerance=tolerance)
        for point in normalized
    )
    verified_segments = 0
    maximum_violation = 0.0
    for first, second in zip(normalized[:-1], normalized[1:]):
        segment_ok = True
        for fraction in np.linspace(0.0, 1.0, samples_per_segment + 1):
            point = first + fraction * (second - first)
            left_side, right_side = oettli_residuals(
                matrix, right_hand_side, point
            )
            maximum_violation = max(
                maximum_violation, float(np.max(left_side - right_side))
            )
            segment_ok = segment_ok and bool(np.all(left_side <= right_side + tolerance))
        if segment_ok:
            verified_segments += 1

    return ConnectedSolutionSamplesResult(
        sampled_points=len(normalized),
        verified_endpoints=verified_endpoints,
        verified_path_segments=verified_segments,
        maximum_residual_violation=maximum_violation,
        is_connected_on_samples=bool(
            verified_endpoints == len(normalized)
            and verified_segments == len(normalized) - 1
        ),
        is_certified=bool(
            verified_endpoints == len(normalized)
            and verified_segments == len(normalized) - 1
        ),
    )


def full_rank_rectangular_bound_certificate(
    matrix: object,
    right_hand_side: object,
    sample_count: int = 64,
    seed: int = 5471,
    tolerance: float = 1e-12,
) -> FullRankBoundResult:
    """Check the full-rank solution bound of theorem 5.3.4 on samples."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    lower_a, upper_a = interval_endpoints(interval_matrix)
    lower_b, upper_b = interval_endpoints(interval_rhs)
    lower_b = lower_b.reshape(-1)
    upper_b = upper_b.reshape(-1)
    rows, columns = lower_a.shape
    if rows < columns or lower_b.shape[0] != rows:
        raise ValueError('the interval matrix must have full row count m >= n')

    generator = np.random.default_rng(seed)
    full_rank = 0
    minimum_singular_value = np.inf
    maximum_sampled_norm = 0.0
    solution_bound = 0.0
    for _ in range(sample_count):
        point_matrix = sample_uniform_matrix(lower_a, upper_a, generator)
        point_rhs = sample_uniform_vector(lower_b, upper_b, generator)
        singular_values = np.linalg.svd(point_matrix, compute_uv=False)
        if singular_values[-1] <= tolerance:
            continue
        full_rank += 1
        minimum_singular_value = min(minimum_singular_value, float(singular_values[-1]))
        solution = np.linalg.lstsq(point_matrix, point_rhs, rcond=None)[0]
        maximum_sampled_norm = max(maximum_sampled_norm, float(np.linalg.norm(solution, np.inf)))
        gram_inverse = np.linalg.inv(point_matrix.T @ point_matrix)
        rhs_bound = np.max(np.abs(point_rhs))
        solution_bound = max(
            solution_bound,
            float(np.linalg.norm(gram_inverse @ point_matrix.T, np.inf) * rhs_bound),
        )

    if not full_rank:
        raise ValueError('no full-rank sample was found')
    return FullRankBoundResult(
        sampled_matrices=sample_count,
        full_rank_samples=full_rank,
        minimum_singular_value=minimum_singular_value,
        solution_bound=solution_bound,
        maximum_sampled_norm=maximum_sampled_norm,
        is_certified=bool(maximum_sampled_norm <= solution_bound + tolerance),
    )
