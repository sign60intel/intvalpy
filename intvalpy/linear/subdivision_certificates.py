"""Contracts for sequentially guaranteeing PSS/PPS subdivision (Shary §9.8).

The legacy :func:`intvalpy.linear.PSS` and :func:`intvalpy.linear.PPS`
algorithms return only an interval vector.  According to §9.8 both methods
are sequentially guaranteeing: every interruption yields a usable external
estimate of the united solution set.  This module makes that property
inspectable and, for small systems, checks final optimality against an
exhaustive Rohn/Jansson enumeration.

The certificate is deliberately conservative.  Sequential guarantee is
asserted only when

* the returned endpoints are finite and ordered;
* repeated runs with increasing iteration budgets narrow the enclosure;
* the enclosure stays inside the base estimator used to start the solver;
* it contains the hull of all nonsingular vertex solutions.

Final guarantee is added only when exhaustive enumeration is decidable and
the enclosure coincides with the enumerated optimal hull within tolerance.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.proof_carrying import CERTIFICATE_CHECKER_VERSION
from ..kernel.proof_carrying import SUBDIVISION_GUARANTEE_CLAIM
from ..kernel.proof_carrying import Certificate, canonical_digest
from ..kernel.proof_carrying import check_subdivision_proof
from ..kernel.proof_carrying import check_certificate_by_trusted_base
from ..kernel.real_intervals import ARITHMETICS, Interval
from .Gauss import Gauss
from .HBR import HBR
from .hbr_certificates import vertex_solution_hull
from .PPS import PPS
from .PSS import PSS
from .solution_set_enumeration import (
    JanssonGuarantee,
    UNITED_SOLUTION_SET,
    enumerate_solution_cells,
    jansson_guarantee,
    proof_carrying_enumeration,
)


__all__ = [
    'PSS_SUBDIVISION',
    'PPS_SUBDIVISION',
    'SUBDIVISION_METHODS',
    'SubdivisionStep',
    'SubdivisionGuarantee',
    'enclosure_bounds',
    'is_enclosure_subset',
    'certified_subdivision_enclosure',
    'certified_pss',
    'certified_pps',
    'ProofCarryingSubdivisionGuarantee',
    'proof_carrying_subdivision_enclosure',
    'proof_carrying_pss',
    'proof_carrying_pps',
    'SUBDIVISION_GUARANTEE_CLAIM',
    'check_subdivision_proof',
]


PSS_SUBDIVISION = 'PSS: solution subdivision'
PPS_SUBDIVISION = 'PPS: parameter subdivision'
SUBDIVISION_METHODS = (PSS_SUBDIVISION, PPS_SUBDIVISION)


def _validate_method(method: str) -> str:
    """Normalise and validate the subdivision method selector."""
    if method not in SUBDIVISION_METHODS:
        raise ValueError(f'unknown subdivision method: {method}')
    return method


@dataclass(frozen=True)
class SubdivisionStep:
    """One interruption point of a subdivision method."""

    iteration_budget: int
    enclosure: object
    max_width: float
    is_subset_of_previous: bool

    def __post_init__(self):
        if self.iteration_budget < 1:
            raise ValueError('iteration budget must be positive')
        if self.max_width < 0.0:
            raise ValueError('enclosure width cannot be negative')


@dataclass(frozen=True)
class SubdivisionGuarantee:
    """Inspectable §9.8 guarantee for a PSS/PPS interruption."""

    method: str
    component: Optional[int]
    enclosure: object
    iteration_budget: int
    max_width: float
    history: Tuple[SubdivisionStep, ...]
    initial_enclosure: object
    is_finite: bool
    is_monotone: bool
    is_subset_of_initial: bool
    contains_witness_hull: bool
    is_sequentially_guaranteed: bool
    reference_hull: Optional[object]
    contains_reference_hull: bool
    enumeration_guarantee: Optional[JanssonGuarantee]
    is_finally_guaranteed: bool
    optimality_tolerance: float = 1e-6

    def __post_init__(self):
        _validate_method(self.method)
        if not np.isfinite(self.optimality_tolerance) or self.optimality_tolerance < 0.0:
            raise ValueError('optimality tolerance must be finite and nonnegative')
        if self.iteration_budget < 1:
            raise ValueError('iteration budget must be positive')
        if self.component is not None and self.component < 0:
            raise ValueError('component index cannot be negative')
        if self.is_finally_guaranteed and not (
            self.is_sequentially_guaranteed
            and self.contains_reference_hull
            and self.enumeration_guarantee is not None
            and self.enumeration_guarantee.is_finally_guaranteed
        ):
            raise ValueError('final guarantee requires exhaustive verification')


@dataclass(frozen=True)
class ProofCarryingSubdivisionGuarantee(Certificate):
    """Proof-carrying variant of the inspectable §9.8 interruption guarantee."""

    claim: str = SUBDIVISION_GUARANTEE_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    method: str = PSS_SUBDIVISION
    component: Optional[int] = None
    enclosure: object = None
    iteration_budget: int = 0
    max_width: float = 0.0
    history: Tuple[SubdivisionStep, ...] = ()
    initial_enclosure: object = None
    is_finite: bool = False
    is_monotone: bool = False
    is_subset_of_initial: bool = False
    contains_witness_hull: bool = False
    is_sequentially_guaranteed: bool = False
    reference_hull: object = None
    contains_reference_hull: bool = False
    enumeration_certificate: object = None
    is_finally_guaranteed: bool = False
    tolerance: float = 1e-12
    optimality_tolerance: float = 1e-6

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts every guarantee flag."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> object:
        """Return the report of the independent subdivision checker."""
        return check_certificate_by_trusted_base(self)


def enclosure_bounds(value: object) -> np.ndarray:
    """Return endpoint pairs without changing the order of interval bounds."""
    if isinstance(value, ARITHMETICS):
        return np.array([[float(value.a), float(value.b)]])
    data = np.asarray(value.data, dtype=object)
    endpoints = np.array(
        [[float(component.a), float(component.b)] for component in data.reshape(-1)]
    )
    return endpoints.reshape(data.shape + (2,))


def _as_bounds(value: object) -> np.ndarray:
    """Accept either an interval vector or an already extracted endpoint array."""
    if isinstance(value, np.ndarray) and value.ndim >= 2 and value.shape[-1] == 2:
        return value.reshape(-1, 2)
    return enclosure_bounds(value)


def is_enclosure_subset(
    inner: object,
    outer: object,
    tolerance: float = 1e-12,
) -> bool:
    """Check ``inner ⊆ outer`` componentwise with a roundoff allowance."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    inner_bounds = _as_bounds(inner)
    outer_bounds = _as_bounds(outer)
    if inner_bounds.shape != outer_bounds.shape:
        return False
    return bool(
        np.all(inner_bounds[:, 0] >= outer_bounds[:, 0] - tolerance)
        and np.all(inner_bounds[:, 1] <= outer_bounds[:, 1] + tolerance)
    )


