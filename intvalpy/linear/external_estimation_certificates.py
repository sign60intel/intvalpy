"""Finite certificates for Shary chapter 9 (optimal external estimation).

Chapter 9 studies optimal outer estimation of the united solution set of an
interval linear system.  The algorithms are inherently branch-and-bound, so a
general convergence or optimality proof is not produced here.  Instead every
section is represented by an inspectable contract with explicit witnesses and
a conservative ``is_certified`` flag:

* §9.1 Oettli enumeration and its optimal hull;
* §9.2 the Jansson orthant graph, including unbounded-cell witnesses;
* §9.3 Rohn extremal solutions and their hull;
* §9.4 PSS branch splitting and interval Omega lower bounds;
* §9.5 sign-definite boxes and local-estimator monotonicity;
* §9.6 base-estimator monotonicity/exactness and endpoint splits;
* §9.7 derivative freezing, weighted splitting, Rohn control records and
  safe discarding of unpromising records;
* §9.9 symmetric linked-parameter splitting.

The flags report only checks that were actually run.  In particular, sample or
grid witnesses do not establish a theorem for all systems.
"""

from dataclasses import dataclass
from itertools import product
from typing import Callable, List, Optional, Sequence, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS, Interval
from .ae_system_utils import system_endpoints
from .Gauss import Gauss
from .hbr_certificates import vertex_solution_hull
from .inverse_interval_matrices import (
    inverse_interval_matrix_2x2,
    inverse_matrix_enclosure,
)
from .local_estimation import (
    PROPAGATED_LOCAL_ESTIMATION,
    LocalEstimationCertificate,
    local_estimation,
    verify_local_estimation,
)
from .parameter_link_certificates import (
    SYMMETRIC_LINK,
    sample_linked_system,
    symmetric_endpoint_rhs_certificate,
)
from .preconditioning import vertex_solutions
from .regularity import as_interval_matrix
from .solution_set_enumeration import (
    JanssonGuarantee,
    as_interval_vector,
    enumerate_solution_cells,
    is_united_solution,
    jansson_guarantee,
    numerical_system,
    oettli_residuals,
    orthant_constraints,
    solve_linear_objective,
)
from .subdivision_certificates import enclosure_bounds, is_enclosure_subset


__all__ = [
    'MATRIX_ENDPOINT_SPLIT',
    'RIGHT_HAND_SIDE_ENDPOINT_SPLIT',
    'ENDPOINT_SPLIT_KINDS',
    'PassiveEnumerationCertificate',
    'JanssonGraphCertificate',
    'RohnExtremalCertificate',
    'PssBranchCertificate',
    'OmegaLowerBoundCertificate',
    'SignDefiniteBoxCertificate',
    'LocalEstimatorMonotonicityCertificate',
    'BaseEstimatorCertificate',
    'ParameterEndpointSplitCertificate',
    'DerivativeSignCertificate',
    'DerivativeWeightedSplitCertificate',
    'RohnControlCertificate',
    'DiscardRecordCertificate',
    'LinkedSymmetricSplitCertificate',
    'passive_enumeration_certificate',
    'jansson_graph_certificate',
    'rohn_extremal_solution_certificate',
    'pss_branch_certificate',
    'omega_lower_bound_certificate',
    'sign_definite_box_certificate',
    'local_estimator_monotonicity_certificate',
    'base_estimator_certificate',
    'parameter_endpoint_split_certificate',
    'derivative_sign_certificate',
    'derivative_weighted_split_certificate',
    'rohn_control_certificate',
    'discard_record_certificate',
    'symmetric_link_split_certificate',
]


MATRIX_ENDPOINT_SPLIT = 'matrix'
RIGHT_HAND_SIDE_ENDPOINT_SPLIT = 'right_hand_side'
ENDPOINT_SPLIT_KINDS = (MATRIX_ENDPOINT_SPLIT, RIGHT_HAND_SIDE_ENDPOINT_SPLIT)


@dataclass(frozen=True)
class PassiveEnumerationCertificate:
    """§9.1 Oettli enumeration with an explicit optimal-hull witness."""

    enumerated_cells: int
    decided_cells: int
    feasible_cells: int
    hull: Optional[object]
    witness_count: int
    witness_failures: int
    is_exhaustive: bool
    is_finally_guaranteed: bool
    is_certified: bool

    def __post_init__(self):
        if self.enumerated_cells < 0 or self.decided_cells < 0:
            raise ValueError('enumeration counts cannot be negative')
        if self.decided_cells > self.enumerated_cells:
            raise ValueError('decided cells cannot exceed enumerated cells')
        if self.witness_count < 0 or self.witness_failures < 0:
            raise ValueError('witness counts cannot be negative')
        if self.witness_failures > self.witness_count:
            raise ValueError('witness failures cannot exceed witness count')
        if self.is_finally_guaranteed and not self.is_exhaustive:
            raise ValueError('final guarantee requires exhaustive enumeration')


@dataclass(frozen=True)
class JanssonGraphCertificate:
    """§9.2 orthant graph built from decided Jansson cells."""

    feasible_patterns: Tuple[Tuple[int, ...], ...]
    edge_count: int
    components: int
    unbounded_patterns: Tuple[Tuple[int, ...], ...]
    is_connected: bool
    is_finally_guaranteed: bool
    is_certified: bool

    def __post_init__(self):
        if self.edge_count < 0 or self.components < 0:
            raise ValueError('graph counts cannot be negative')
        if self.is_finally_guaranteed and not self.is_connected:
            raise ValueError('Jansson final guarantee requires a connected graph')


@dataclass(frozen=True)
class RohnExtremalCertificate:
    """§9.3 Rohn sign-pair extremal solutions and their hull."""

    sign_pairs: int
    solved_systems: int
    maximum_extremality_residual: float
    hull: Optional[object]
    reference_hull: Optional[object]
    is_exhaustive: bool
    is_finally_guaranteed: bool
    is_certified: bool

    def __post_init__(self):
        if self.sign_pairs < 0 or self.solved_systems < 0:
            raise ValueError('sign-pair counts cannot be negative')
        if self.solved_systems > self.sign_pairs:
            raise ValueError('solved systems cannot exceed sign pairs')
        if self.maximum_extremality_residual < 0.0:
            raise ValueError('extremality residual cannot be negative')
        if self.is_finally_guaranteed and not self.is_exhaustive:
            raise ValueError('final guarantee requires all sign pairs')


@dataclass(frozen=True)
class PssBranchCertificate:
    """§9.4a–9.4в PSS split coverage, width contraction and leaf count."""

    parameter_box: object
    left_child: object
    right_child: object
    split_component: int
    split_point: float
    children_inside_parent: bool
    children_cover_parent: bool
    maximum_width_ratio: float
    depth: int
    leaf_count: int
    is_certified: bool

    def __post_init__(self):
        if self.split_component < 0:
            raise ValueError('split component cannot be negative')
        if self.depth < 1:
            raise ValueError('branch depth must be positive')
        if self.leaf_count != 2 ** self.depth:
            raise ValueError('binary branch leaf count must equal 2 ** depth')
        if self.maximum_width_ratio < 0.0:
            raise ValueError('width ratio cannot be negative')


