"""Interval estimation problems (Shary §4.3--4.4).

An interval estimation problem is the quadruple ``(S, E, M, rho)`` of
Definition 4.3.1: a family of solution sets, a class of estimating sets, a
relation that an admissible estimate must satisfy, and a nonnegative error
functional. This module makes each component explicit and returns certificates
instead of bare booleans. The supported relations reproduce the ways of
estimating by boxes described in §4.3б:

* external estimation: ``candidate`` covers the solution set;
* internal estimation: ``candidate`` is contained in the solution set;
* weak external estimation: every coordinate interval of ``candidate`` is
  contained in the corresponding projection of the solution set;
* mixed estimation: the inclusion direction is chosen coordinate-wise.

§4.4 adds the order induced by ``M`` (an estimate is not worse when its
preimage under ``M`` is narrower), the optimality of the interval hull, and
the complexity classification of the classical interval estimation tasks.
"""

from dataclasses import dataclass
from typing import Dict, Optional, Sequence, Tuple

import numpy as np

from .kernel.preprocessing import asinterval
from .kernel.real_intervals import ARITHMETICS, ArrayInterval


__all__ = [
    'EXTERNAL_ESTIMATION',
    'INTERNAL_ESTIMATION',
    'WEAK_EXTERNAL_ESTIMATION',
    'MIXED_ESTIMATION',
    'ESTIMATION_MODES',
    'HAUSDORFF_METRIC',
    'ENDPOINT_ERROR_METRIC',
    'EXCESS_WIDTH_METRIC',
    'ESTIMATION_METRICS',
    'INTERVAL_HULL_REPRESENTATION',
    'POINT_SAMPLE_REPRESENTATION',
    'STEPWISE_PARADIGM',
    'A_POSTERIORI_PARADIGM',
    'FORMAL_ALGEBRAIC_PARADIGM',
    'INTERVAL_PARADIGMS',
    'COMPLEXITY_NP_HARD',
    'OPTIMAL_EXTERNAL_ESTIMATION_TASK',
    'POLYNOMIAL_RANGE_TASK',
    'NONCONVEX_MINIMUM_TASK',
    'UNITED_RECOGNITION_TASK',
    'UNITED_ESTIMATION_TASK',
    'AE_RECOGNITION_TASK',
    'AE_ESTIMATION_TASK',
    'FORMAL_SOLUTION_TASK',
    'NONLINEAR_RECOGNITION_TASK',
    'EstimationCertificate',
    'OptimalityCertificate',
    'Paradigm',
    'ComplexityFact',
    'PARADIGMS',
    'COMPLEXITY_FACTS',
    'interval_paradigm',
    'complexity_fact',
    'task_complexity',
    'is_np_hard',
    'estimation_certificate',
    'estimation_holds',
    'estimation_error',
    'is_not_worse',
    'external_optimality_certificate',
    'IntervalEstimationProblem',
]

EXTERNAL_ESTIMATION = 'external'
INTERNAL_ESTIMATION = 'internal'
WEAK_EXTERNAL_ESTIMATION = 'weak_external'
MIXED_ESTIMATION = 'mixed'
ESTIMATION_MODES = (
    EXTERNAL_ESTIMATION,
    INTERNAL_ESTIMATION,
    WEAK_EXTERNAL_ESTIMATION,
    MIXED_ESTIMATION,
)

HAUSDORFF_METRIC = 'hausdorff'
ENDPOINT_ERROR_METRIC = 'endpoint_error'
EXCESS_WIDTH_METRIC = 'excess_width'
ESTIMATION_METRICS = (
    HAUSDORFF_METRIC,
    ENDPOINT_ERROR_METRIC,
    EXCESS_WIDTH_METRIC,
)

INTERVAL_HULL_REPRESENTATION = 'interval_hull'
POINT_SAMPLE_REPRESENTATION = 'point_sample'

STEPWISE_PARADIGM = 'stepwise'
A_POSTERIORI_PARADIGM = 'a_posteriori'
FORMAL_ALGEBRAIC_PARADIGM = 'formal_algebraic'
INTERVAL_PARADIGMS = (
    STEPWISE_PARADIGM,
    A_POSTERIORI_PARADIGM,
    FORMAL_ALGEBRAIC_PARADIGM,
)