def _component_bounds(bounds: np.ndarray, component: Optional[int]) -> np.ndarray:
    """Slice endpoint pairs when only one solution component was requested."""
    if component is None:
        return bounds
    if component >= bounds.shape[0]:
        raise ValueError('component index is outside the solution vector')
    return bounds[component:component + 1]


def _interval_array(lower: np.ndarray, upper: np.ndarray) -> object:
    """Assemble an interval vector from lower and upper endpoint arrays."""
    return asinterval([
        Interval(float(low), float(high))
        for low, high in zip(lower.reshape(-1), upper.reshape(-1))
    ])


def _base_enclosure(matrix: object, right_hand_side: object, method: str) -> object:
    """Return the outer estimate used internally to start PSS/PPS."""
    estimator = Gauss if method == PSS_SUBDIVISION else HBR
    try:
        return estimator(matrix, right_hand_side)
    except (ValueError, ArithmeticError, np.linalg.LinAlgError):
        dimension = matrix.shape[0]
        return Interval([-1e14] * dimension, [1e14] * dimension, sortQ=False)


def _witness_hull(matrix: object, right_hand_side: object) -> Optional[object]:
    """Return the hull of nonsingular vertex solutions, when available."""
    if matrix.shape[0] != matrix.shape[1]:
        return None
    try:
        return vertex_solution_hull(matrix, right_hand_side)
    except (ValueError, ArithmeticError, np.linalg.LinAlgError):
        return None


def _enumeration_hull(
    matrix: object,
    right_hand_side: object,
    dimension_limit: int,
) -> Tuple[Optional[object], Optional[JanssonGuarantee]]:
    """Return the exhaustive optimal hull for small square systems."""
    if matrix.shape[0] != matrix.shape[1] or matrix.shape[0] > dimension_limit:
        return None, None
    enumeration = enumerate_solution_cells(matrix, right_hand_side)
    guarantee = jansson_guarantee(enumeration)
    if not guarantee.is_finally_guaranteed:
        return None, guarantee
    decided = [
        enclosure_bounds(cell.enclosure)
        for cell in enumeration.cells
        if cell.enclosure is not None
    ]
    if not decided:
        return None, guarantee
    lower = np.min(np.stack([bounds[:, 0] for bounds in decided]), axis=0)
    upper = np.max(np.stack([bounds[:, 1] for bounds in decided]), axis=0)
    if not np.isfinite(lower).all() or not np.isfinite(upper).all():
        return None, guarantee
    return _interval_array(lower, upper), guarantee


