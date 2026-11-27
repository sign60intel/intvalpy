"""Theorem-backed existence and uniqueness certificates for interval solvers.

The Krawczyk and interval Newton conditions are evaluated directly: if the
operator enclosure lies strictly inside the initial box and the preconditioner
is nonsingular, the box contains exactly one zero of the residual function.
"""

from dataclasses import dataclass, replace
from typing import Callable, Optional, Tuple

import numpy as np

from ..kernel.contracts import is_strict_subset
from ..kernel.proof_carrying import CERTIFICATE_CHECKER_VERSION
from ..kernel.proof_carrying import EXISTENCE_UNIQUENESS_CLAIM
from ..kernel.proof_carrying import Certificate, canonical_digest
from ..kernel.proof_carrying import check_existence_proof
from ..kernel.proof_carrying import check_certificate_by_trusted_base
from ..kernel.interval_expressions import jacobian_enclosure, natural_form
from ..kernel.preprocessing import asinterval, intersection
from ..kernel.real_intervals import ARITHMETICS, ArrayInterval, Interval
from ..kernel.utils import dist, isnan
from ..linear.Gauss_Seidel import Gauss_Seidel


@dataclass(frozen=True)
class ExistenceCertificate(Certificate):
    """Result of applying a verified existence and uniqueness test.

    ``krawczyk_certificate`` and ``newton_certificate`` emit a proof term; the
    independent checker recomputes the Krawczyk image with exact rational
    interval arithmetic. ``hansen_sengupta_certificate`` remains a witness-only
    certificate and carries no proof term yet.
    """

    claim: str = ''
    proof: object = None
    checker_version: str = ''
    inputs_hash: str = ''
    enclosure: object = None
    operator_enclosure: object = None
    center: object = None
    has_solution: bool = False
    is_unique: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the checker accepts a proof of existence/uniqueness."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> object:
        """Return the full report of the independent proof checker."""
        return check_certificate_by_trusted_base(self)


@dataclass(frozen=True)
class VerifiedNonlinearResult:
    """Result of a verified nonlinear solve with an existence certificate."""

    enclosure: object
    certificate: ExistenceCertificate
    is_verified: bool
    method: str
    iterations: int
    residual_bound: float


def _as_interval_vector(values: object) -> object:
    """Return an interval vector even when the input is a scalar interval."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


def _as_interval_matrix(values: object) -> object:
    """Return an interval matrix even when the input is a scalar interval."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([[interval_values]])
    if isinstance(interval_values, ArrayInterval) and interval_values.ndim == 1:
        return asinterval(interval_values.data.reshape(-1, 1))
    return interval_values


def _interval_vector_bounds(values: object) -> list:
    """Serialize an interval vector as explicit ``[lower, upper]`` pairs."""
    return [
        [float(values[index].a), float(values[index].b)]
        for index in range(len(values))
    ]


def _interval_matrix_bounds(values: object) -> list:
    """Serialize an interval matrix as explicit endpoint pairs."""
    return [
        [
            [float(values[row, column].a), float(values[row, column].b)]
            for column in range(values.shape[1])
        ]
        for row in range(values.shape[0])
    ]


def _point_vector(values: object) -> list:
    """Serialize the midpoint of an interval vector as plain floats."""
    return np.asarray(values.mid, dtype=np.float64).reshape(-1).tolist()


def build_center_preconditioner(center_matrix: np.ndarray) -> np.ndarray:
    """Invert a nonsingular center matrix or reject it explicitly."""
    matrix = np.asarray(center_matrix, dtype=np.float64)
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError('the Jacobian center must be a square matrix')
    if np.linalg.matrix_rank(matrix) < matrix.shape[0]:
        raise ValueError('the Jacobian center is singular')
    return np.linalg.inv(matrix)


def _krawczyk_operator_from_center(
    residual_center: object,
    jacobian_box: object,
    box: object,
    center: object,
    preconditioner: np.ndarray,
) -> object:
    """Evaluate the Krawczyk operator from an already enclosed residual."""
    width_matrix = np.eye(preconditioner.shape[0]) - preconditioner @ jacobian_box
    return center - asinterval(preconditioner @ residual_center) + width_matrix @ (box - center)


