"""Certified multi-method enclosure scheme from the end of Shary §7.7.

Theorem 7.7.1 (Hansen–Bliek–Rohn) is never worse than the Kravchik method,
and the book recommends following it with several interval Gauss–Seidel steps
whenever the midpoint matrix is not diagonal.  Interval Gaussian elimination
is a third, complementary direct method: it can tighten coordinates that the
two previous methods leave wide, but it is not monotone in general.

This module chains the three methods and attaches an explicit ``not worse``
certificate to every transition.  A raw method output is accepted only when it
is a subset of the previous enclosure and still covers all vertex witnesses;
otherwise the intersection of the two boxes is tried, and if that also loses a
witness the step is recorded as rejected and the previous box is retained.
Thus no accepted transition can widen the enclosure.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from ..interval_estimation import (
    INTERNAL_ESTIMATION,
    estimation_holds,
    external_optimality_certificate,
)
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval
from .Gauss import Gauss
from .hbr_certificates import (
    HBRResult,
    certified_hbr,
    refine_hbr_enclosure,
    vertex_solution_hull,
)
from .preconditioning import vertex_solutions


__all__ = [
    'HBR_METHOD',
    'GAUSS_SEIDEL_METHOD',
    'GAUSS_METHOD',
    'MULTIMETHOD_STEPS',
    'NotWorseCertificate',
    'MultiMethodStep',
    'MultiMethodResult',
    'box_endpoints',
    'total_width',
    'points_in_box',
    'not_worse_certificate',
    'enclosure_is_not_worse',
    'intersect_boxes',
    'project_not_worse',
    'gauss_enclosure',
    'certified_multimethod',
    'multimethod_optimality_certificate',
]


HBR_METHOD = 'hbr'
GAUSS_SEIDEL_METHOD = 'gauss_seidel'
GAUSS_METHOD = 'gauss'
MULTIMETHOD_STEPS = (HBR_METHOD, GAUSS_SEIDEL_METHOD, GAUSS_METHOD)


@dataclass(frozen=True)
class NotWorseCertificate:
    """Certificate that a candidate box does not worsen a previous enclosure."""

    is_subset: bool
    witnesses: int
    witness_failures: int
    is_not_worse: bool
    tolerance: float

    def __post_init__(self):
        if self.tolerance < 0.0 or not np.isfinite(self.tolerance):
            raise ValueError('tolerance must be nonnegative and finite')
        if self.witnesses < 0 or self.witness_failures < 0:
            raise ValueError('witness counts cannot be negative')
        if self.witness_failures > self.witnesses:
            raise ValueError('witness failures cannot exceed the witness count')
        if self.is_not_worse and not self.is_subset:
            raise ValueError('not-worse certification requires subset inclusion')
        if self.is_not_worse and self.witness_failures:
            raise ValueError('not-worse certification requires witness coverage')


@dataclass(frozen=True)
class MultiMethodStep:
    """One transition of the HBR → Gauss–Seidel → Gauss scheme."""

    method: str
    enclosure: object
    raw_enclosure: object
    certificate: NotWorseCertificate
    used_intersection: bool
    width_before: Optional[float]
    width_after: float

    def __post_init__(self):
        if self.method not in MULTIMETHOD_STEPS:
            raise ValueError(f'unknown multi-method step: {self.method}')
        if self.width_after < 0.0 or not np.isfinite(self.width_after):
            raise ValueError('enclosure width must be finite and nonnegative')
        if self.width_before is not None and (
            self.width_before < 0.0 or not np.isfinite(self.width_before)
        ):
            raise ValueError('previous enclosure width must be finite and nonnegative')
        if self.certificate.is_not_worse and self.width_before is not None:
            if self.width_after > self.width_before + self.certificate.tolerance:
                raise ValueError('a not-worse step cannot widen the enclosure')


@dataclass(frozen=True)
class MultiMethodResult:
    """Final enclosure with the full chain of certified transitions."""

    enclosure: object
    hbr: HBRResult
    steps: Tuple[MultiMethodStep, ...]
    witness_count: int
    witness_failures: int
    is_monotone: bool
    is_certified: bool
    total_width_reduction: float

    def __post_init__(self):
        if not self.steps:
            raise ValueError('a multi-method result requires at least one step')
        if self.steps[0].method != HBR_METHOD:
            raise ValueError('the multi-method scheme must start with HBR')
        if self.enclosure is None:
            raise ValueError('a multi-method result requires an enclosure')
        if self.witness_count < 0 or self.witness_failures < 0:
            raise ValueError('witness counts cannot be negative')
        if self.witness_failures > self.witness_count:
            raise ValueError('witness failures cannot exceed the witness count')
        if not np.isfinite(self.total_width_reduction):
            raise ValueError('width reduction must be finite')
        if self.is_certified and (self.witness_failures or not self.is_monotone):
            raise ValueError('certification requires monotone witness-covering steps')


def box_endpoints(box: object) -> np.ndarray:
    """Return endpoint pairs componentwise, avoiding aggregated ArrayInterval dtypes."""
    pairs = []
    for index in range(len(box)):
        component = box[index]
        pairs.append([float(component.a), float(component.b)])
    return np.asarray(pairs, dtype=np.float64)


def total_width(box: object) -> float:
    """Sum of component widths of an interval vector."""
    endpoints = box_endpoints(box)
    return float(np.sum(endpoints[:, 1] - endpoints[:, 0]))


def points_in_box(points: Optional[np.ndarray], box: object, tolerance: float) -> int:
    """Count points outside ``box``; no points means no detected failures."""
    if points is None or not len(points):
        return 0
    endpoints = box_endpoints(box)
    if not np.isfinite(endpoints).all():
        return len(points)
    return int(
        np.count_nonzero(
            np.any(
                (points < endpoints[:, 0] - tolerance)
                | (points > endpoints[:, 1] + tolerance),
                axis=1,
            )
        )
    )


def not_worse_certificate(
    previous: object,
    candidate: object,
    witnesses: Optional[np.ndarray] = None,
    tolerance: float = 1e-12,
) -> NotWorseCertificate:
    """Certify ``candidate ⊆ previous`` together with witness preservation."""
    if tolerance < 0.0 or not np.isfinite(tolerance):
        raise ValueError('tolerance must be nonnegative and finite')
    is_subset = estimation_holds(
        previous, candidate, INTERNAL_ESTIMATION, tolerance=tolerance
    )
    failures = points_in_box(witnesses, candidate, tolerance)
    count = 0 if witnesses is None else len(witnesses)
    return NotWorseCertificate(
        is_subset=bool(is_subset),
        witnesses=count,
        witness_failures=failures,
        is_not_worse=bool(is_subset and failures == 0),
        tolerance=tolerance,
    )


def enclosure_is_not_worse(
    previous: object,
    candidate: object,
    witnesses: Optional[np.ndarray] = None,
    tolerance: float = 1e-12,
) -> bool:
    """Boolean form of :func:`not_worse_certificate`."""
    return not_worse_certificate(previous, candidate, witnesses, tolerance).is_not_worse


def intersect_boxes(first: object, second: object) -> Optional[object]:
    """Componentwise intersection, or ``None`` when any coordinate is disjoint."""
    components = []
    for index in range(len(first)):
        lower = max(float(first[index].a), float(second[index].a))
        upper = min(float(first[index].b), float(second[index].b))
        if upper < lower:
            return None
        components.append(Interval(lower, upper, sortQ=False))
    return asinterval(components)


def project_not_worse(
    previous: object,
    candidate: object,
    witnesses: Optional[np.ndarray] = None,
    tolerance: float = 1e-12,
) -> Tuple[object, NotWorseCertificate, bool]:
    """Return a never-worse box, its certificate, and whether clipping was used."""
    certificate = not_worse_certificate(previous, candidate, witnesses, tolerance)
    if certificate.is_not_worse:
        return candidate, certificate, False

    clipped = intersect_boxes(previous, candidate)
    if clipped is not None:
        clipped_certificate = not_worse_certificate(
            previous, clipped, witnesses, tolerance
        )
        if clipped_certificate.is_not_worse:
            return clipped, clipped_certificate, True
    return previous, certificate, False


def gauss_enclosure(matrix: object, right_hand_side: object) -> Optional[object]:
    """Interval Gaussian elimination with pivoting, or ``None`` on pivot failure."""
    try:
        enclosure = Gauss(matrix.copy(), right_hand_side.copy())
    except (ValueError, ZeroDivisionError, FloatingPointError):
        return None
    endpoints = box_endpoints(enclosure)
    if not np.isfinite(endpoints).all():
        return None
    return enclosure


def certified_multimethod(
    matrix: object,
    right_hand_side: object,
    preconditioner: Optional[object] = None,
    gauss_seidel_steps: int = 2,
    use_gauss: bool = True,
    check_witnesses: bool = True,
    tolerance: float = 1e-12,
) -> MultiMethodResult:
    """Chain HBR, interval Gauss–Seidel and Gauss with a not-worse certificate."""
    if gauss_seidel_steps < 0:
        raise ValueError('Gauss–Seidel step count cannot be negative')
    if tolerance < 0.0 or not np.isfinite(tolerance):
        raise ValueError('tolerance must be nonnegative and finite')

    hbr = certified_hbr(
        matrix,
        right_hand_side,
        preconditioner=preconditioner,
        check_witnesses=check_witnesses,
        tolerance=tolerance,
    )
    if hbr.enclosure is None:
        raise ValueError('HBR is inapplicable; the multi-method scheme needs theorem 7.7.1')

    transformed_matrix = hbr.preconditioned_matrix
    transformed_rhs = hbr.preconditioned_rhs
    witnesses = None
    if check_witnesses:
        try:
            witnesses = vertex_solutions(transformed_matrix, transformed_rhs)
        except ValueError:
            witnesses = None

    witness_count = 0 if witnesses is None else len(witnesses)
    witness_failures = points_in_box(witnesses, hbr.enclosure, tolerance)
    # The first step has no predecessor: its not-worse certificate records that
    # theorem 7.7.1 itself keeps every witness inside the established box.
    hbr_certificate = NotWorseCertificate(
        is_subset=True,
        witnesses=witness_count,
        witness_failures=witness_failures,
        is_not_worse=bool(witness_failures == 0),
        tolerance=tolerance,
    )
    steps = [
        MultiMethodStep(
            method=HBR_METHOD,
            enclosure=hbr.enclosure,
            raw_enclosure=hbr.enclosure,
            certificate=hbr_certificate,
            used_intersection=False,
            width_before=None,
            width_after=total_width(hbr.enclosure),
        )
    ]
    current = hbr.enclosure

    if gauss_seidel_steps:
        raw = refine_hbr_enclosure(
            hbr, steps=gauss_seidel_steps, tolerance=tolerance
        ).enclosure
        previous_width = total_width(current)
        projected, certificate, used_intersection = project_not_worse(
            current, raw, witnesses, tolerance
        )
        steps.append(
            MultiMethodStep(
                method=GAUSS_SEIDEL_METHOD,
                enclosure=projected,
                raw_enclosure=raw,
                certificate=certificate,
                used_intersection=used_intersection,
                width_before=previous_width,
                width_after=total_width(projected),
            )
        )
        current = projected

    if use_gauss:
        raw = gauss_enclosure(transformed_matrix, transformed_rhs)
        previous_width = total_width(current)
        if raw is None:
            certificate = NotWorseCertificate(
                is_subset=False,
                witnesses=0 if witnesses is None else len(witnesses),
                witness_failures=0 if witnesses is None else len(witnesses),
                is_not_worse=False,
                tolerance=tolerance,
            )
            projected, used_intersection = current, False
        else:
            projected, certificate, used_intersection = project_not_worse(
                current, raw, witnesses, tolerance
            )
        steps.append(
            MultiMethodStep(
                method=GAUSS_METHOD,
                enclosure=projected,
                raw_enclosure=raw,
                certificate=certificate,
                used_intersection=used_intersection,
                width_before=previous_width,
                width_after=total_width(projected),
            )
        )
        current = projected

    witness_failures = points_in_box(witnesses, current, tolerance)
    is_monotone = all(
        step.certificate.is_subset and step.width_after <= step.width_before + tolerance
        for step in steps
        if step.width_before is not None
    )
    reduction = sum(
        step.width_before - step.width_after
        for step in steps
        if step.width_before is not None
    )
    return MultiMethodResult(
        enclosure=current,
        hbr=hbr,
        steps=tuple(steps),
        witness_count=witness_count,
        witness_failures=witness_failures,
        is_monotone=is_monotone,
        is_certified=bool(
            hbr.is_inclusion_certified
            and witness_failures == 0
            and is_monotone
            and all(step.certificate.is_not_worse for step in steps)
        ),
        total_width_reduction=float(reduction),
    )


def multimethod_optimality_certificate(
    matrix: object,
    right_hand_side: object,
    result: MultiMethodResult,
    exact_hull: Optional[object] = None,
    tolerance: float = 1e-12,
) -> object:
    """Compare the final multi-method box with the exact hull of vertex solutions."""
    del matrix, right_hand_side
    if exact_hull is None:
        exact_hull = vertex_solution_hull(
            result.hbr.preconditioned_matrix, result.hbr.preconditioned_rhs
        )
    return external_optimality_certificate(exact_hull, result.enclosure, tolerance)