def _iteration_budgets(maxiter: int, trace_limit: int) -> Tuple[int, ...]:
    """Choose interruption points without re-running an excessive trace."""
    traced = range(1, min(maxiter, trace_limit) + 1)
    return tuple(sorted(set(traced) | {maxiter}))


def certified_subdivision_enclosure(
    matrix: object,
    right_hand_side: object,
    method: str = PSS_SUBDIVISION,
    maxiter: int = 16,
    tolerance: float = 1e-12,
    nu: Optional[int] = None,
    trace_limit: int = 24,
    verify_final: bool = True,
    final_dimension_limit: int = 6,
    optimality_tolerance: float = 1e-6,
) -> SubdivisionGuarantee:
    """Run PSS/PPS and return an inspectable §9.8 interruption certificate."""
    method = _validate_method(method)
    if maxiter < 1:
        raise ValueError('maxiter must be positive')
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    if not np.isfinite(optimality_tolerance) or optimality_tolerance < 0.0:
        raise ValueError('optimality tolerance must be finite and nonnegative')
    if trace_limit < 1:
        raise ValueError('trace_limit must be positive')
    if final_dimension_limit < 1:
        raise ValueError('final_dimension_limit must be positive')
    dimension = matrix.shape[0]
    if nu is not None and not 0 <= nu < matrix.shape[1]:
        raise ValueError('component index is outside the solution vector')

    solver = PSS if method == PSS_SUBDIVISION else PPS
    initial = _base_enclosure(matrix, right_hand_side, method)
    witness = _witness_hull(matrix, right_hand_side)

    history = []
    previous_component_bounds = None
    for budget in _iteration_budgets(maxiter, trace_limit):
        enclosure = solver(
            matrix, right_hand_side, tol=tolerance, maxiter=budget, nu=nu
        )
        bounds = enclosure_bounds(enclosure)
        if bounds.shape[0] == 1 and dimension == 1:
            bounds = bounds.reshape(1, 2)
        max_width = float(np.max(bounds[:, 1] - bounds[:, 0]))
        subset = (
            previous_component_bounds is not None
            and is_enclosure_subset(bounds, previous_component_bounds, tolerance)
        )
        history.append(SubdivisionStep(budget, enclosure, max_width, subset))
        previous_component_bounds = bounds

    enclosure = history[-1].enclosure
    bounds = enclosure_bounds(enclosure)
    if bounds.shape[0] == 1 and dimension == 1:
        bounds = bounds.reshape(1, 2)
    initial_bounds = _component_bounds(enclosure_bounds(initial), nu)
    witness_bounds = (
        _component_bounds(enclosure_bounds(witness), nu) if witness is not None else None
    )

    is_finite = bool(np.isfinite(bounds).all() and np.all(bounds[:, 0] <= bounds[:, 1]))
    is_monotone = all(step.is_subset_of_previous for step in history[1:])
    is_subset_of_initial = is_enclosure_subset(bounds, initial_bounds, tolerance)
    contains_witness = bool(
        witness_bounds is not None
        and is_enclosure_subset(witness_bounds, bounds, tolerance)
    )

    reference_hull, enumeration_guarantee = (None, None)
    if verify_final:
        reference_hull, enumeration_guarantee = _enumeration_hull(
            matrix, right_hand_side, final_dimension_limit
        )
    if reference_hull is None:
        contains_reference = False
    else:
        reference_bounds = _component_bounds(enclosure_bounds(reference_hull), nu)
        contains_reference = is_enclosure_subset(
            reference_bounds, bounds, optimality_tolerance
        ) and is_enclosure_subset(bounds, reference_bounds, optimality_tolerance)

    sequential = bool(
        is_finite
        and is_monotone
        and is_subset_of_initial
        and contains_witness
    )
    final = bool(
        sequential
        and contains_reference
        and enumeration_guarantee is not None
        and enumeration_guarantee.is_finally_guaranteed
    )

    return SubdivisionGuarantee(
        method=method,
        component=nu,
        enclosure=enclosure,
        iteration_budget=maxiter,
        max_width=float(np.max(bounds[:, 1] - bounds[:, 0])),
        history=tuple(history),
        initial_enclosure=initial,
        is_finite=is_finite,
        is_monotone=is_monotone,
        is_subset_of_initial=is_subset_of_initial,
        contains_witness_hull=contains_witness,
        is_sequentially_guaranteed=sequential,
        reference_hull=reference_hull,
        contains_reference_hull=contains_reference,
        enumeration_guarantee=enumeration_guarantee,
        is_finally_guaranteed=final,
        optimality_tolerance=optimality_tolerance,
    )


def certified_pss(
    matrix: object,
    right_hand_side: object,
    **kwargs,
) -> SubdivisionGuarantee:
    """Certified PSS interruption with the solution-subdivision method."""
    return certified_subdivision_enclosure(
        matrix, right_hand_side, method=PSS_SUBDIVISION, **kwargs
    )