@dataclass(frozen=True)
class OmegaLowerBoundCertificate:
    """§9.4 interval Omega minorant with point-witness checks."""

    parameter_box: object
    lower_bound: float
    sampled_solutions: int
    violations: int
    is_finite: bool
    is_certified: bool

    def __post_init__(self):
        if self.sampled_solutions < 0 or self.violations < 0:
            raise ValueError('sample counts cannot be negative')
        if self.violations > self.sampled_solutions:
            raise ValueError('violations cannot exceed sampled solutions')
        if self.is_certified and not (self.is_finite and self.violations == 0):
            raise ValueError('Omega certification requires finite bounds and no violations')


@dataclass(frozen=True)
class SignDefiniteBoxCertificate:
    """§9.5a LP bounds on a sign-definite PSS box."""

    parameter_box: object
    component: int
    is_sign_definite: bool
    negative_orthant_bound: float
    positive_orthant_bound: float
    lower_bound: float
    reference_lower_bound: float
    is_certified: bool

    def __post_init__(self):
        if self.component < 0:
            raise ValueError('component index cannot be negative')
        if self.is_certified and not (
            self.is_sign_definite and np.isfinite(self.lower_bound)
        ):
            raise ValueError('sign-definite certification requires a finite LP bound')


@dataclass(frozen=True)
class LocalEstimatorMonotonicityCertificate:
    """§9.5б condition (9.30) checked on a nested pair of boxes."""

    parent_lower: float
    child_lower: float
    child_inside_parent: bool
    parent_certificate: LocalEstimationCertificate
    child_certificate: LocalEstimationCertificate
    is_monotone: bool
    is_certified: bool

    def __post_init__(self):
        if self.is_certified and not (
            self.child_inside_parent and self.is_monotone
            and self.parent_certificate.is_inclusion_certified
            and self.child_certificate.is_inclusion_certified
        ):
            raise ValueError('certification requires nested, covering local estimates')


@dataclass(frozen=True)
class BaseEstimatorCertificate:
    """§9.6б conditions (9.38) and (9.40) on sampled systems."""

    component: int
    sampled_nested_pairs: int
    monotonicity_violations: int
    sampled_point_systems: int
    maximum_exactness_error: float
    is_monotone: bool
    is_exact_on_samples: bool
    is_certified: bool

    def __post_init__(self):
        if self.component < 0:
            raise ValueError('component index cannot be negative')
        if self.sampled_nested_pairs < 0 or self.monotonicity_violations < 0:
            raise ValueError('nested-pair counts cannot be negative')
        if self.monotonicity_violations > self.sampled_nested_pairs:
            raise ValueError('monotonicity violations exceed sampled pairs')
        if self.sampled_point_systems < 0:
            raise ValueError('point-system count cannot be negative')
        if self.maximum_exactness_error < 0.0:
            raise ValueError('exactness error cannot be negative')
        if self.is_certified and not (
            self.is_monotone and self.is_exact_on_samples
            and self.sampled_nested_pairs > 0 and self.sampled_point_systems > 0
        ):
            raise ValueError('base-estimator certification requires sampled checks')


@dataclass(frozen=True)
class ParameterEndpointSplitCertificate:
    """§9.6 endpoint split of one interval matrix or right-hand-side entry."""

    system_kind: str
    index: Tuple[int, ...]
    parent_endpoints: Tuple[float, float]
    child_endpoints: Tuple[Tuple[float, float], Tuple[float, float]]
    children_inside_parent: bool
    children_are_parent_endpoints: bool
    is_certified: bool

    def __post_init__(self):
        if self.system_kind not in ENDPOINT_SPLIT_KINDS:
            raise ValueError(f'unknown endpoint split kind: {self.system_kind}')
        if self.is_certified and not (
            self.children_inside_parent and self.children_are_parent_endpoints
        ):
            raise ValueError('endpoint split certification requires endpoint children')


@dataclass(frozen=True)
class DerivativeSignCertificate:
    """§9.7a derivative signs, frozen parameters and lower-bound witnesses.

    ``containment_failures`` counts sampled solutions that fall below the lower
    bound of the enclosure of the frozen parameter system.  The check is a
    witness test, not a proof that freezing preserves the extremum for every
    system in the interval family.
    """

    component: int
    matrix_derivatives: object
    rhs_derivatives: object
    frozen_matrix_entries: int
    frozen_rhs_entries: int
    reduced_system: object
    sampled_solutions: int
    containment_failures: int
    is_frozen: bool
    is_certified: bool

    def __post_init__(self):
        if self.component < 0:
            raise ValueError('component index cannot be negative')
        if self.frozen_matrix_entries < 0 or self.frozen_rhs_entries < 0:
            raise ValueError('frozen-entry counts cannot be negative')
        if self.sampled_solutions < 0 or self.containment_failures < 0:
            raise ValueError('sample counts cannot be negative')
        if self.containment_failures > self.sampled_solutions:
            raise ValueError('containment failures exceed sampled solutions')
        if self.is_certified and not (
            self.is_frozen and self.sampled_solutions > 0
            and self.containment_failures == 0
        ):
            raise ValueError('derivative certification requires frozen, covering samples')


@dataclass(frozen=True)
class DerivativeWeightedSplitCertificate:
    """§9.7б split choice by ``|derivative| · width``."""

    component: int
    matrix_weights: np.ndarray
    rhs_weights: np.ndarray
    selected_element: Tuple[str, ...]
    widest_element: Tuple[str, ...]
    selection_differs: bool
    is_certified: bool

    def __post_init__(self):
        if self.component < 0:
            raise ValueError('component index cannot be negative')
        if self.selected_element[0] not in ENDPOINT_SPLIT_KINDS:
            raise ValueError('selected element has an unknown split kind')
        if self.widest_element[0] not in ENDPOINT_SPLIT_KINDS:
            raise ValueError('widest element has an unknown split kind')


@dataclass(frozen=True)
class RohnControlCertificate:
    """§9.7в consistency of Rohn control records ``W = s tᵀ``."""

    sigma: Tuple[int, ...]
    tau: Tuple[int, ...]
    control_matrix: np.ndarray
    control_row: np.ndarray
    control_column: np.ndarray
    endpoint_violations: int
    is_consistent: bool
    is_certified: bool

    def __post_init__(self):
        if self.endpoint_violations < 0:
            raise ValueError('endpoint violations cannot be negative')
        if self.is_certified and not (
            self.is_consistent and self.endpoint_violations == 0
        ):
            raise ValueError('control certification requires a consistent record')