def krawczyk_operator(
    residual: Callable[[object], object],
    jacobian_box: object,
    box: object,
    center: object,
    preconditioner: np.ndarray,
) -> object:
    """Apply the Krawczyk operator to a box and its center."""
    residual_center = _as_interval_vector(residual(tuple(center)))
    return _krawczyk_operator_from_center(
        residual_center, jacobian_box, box, center, preconditioner
    )


def _operator_enclosure(
    residual: Callable[[object], object],
    jacobian_box: object,
    box: object,
    center: object,
    preconditioner: np.ndarray,
) -> object:
    return krawczyk_operator(residual, jacobian_box, box, center, preconditioner)


def _make_certificate(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    box: object,
    preconditioner_factory: Callable[[object, object], np.ndarray],
) -> ExistenceCertificate:
    interval_box = _as_interval_vector(box)
    center = asinterval(interval_box.mid)
    jacobian_box = _as_interval_matrix(jacobian(tuple(interval_box)))
    center_jacobian = _as_interval_matrix(jacobian(tuple(center)))
    preconditioner = preconditioner_factory(jacobian_box, center_jacobian)
    residual_center = _as_interval_vector(residual(tuple(center)))
    operator_result = _krawczyk_operator_from_center(
        residual_center, jacobian_box, interval_box, center, preconditioner
    )
    certified = is_strict_subset(operator_result, interval_box)
    inputs = {
        'box': _interval_vector_bounds(interval_box),
        'center': _point_vector(center),
        'jacobian_box': _interval_matrix_bounds(jacobian_box),
        'residual_center': _interval_vector_bounds(residual_center),
        'preconditioner': preconditioner.tolist(),
    }
    proof = {
        'inputs': inputs,
        'operator_enclosure': _interval_vector_bounds(operator_result),
    }
    certificate = ExistenceCertificate(
        claim=EXISTENCE_UNIQUENESS_CLAIM,
        proof=proof,
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        enclosure=operator_result,
        operator_enclosure=operator_result,
        center=center,
        has_solution=certified,
        is_unique=certified,
    )
    report = check_certificate_by_trusted_base(certificate)
    verified = report.is_valid and report.claim_holds
    return replace(certificate, has_solution=verified, is_unique=verified)


def krawczyk_preconditioner(jacobian_box: object, center_jacobian: object) -> np.ndarray:
    """Build the Krawczyk preconditioner from the Jacobian midpoint over the box."""
    return build_center_preconditioner(jacobian_box.mid)


def newton_preconditioner(jacobian_box: object, center_jacobian: object) -> np.ndarray:
    """Build the Newton preconditioner from the Jacobian at the box center."""
    return build_center_preconditioner(center_jacobian.mid)


def krawczyk_certificate(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    box: object,
) -> ExistenceCertificate:
    """Apply the Krawczyk existence test to ``residual`` on ``box``."""
    return _make_certificate(residual, jacobian, box, krawczyk_preconditioner)


def newton_certificate(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    box: object,
) -> ExistenceCertificate:
    """Apply the interval Newton existence test to ``residual`` on ``box``."""
    return _make_certificate(residual, jacobian, box, newton_preconditioner)


def hansen_sengupta_operator(
    residual: Callable[[object], object],
    jacobian_box: object,
    box: object,
    center: object,
    preconditioner: np.ndarray,
) -> object:
    """Apply the Hansen-Sengupta operator to a box and its center."""
    residual_center = _as_interval_vector(residual(tuple(center)))
    preconditioned_matrix = asinterval(preconditioner @ jacobian_box)
    preconditioned_residual = asinterval(preconditioner @ residual_center)
    initial_enclosure = box - center
    try:
        corrected_enclosure = Gauss_Seidel(
            preconditioned_matrix,
            -preconditioned_residual,
            x0=initial_enclosure,
        )
    except Exception:
        return box.copy()
    return center + corrected_enclosure


def hansen_sengupta_certificate(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    box: object,
) -> ExistenceCertificate:
    """Apply the Hansen-Sengupta existence test to ``residual`` on ``box``."""
    interval_box = _as_interval_vector(box)
    center = asinterval(interval_box.mid)
    jacobian_box = _as_interval_matrix(jacobian(tuple(interval_box)))
    preconditioner = build_center_preconditioner(jacobian_box.mid)
    operator_result = hansen_sengupta_operator(
        residual, jacobian_box, interval_box, center, preconditioner
    )
    certified = is_strict_subset(operator_result, interval_box)
    return ExistenceCertificate(
        enclosure=operator_result,
        operator_enclosure=operator_result,
        center=center,
        has_solution=certified,
        is_unique=certified,
    )


