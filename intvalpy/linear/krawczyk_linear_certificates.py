"""Certified linear Krawczyk iterations (Shary §7.6).

For an ISLAU ``A x = b`` and a point preconditioner ``Λ`` the Krawczyk
iteration (7.45) is

    x^{k+1} ← (Λb + (I − ΛA) x^k) ∩ x^k,

starting from any box that contains the united solution set.  With the
infinity-norm bound ``η = ‖|I − ΛA|‖∞ < 1``, proposition 5.8.1 gives the
explicit initial box ``[-θ, θ]`` with ``θ = ‖Λb‖∞ / (1 − η)``.  Theorem 7.6.2
then bounds the radius of the limit box by ``(1 + η)/(1 − η)`` times the radius
of the exact solution hull.

The module exposes the applicability data, the iterations with their stopping
status, witness-based inclusion checks, the theorem's quality bound, and the
comparison with the Hansen–Bliek–Rohn enclosure promised at the end of §7.7.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval, intersection
from ..kernel.real_intervals import Interval
from ..kernel.utils import dist
from .hbr_certificates import HBRResult, certified_hbr, vertex_solution_hull
from .multimethod import (
    NotWorseCertificate,
    box_endpoints,
    not_worse_certificate,
    points_in_box,
    total_width,
)
from .preconditioning import (
    condition_matrix_bound,
    precondition_system,
    vertex_solutions,
)


__all__ = [
    'INFINITY_NORM',
    'KRAWCZYK_NORMS',
    'KrawczykApplicability',
    'KrawczykLinearResult',
    'HBRKravchikComparison',
    'krawczyk_applicability',
    'certified_linear_krawczyk',
    'hbr_not_worse_than_krawczyk',
]


INFINITY_NORM = 'infinity'
KRAWCZYK_NORMS = (INFINITY_NORM,)


@dataclass(frozen=True)
class KrawczykApplicability:
    """Condition (7.6.2) data for the Krawczyk iteration in the infinity norm."""

    preconditioner: np.ndarray
    preconditioned_matrix: object
    preconditioned_rhs: object
    condition_matrix: np.ndarray
    eta: float
    norm: str
    rhs_norm: float
    theta: float
    initial_box: Optional[object]
    is_applicable: bool

    def __post_init__(self):
        if self.norm not in KRAWCZYK_NORMS:
            raise ValueError(f'unknown Krawczyk norm: {self.norm}')
        if not np.isfinite(self.eta) or self.eta < 0.0:
            raise ValueError('the Krawczyk norm bound must be finite and nonnegative')
        if not np.isfinite(self.rhs_norm) or self.rhs_norm < 0.0:
            raise ValueError('the preconditioned right-hand side norm must be finite')
        if self.theta < 0.0:
            raise ValueError('the initial box radius cannot be negative')
        if self.preconditioned_matrix.shape[0] != self.preconditioned_matrix.shape[1]:
            raise ValueError('the preconditioned matrix must be square')
        if self.preconditioned_rhs.shape[0] != self.preconditioned_matrix.shape[0]:
            raise ValueError('the right-hand side dimension must match the matrix order')
        if self.is_applicable:
            if self.eta >= 1.0:
                raise ValueError('applicability requires a norm bound below one')
            if self.initial_box is None or not np.isfinite(self.theta):
                raise ValueError('an applicable iteration requires a finite initial box')
        elif self.initial_box is not None:
            raise ValueError('an inapplicable iteration has no certified initial box')


@dataclass(frozen=True)
class KrawczykLinearResult:
    """Outcome of certified Krawczyk iterations for a united solution set."""

    enclosure: Optional[object]
    applicability: KrawczykApplicability
    iterations: int
    is_converged: bool
    initial_failures: int
    witness_count: int
    witness_failures: int
    hull_radius: Optional[float]
    limit_radius: Optional[float]
    quality_bound: Optional[float]
    is_quality_certified: bool
    is_inclusion_certified: bool
    is_certified: bool

    def __post_init__(self):
        if self.iterations < 0:
            raise ValueError('iteration count cannot be negative')
        if self.witness_count < 0 or self.witness_failures < 0:
            raise ValueError('witness counts cannot be negative')
        if self.witness_failures > self.witness_count:
            raise ValueError('witness failures cannot exceed the witness count')
        if self.initial_failures < 0 or self.initial_failures > self.witness_count:
            raise ValueError('initial witness failures are inconsistent')
        for name in ('hull_radius', 'limit_radius', 'quality_bound'):
            value = getattr(self, name)
            if value is not None and (not np.isfinite(value) or value < 0.0):
                raise ValueError(f'{name} must be finite and nonnegative')
        if self.is_certified and (
            self.enclosure is None
            or not self.is_inclusion_certified
            or not self.is_quality_certified
        ):
            raise ValueError('certification requires inclusion and quality bounds')


@dataclass(frozen=True)
class HBRKravchikComparison:
    """The end-of-§7.7 claim that HBR is not worse than the Krawczyk method."""

    certificate: NotWorseCertificate
    hbr_width: float
    krawczyk_width: float
    is_not_worse: bool
    is_certified: bool

    def __post_init__(self):
        if self.hbr_width < 0.0 or self.krawczyk_width < 0.0:
            raise ValueError('enclosure widths cannot be negative')
        if self.is_not_worse and not self.certificate.is_not_worse:
            raise ValueError('not-worse status must match its certificate')
        if self.is_certified and not self.is_not_worse:
            raise ValueError('certification requires the not-worse relation')


def _radius_bound(box: object) -> float:
    """Infinity-norm radius of an interval vector."""
    endpoints = box_endpoints(box)
    return float(np.max(0.5 * (endpoints[:, 1] - endpoints[:, 0])))


def krawczyk_applicability(
    matrix: object,
    right_hand_side: object,
    preconditioner: Optional[object] = None,
    tolerance: float = 1e-12,
) -> KrawczykApplicability:
    """Build the initial box ``[-θ, θ]`` and check ``η < 1`` from §7.6."""
    if tolerance < 0.0 or not np.isfinite(tolerance):
        raise ValueError('tolerance must be nonnegative and finite')
    system = precondition_system(
        matrix,
        right_hand_side,
        preconditioner=preconditioner,
        check_witnesses=False,
        tolerance=tolerance,
    )
    point_preconditioner = system.certificate.preconditioner
    condition, _ = condition_matrix_bound(matrix, point_preconditioner, tolerance)
    eta = float(np.max(np.sum(condition, axis=1)))
    rhs_norm = float(np.max(np.abs(box_endpoints(system.right_hand_side))))
    is_applicable = bool(np.isfinite(eta) and eta < 1.0)
    theta = rhs_norm / (1.0 - eta) if is_applicable else float('inf')
    initial_box = None
    if is_applicable:
        dimension = system.matrix.shape[0]
        initial_box = asinterval(
            [Interval(-theta, theta, sortQ=False) for _ in range(dimension)]
        )
    return KrawczykApplicability(
        preconditioner=point_preconditioner,
        preconditioned_matrix=system.matrix,
        preconditioned_rhs=system.right_hand_side,
        condition_matrix=condition,
        eta=eta,
        norm=INFINITY_NORM,
        rhs_norm=rhs_norm,
        theta=theta,
        initial_box=initial_box,
        is_applicable=is_applicable,
    )


def certified_linear_krawczyk(
    matrix: object,
    right_hand_side: object,
    preconditioner: Optional[object] = None,
    tolerance: float = 1e-12,
    maxiter: int = 1000,
    check_witnesses: bool = True,
) -> KrawczykLinearResult:
    """Iterate (7.45) with intersection and certify inclusion and quality."""
    if maxiter < 1:
        raise ValueError('maxiter must be positive')
    applicability = krawczyk_applicability(
        matrix, right_hand_side, preconditioner, tolerance
    )
    if not applicability.is_applicable:
        return KrawczykLinearResult(
            enclosure=None,
            applicability=applicability,
            iterations=0,
            is_converged=False,
            initial_failures=0,
            witness_count=0,
            witness_failures=0,
            hull_radius=None,
            limit_radius=None,
            quality_bound=None,
            is_quality_certified=False,
            is_inclusion_certified=False,
            is_certified=False,
        )

    dimension = applicability.preconditioned_matrix.shape[0]
    identity = asinterval(np.eye(dimension))
    operator = identity - applicability.preconditioned_matrix
    rhs = applicability.preconditioned_rhs
    current = applicability.initial_box.copy()

    is_converged = False
    iterations = 0
    for iteration in range(1, maxiter + 1):
        candidate = intersection(rhs + operator @ current, current)
        if not np.isfinite(box_endpoints(candidate)).all():
            raise ValueError('Krawczyk iteration produced an empty intersection')
        separation = float(dist(candidate, current))
        current = candidate
        iterations = iteration
        if separation <= tolerance:
            is_converged = True
            break

    witnesses = None
    if check_witnesses:
        try:
            witnesses = vertex_solutions(
                applicability.preconditioned_matrix, applicability.preconditioned_rhs
            )
        except ValueError:
            witnesses = None
    witness_count = 0 if witnesses is None else len(witnesses)
    initial_failures = points_in_box(witnesses, applicability.initial_box, tolerance)
    witness_failures = points_in_box(witnesses, current, tolerance)

    hull_radius = None
    try:
        hull = vertex_solution_hull(
            applicability.preconditioned_matrix, applicability.preconditioned_rhs
        )
    except ValueError:
        hull = None
    if hull is not None:
        hull_radius = _radius_bound(hull)
    limit_radius = _radius_bound(current)
    quality_bound = (1.0 + applicability.eta) / (1.0 - applicability.eta)
    quality_ok = bool(
        (is_converged and hull_radius is None)
        or (
            is_converged
            and hull_radius is not None
            and hull_radius - tolerance <= limit_radius
            <= quality_bound * hull_radius + tolerance
        )
    )
    is_inclusion_certified = bool(
        applicability.is_applicable
        and initial_failures == 0
        and witness_failures == 0
    )
    return KrawczykLinearResult(
        enclosure=current,
        applicability=applicability,
        iterations=iterations,
        is_converged=is_converged,
        initial_failures=initial_failures,
        witness_count=witness_count,
        witness_failures=witness_failures,
        hull_radius=hull_radius,
        limit_radius=limit_radius,
        quality_bound=quality_bound,
        is_quality_certified=quality_ok,
        is_inclusion_certified=is_inclusion_certified,
        is_certified=bool(
            is_inclusion_certified and quality_ok
        ),
    )


def hbr_not_worse_than_krawczyk(
    matrix: object,
    right_hand_side: object,
    hbr_result: Optional[HBRResult] = None,
    krawczyk_result: Optional[KrawczykLinearResult] = None,
    preconditioner: Optional[object] = None,
    check_witnesses: bool = True,
    tolerance: float = 1e-12,
) -> HBRKravchikComparison:
    """Compare HBR with Krawczyk using the explicit not-worse relation."""
    if hbr_result is None:
        hbr_result = certified_hbr(
            matrix,
            right_hand_side,
            preconditioner=preconditioner,
            check_witnesses=check_witnesses,
            tolerance=tolerance,
        )
    if krawczyk_result is None:
        krawczyk_result = certified_linear_krawczyk(
            matrix,
            right_hand_side,
            preconditioner=preconditioner,
            tolerance=tolerance,
            check_witnesses=check_witnesses,
        )
    if hbr_result.enclosure is None or krawczyk_result.enclosure is None:
        raise ValueError('both methods must be applicable for a comparison')

    witnesses = None
    if check_witnesses:
        applicability = krawczyk_result.applicability
        try:
            witnesses = vertex_solutions(
                applicability.preconditioned_matrix, applicability.preconditioned_rhs
            )
        except ValueError:
            witnesses = None
    certificate = not_worse_certificate(
        krawczyk_result.enclosure, hbr_result.enclosure, witnesses, tolerance
    )
    return HBRKravchikComparison(
        certificate=certificate,
        hbr_width=total_width(hbr_result.enclosure),
        krawczyk_width=total_width(krawczyk_result.enclosure),
        is_not_worse=certificate.is_not_worse,
        is_certified=bool(
            certificate.is_not_worse
            and hbr_result.is_inclusion_certified
            and krawczyk_result.is_inclusion_certified
        ),
    )