def certified_pps(
    matrix: object,
    right_hand_side: object,
    **kwargs,
) -> SubdivisionGuarantee:
    """Certified PPS interruption with the parameter-subdivision method."""
    return certified_subdivision_enclosure(
        matrix, right_hand_side, method=PPS_SUBDIVISION, **kwargs
    )


def _rational_endpoint_bounds(value: object) -> list:
    """Serialize endpoint pairs as exact rational strings for the checker."""
    pairs = np.asarray(_as_bounds(value), dtype=np.float64).reshape(-1, 2)
    return [
        [str(Fraction(float(pair[0]))), str(Fraction(float(pair[1])))]
        for pair in pairs
    ]


def _jansson_certificate_document(guarantee: object) -> dict:
    """Expose a proof-carrying Jansson guarantee as a checkable document."""
    return {
        'claim': guarantee.claim,
        'proof': guarantee.proof,
        'checker_version': guarantee.checker_version,
        'inputs_hash': guarantee.inputs_hash,
        'is_sequentially_guaranteed': guarantee.is_sequentially_guaranteed,
        'is_finally_guaranteed': guarantee.is_finally_guaranteed,
        'processed_cells': guarantee.processed_cells,
        'total_cells': guarantee.total_cells,
    }


def proof_carrying_subdivision_enclosure(
    matrix: object,
    right_hand_side: object,
    method: str = PSS_SUBDIVISION,
    maxiter: int = 16,
    tolerance: float = 1e-12,
    nu: Optional[int] = None,
    trace_limit: int = 24,
    verify_final: bool = True,
    final_dimension_limit: int = 6,
    optimality_tolerance: float = 1e-6,
) -> ProofCarryingSubdivisionGuarantee:
    """Run PSS/PPS and emit a proof-carrying §9.8 interruption guarantee."""
    method = _validate_method(method)
    result = certified_subdivision_enclosure(
        matrix,
        right_hand_side,
        method=method,
        maxiter=maxiter,
        tolerance=tolerance,
        nu=nu,
        trace_limit=trace_limit,
        verify_final=verify_final,
        final_dimension_limit=final_dimension_limit,
        optimality_tolerance=optimality_tolerance,
    )

    enumeration_document = None
    if verify_final and matrix.shape[0] <= final_dimension_limit:
        enumeration = proof_carrying_enumeration(
            matrix, right_hand_side, UNITED_SOLUTION_SET
        )
        enumeration_document = _jansson_certificate_document(enumeration.guarantee)

    initial_bounds = _component_bounds(
        enclosure_bounds(result.initial_enclosure), nu
    )
    inputs = {
        'method': method,
        'component': nu,
        'tolerance': float(tolerance),
        'optimality_tolerance': float(optimality_tolerance),
        'iteration_budget': result.iteration_budget,
        'iteration_budgets': [
            step.iteration_budget for step in result.history
        ],
        'history_bounds': [
            _rational_endpoint_bounds(step.enclosure) for step in result.history
        ],
        'initial_bounds': _rational_endpoint_bounds(initial_bounds),
        'enumeration_certificate': enumeration_document,
    }
    certificate = ProofCarryingSubdivisionGuarantee(
        claim=SUBDIVISION_GUARANTEE_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        method=result.method,
        component=result.component,
        enclosure=result.enclosure,
        iteration_budget=result.iteration_budget,
        max_width=result.max_width,
        history=result.history,
        initial_enclosure=result.initial_enclosure,
        is_finite=result.is_finite,
        is_monotone=result.is_monotone,
        is_subset_of_initial=result.is_subset_of_initial,
        contains_witness_hull=result.contains_witness_hull,
        is_sequentially_guaranteed=result.is_sequentially_guaranteed,
        reference_hull=result.reference_hull,
        contains_reference_hull=result.contains_reference_hull,
        enumeration_certificate=enumeration_document,
        is_finally_guaranteed=result.is_finally_guaranteed,
        tolerance=float(tolerance),
        optimality_tolerance=result.optimality_tolerance,
    )
    return certificate


def proof_carrying_pss(
    matrix: object,
    right_hand_side: object,
    **kwargs,
) -> ProofCarryingSubdivisionGuarantee:
    """Proof-carrying PSS interruption with the solution-subdivision method."""
    return proof_carrying_subdivision_enclosure(
        matrix, right_hand_side, method=PSS_SUBDIVISION, **kwargs
    )


def proof_carrying_pps(
    matrix: object,
    right_hand_side: object,
    **kwargs,
) -> ProofCarryingSubdivisionGuarantee:
    """Proof-carrying PPS interruption with the parameter-subdivision method."""
    return proof_carrying_subdivision_enclosure(
        matrix, right_hand_side, method=PPS_SUBDIVISION, **kwargs
    )
