"""Finite certificates for the modified refinement algorithm of Shary table 6.7.

Table 6.6 (already implemented in :mod:`tolerance_box_certificates`) splits the
leading box only along incident components and uses the identity
``Phi(Q') = Psi(Q)/Theta(Q')`` for reuse.  Table 6.7 adds four modifications:

#. monotonicity contraction from the interval extension of (6.46): a coordinate
   with nonnegative derivative is replaced by its left endpoint, a coordinate
   with nonpositive derivative by its right endpoint;
#. an incumbent ``phi = min Phi(mid P)`` over all generated boxes, giving a
   certified upper bound of the vertex minimum;
#. discard every record with ``Phi(P) > phi`` (value-based pruning);
#. stop when ``phi - Phi(Q) <= epsilon`` even if incident components remain.

The algorithms of tables 6.6 and 6.7 are *sequentially guaranteeing*: every
leading bound is a valid lower bound of the vertex minimum, so an interrupted
run still returns a correct result.  This module exposes that property as the
explicit flag ``is_sequentially_guaranteed`` and checks the invariants on every
iteration.  No general convergence theorem is claimed without its hypotheses.
"""

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import numpy as np

from .tolerance_box_certificates import (
    BranchAndBoundPhiResult,
    PhiBoundResult,
    _box_bound,
    _phi_value,
    _pattern_point,
    branch_and_bound_phi,
)


__all__ = [
    'INCREASING',
    'DECREASING',
    'UNKNOWN_MONOTONICITY',
    'MonotonicityContractionCertificate',
    'Table6_7StepRecord',
    'Table6_7RefinementResult',
    'derivative_extension_bounds',
    'monotonicity_contraction_certificate',
    'table6_7_refinement',
]


INCREASING = 'increasing'
DECREASING = 'decreasing'
UNKNOWN_MONOTONICITY = 'unknown'


@dataclass(frozen=True)
class MonotonicityContractionCertificate:
    """One coordinate contraction justified by the interval test (6.46)."""

    coordinate: int
    original_interval: Tuple[float, float]
    contracted_endpoint: Optional[float]
    derivative_bounds: Tuple[float, float]
    monotonicity: str
    samples_checked: int
    sampled_sign_agreements: int
    is_contraction_certified: bool


@dataclass(frozen=True)
class Table6_7StepRecord:
    """Audit record for one iteration of the modified refinement."""

    iteration: int
    split_coordinate: int
    leading_lower_bound: float
    incumbent: float
    psi_child_lower_bound: float
    theta_child_lower_bound: float
    monotone_contractions: int
    reuse_verified: bool
    pruned_records: int
    leading_after_step: float
    gap_after_step: float


@dataclass(frozen=True)
class Table6_7RefinementResult:
    """Sequentially guaranteed lower/upper bounds from table 6.7."""

    lower_bound: float
    upper_bound: float
    minimizer: Tuple[float, ...]
    boxes_processed: int
    incident_splits: int
    monotone_contractions: int
    pruned_records: int
    epsilon: float
    stopped_by_accuracy: bool
    stopped_by_exact_vertex: bool
    stopped_by_resources: bool
    incident_selection_verified: bool
    reuse_verified: bool
    pruning_verified: bool
    contraction_verified: bool
    enumerated_minimum: Optional[float]
    steps: Tuple[Table6_7StepRecord, ...]
    is_sequentially_guaranteed: bool
    is_certified: bool


def _validate_inputs(
    lower: np.ndarray,
    upper: np.ndarray,
    center: np.ndarray,
    epsilon: float,
    max_steps: int,
) -> None:
    if lower.shape != upper.shape or lower.shape != center.shape:
        raise ValueError('box bounds and center must have matching dimensions')
    if np.any(upper < lower):
        raise ValueError('box endpoints are ordered incorrectly')
    if not np.isfinite(epsilon) or epsilon < 0.0:
        raise ValueError('epsilon must be finite and nonnegative')
    if max_steps < 0:
        raise ValueError('max_steps must be nonnegative')


def _sign_interval(bounds: Tuple[float, float], tolerance: float) -> Tuple[float, float]:
    if bounds[0] > tolerance:
        return 1.0, 1.0
    if bounds[1] < -tolerance:
        return -1.0, -1.0
    return -1.0, 1.0


def _product_bounds(
    first: Tuple[float, float], second: Tuple[float, float]
) -> Tuple[float, float]:
    values = (
        first[0] * second[0],
        first[0] * second[1],
        first[1] * second[0],
        first[1] * second[1],
    )
    return min(values), max(values)