@dataclass(frozen=True)
class DiscardRecordCertificate:
    """§9.7д safe discarding of records above a reference lower bound."""

    record_count: int
    retained_count: int
    discarded_count: int
    discarded_violations: int
    reference_attained: bool
    is_certified: bool

    def __post_init__(self):
        if min(self.record_count, self.retained_count, self.discarded_count) < 0:
            raise ValueError('record counts cannot be negative')
        if self.retained_count + self.discarded_count != self.record_count:
            raise ValueError('retained and discarded counts must sum to total')
        if self.discarded_violations > self.discarded_count:
            raise ValueError('discard violations exceed discarded records')
        if self.is_certified and not (
            self.discarded_violations == 0 and self.reference_attained
        ):
            raise ValueError('discard certification requires a retained optimum')


@dataclass(frozen=True)
class LinkedSymmetricSplitCertificate:
    """§9.9 symmetric linked-parameter split with witness coverage."""

    pair: Tuple[int, int]
    parent_endpoints: Tuple[float, float]
    child_endpoints: Tuple[Tuple[float, float], Tuple[float, float]]
    children_symmetric: bool
    children_cover_parent: bool
    endpoint_rhs_certified: bool
    witnesses_checked: int
    witnesses_covered: int
    is_certified: bool

    def __post_init__(self):
        if self.pair[0] >= self.pair[1]:
            raise ValueError('symmetric pair requires two distinct indices')
        if self.witnesses_checked < 0 or self.witnesses_covered < 0:
            raise ValueError('witness counts cannot be negative')
        if self.witnesses_covered > self.witnesses_checked:
            raise ValueError('covered witnesses exceed checked witnesses')
        if self.is_certified and not (
            self.children_symmetric and self.children_cover_parent
            and self.endpoint_rhs_certified and self.witnesses_checked > 0
            and self.witnesses_covered == self.witnesses_checked
        ):
            raise ValueError('linked split certification requires symmetry and coverage')


def _bounds(value: object) -> np.ndarray:
    """Return endpoint pairs of an interval vector in stored order."""
    return enclosure_bounds(value).reshape(-1, 2)


def _interval_vector(lower: np.ndarray, upper: np.ndarray) -> object:
    """Assemble an interval vector from lower and upper endpoint arrays."""
    lower_values = np.asarray(lower, dtype=np.float64).reshape(-1)
    upper_values = np.asarray(upper, dtype=np.float64).reshape(-1)
    if lower_values.shape != upper_values.shape:
        raise ValueError('lower and upper endpoint arrays must have equal length')
    return asinterval([
        Interval(float(low), float(high))
        for low, high in zip(lower_values, upper_values)
    ])


def _interval_matrix(lower: np.ndarray, upper: np.ndarray) -> object:
    """Assemble an interval matrix from lower and upper endpoint arrays."""
    lower_values = np.asarray(lower, dtype=np.float64)
    upper_values = np.asarray(upper, dtype=np.float64)
    if lower_values.shape != upper_values.shape or lower_values.ndim != 2:
        raise ValueError('matrix endpoint arrays must be two-dimensional')
    rows = []
    for row in range(lower_values.shape[0]):
        rows.append([
            Interval(float(lower_values[row, column]), float(upper_values[row, column]))
            for column in range(lower_values.shape[1])
        ])
    return asinterval(np.asarray(rows, dtype=object))


def _parameter_box(box: object, dimension: int) -> np.ndarray:
    """Normalize a parameter box to ``(dimension, 2)`` endpoint pairs."""
    if isinstance(box, ARITHMETICS):
        if dimension != 1:
            raise ValueError('scalar parameter box is only valid in dimension one')
        return np.array([[float(box.a), float(box.b)]], dtype=np.float64)
    bounds = _bounds(box)
    if bounds.shape[0] != dimension:
        raise ValueError('parameter box dimension is one less than the system order')
    if not np.isfinite(bounds).all() or np.any(bounds[:, 0] > bounds[:, 1]):
        raise ValueError('parameter box must have finite ordered endpoints')
    return bounds


def _hull_of_cells(cells: Sequence[object]) -> Optional[object]:
    """Return the hull of decided finite cell enclosures."""
    decided = [cell for cell in cells if cell.enclosure is not None]
    if not decided:
        return None
    try:
        bounds = [_bounds(cell.enclosure) for cell in decided]
    except (TypeError, ValueError, AttributeError):
        return None
    if not bounds or any(not np.isfinite(value).all() for value in bounds):
        return None
    stacked = np.stack(bounds, axis=0)
    return _interval_vector(stacked[:, :, 0].min(axis=0), stacked[:, :, 1].max(axis=0))


def _sample_point_systems(
    lower_a: np.ndarray,
    upper_a: np.ndarray,
    lower_b: np.ndarray,
    upper_b: np.ndarray,
    sample_count: int,
    seed: int,
) -> List[Tuple[np.ndarray, np.ndarray]]:
    """Sample point systems uniformly from interval endpoints."""
    generator = np.random.default_rng(seed)
    samples = []
    for _ in range(sample_count):
        point_matrix = generator.uniform(lower_a, upper_a)
        point_rhs = generator.uniform(lower_b, upper_b).reshape(-1)
        samples.append((point_matrix, point_rhs))
    return samples


def _is_point_in_box(point: np.ndarray, bounds: np.ndarray, tolerance: float) -> bool:
    """Check that a point lies componentwise inside endpoint pairs."""
    return bool(
        np.all(point >= bounds[:, 0] - tolerance)
        and np.all(point <= bounds[:, 1] + tolerance)
    )


