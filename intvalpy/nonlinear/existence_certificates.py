"""Theorem-backed existence and uniqueness certificates for interval solvers.

The Krawczyk and interval Newton conditions are evaluated directly: if the
operator enclosure lies strictly inside the initial box and the preconditioner
is nonsingular, the box contains exactly one zero of the residual function.
"""

from dataclasses import dataclass
from typing import Callable, Optional, Tuple

import numpy as np

from ..kernel.contracts import is_strict_subset
from ..kernel.interval_expressions import jacobian_enclosure, natural_form
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS, ArrayInterval


@dataclass(frozen=True)
class ExistenceCertificate:
    """Result of applying a verified existence and uniqueness test."""

    enclosure: object
    operator_enclosure: object
    center: object
    has_solution: bool
    is_unique: bool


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


def build_center_preconditioner(center_matrix: np.ndarray) -> np.ndarray:
    """Invert a nonsingular center matrix or reject it explicitly."""
    matrix = np.asarray(center_matrix, dtype=np.float64)
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError('the Jacobian center must be a square matrix')
    if np.linalg.matrix_rank(matrix) < matrix.shape[0]:
        raise ValueError('the Jacobian center is singular')
    return np.linalg.inv(matrix)


def _operator_enclosure(
    residual: Callable[[object], object],
    jacobian_box: object,
    box: object,
    center: object,
    preconditioner: np.ndarray,
) -> object:
    residual_center = _as_interval_vector(residual(tuple(center)))
    width_matrix = np.eye(preconditioner.shape[0]) - preconditioner @ jacobian_box
    return center - asinterval(preconditioner @ residual_center) + width_matrix @ (box - center)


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
    operator_result = _operator_enclosure(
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