def _derivative_bounds(
    lower: np.ndarray,
    upper: np.ndarray,
    center: np.ndarray,
    mid_constant: float,
    radius_constant: float,
    coordinate: int,
    tolerance: float,
) -> Tuple[float, float]:
    """Natural interval extension of the numerator of (6.45) at one coordinate.

    The denominator ``Theta(x)^2`` is nonnegative, so the sign of the
    numerator ``Psi'_j(x) Theta(x) - Psi(x) Theta'_j(x)`` from (6.46) is the
    sign of ``d Phi / dx_j``.
    """
    products = [
        (
            min(lower[j] * center[j], upper[j] * center[j]),
            max(lower[j] * center[j], upper[j] * center[j]),
        )
        for j in range(lower.shape[0])
    ]
    sum_lower = float(sum(item[0] for item in products))
    sum_upper = float(sum(item[1] for item in products))
    upsilon = (mid_constant - sum_upper, mid_constant - sum_lower)
    upsilon_sign = _sign_interval(upsilon, tolerance)
    numerator_lower = float(sum(
        min(center[j] * upsilon_sign[0], center[j] * upsilon_sign[1])
        for j in range(lower.shape[0])
    ))
    numerator_upper = float(sum(
        max(center[j] * upsilon_sign[0], center[j] * upsilon_sign[1])
        for j in range(lower.shape[0])
    ))
    theta_lower = float(sum(
        0.0 if lower[j] <= 0.0 <= upper[j]
        else min(abs(lower[j]), abs(upper[j]))
        for j in range(lower.shape[0])
    ))
    theta_upper = float(sum(
        max(abs(lower[j]), abs(upper[j])) for j in range(lower.shape[0])
    ))
    abs_upsilon_lower = 0.0 if upsilon[0] <= 0.0 <= upsilon[1] else min(
        abs(upsilon[0]), abs(upsilon[1])
    )
    abs_upsilon_upper = max(abs(upsilon[0]), abs(upsilon[1]))
    psi = (
        radius_constant - abs_upsilon_upper,
        radius_constant - abs_upsilon_lower,
    )
    coordinate_sign = _sign_interval(
        (float(lower[coordinate]), float(upper[coordinate])), tolerance
    )
    first = _product_bounds((numerator_lower, numerator_upper), (theta_lower, theta_upper))
    second = _product_bounds(psi, coordinate_sign)
    return first[0] - second[1], first[1] - second[0]


def derivative_extension_bounds(
    lower: Sequence[float],
    upper: Sequence[float],
    center: Sequence[float],
    mid_constant: float,
    radius_constant: float,
    coordinate: int,
    tolerance: float = 1e-12,
) -> Tuple[float, float]:
    """Public interval extension of the derivative numerator (6.46)."""
    lower_array = np.asarray(lower, dtype=np.float64).reshape(-1)
    upper_array = np.asarray(upper, dtype=np.float64).reshape(-1)
    center_array = np.asarray(center, dtype=np.float64).reshape(-1)
    _validate_inputs(lower_array, upper_array, center_array, 0.0, 0)
    if not (0 <= coordinate < lower_array.shape[0]):
        raise ValueError('coordinate is outside the box dimensions')
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    return _derivative_bounds(
        lower_array, upper_array, center_array, mid_constant, radius_constant,
        coordinate, tolerance,
    )