def passive_enumeration_certificate(
    matrix: object,
    right_hand_side: object,
    max_cells: Optional[int] = None,
    sample_count: int = 24,
    seed: int = 5801,
    tolerance: float = 1e-6,
) -> PassiveEnumerationCertificate:
    """Build the §9.1 Oettli enumeration certificate for a small system."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    enumeration = enumerate_solution_cells(
        matrix, right_hand_side, max_cells=max_cells
    )
    guarantee = jansson_guarantee(enumeration)
    hull = _hull_of_cells(enumeration.cells)
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    witnesses = []
    try:
        witnesses.extend(vertex_solutions(matrix, right_hand_side))
    except (ValueError, ArithmeticError, np.linalg.LinAlgError):
        pass
    for point_matrix, point_rhs in _sample_point_systems(
        lower_a, upper_a, lower_b, upper_b, sample_count, seed
    ):
        try:
            point = np.linalg.solve(point_matrix, point_rhs)
        except np.linalg.LinAlgError:
            continue
        if is_united_solution(matrix, right_hand_side, point, 1e-9):
            witnesses.append(point)
    checked = 0
    failures = 0
    if hull is not None:
        hull_bounds = _bounds(hull)
        for point in witnesses:
            checked += 1
            if not _is_point_in_box(point, hull_bounds, tolerance):
                failures += 1
    return PassiveEnumerationCertificate(
        enumerated_cells=len(enumeration.cells),
        decided_cells=sum(cell.is_decided for cell in enumeration.cells),
        feasible_cells=sum(
            cell.is_feasible and cell.enclosure is not None
            for cell in enumeration.cells
        ),
        hull=hull,
        witness_count=checked,
        witness_failures=failures,
        is_exhaustive=bool(guarantee.is_finally_guaranteed),
        is_finally_guaranteed=bool(guarantee.is_finally_guaranteed),
        is_certified=bool(
            guarantee.is_sequentially_guaranteed
            and hull is not None and checked > 0 and failures == 0
        ),
    )


def jansson_graph_certificate(
    matrix: object,
    right_hand_side: object,
    max_cells: Optional[int] = None,
    tolerance: float = 1e-12,
) -> JanssonGraphCertificate:
    """Build the §9.2 orthant adjacency graph from decided cells."""
    enumeration = enumerate_solution_cells(
        matrix, right_hand_side, max_cells=max_cells
    )
    guarantee = jansson_guarantee(enumeration)
    patterns: List[Tuple[int, ...]] = []
    unbounded: List[Tuple[int, ...]] = []
    for cell in enumeration.cells:
        if not cell.is_feasible or cell.enclosure is None:
            continue
        patterns.append(tuple(cell.sign_pattern))
        bounds = _bounds(cell.enclosure)
        if not np.isfinite(bounds).all():
            unbounded.append(tuple(cell.sign_pattern))
    adjacency = {pattern: set() for pattern in patterns}
    for first_index, first in enumerate(patterns):
        for second in patterns[first_index + 1:]:
            if sum(left != right for left, right in zip(first, second)) == 1:
                adjacency[first].add(second)
                adjacency[second].add(first)
    components = 0
    unseen = set(patterns)
    while unseen:
        components += 1
        start = next(iter(unseen))
        stack = [start]
        unseen.remove(start)
        while stack:
            current = stack.pop()
            for neighbour in adjacency[current] & unseen:
                unseen.remove(neighbour)
                stack.append(neighbour)
    edge_count = sum(len(neighbours) for neighbours in adjacency.values()) // 2
    is_connected = components <= 1
    return JanssonGraphCertificate(
        feasible_patterns=tuple(patterns),
        edge_count=edge_count,
        components=components,
        unbounded_patterns=tuple(unbounded),
        is_connected=is_connected,
        is_finally_guaranteed=bool(guarantee.is_finally_guaranteed and is_connected),
        is_certified=bool(
            guarantee.is_sequentially_guaranteed and patterns
        ),
    )


def rohn_extremal_solution_certificate(
    matrix: object,
    right_hand_side: object,
    tolerance: float = 1e-8,
    dimension_limit: int = 5,
) -> RohnExtremalCertificate:
    """Verify §9.3 extremal solutions for all Rohn sign pairs."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[0]
    if dimension > dimension_limit:
        raise ValueError('Rohn extremal enumeration exceeds the dimension limit')
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    signs = tuple(product((-1, 1), repeat=dimension))
    solutions = []
    residuals = []
    sign_pair_count = 0
    for sigma in signs:
        sigma_array = np.asarray(sigma, dtype=np.float64)
        for tau in signs:
            sign_pair_count += 1
            tau_array = np.asarray(tau, dtype=np.float64)
            point_matrix = np.where(
                np.outer(sigma_array, tau_array) > 0, upper_a, lower_a
            )
            point_rhs = np.where(sigma_array > 0, upper_b, lower_b)
            try:
                point_solution = np.linalg.solve(point_matrix, point_rhs)
            except np.linalg.LinAlgError:
                continue
            solutions.append(point_solution)
            left_side, right_side = oettli_residuals(
                interval_matrix, interval_rhs, point_solution
            )
            residuals.append(float(max(0.0, np.max(left_side - right_side))))
    hull = None
    if solutions:
        points = np.asarray(solutions, dtype=np.float64)
        hull = _interval_vector(points.min(axis=0), points.max(axis=0))
    reference_hull = None
    try:
        reference_hull = vertex_solution_hull(matrix, right_hand_side)
    except (ValueError, ArithmeticError, np.linalg.LinAlgError):
        reference_hull = None
    maximum_residual = max(residuals, default=np.inf)
    covers_reference = bool(
        reference_hull is not None and hull is not None
        and is_enclosure_subset(
            _bounds(reference_hull), _bounds(hull), tolerance
        )
    )
    solved_count = len(solutions)
    is_exhaustive = sign_pair_count == 4 ** dimension
    return RohnExtremalCertificate(
        sign_pairs=sign_pair_count,
        solved_systems=solved_count,
        maximum_extremality_residual=maximum_residual,
        hull=hull,
        reference_hull=reference_hull,
        is_exhaustive=is_exhaustive,
        is_finally_guaranteed=bool(
            is_exhaustive and solved_count == sign_pair_count and covers_reference
            and maximum_residual <= tolerance
        ),
        is_certified=bool(
            solved_count > 0 and maximum_residual <= tolerance and covers_reference
        ),
    )


def pss_branch_certificate(
    parameter_box: object,
    component: Optional[int] = None,
    depth: int = 1,
    use_zero_split: bool = False,
) -> PssBranchCertificate:
    """Verify the §9.4 binary split of a PSS parameter box."""
    bounds = _bounds(parameter_box)
    parent_lower = bounds[:, 0]
    parent_upper = bounds[:, 1]
    if depth < 1:
        raise ValueError('depth must be positive')
    if component is None:
        component = int(np.argmax(parent_upper - parent_lower))
    if not 0 <= component < len(parent_lower):
        raise ValueError('split component is outside the parameter box')
    low = float(parent_lower[component])
    high = float(parent_upper[component])
    if high < low:
        raise ValueError('split component has reversed endpoints')
    if use_zero_split and low < 0.0 < high:
        split = 0.0
    else:
        split = (low + high) / 2.0
    left_lower = parent_lower.copy()
    left_upper = parent_upper.copy()
    right_lower = parent_lower.copy()
    right_upper = parent_upper.copy()
    left_upper[component] = split
    right_lower[component] = split
    left_child = _interval_vector(left_lower, left_upper)
    right_child = _interval_vector(right_lower, right_upper)
    inside = bool(
        is_enclosure_subset(left_child, parameter_box)
        and is_enclosure_subset(right_child, parameter_box)
    )
    untouched = [index for index in range(len(parent_lower)) if index != component]
    covers = bool(
        abs(left_upper[component] - right_lower[component]) <= 1e-12
        and np.allclose(left_lower, parent_lower, atol=1e-12)
        and np.allclose(left_upper[untouched], parent_upper[untouched], atol=1e-12)
        and np.allclose(right_lower[untouched], parent_lower[untouched], atol=1e-12)
        and np.allclose(right_upper, parent_upper, atol=1e-12)
    )
    parent_width = high - low
    ratio = (
        max(split - low, high - split) / parent_width
        if parent_width > 0.0 else 0.0
    )
    return PssBranchCertificate(
        parameter_box=parameter_box,
        left_child=left_child,
        right_child=right_child,
        split_component=component,
        split_point=split,
        children_inside_parent=inside,
        children_cover_parent=covers,
        maximum_width_ratio=ratio,
        depth=depth,
        leaf_count=2 ** depth,
        is_certified=bool(
            inside and covers and (parent_width == 0.0 or ratio < 1.0)
        ),
    )