COMPLEXITY_NP_HARD = 'NP-hard'
OPTIMAL_EXTERNAL_ESTIMATION_TASK = 'optimal_external_estimation'
POLYNOMIAL_RANGE_TASK = 'polynomial_range_on_box'
NONCONVEX_MINIMUM_TASK = 'nonconvex_global_minimum_on_box'
UNITED_RECOGNITION_TASK = 'united_recognition'
UNITED_ESTIMATION_TASK = 'united_external_estimation'
AE_RECOGNITION_TASK = 'ae_recognition'
AE_ESTIMATION_TASK = 'ae_estimation'
FORMAL_SOLUTION_TASK = 'formal_solution_linear_system'
NONLINEAR_RECOGNITION_TASK = 'nonlinear_solution_recognition_in_box'


@dataclass(frozen=True)
class EstimationCertificate:
    """Result of checking the relation ``M`` between a solution set and an estimate."""

    mode: str
    solution_representation: str
    condition: str
    is_satisfied: bool
    error: float
    dimension: int

    def __post_init__(self):
        if self.mode not in ESTIMATION_MODES:
            raise ValueError(f'unknown estimation mode: {self.mode}')
        if self.solution_representation not in (
            INTERVAL_HULL_REPRESENTATION, POINT_SAMPLE_REPRESENTATION
        ):
            raise ValueError(
                f'unknown solution representation: {self.solution_representation}'
            )
        if self.dimension < 1:
            raise ValueError('estimation dimension must be positive')
        if not np.isfinite(self.error) or self.error < 0.0:
            raise ValueError('estimation error must be a finite nonnegative number')


@dataclass(frozen=True)
class OptimalityCertificate:
    """Whether a box coincides with the interval hull (Definition 4.4.1)."""

    is_optimal: bool
    error: float
    tolerance: float

    def __post_init__(self):
        if self.tolerance < 0.0:
            raise ValueError('tolerance must be nonnegative')


@dataclass(frozen=True)
class Paradigm:
    """One of the three computational paradigms of §4.3в."""

    name: str
    guarantee: str
    requires_directed_rounding: bool
    uses_formal_solution: bool

    def __post_init__(self):
        if self.name not in INTERVAL_PARADIGMS:
            raise ValueError(f'unknown interval paradigm: {self.name}')


@dataclass(frozen=True)
class ComplexityFact:
    """Complexity statement from §4.4 with its source in the book."""

    task: str
    complexity_class: str
    source: str

    def __post_init__(self):
        if self.complexity_class != COMPLEXITY_NP_HARD:
            raise ValueError(f'unknown complexity class: {self.complexity_class}')


PARADIGMS: Dict[str, Paradigm] = {
    STEPWISE_PARADIGM: Paradigm(
        STEPWISE_PARADIGM,
        'guarantee is preserved at every computation step',
        True,
        False,
    ),
    A_POSTERIORI_PARADIGM: Paradigm(
        A_POSTERIORI_PARADIGM,
        'guaranteed enclosure is obtained by a final a posteriori procedure',
        False,
        False,
    ),
    FORMAL_ALGEBRAIC_PARADIGM: Paradigm(
        FORMAL_ALGEBRAIC_PARADIGM,
        'estimation is replaced by a formal solution in Kaucher arithmetic',
        False,
        True,
    ),
}