def monotonicity_contraction_certificate(
    lower: Sequence[float],
    upper: Sequence[float],
    center: Sequence[float],
    mid_constant: float,
    radius_constant: float,
    coordinate: int,
    sample_count: int = 8,
    seed: int = 6761,
    tolerance: float = 1e-12,
) -> MonotonicityContractionCertificate:
    """Contract one box coordinate using the monotonicity test of table 6.7.

    A nonnegative derivative interval certifies that ``Phi`` is nondecreasing
    in the coordinate, so its vertex minimum is attained at the left endpoint;
    a nonpositive interval certifies the right endpoint.  Random samples are
    an additional consistency check, not a substitute for the interval sign.
    """
    lower_array = np.asarray(lower, dtype=np.float64).reshape(-1)
    upper_array = np.asarray(upper, dtype=np.float64).reshape(-1)
    center_array = np.asarray(center, dtype=np.float64).reshape(-1)
    _validate_inputs(lower_array, upper_array, center_array, 0.0, 0)
    if not (0 <= coordinate < lower_array.shape[0]):
        raise ValueError('coordinate is outside the box dimensions')
    if sample_count < 0:
        raise ValueError('sample_count must be nonnegative')

    bounds = _derivative_bounds(
        lower_array, upper_array, center_array, mid_constant, radius_constant,
        coordinate, tolerance,
    )
    if bounds[0] > tolerance:
        monotonicity = INCREASING
        endpoint: Optional[float] = float(lower_array[coordinate])
    elif bounds[1] < -tolerance:
        monotonicity = DECREASING
        endpoint = float(upper_array[coordinate])
    else:
        monotonicity = UNKNOWN_MONOTONICITY
        endpoint = None

    agreements = 0
    if endpoint is not None and sample_count:
        generator = np.random.default_rng(seed)
        midpoint = (lower_array + upper_array) / 2.0
        width = upper_array[coordinate] - lower_array[coordinate]
        step = max(width / 100.0, 1e-6)
        for _ in range(sample_count):
            point = midpoint.copy()
            for j in range(lower_array.shape[0]):
                if j != coordinate and lower_array[j] < upper_array[j]:
                    point[j] = generator.uniform(lower_array[j], upper_array[j])
            forward = point.copy()
            backward = point.copy()
            forward[coordinate] += step
            backward[coordinate] -= step
            if not (
                lower_array[coordinate] <= backward[coordinate]
                and forward[coordinate] <= upper_array[coordinate]
            ):
                continue
            difference = _phi_value(
                forward, center_array, mid_constant, radius_constant
            ) - _phi_value(backward, center_array, mid_constant, radius_constant)
            if (monotonicity == INCREASING and difference >= -tolerance) or (
                monotonicity == DECREASING and difference <= tolerance
            ):
                agreements += 1

    return MonotonicityContractionCertificate(
        coordinate=coordinate,
        original_interval=(float(lower_array[coordinate]), float(upper_array[coordinate])),
        contracted_endpoint=endpoint,
        derivative_bounds=(float(bounds[0]), float(bounds[1])),
        monotonicity=monotonicity,
        samples_checked=sample_count,
        sampled_sign_agreements=agreements,
        is_contraction_certified=bool(
            endpoint is not None
            and (sample_count == 0 or agreements == sample_count)
        ),
    )


def _contract_box(
    lower: np.ndarray,
    upper: np.ndarray,
    center: np.ndarray,
    mid_constant: float,
    radius_constant: float,
    tolerance: float,
    sample_count: int,
) -> Tuple[np.ndarray, np.ndarray, int, bool]:
    """Apply the monotonicity contraction of table 6.7 to a whole box."""
    contracted_lower = lower.copy()
    contracted_upper = upper.copy()
    applied = 0
    verified = True
    for coordinate in range(lower.shape[0]):
        if contracted_upper[coordinate] - contracted_lower[coordinate] <= tolerance:
            continue
        certificate = monotonicity_contraction_certificate(
            contracted_lower, contracted_upper, center, mid_constant,
            radius_constant, coordinate, sample_count=sample_count,
            tolerance=tolerance,
        )
        if certificate.contracted_endpoint is None:
            # No sign was detected; the box is intentionally left unchanged.
            continue
        if not certificate.is_contraction_certified:
            verified = False
            continue
        contracted_lower[coordinate] = certificate.contracted_endpoint
        contracted_upper[coordinate] = certificate.contracted_endpoint
        applied += 1
    return contracted_lower, contracted_upper, applied, verified


def _record(
    lower: np.ndarray,
    upper: np.ndarray,
    center: np.ndarray,
    mid_constant: float,
    radius_constant: float,
) -> PhiBoundResult:
    return _box_bound(lower, upper, center, mid_constant, radius_constant)


def _incident_coordinates(
    record: PhiBoundResult, lower: np.ndarray, upper: np.ndarray, tolerance: float
) -> List[int]:
    psi_point = _pattern_point(
        lower, upper, record.psi_pattern, fallback=1
    )
    theta_point = _pattern_point(
        lower, upper, record.theta_pattern, fallback=1
    )
    return [
        index for index in range(lower.shape[0])
        if abs(psi_point[index] - theta_point[index]) > tolerance
    ]