def omega_lower_bound_certificate(
    matrix: object,
    right_hand_side: object,
    parameter_box: object,
    component: int,
    initial_box: Optional[object] = None,
    sample_count: int = 16,
    seed: int = 5827,
    tolerance: float = 1e-9,
) -> OmegaLowerBoundCertificate:
    """Build the §9.4 Ω minorant on a PSS box and test point witnesses."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    dimension = interval_matrix.shape[0]
    if not 0 <= component < dimension:
        raise ValueError('component index is outside the solution vector')
    parameter_bounds = _parameter_box(parameter_box, dimension - 1)
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    residual_lower = lower_b.copy()
    residual_upper = upper_b.copy()
    parameter_index = 0
    for column in range(dimension):
        if column == component:
            continue
        parameter_low = parameter_bounds[parameter_index, 0]
        parameter_high = parameter_bounds[parameter_index, 1]
        parameter_index += 1
        coefficient_low = lower_a[:, column]
        coefficient_high = upper_a[:, column]
        products = np.array([
            coefficient_low * parameter_low,
            coefficient_low * parameter_high,
            coefficient_high * parameter_low,
            coefficient_high * parameter_high,
        ])
        residual_lower -= products.max(axis=0)
        residual_upper -= products.min(axis=0)
    row_lower = []
    row_upper = []
    for row in range(dimension):
        denominator_low = lower_a[row, component]
        denominator_high = upper_a[row, component]
        quotients = [
            residual_lower[row] / denominator_low,
            residual_lower[row] / denominator_high,
            residual_upper[row] / denominator_low,
            residual_upper[row] / denominator_high,
        ]
        row_lower.append(min(quotients))
        row_upper.append(max(quotients))
    lower_bound = max(row_lower)
    upper_bound = min(row_upper)
    if initial_box is not None:
        initial_component = _bounds(initial_box)[component]
        lower_bound = max(lower_bound, float(initial_component[0]))
        upper_bound = min(upper_bound, float(initial_component[1]))
    is_finite = bool(
        np.isfinite(lower_bound) and np.isfinite(upper_bound)
        and lower_bound <= upper_bound + tolerance
    )
    samples = _sample_point_systems(
        lower_a, upper_a, lower_b, upper_b, sample_count, seed
    )
    checked = 0
    violations = 0
    for point_matrix, point_rhs in samples:
        try:
            solution = np.linalg.solve(point_matrix, point_rhs)
        except np.linalg.LinAlgError:
            continue
        non_component = [index for index in range(dimension) if index != component]
        if not _is_point_in_box(solution[non_component], parameter_bounds, tolerance):
            continue
        checked += 1
        if solution[component] < lower_bound - tolerance:
            violations += 1
    return OmegaLowerBoundCertificate(
        parameter_box=parameter_box,
        lower_bound=float(lower_bound),
        sampled_solutions=checked,
        violations=violations,
        is_finite=is_finite,
        is_certified=bool(is_finite and checked > 0 and violations == 0),
    )


def sign_definite_box_certificate(
    matrix: object,
    right_hand_side: object,
    parameter_box: object,
    component: int,
    initial_box: Optional[object] = None,
    tolerance: float = 1e-9,
) -> SignDefiniteBoxCertificate:
    """Solve the two §9.5a LP problems for a sign-definite box."""
    interval_matrix = as_interval_matrix(matrix)
    dimension = interval_matrix.shape[0]
    if not 0 <= component < dimension:
        raise ValueError('component index is outside the solution vector')
    parameter_bounds = _parameter_box(parameter_box, dimension - 1)
    is_sign_definite = bool(np.all(
        (parameter_bounds[:, 0] >= 0.0) | (parameter_bounds[:, 1] <= 0.0)
    ))
    sign_values = np.where(
        (parameter_bounds[:, 0] + parameter_bounds[:, 1]) >= 0.0, 1, -1
    )
    if initial_box is None:
        lower_b, upper_b = system_endpoints(matrix, right_hand_side)[2:]
        component_bounds = np.array([
            [float(np.min(lower_b)) - 1e6, float(np.max(upper_b)) + 1e6]
        ])
    else:
        component_bounds = _bounds(initial_box)[component:component + 1]
    center_matrix, radius_matrix, center_rhs, radius_rhs = numerical_system(
        matrix, right_hand_side
    )
    bounds_by_coordinate = []
    parameter_index = 0
    for coordinate in range(dimension):
        if coordinate == component:
            bounds_by_coordinate.append(component_bounds[0])
        else:
            bounds_by_coordinate.append(parameter_bounds[parameter_index])
            parameter_index += 1
    lower_values = np.array([pair[0] for pair in bounds_by_coordinate], dtype=np.float64)
    upper_values = np.array([pair[1] for pair in bounds_by_coordinate], dtype=np.float64)
    box_constraint = np.vstack([
        -np.eye(dimension), np.eye(dimension)
    ])
    box_rhs = np.concatenate([-lower_values, upper_values])
    objective = np.zeros(dimension, dtype=np.float64)
    objective[component] = 1.0
    orthant_bounds = []
    for component_sign in (-1, 1):
        sign_pattern = tuple(int(value) for value in np.insert(
            sign_values, component, component_sign
        ))
        cell_matrix, cell_rhs = orthant_constraints(
            center_matrix, radius_matrix, center_rhs, radius_rhs,
            sign_pattern, 'united',
        )
        status, minimizer = solve_linear_objective(
            np.vstack([cell_matrix, box_constraint]),
            np.concatenate([cell_rhs, box_rhs]),
            objective,
        )
        if status == 'optimal':
            orthant_bounds.append(float(minimizer[component]))
        else:
            orthant_bounds.append(np.inf)
    lower_bound = min(orthant_bounds)
    try:
        reference_hull = vertex_solution_hull(matrix, right_hand_side)
        reference_lower = float(_bounds(reference_hull)[component, 0])
    except (ValueError, ArithmeticError, np.linalg.LinAlgError, TypeError):
        reference_lower = -np.inf
    return SignDefiniteBoxCertificate(
        parameter_box=parameter_box,
        component=component,
        is_sign_definite=is_sign_definite,
        negative_orthant_bound=orthant_bounds[0],
        positive_orthant_bound=orthant_bounds[1],
        lower_bound=float(lower_bound),
        reference_lower_bound=reference_lower,
        is_certified=bool(
            is_sign_definite and np.isfinite(lower_bound)
            and lower_bound >= reference_lower - tolerance
        ),
    )


def local_estimator_monotonicity_certificate(
    matrix: object,
    right_hand_side: object,
    parent_box: object,
    child_box: object,
    component: int,
    mode: str = PROPAGATED_LOCAL_ESTIMATION,
    tolerance: float = 1e-9,
) -> LocalEstimatorMonotonicityCertificate:
    """Check that a nested child does not lower the §9.5б local estimate."""
    if not 0 <= component < as_interval_matrix(matrix).shape[0]:
        raise ValueError('component index is outside the solution vector')
    child_inside_parent = bool(is_enclosure_subset(child_box, parent_box, tolerance))
    parent_result = local_estimation(matrix, right_hand_side, parent_box, mode)
    child_result = local_estimation(matrix, right_hand_side, child_box, mode)
    parent_certificate = verify_local_estimation(
        matrix, right_hand_side, parent_box, parent_result, tolerance
    )
    child_certificate = verify_local_estimation(
        matrix, right_hand_side, child_box, child_result, tolerance
    )
    parent_lower = (
        float(_bounds(parent_result.enclosure)[component, 0])
        if parent_result.enclosure is not None else np.inf
    )
    child_lower = (
        float(_bounds(child_result.enclosure)[component, 0])
        if child_result.enclosure is not None else np.inf
    )
    is_monotone = bool(child_lower >= parent_lower - tolerance)
    return LocalEstimatorMonotonicityCertificate(
        parent_lower=parent_lower,
        child_lower=child_lower,
        child_inside_parent=child_inside_parent,
        parent_certificate=parent_certificate,
        child_certificate=child_certificate,
        is_monotone=is_monotone,
        is_certified=bool(
            child_inside_parent and is_monotone
            and parent_result.enclosure is not None
            and child_result.enclosure is not None
            and parent_certificate.is_inclusion_certified
            and child_certificate.is_inclusion_certified
        ),
    )


def base_estimator_certificate(
    matrix: object,
    right_hand_side: object,
    component: int,
    estimator: Callable = Gauss,
    sample_count: int = 16,
    seed: int = 5843,
    tolerance: float = 1e-7,
) -> BaseEstimatorCertificate:
    """Sample-check §9.6б monotonicity (9.38) and exactness (9.40)."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[0]
    if not 0 <= component < dimension:
        raise ValueError('component index is outside the solution vector')
    generator = np.random.default_rng(seed)
    nested_pairs = 0
    monotonicity_violations = 0
    base_lower = float(_bounds(estimator(matrix, right_hand_side))[component, 0])
    for _ in range(sample_count):
        first = generator.random((dimension, dimension))
        second = generator.random((dimension, dimension))
        matrix_fraction = np.minimum(first, second)
        matrix_fraction_high = np.maximum(first, second)
        rhs_fraction = generator.random(dimension)
        rhs_fraction_high = generator.random(dimension)
        rhs_low_fraction = np.minimum(rhs_fraction, rhs_fraction_high)
        rhs_high_fraction = np.maximum(rhs_fraction, rhs_fraction_high)
        nested_matrix = _interval_matrix(
            lower_a + matrix_fraction * (upper_a - lower_a),
            lower_a + matrix_fraction_high * (upper_a - lower_a),
        )
        nested_rhs = _interval_vector(
            lower_b + rhs_low_fraction * (upper_b - lower_b),
            lower_b + rhs_high_fraction * (upper_b - lower_b),
        )
        nested_lower = float(_bounds(estimator(nested_matrix, nested_rhs))[component, 0])
        nested_pairs += 1
        if nested_lower < base_lower - tolerance:
            monotonicity_violations += 1
    point_systems = _sample_point_systems(
        lower_a, upper_a, lower_b, upper_b, sample_count, seed + 1
    )
    exactness_errors = []
    for point_matrix, point_rhs in point_systems:
        try:
            solution = np.linalg.solve(point_matrix, point_rhs)
        except np.linalg.LinAlgError:
            continue
        point_matrix_interval = _interval_matrix(point_matrix, point_matrix)
        point_rhs_interval = _interval_vector(point_rhs, point_rhs)
        point_lower = float(
            _bounds(estimator(point_matrix_interval, point_rhs_interval))[component, 0]
        )
        exactness_errors.append(abs(point_lower - float(solution[component])))
    maximum_error = max(exactness_errors, default=np.inf)
    is_monotone = monotonicity_violations == 0
    is_exact = bool(exactness_errors and maximum_error <= tolerance)
    return BaseEstimatorCertificate(
        component=component,
        sampled_nested_pairs=nested_pairs,
        monotonicity_violations=monotonicity_violations,
        sampled_point_systems=len(exactness_errors),
        maximum_exactness_error=maximum_error,
        is_monotone=is_monotone,
        is_exact_on_samples=is_exact,
        is_certified=bool(is_monotone and is_exact),
    )