COMPLEXITY_FACTS: Dict[str, ComplexityFact] = {
    OPTIMAL_EXTERNAL_ESTIMATION_TASK: ComplexityFact(
        OPTIMAL_EXTERNAL_ESTIMATION_TASK,
        COMPLEXITY_NP_HARD,
        '§4.4, bound-conserving algorithms',
    ),
    POLYNOMIAL_RANGE_TASK: ComplexityFact(
        POLYNOMIAL_RANGE_TASK, COMPLEXITY_NP_HARD, '§4.4, Gaganov [10, 22, 56]'
    ),
    NONCONVEX_MINIMUM_TASK: ComplexityFact(
        NONCONVEX_MINIMUM_TASK, COMPLEXITY_NP_HARD, '§4.4, [51]'
    ),
    UNITED_RECOGNITION_TASK: ComplexityFact(
        UNITED_RECOGNITION_TASK, COMPLEXITY_NP_HARD, '§4.4, [52, 53, 55, 61]'
    ),
    UNITED_ESTIMATION_TASK: ComplexityFact(
        UNITED_ESTIMATION_TASK, COMPLEXITY_NP_HARD, '§4.4, [52, 53, 55, 61]'
    ),
    AE_RECOGNITION_TASK: ComplexityFact(
        AE_RECOGNITION_TASK, COMPLEXITY_NP_HARD, '§4.4, [62]'
    ),
    AE_ESTIMATION_TASK: ComplexityFact(
        AE_ESTIMATION_TASK, COMPLEXITY_NP_HARD, '§4.4, [62]'
    ),
    FORMAL_SOLUTION_TASK: ComplexityFact(
        FORMAL_SOLUTION_TASK, COMPLEXITY_NP_HARD, '§4.4, [59, 60]'
    ),
    NONLINEAR_RECOGNITION_TASK: ComplexityFact(
        NONLINEAR_RECOGNITION_TASK, COMPLEXITY_NP_HARD, '§4.4, [45, 55]'
    ),
}


def interval_paradigm(name: str) -> Paradigm:
    """Return the paradigm record for ``name``."""
    try:
        return PARADIGMS[name]
    except KeyError:
        raise ValueError(f'unknown interval paradigm: {name}') from None


def complexity_fact(task: str) -> ComplexityFact:
    """Return the complexity classification of an interval estimation task."""
    try:
        return COMPLEXITY_FACTS[task]
    except KeyError:
        raise ValueError(f'unknown complexity task: {task}') from None


def task_complexity(task: str) -> str:
    """Return the complexity class of an interval estimation task."""
    return complexity_fact(task).complexity_class


def is_np_hard(task: str) -> bool:
    """Whether Shary's §4.4 classifies ``task`` as NP-hard."""
    return task_complexity(task) == COMPLEXITY_NP_HARD