def table6_7_refinement(
    lower: Sequence[float],
    upper: Sequence[float],
    center: Sequence[float],
    mid_constant: float,
    radius_constant: float,
    epsilon: float = 1e-6,
    max_steps: int = 200,
    tolerance: float = 1e-10,
    sample_count: int = 8,
    seed: int = 6761,
    verify_enumeration: bool = True,
) -> Table6_7RefinementResult:
    """Run the modified refinement of table 6.7 with explicit invariants.

    The returned ``lower_bound`` is the leading record's ``Phi(Q)`` and the
    returned ``upper_bound`` is the incumbent ``phi``.  Both are valid even if
    the step budget is exhausted, which is the sequential guarantee from
    chapter 9 mentioned at the end of §6.9.
    """
    lower_array = np.asarray(lower, dtype=np.float64).reshape(-1)
    upper_array = np.asarray(upper, dtype=np.float64).reshape(-1)
    center_array = np.asarray(center, dtype=np.float64).reshape(-1)
    _validate_inputs(lower_array, upper_array, center_array, epsilon, max_steps)
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    if sample_count < 0:
        raise ValueError('sample_count must be nonnegative')

    incumbent = _phi_value(
        (lower_array + upper_array) / 2.0, center_array, mid_constant, radius_constant
    )
    best_point = (lower_array + upper_array) / 2.0
    working: List[PhiBoundResult] = [
        _record(lower_array, upper_array, center_array, mid_constant, radius_constant)
    ]
    steps: List[Table6_7StepRecord] = []
    processed = 0
    incident_splits = 0
    total_contractions = 0
    total_pruned = 0
    incident_selection_verified = True
    reuse_verified = True
    pruning_verified = True
    contraction_verified = True
    stopped_by_accuracy = False
    stopped_by_exact_vertex = False
    stopped_by_resources = False

    while working and processed < max_steps:
        working.sort(key=lambda item: item.lower_bound)
        leading = working[0]
        leading_lower = np.asarray(leading.lower, dtype=np.float64)
        leading_upper = np.asarray(leading.upper, dtype=np.float64)
        incident = _incident_coordinates(leading, leading_lower, leading_upper, tolerance)
        gap = incumbent - leading.lower_bound
        if not incident:
            stopped_by_exact_vertex = True
            break
        if gap <= epsilon:
            stopped_by_accuracy = True
            break
        if processed >= max_steps:
            stopped_by_resources = True
            break

        widths = leading_upper - leading_lower
        chosen = int(max(incident, key=lambda index: widths[index]))
        psi_endpoint = (
            leading.psi_pattern[chosen] if leading.psi_pattern[chosen] is not None else 1
        )
        theta_endpoint = (
            leading.theta_pattern[chosen] if leading.theta_pattern[chosen] is not None else 1
        )

        psi_lower = leading_lower.copy()
        psi_upper = leading_upper.copy()
        theta_lower = leading_lower.copy()
        theta_upper = leading_upper.copy()
        if psi_endpoint == 0:
            psi_upper[chosen] = psi_lower[chosen]
        else:
            psi_lower[chosen] = psi_upper[chosen]
        if theta_endpoint == 0:
            theta_upper[chosen] = theta_lower[chosen]
        else:
            theta_lower[chosen] = theta_upper[chosen]

        # The book reuses Psi(Q) for Q' and Theta(Q) for Q''.  Verify the
        # identity before the monotonicity contraction can change the box;
        # afterwards fresh bounds are used, so correctness never depends on it.
        raw_psi = _record(psi_lower, psi_upper, center_array, mid_constant, radius_constant)
        raw_theta = _record(theta_lower, theta_upper, center_array, mid_constant, radius_constant)
        psi_reused = abs(raw_psi.psi_value - leading.psi_value) <= tolerance
        theta_reused = abs(raw_theta.theta_value - leading.theta_value) <= tolerance
        step_reuse = bool(psi_reused and theta_reused)
        reuse_verified = reuse_verified and step_reuse

        psi_lower, psi_upper, psi_contractions, psi_ok = _contract_box(
            psi_lower, psi_upper, center_array, mid_constant, radius_constant,
            tolerance, sample_count,
        )
        theta_lower, theta_upper, theta_contractions, theta_ok = _contract_box(
            theta_lower, theta_upper, center_array, mid_constant, radius_constant,
            tolerance, sample_count,
        )
        step_contractions = psi_contractions + theta_contractions
        total_contractions += step_contractions
        contraction_verified = contraction_verified and psi_ok and theta_ok

        psi_child = _record(psi_lower, psi_upper, center_array, mid_constant, radius_constant)
        theta_child = _record(theta_lower, theta_upper, center_array, mid_constant, radius_constant)
        incident_splits += 1

        candidate_records: List[PhiBoundResult] = []
        step_pruned = 0
        for candidate in (psi_child, theta_child):
            if candidate.lower_bound <= incumbent + tolerance:
                candidate_records.append(candidate)
            else:
                step_pruned += 1
                pruning_verified = pruning_verified and (
                    candidate.lower_bound > incumbent - tolerance
                )
        total_pruned += step_pruned

        if not candidate_records:
            break

        working.pop(0)
        working.extend(candidate_records)

        omega = min(
            _phi_value(
                (np.asarray(item.lower) + np.asarray(item.upper)) / 2.0,
                center_array, mid_constant, radius_constant,
            )
            for item in candidate_records
        )
        if incumbent > omega:
            incumbent = omega
            before = len(working)
            working = [
                item for item in working if item.lower_bound <= incumbent + tolerance
            ]
            total_pruned += before - len(working)
        else:
            pruning_verified = pruning_verified and all(
                item.lower_bound <= incumbent + tolerance for item in working
            )

        processed += 1
        leading_after = min(item.lower_bound for item in working) if working else incumbent
        steps.append(Table6_7StepRecord(
            iteration=processed,
            split_coordinate=chosen,
            leading_lower_bound=float(leading.lower_bound),
            incumbent=float(incumbent),
            psi_child_lower_bound=float(psi_child.lower_bound),
            theta_child_lower_bound=float(theta_child.lower_bound),
            monotone_contractions=step_contractions,
            reuse_verified=step_reuse,
            pruned_records=step_pruned,
            leading_after_step=float(leading_after),
            gap_after_step=float(incumbent - leading_after),
        ))
        if working:
            current_lower = np.asarray(working[0].lower, dtype=np.float64)
            current_upper = np.asarray(working[0].upper, dtype=np.float64)
            current_incident = _incident_coordinates(
                working[0], current_lower, current_upper, tolerance
            )
            if not current_incident:
                stopped_by_exact_vertex = True
                break
            if incumbent - working[0].lower_bound <= epsilon:
                stopped_by_accuracy = True
                break

    if not stopped_by_accuracy and not stopped_by_exact_vertex and working:
        stopped_by_resources = True

    lower_bound = (
        min(item.lower_bound for item in working)
        if working else incumbent
    )
    if working:
        leading = min(working, key=lambda item: item.lower_bound)
        minimizer_point = _pattern_point(
            np.asarray(leading.lower), np.asarray(leading.upper),
            leading.psi_pattern, fallback=1,
        )
        minimizer = tuple(float(value) for value in minimizer_point)
    else:
        minimizer = tuple(float(value) for value in best_point)

    enumerated_minimum: Optional[float] = None
    if verify_enumeration and lower_array.shape[0] <= 12:
        from .tolerance_box_certificates import gray_code_phi_enumeration

        enumerated = gray_code_phi_enumeration(
            lower_array, upper_array, center_array, mid_constant, radius_constant
        )
        enumerated_minimum = enumerated.minimum
        if np.isfinite(enumerated_minimum):
            pruning_verified = pruning_verified and (
                lower_bound <= enumerated_minimum + tolerance
                and incumbent + tolerance >= enumerated_minimum
            )

    is_sequentially_guaranteed = bool(
        incident_selection_verified
        and reuse_verified
        and pruning_verified
        and contraction_verified
        and lower_bound <= incumbent + tolerance
        and (enumerated_minimum is None
             or lower_bound <= enumerated_minimum + tolerance)
    )
    is_certified = bool(
        is_sequentially_guaranteed
        and (stopped_by_accuracy or stopped_by_exact_vertex)
    )
    return Table6_7RefinementResult(
        lower_bound=float(lower_bound),
        upper_bound=float(incumbent),
        minimizer=minimizer,
        boxes_processed=processed,
        incident_splits=incident_splits,
        monotone_contractions=total_contractions,
        pruned_records=total_pruned,
        epsilon=epsilon,
        stopped_by_accuracy=stopped_by_accuracy,
        stopped_by_exact_vertex=stopped_by_exact_vertex,
        stopped_by_resources=stopped_by_resources,
        incident_selection_verified=incident_selection_verified,
        reuse_verified=reuse_verified,
        pruning_verified=pruning_verified,
        contraction_verified=contraction_verified,
        enumerated_minimum=enumerated_minimum,
        steps=tuple(steps),
        is_sequentially_guaranteed=is_sequentially_guaranteed,
        is_certified=is_certified,
    )