def parameter_endpoint_split_certificate(
    matrix: object,
    right_hand_side: object,
    system_kind: str,
    index: Tuple[int, ...],
) -> ParameterEndpointSplitCertificate:
    """Verify one GLinPPS endpoint split (table 9.5)."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    if system_kind == MATRIX_ENDPOINT_SPLIT:
        if len(index) != 2:
            raise ValueError('matrix endpoint index must be a pair')
        lower = float(lower_a[index])
        upper = float(upper_a[index])
        normalized_index = (int(index[0]), int(index[1]))
    elif system_kind == RIGHT_HAND_SIDE_ENDPOINT_SPLIT:
        if len(index) != 1:
            raise ValueError('right-hand-side endpoint index must be a scalar index')
        lower = float(lower_b[index[0]])
        upper = float(upper_b[index[0]])
        normalized_index = (int(index[0]),)
    else:
        raise ValueError(f'unknown endpoint split kind: {system_kind}')
    children = ((lower, lower), (upper, upper))
    inside = bool(all(
        lower - 1e-12 <= child_low <= upper + 1e-12
        and lower - 1e-12 <= child_high <= upper + 1e-12
        for child_low, child_high in children
    ))
    endpoints_match = bool(
        children[0][0] == lower and children[1][1] == upper
    )
    return ParameterEndpointSplitCertificate(
        system_kind=system_kind,
        index=normalized_index,
        parent_endpoints=(lower, upper),
        child_endpoints=children,
        children_inside_parent=inside,
        children_are_parent_endpoints=endpoints_match,
        is_certified=bool(inside and endpoints_match),
    )


def derivative_sign_certificate(
    matrix: object,
    right_hand_side: object,
    component: int,
    use_exact_inverse_2x2: bool = True,
    sample_count: int = 16,
    seed: int = 5861,
    tolerance: float = 1e-9,
) -> DerivativeSignCertificate:
    """Freeze parameters with definite §9.7a derivative signs (9.41)–(9.42)."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[0]
    if not 0 <= component < dimension:
        raise ValueError('component index is outside the solution vector')
    if dimension == 2 and use_exact_inverse_2x2:
        inverse_enclosure = inverse_interval_matrix_2x2(matrix)
    else:
        inverse_enclosure = inverse_matrix_enclosure(matrix).enclosure
    inverse_bounds = _bounds(inverse_enclosure)
    try:
        solution_enclosure = Gauss(matrix, right_hand_side)
    except (ValueError, ArithmeticError, np.linalg.LinAlgError):
        solution_enclosure = _interval_vector(
            [-1e6] * dimension, [1e6] * dimension
        )
    solution_bounds = _bounds(solution_enclosure)
    matrix_derivatives = np.empty((dimension, dimension), dtype=object)
    rhs_derivatives = np.empty(dimension, dtype=object)
    frozen_lower_a = lower_a.copy()
    frozen_upper_a = upper_a.copy()
    frozen_lower_b = lower_b.copy()
    frozen_upper_b = upper_b.copy()
    frozen_matrix_entries = 0
    frozen_rhs_entries = 0
    for row in range(dimension):
        inverse_low = inverse_bounds[row * dimension + component, 0]
        inverse_high = inverse_bounds[row * dimension + component, 1]
        rhs_derivatives[row] = Interval(inverse_low, inverse_high)
        for column in range(dimension):
            negative_solution = Interval(
                -solution_bounds[column, 1], -solution_bounds[column, 0]
            )
            derivative = negative_solution * Interval(inverse_low, inverse_high)
            matrix_derivatives[row, column] = derivative
            if float(derivative.a) >= -tolerance:
                frozen_lower_a[row, column] = lower_a[row, column]
                frozen_upper_a[row, column] = lower_a[row, column]
                frozen_matrix_entries += 1
            elif float(derivative.b) <= tolerance:
                frozen_lower_a[row, column] = upper_a[row, column]
                frozen_upper_a[row, column] = upper_a[row, column]
                frozen_matrix_entries += 1
        if float(rhs_derivatives[row].a) >= -tolerance:
            frozen_lower_b[row] = lower_b[row]
            frozen_upper_b[row] = lower_b[row]
            frozen_rhs_entries += 1
        elif float(rhs_derivatives[row].b) <= tolerance:
            frozen_lower_b[row] = upper_b[row]
            frozen_upper_b[row] = upper_b[row]
            frozen_rhs_entries += 1
    reduced_matrix = _interval_matrix(frozen_lower_a, frozen_upper_a)
    reduced_rhs = _interval_vector(frozen_lower_b, frozen_upper_b)
    try:
        reduced_lower = float(
            _bounds(Gauss(reduced_matrix, reduced_rhs))[component, 0]
        )
    except (ValueError, ArithmeticError, np.linalg.LinAlgError):
        reduced_lower = -np.inf
    samples = _sample_point_systems(
        lower_a, upper_a, lower_b, upper_b, sample_count, seed
    )
    checked = 0
    failures = 0
    for point_matrix, point_rhs in samples:
        try:
            solution = np.linalg.solve(point_matrix, point_rhs)
        except np.linalg.LinAlgError:
            continue
        checked += 1
        if solution[component] < reduced_lower - tolerance:
            failures += 1
    return DerivativeSignCertificate(
        component=component,
        matrix_derivatives=matrix_derivatives,
        rhs_derivatives=rhs_derivatives,
        frozen_matrix_entries=frozen_matrix_entries,
        frozen_rhs_entries=frozen_rhs_entries,
        reduced_system=(reduced_matrix, reduced_rhs),
        sampled_solutions=checked,
        containment_failures=failures,
        is_frozen=bool(frozen_matrix_entries or frozen_rhs_entries),
        is_certified=bool(
            (frozen_matrix_entries or frozen_rhs_entries) > 0
            and checked > 0 and failures == 0 and np.isfinite(reduced_lower)
        ),
    )