def _as_interval_vector(values: object) -> object:
    """Normalize a scalar interval or an interval array to a vector."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    if interval_values.ndim != 1:
        raise ValueError('an interval estimate must be one-dimensional')
    return interval_values


def _box_bounds(box: object, tolerance: float) -> Tuple[np.ndarray, np.ndarray]:
    """Validate a proper interval box and return its endpoint arrays."""
    vector = _as_interval_vector(box)
    # Per-component access preserves fractional endpoints even when
    # ArrayInterval's aggregated endpoint arrays inherit an integer dtype.
    lower = np.array([float(vector[index].a) for index in range(len(vector))])
    upper = np.array([float(vector[index].b) for index in range(len(vector))])
    if lower.shape != upper.shape or lower.size == 0:
        raise ValueError('interval estimate must be a nonempty vector')
    if not np.all(np.isfinite(lower)) or not np.all(np.isfinite(upper)):
        raise ValueError('interval estimate must have finite endpoints')
    if np.any(lower > upper + tolerance):
        raise ValueError('interval estimate must contain only proper intervals')
    return lower, upper


def _solution_bounds(
    solution: object, tolerance: float
) -> Tuple[np.ndarray, np.ndarray, str, Optional[np.ndarray]]:
    """Return lower/upper bounds of an interval hull or a finite point sample."""
    if isinstance(solution, (ARITHMETICS, ArrayInterval)):
        lower, upper = _box_bounds(solution, tolerance)
        return lower, upper, INTERVAL_HULL_REPRESENTATION, None
    points = np.asarray(solution, dtype=np.float64)
    if points.ndim == 1:
        points = points.reshape(1, -1)
    if points.ndim != 2 or points.shape[0] == 0:
        raise ValueError('point sample must be a nonempty two-dimensional array')
    if not np.all(np.isfinite(points)):
        raise ValueError('point sample must have finite coordinates')
    return (
        points.min(axis=0),
        points.max(axis=0),
        POINT_SAMPLE_REPRESENTATION,
        points,
    )


def _mixed_indices(
    external_indices: Optional[Sequence[int]], dimension: int
) -> Tuple[int, ...]:
    """Validate the coordinate subset that uses external inclusions."""
    if external_indices is None:
        return ()
    indices = tuple(int(index) for index in external_indices)
    for index in indices:
        if index < 0 or index >= dimension:
            raise ValueError('mixed estimation index outside the box dimension')
    if len(set(indices)) != len(indices):
        raise ValueError('mixed estimation indices must be distinct')
    return indices


def _covers(
    outer_lower: np.ndarray,
    outer_upper: np.ndarray,
    inner_lower: np.ndarray,
    inner_upper: np.ndarray,
    tolerance: float,
) -> bool:
    return bool(
        np.all(outer_lower <= inner_lower + tolerance)
        and np.all(outer_upper >= inner_upper - tolerance)
    )


def _condition_text(
    mode: str, representation: str, mixed: Tuple[int, ...]
) -> str:
    if mode == EXTERNAL_ESTIMATION:
        return 'candidate covers the solution set'
    if mode == INTERNAL_ESTIMATION:
        return 'candidate is contained in the solution set'
    if mode == WEAK_EXTERNAL_ESTIMATION:
        return 'candidate coordinates are contained in the projections'
    if representation == POINT_SAMPLE_REPRESENTATION:
        return 'mixed estimation requires an interval solution representation'
    return f'external coordinates {mixed}, remaining coordinates internal'


def estimation_certificate(
    solution: object,
    candidate: object,
    mode: str = EXTERNAL_ESTIMATION,
    metric: str = HAUSDORFF_METRIC,
    external_indices: Optional[Sequence[int]] = None,
    tolerance: float = 1e-12,
) -> EstimationCertificate:
    """Check ``candidate M solution`` and measure the error in metric ``rho``."""
    if mode not in ESTIMATION_MODES:
        raise ValueError(f'unknown estimation mode: {mode}')
    if tolerance < 0.0:
        raise ValueError('tolerance must be nonnegative')
    lower, upper, representation, points = _solution_bounds(solution, tolerance)
    candidate_lower, candidate_upper = _box_bounds(candidate, tolerance)
    if lower.shape != candidate_lower.shape:
        raise ValueError('estimate dimension must match the solution set')

    mixed = _mixed_indices(external_indices, lower.size)
    if mode in (INTERNAL_ESTIMATION, MIXED_ESTIMATION) and representation == POINT_SAMPLE_REPRESENTATION:
        raise ValueError(
            f'{mode} estimation cannot be certified from a finite point sample'
        )

    if mode == EXTERNAL_ESTIMATION:
        satisfied = _covers(
            candidate_lower, candidate_upper, lower, upper, tolerance
        )
    elif mode == INTERNAL_ESTIMATION:
        satisfied = _covers(lower, upper, candidate_lower, candidate_upper, tolerance)
    elif mode == WEAK_EXTERNAL_ESTIMATION:
        satisfied = _covers(lower, upper, candidate_lower, candidate_upper, tolerance)
    else:
        satisfied = True
        for coordinate in range(lower.size):
            if coordinate in mixed:
                coordinate_ok = _covers(
                    candidate_lower[coordinate : coordinate + 1],
                    candidate_upper[coordinate : coordinate + 1],
                    lower[coordinate : coordinate + 1],
                    upper[coordinate : coordinate + 1],
                    tolerance,
                )
            else:
                coordinate_ok = _covers(
                    lower[coordinate : coordinate + 1],
                    upper[coordinate : coordinate + 1],
                    candidate_lower[coordinate : coordinate + 1],
                    candidate_upper[coordinate : coordinate + 1],
                    tolerance,
                )
            satisfied = satisfied and coordinate_ok

    if points is not None and mode == EXTERNAL_ESTIMATION:
        satisfied = bool(
            np.all(candidate_lower <= points.min(axis=0) + tolerance)
            and np.all(candidate_upper >= points.max(axis=0) - tolerance)
        )

    error = estimation_error(solution, candidate, metric, mode)
    return EstimationCertificate(
        mode=mode,
        solution_representation=representation,
        condition=_condition_text(mode, representation, mixed),
        is_satisfied=bool(satisfied),
        error=error,
        dimension=int(lower.size),
    )


def estimation_holds(
    solution: object,
    candidate: object,
    mode: str = EXTERNAL_ESTIMATION,
    external_indices: Optional[Sequence[int]] = None,
    tolerance: float = 1e-12,
) -> bool:
    """Whether ``candidate`` satisfies the requested estimation relation."""
    return estimation_certificate(
        solution, candidate, mode, HAUSDORFF_METRIC, external_indices, tolerance
    ).is_satisfied


def estimation_error(
    solution: object,
    candidate: object,
    metric: str = HAUSDORFF_METRIC,
    mode: str = EXTERNAL_ESTIMATION,
) -> float:
    """Evaluate the metric ``rho(estimate, solution)`` of Definition 4.3.1."""
    if metric not in ESTIMATION_METRICS:
        raise ValueError(f'unknown estimation metric: {metric}')
    if mode not in ESTIMATION_MODES:
        raise ValueError(f'unknown estimation mode: {mode}')
    lower, upper, _, _ = _solution_bounds(solution, 0.0)
    candidate_lower, candidate_upper = _box_bounds(candidate, 0.0)
    if lower.shape != candidate_lower.shape:
        raise ValueError('estimate dimension must match the solution set')
    endpoint_errors = np.abs(candidate_lower - lower) + np.abs(candidate_upper - upper)
    if metric == HAUSDORFF_METRIC:
        return float(np.max(np.maximum(np.abs(candidate_lower - lower), np.abs(candidate_upper - upper))))
    if metric == ENDPOINT_ERROR_METRIC:
        return float(np.sum(endpoint_errors))
    candidate_width = candidate_upper - candidate_lower
    solution_width = upper - lower
    if mode in (INTERNAL_ESTIMATION, WEAK_EXTERNAL_ESTIMATION):
        return float(np.sum(np.maximum(solution_width - candidate_width, 0.0)))
    return float(np.sum(np.maximum(candidate_width - solution_width, 0.0)))


def is_not_worse(
    mode: str,
    first: object,
    second: object,
    tolerance: float = 1e-12,
) -> bool:
    """Order (4.24): ``first`` is not worse than ``second`` in the sense of ``M``."""
    if mode not in ESTIMATION_MODES:
        raise ValueError(f'unknown estimation mode: {mode}')
    first_lower, first_upper = _box_bounds(first, tolerance)
    second_lower, second_upper = _box_bounds(second, tolerance)
    if first_lower.shape != second_lower.shape:
        raise ValueError('estimates must have the same dimension')
    if mode in (EXTERNAL_ESTIMATION, WEAK_EXTERNAL_ESTIMATION, MIXED_ESTIMATION):
        return _covers(second_lower, second_upper, first_lower, first_upper, tolerance)
    return _covers(first_lower, first_upper, second_lower, second_upper, tolerance)


def external_optimality_certificate(
    candidate: object,
    solution: object,
    tolerance: float = 1e-12,
) -> OptimalityCertificate:
    """Certify Definition 4.4.1: the estimate equals the interval hull."""
    error = estimation_error(solution, candidate, HAUSDORFF_METRIC)
    return OptimalityCertificate(
        is_optimal=bool(error <= tolerance),
        error=error,
        tolerance=tolerance,
    )


@dataclass(frozen=True)
class IntervalEstimationProblem:
    """Mass estimation problem ``P = (S, E, M, rho)`` of Definition 4.3.1."""

    name: str
    solution_family: str
    estimating_class: str
    mode: str
    metric: str

    def __post_init__(self):
        for value, field_name in (
            (self.name, 'name'),
            (self.solution_family, 'solution_family'),
            (self.estimating_class, 'estimating_class'),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f'{field_name} must be a nonempty string')
        if self.mode not in ESTIMATION_MODES:
            raise ValueError(f'unknown estimation mode: {self.mode}')
        if self.metric not in ESTIMATION_METRICS:
            raise ValueError(f'unknown estimation metric: {self.metric}')

    @property
    def description(self) -> str:
        """Compact notation of the quadruple."""
        return (
            f'{self.name}: S={self.solution_family}, E={self.estimating_class}, '
            f'M={self.mode}, rho={self.metric}'
        )

    def evaluate(
        self,
        solution: object,
        candidate: object,
        external_indices: Optional[Sequence[int]] = None,
        tolerance: float = 1e-12,
    ) -> EstimationCertificate:
        """Check the estimate and measure its error in the problem's metric."""
        return estimation_certificate(
            solution,
            candidate,
            self.mode,
            self.metric,
            external_indices,
            tolerance,
        )
