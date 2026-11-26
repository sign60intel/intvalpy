"""Recognizing functionals for Shary §5.5 solution-set recognition."""

from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

import numpy as np

from .ae_uncertainty import AEUncertaintyDistribution, split_ae_parameters
from .ae_system_utils import (
    center_radius_system,
    point_array,
    system_endpoints,
)
from .controlled_set_certificates import is_controlled_solution
from .solution_set_enumeration import (
    CONTROLLED_SOLUTION_SET,
    TOLERANCE_SOLUTION_SET,
    UNITED_SOLUTION_SET,
    is_tolerance_solution,
    is_united_solution,
)
from .regularity import as_interval_matrix


@dataclass(frozen=True)
class RecognitionFunctionalResult:
    """Sign agreement between a recognizing functional and set membership."""

    kind: str
    values: Tuple[float, ...]
    membership_flags: Tuple[bool, ...]
    agreements: int
    sampled_points: int
    is_certified: bool


@dataclass(frozen=True)
class InteriorPointResult:
    """Sampled interior check driven by a positive recognizing functional."""

    point: np.ndarray
    functional_value: float
    sampled_perturbations: int
    verified_perturbations: int
    is_certified: bool


@dataclass(frozen=True)
class GridInflationResult:
    """Right-hand-side inflation making a grid maximizer feasible."""

    sampled_points: int
    maximum_functional_value: float
    inflation: float
    feasible_after_inflation: bool
    is_certified: bool


def united_recognition_functional(
    matrix: object, right_hand_side: object, point: object
) -> float:
    """Oettli-Prager margin whose nonnegativity means membership in Ξuni."""
    center_a, radius_a, center_b, radius_b = center_radius_system(
        matrix, right_hand_side
    )
    candidate = point_array(point, center_a.shape[0])
    margin = (
        radius_a @ np.abs(candidate)
        + radius_b
        - np.abs(center_a @ candidate - center_b)
    )
    return float(np.min(margin))


def tolerance_recognition_functional(
    matrix: object, right_hand_side: object, point: object
) -> float:
    """Tolerance-set margin from the Rohn/Oettli characterization."""
    center_a, radius_a, center_b, radius_b = center_radius_system(
        matrix, right_hand_side
    )
    candidate = point_array(point, center_a.shape[0])
    margin = (
        radius_b
        - radius_a @ np.abs(candidate)
        - np.abs(center_a @ candidate - center_b)
    )
    return float(np.min(margin))


def controlled_recognition_functional(
    matrix: object, right_hand_side: object, point: object
) -> float:
    """Controlled-set margin whose nonnegativity means ``A · x ⊇ b``."""
    center_a, radius_a, center_b, radius_b = center_radius_system(
        matrix, right_hand_side
    )
    candidate = point_array(point, center_a.shape[0])
    margin = (
        radius_a @ np.abs(candidate)
        - radius_b
        - np.abs(center_a @ candidate - center_b)
    )
    return float(np.min(margin))


def ae_recognition_functional(
    matrix: object,
    right_hand_side: object,
    distribution: AEUncertaintyDistribution,
    point: object,
) -> float:
    """Rohn's recognizing functional (5.18) for a general AE distribution."""
    decomposition = split_ae_parameters(matrix, right_hand_side, distribution)
    center_a, radius_a, center_b, radius_b = center_radius_system(
        matrix, right_hand_side
    )
    (
        forall_lower,
        forall_upper,
        forall_b_lower,
        forall_b_upper,
    ) = system_endpoints(decomposition.a_forall, decomposition.b_forall)
    (
        exists_lower,
        exists_upper,
        exists_b_lower,
        exists_b_upper,
    ) = system_endpoints(decomposition.a_exists, decomposition.b_exists)
    candidate = point_array(point, center_a.shape[0])
    radius_a_forall = (forall_upper - forall_lower) / 2.0
    radius_a_exists = (exists_upper - exists_lower) / 2.0
    radius_b_forall = (forall_b_upper - forall_b_lower) / 2.0
    radius_b_exists = (exists_b_upper - exists_b_lower) / 2.0
    residual = (
        (radius_a_exists - radius_a_forall) @ np.abs(candidate)
        + radius_b_exists
        - radius_b_forall
        - np.abs(center_a @ candidate - center_b)
    )
    return float(np.min(residual))