def derivative_weighted_split_certificate(
    matrix: object,
    right_hand_side: object,
    component: int,
    derivative_certificate: Optional[DerivativeSignCertificate] = None,
) -> DerivativeWeightedSplitCertificate:
    """Choose the §9.7б split by maximal derivative-weight product."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[0]
    if not 0 <= component < dimension:
        raise ValueError('component index is outside the solution vector')
    if derivative_certificate is None:
        derivative_certificate = derivative_sign_certificate(
            matrix, right_hand_side, component
        )
    if derivative_certificate.component != component:
        raise ValueError('derivative certificate belongs to another component')
    matrix_weights = np.zeros((dimension, dimension), dtype=np.float64)
    rhs_weights = np.zeros(dimension, dtype=np.float64)
    for row in range(dimension):
        matrix_derivative = derivative_certificate.matrix_derivatives[row]
        for column in range(dimension):
            derivative = matrix_derivative[column]
            magnitude = max(abs(float(derivative.a)), abs(float(derivative.b)))
            matrix_weights[row, column] = magnitude * (
                upper_a[row, column] - lower_a[row, column]
            )
        rhs_derivative = derivative_certificate.rhs_derivatives[row]
        rhs_magnitude = max(
            abs(float(rhs_derivative.a)), abs(float(rhs_derivative.b))
        )
        rhs_weights[row] = rhs_magnitude * (upper_b[row] - lower_b[row])
    matrix_widths = upper_a - lower_a
    rhs_widths = upper_b - lower_b
    matrix_index = np.unravel_index(
        int(np.argmax(matrix_weights)), matrix_weights.shape
    )
    rhs_index = int(np.argmax(rhs_weights))
    selected = (
        (MATRIX_ENDPOINT_SPLIT, int(matrix_index[0]), int(matrix_index[1]))
        if matrix_weights[matrix_index] >= rhs_weights[rhs_index]
        else (RIGHT_HAND_SIDE_ENDPOINT_SPLIT, rhs_index)
    )
    widest_matrix_index = np.unravel_index(
        int(np.argmax(matrix_widths)), matrix_widths.shape
    )
    widest = (
        (MATRIX_ENDPOINT_SPLIT, int(widest_matrix_index[0]), int(widest_matrix_index[1]))
        if matrix_widths[widest_matrix_index] >= rhs_widths.max()
        else (RIGHT_HAND_SIDE_ENDPOINT_SPLIT, int(np.argmax(rhs_widths)))
    )
    return DerivativeWeightedSplitCertificate(
        component=component,
        matrix_weights=matrix_weights,
        rhs_weights=rhs_weights,
        selected_element=selected,
        widest_element=widest,
        selection_differs=bool(selected != widest),
        is_certified=bool(
            np.isfinite(matrix_weights).all()
            and np.isfinite(rhs_weights).all()
            and max(matrix_weights.max(), rhs_weights.max()) > 0.0
        ),
    )


def rohn_control_certificate(
    matrix: object,
    right_hand_side: object,
    sigma: Sequence[int],
    tau: Sequence[int],
    tolerance: float = 1e-12,
) -> RohnControlCertificate:
    """Verify the §9.7в control record ``W = s tᵀ`` for one sign pair."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[0]
    sigma_array = np.asarray(sigma, dtype=np.int64).reshape(-1)
    tau_array = np.asarray(tau, dtype=np.int64).reshape(-1)
    if sigma_array.shape != (dimension,) or tau_array.shape != (dimension,):
        raise ValueError('Rohn sign vectors must match the matrix order')
    if not np.all(np.isin(sigma_array, (-1, 1))) or not np.all(np.isin(tau_array, (-1, 1))):
        raise ValueError('Rohn sign vectors must contain only plus and minus one')
    chosen_a = np.where(
        np.outer(sigma_array, tau_array) > 0, upper_a, lower_a
    )
    chosen_b = np.where(sigma_array > 0, upper_b, lower_b)
    control_matrix = np.zeros((dimension, dimension), dtype=np.int64)
    control_row = np.zeros(dimension, dtype=np.int64)
    for row in range(dimension):
        for column in range(dimension):
            if abs(upper_a[row, column] - lower_a[row, column]) <= tolerance:
                control_matrix[row, column] = int(sigma_array[row] * tau_array[column])
            elif abs(chosen_a[row, column] - lower_a[row, column]) <= tolerance:
                control_matrix[row, column] = -1
            elif abs(chosen_a[row, column] - upper_a[row, column]) <= tolerance:
                control_matrix[row, column] = 1
        if abs(upper_b[row] - lower_b[row]) <= tolerance:
            control_row[row] = int(sigma_array[row])
        elif abs(chosen_b[row] - lower_b[row]) <= tolerance:
            control_row[row] = -1
        elif abs(chosen_b[row] - upper_b[row]) <= tolerance:
            control_row[row] = 1
    control_column = np.zeros(dimension, dtype=np.int64)
    is_consistent = True
    for column in range(dimension):
        candidates = set()
        for row in range(dimension):
            if control_row[row] != 0 and control_matrix[row, column] != 0:
                candidates.add(int(control_matrix[row, column] * control_row[row]))
        if len(candidates) > 1:
            is_consistent = False
        if candidates:
            control_column[column] = next(iter(candidates))
    expected_matrix = np.outer(sigma_array, tau_array)
    violations = 0
    for row in range(dimension):
        for column in range(dimension):
            if control_matrix[row, column] != 0 and (
                control_matrix[row, column] != expected_matrix[row, column]
            ):
                violations += 1
        if control_row[row] != 0 and control_row[row] != sigma_array[row]:
            violations += 1
        if control_column[column] != 0 and control_column[column] != tau_array[column]:
            violations += 1
    return RohnControlCertificate(
        sigma=tuple(int(value) for value in sigma_array),
        tau=tuple(int(value) for value in tau_array),
        control_matrix=control_matrix,
        control_row=control_row,
        control_column=control_column,
        endpoint_violations=violations,
        is_consistent=is_consistent,
        is_certified=bool(is_consistent and violations == 0),
    )