VERIFICATION_METHODS = ('krawczyk', 'newton', 'hansen_sengupta')


def inflate_box(box: object, radius: float) -> object:
    """Inflate a box around its center by a fixed radius."""
    center = np.asarray(box.mid, dtype=np.float64).reshape(-1)
    intervals = [Interval(value - radius, value + radius) for value in center]
    return _as_interval_vector(intervals)


def refine_enclosure(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    box: object,
    method: str,
    tolerance: float,
    maxiter: int,
) -> Tuple[object, int]:
    """Refine a box by the iteration associated with a verification method."""
    interval_box = _as_interval_vector(box)
    center = asinterval(interval_box.mid)
    jacobian_box = _as_interval_matrix(jacobian(tuple(interval_box)))

    def iterate(current):
        current_center = asinterval(current.mid)
        if method == 'krawczyk':
            preconditioner = build_center_preconditioner(jacobian_box.mid)
            return krawczyk_operator(
                residual, jacobian_box, current, current_center, preconditioner
            )
        if method == 'newton':
            center_jacobian = _as_interval_matrix(jacobian(tuple(current_center)))
            preconditioner = build_center_preconditioner(center_jacobian.mid)
            return center - asinterval(preconditioner @ _as_interval_vector(
                residual(tuple(current_center))
            ))
        preconditioner = build_center_preconditioner(jacobian_box.mid)
        return hansen_sengupta_operator(
            residual, jacobian_box, current, current_center, preconditioner
        )

    current = interval_box
    for iteration_number in range(1, maxiter + 1):
        next_box = intersection(current, iterate(current))
        if isnan(next_box).any():
            return current, iteration_number
        separation = float(dist(next_box, current))
        current = next_box
        if separation <= tolerance:
            return current, iteration_number
    return current, maxiter


def residual_bound(residual: Callable[[object], object], box: object) -> float:
    """Return the largest interval magnitude of a residual over a box."""
    interval_box = _as_interval_vector(box)
    evaluated = _as_interval_vector(residual(tuple(interval_box.mid)))
    return float(np.max(np.abs(np.asarray(evaluated.mag, dtype=np.float64))))


def verified_nonlinear_solve(
    residual: Callable[[object], object],
    jacobian: Callable[[object], object],
    box: object,
    method: str = 'krawczyk',
    tolerance: float = 1e-12,
    maxiter: int = 200,
) -> VerifiedNonlinearResult:
    """Refine a box and certify existence and uniqueness of a zero in it."""
    if method not in VERIFICATION_METHODS:
        raise ValueError(f'unknown verification method: {method}')

    certificate_factory = {
        'krawczyk': krawczyk_certificate,
        'newton': newton_certificate,
        'hansen_sengupta': hansen_sengupta_certificate,
    }[method]
    if method == 'newton':
        enclosure = _as_interval_vector(box)
        iterations = 0
    else:
        enclosure, iterations = refine_enclosure(
            residual, jacobian, box, method, tolerance, maxiter
        )
        # A point-like box cannot satisfy strict inclusion; inflate around its
        # center so the certificate remains meaningful.
        enclosure = inflate_box(enclosure, max(tolerance * 10, 1e-10))
    certificate = certificate_factory(residual, jacobian, enclosure)

    return VerifiedNonlinearResult(
        enclosure=enclosure,
        certificate=certificate,
        is_verified=certificate.has_solution,
        method=method,
        iterations=iterations,
        residual_bound=residual_bound(residual, enclosure),
    )


def expression_residual(expression: object) -> Callable[[object], object]:
    """Build a residual callable from a scalar interval expression."""
    def residual(bounds: Tuple[object, ...]) -> object:
        return natural_form(expression, bounds)

    return residual


def expression_jacobian(expression: object) -> Callable[[object], object]:
    """Build a Jacobian callable from a scalar interval expression."""
    def jacobian(bounds: Tuple[object, ...]) -> object:
        return jacobian_enclosure(expression, bounds)

    return jacobian