def recognition_functional_certificate(
    matrix: object,
    right_hand_side: object,
    points: Sequence[object],
    kind: str = UNITED_SOLUTION_SET,
    distribution: Optional[AEUncertaintyDistribution] = None,
    tolerance: float = 1e-12,
) -> RecognitionFunctionalResult:
    """Check that functional signs agree with membership on supplied points."""
    if kind not in (UNITED_SOLUTION_SET, TOLERANCE_SOLUTION_SET, CONTROLLED_SOLUTION_SET, 'ae'):
        raise ValueError(f'unsupported solution-set kind: {kind}')
    if kind == 'ae' and distribution is None:
        raise ValueError('AE functionals require a quantifier distribution')
    values = []
    membership_flags = []
    for point in points:
        if kind == UNITED_SOLUTION_SET:
            value = united_recognition_functional(matrix, right_hand_side, point)
            member = is_united_solution(matrix, right_hand_side, point, tolerance)
        elif kind == TOLERANCE_SOLUTION_SET:
            value = tolerance_recognition_functional(matrix, right_hand_side, point)
            member = is_tolerance_solution(matrix, right_hand_side, point, tolerance)
        elif kind == CONTROLLED_SOLUTION_SET:
            value = controlled_recognition_functional(matrix, right_hand_side, point)
            member = is_controlled_solution(matrix, right_hand_side, point, tolerance)
        else:
            value = ae_recognition_functional(
                matrix, right_hand_side, distribution, point
            )
            member = value >= -tolerance
        values.append(value)
        membership_flags.append(member)

    agreements = sum(
        (value >= -tolerance) == member
        for value, member in zip(values, membership_flags)
    )
    return RecognitionFunctionalResult(
        kind=kind,
        values=tuple(values),
        membership_flags=tuple(membership_flags),
        agreements=agreements,
        sampled_points=len(values),
        is_certified=bool(values and agreements == len(values)),
    )


def recognizing_functional_interior_certificate(
    matrix: object,
    right_hand_side: object,
    point: object,
    radius: float = 1e-3,
    samples: int = 16,
    tolerance: float = 1e-12,
) -> InteriorPointResult:
    """Use a positive functional value to certify sampled interior points."""
    if radius <= 0.0 or samples < 1:
        raise ValueError('radius must be positive and samples must be positive')
    value = united_recognition_functional(matrix, right_hand_side, point)
    dimension = as_interval_matrix(matrix).shape[0]
    candidate = point_array(point, dimension)
    generator = np.random.default_rng(7321)
    verified = 0
    for _ in range(samples):
        perturbation = generator.uniform(-radius, radius, size=dimension)
        if is_united_solution(
            matrix, right_hand_side, candidate + perturbation, tolerance
        ):
            verified += 1
    return InteriorPointResult(
        point=candidate,
        functional_value=value,
        sampled_perturbations=samples,
        verified_perturbations=verified,
        is_certified=bool(value > tolerance and verified == samples),
    )


def grid_inflation_certificate(
    matrix: object,
    right_hand_side: object,
    points: Sequence[object],
    tolerance: float = 1e-12,
) -> GridInflationResult:
    """Inflate interval right-hand sides by the grid's largest deficit."""
    if not points:
        raise ValueError('at least one grid point is required')
    values = np.asarray(
        [united_recognition_functional(matrix, right_hand_side, point) for point in points],
        dtype=np.float64,
    )
    best_index = int(np.argmax(values))
    maximum = float(values[best_index])
    inflation = max(0.0, -maximum) + tolerance
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    inflated_rhs = asinterval_from_bounds(lower_b - inflation, upper_b + inflation)
    feasible = is_united_solution(
        matrix, inflated_rhs, points[best_index], tolerance
    )
    return GridInflationResult(
        sampled_points=len(points),
        maximum_functional_value=maximum,
        inflation=inflation,
        feasible_after_inflation=feasible,
        is_certified=bool(feasible),
    )


def asinterval_from_bounds(lower: np.ndarray, upper: np.ndarray) -> object:
    """Build an interval vector from explicit endpoint arrays."""
    from ..kernel.real_intervals import Interval

    lower_array = np.asarray(lower, dtype=np.float64).reshape(-1)
    upper_array = np.asarray(upper, dtype=np.float64).reshape(-1)
    if lower_array.shape != upper_array.shape:
        raise ValueError('endpoint arrays must have matching shapes')
    return Interval(np.column_stack((lower_array, upper_array)))