def discard_record_certificate(
    records: Sequence[Tuple[object, float]],
    reference_lower_bound: float,
    tolerance: float = 1e-9,
) -> DiscardRecordCertificate:
    """Certify that discarded records lie above a verified lower bound."""
    if not np.isfinite(reference_lower_bound):
        raise ValueError('reference lower bound must be finite')
    retained = []
    discarded = []
    for record, lower_bound in records:
        if float(lower_bound) > reference_lower_bound + tolerance:
            discarded.append((record, float(lower_bound)))
        else:
            retained.append((record, float(lower_bound)))
    violations = sum(
        1 for _, lower_bound in discarded
        if lower_bound <= reference_lower_bound + tolerance
    )
    reference_attained = bool(
        retained and min(value for _, value in retained)
        <= reference_lower_bound + tolerance
    )
    return DiscardRecordCertificate(
        record_count=len(records),
        retained_count=len(retained),
        discarded_count=len(discarded),
        discarded_violations=violations,
        reference_attained=reference_attained,
        is_certified=bool(violations == 0 and reference_attained),
    )


def symmetric_link_split_certificate(
    matrix: object,
    right_hand_side: object,
    pair: Tuple[int, int],
    sample_count: int = 8,
    seed: int = 5887,
    tolerance: float = 1e-9,
) -> LinkedSymmetricSplitCertificate:
    """Split one symmetric parameter pair and check §9.9 witness coverage."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[0]
    if len(pair) != 2:
        raise ValueError('symmetric pair must have two indices')
    first, second = int(pair[0]), int(pair[1])
    if not 0 <= first < second < dimension:
        raise ValueError('symmetric pair indices are out of range')
    if (
        abs(lower_a[first, second] - lower_a[second, first]) > tolerance
        or abs(upper_a[first, second] - upper_a[second, first]) > tolerance
    ):
        raise ValueError('matrix interval is not symmetric at the requested pair')
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    low = float(lower_a[first, second])
    high = float(upper_a[first, second])
    midpoint = (low + high) / 2.0
    children_endpoints = ((low, midpoint), (midpoint, high))
    children = []
    for child_low, child_high in children_endpoints:
        child_lower = lower_a.copy()
        child_upper = upper_a.copy()
        child_lower[first, second] = child_low
        child_upper[first, second] = child_high
        child_lower[second, first] = child_low
        child_upper[second, first] = child_high
        children.append(_interval_matrix(child_lower, child_upper))
    children_symmetric = True
    for child in children:
        child_lower, child_upper = system_endpoints(child, right_hand_side)[:2]
        for row in range(dimension):
            for column in range(dimension):
                if (
                    abs(child_lower[row, column] - child_lower[column, row]) > tolerance
                    or abs(child_upper[row, column] - child_upper[column, row]) > tolerance
                ):
                    children_symmetric = False
    children_cover_parent = bool(
        abs(children_endpoints[0][1] - children_endpoints[1][0]) <= tolerance
        and abs(children_endpoints[0][0] - low) <= tolerance
        and abs(children_endpoints[1][1] - high) <= tolerance
    )
    endpoint_result = symmetric_endpoint_rhs_certificate(
        matrix, right_hand_side, sample_count=sample_count, seed=seed,
        tolerance=tolerance,
    )
    point_matrices, sampled_rhs, _ = sample_linked_system(
        matrix, right_hand_side, SYMMETRIC_LINK, sample_count, seed + 1,
        tolerance,
    )
    child_bounds = []
    for child in children:
        try:
            child_bounds.append(_bounds(Gauss(child, right_hand_side)))
        except (ValueError, ArithmeticError, np.linalg.LinAlgError):
            child_bounds.append(None)
    checked = 0
    covered = 0
    for point_matrix in point_matrices:
        for rhs_values in product(*zip(lower_b, upper_b)):
            point_rhs = np.asarray(rhs_values, dtype=np.float64).reshape(-1)
            try:
                solution = np.linalg.solve(point_matrix, point_rhs)
            except np.linalg.LinAlgError:
                continue
            if not is_united_solution(
                matrix, right_hand_side, solution, tolerance
            ):
                continue
            checked += 1
            if any(
                bounds is not None and _is_point_in_box(solution, bounds, tolerance)
                for bounds in child_bounds
            ):
                covered += 1
    return LinkedSymmetricSplitCertificate(
        pair=(first, second),
        parent_endpoints=(low, high),
        child_endpoints=children_endpoints,
        children_symmetric=children_symmetric,
        children_cover_parent=children_cover_parent,
        endpoint_rhs_certified=bool(endpoint_result.is_certified),
        witnesses_checked=checked,
        witnesses_covered=covered,
        is_certified=bool(
            children_symmetric and children_cover_parent
            and endpoint_result.is_certified and checked > 0
            and covered == checked
        ),
    )
