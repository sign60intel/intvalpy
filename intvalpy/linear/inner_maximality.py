"""Maximality certificates for formal inner estimates (Shary §11.4).

Theorem 11.2.2 says that a proper formal solution of the characteristic
equation ``Aᶜ x = bᶜ`` is an inner estimate of the corresponding AE solution
set. Theorem 11.4.2 gives a necessary and sufficient column-wise criterion for
that inner estimate to be maximal by inclusion. This module implements that
criterion, together with the sufficient column condition of theorem 11.4.3.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from .ae_uncertainty import (
    AEUncertaintyDistribution,
    ae_distribution_from_kind,
    split_ae_parameters,
)
from .regularity import as_interval_matrix
from .solution_set_enumeration import UNITED_SOLUTION_SET, as_interval_vector


@dataclass(frozen=True)
class ColumnMaximalityCertificate:
    """The four alternatives of theorem 11.4.2 applied to one matrix column."""

    column: int
    has_zero_free_projection: bool
    has_interior_zero: bool
    has_improper_zero_crossing: bool
    chi_values: Tuple[float, ...]
    solution_chi: Optional[float]
    satisfied_condition: Optional[str]

    @property
    def is_maximal(self) -> bool:
        """Whether this column permits a maximal formal inner estimate."""
        return self.satisfied_condition is not None


@dataclass(frozen=True)
class InnerMaximalityCertificate:
    """A checkable certificate for theorems 11.4.2 and 11.4.3."""

    characteristic_matrix: object
    characteristic_rhs: object
    formal_solution: object
    distribution: Optional[AEUncertaintyDistribution]
    columns: Tuple[ColumnMaximalityCertificate, ...]
    max_abs_residual: float
    tolerance: float
    is_formal_solution: bool
    formal_solution_is_proper: bool
    is_maximal: bool
    original_columns_zero_free: Tuple[bool, ...]
    is_maximal_for_all_distributions: bool

    def __post_init__(self):
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('tolerance must be finite and nonnegative')
        if self.max_abs_residual < 0.0:
            raise ValueError('the residual cannot be negative')
        if len(self.columns) != self.characteristic_matrix.shape[1]:
            raise ValueError('the column certificates must match the matrix order')


def _endpoints(values: object) -> Tuple[np.ndarray, np.ndarray]:
    """Return endpoint arrays of an interval scalar, vector or matrix."""
    return np.asarray(values.a, dtype=float), np.asarray(values.b, dtype=float)


def _projection_contains_zero(lower: float, upper: float) -> bool:
    """Whether the projection of a Kaucher interval contains zero."""
    return bool(min(lower, upper) <= 0.0 <= max(lower, upper))


def _zero_is_interior(lower: float, upper: float) -> bool:
    """Whether zero is strictly inside the Kaucher interval."""
    return bool(min(lower, upper) < 0.0 < max(lower, upper))


def _interval_chi(lower: float, upper: float) -> float:
    """Raczek's relative narrowness functional for a nonzero interval."""
    if abs(lower) <= abs(upper):
        return float(lower / upper)
    return float(upper / lower)


def characteristic_system(
    matrix: object,
    right_hand_side: object,
    distribution: Optional[AEUncertaintyDistribution] = None,
) -> Tuple[object, object, AEUncertaintyDistribution]:
    """Build ``Aᶜ = A∀ + dual(A∃)`` and ``bᶜ = dual(b∀) + b∃`` of §5.2.

    With no distribution the united solution set is used, so ``Aᶜ = dual(A)``
    and ``bᶜ = b`` as in theorem 11.2.1.
    """
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    rows, columns = interval_matrix.shape
    if interval_rhs.shape[0] != rows:
        raise ValueError('right-hand side dimension must match the matrix order')
    if distribution is None:
        distribution = ae_distribution_from_kind(
            UNITED_SOLUTION_SET, columns, rows
        )
    decomposition = split_ae_parameters(interval_matrix, interval_rhs, distribution)

    characteristic_values = np.empty((rows, columns), dtype=object)
    for row in range(rows):
        for column in range(columns):
            characteristic_values[row, column] = (
                decomposition.a_forall[row, column]
                + decomposition.a_exists[row, column].dual
            )
    rhs_values = np.empty(rows, dtype=object)
    for row in range(rows):
        rhs_values[row] = (
            decomposition.b_forall[row].dual + decomposition.b_exists[row]
        )

    return asinterval(characteristic_values), asinterval(rhs_values), distribution


def characteristic_inner_maximality_certificate(
    characteristic_matrix: object,
    characteristic_rhs: object,
    formal_solution: object,
    distribution: Optional[AEUncertaintyDistribution] = None,
    original_matrix: Optional[object] = None,
    tolerance: float = 1e-12,
) -> InnerMaximalityCertificate:
    """Check theorem 11.4.2 directly for a characteristic system."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')

    interval_matrix = as_interval_matrix(characteristic_matrix)
    interval_rhs = as_interval_vector(characteristic_rhs)
    solution = as_interval_vector(formal_solution)
    rows, columns = interval_matrix.shape
    if solution.shape[0] != columns:
        raise ValueError('formal solution dimension must match the matrix order')
    if interval_rhs.shape[0] != rows:
        raise ValueError('right-hand side dimension must match the matrix order')

    product = interval_matrix @ solution
    product_lower, product_upper = _endpoints(product)
    rhs_lower, rhs_upper = _endpoints(interval_rhs)
    residual = max(
        float(np.max(np.abs(product_lower - rhs_lower))),
        float(np.max(np.abs(product_upper - rhs_upper))),
    )
    is_formal = residual <= tolerance

    lower, upper = _endpoints(solution)
    solution_is_proper = bool(
        np.isfinite(lower).all()
        and np.isfinite(upper).all()
        and np.all(lower <= upper)
    )

    matrix_lower, matrix_upper = _endpoints(interval_matrix)
    column_certificates = []
    for column in range(columns):
        zero_free = []
        interior_zero = []
        improper_crossing = []
        chi_values = []
        for row in range(rows):
            element_lower = float(matrix_lower[row, column])
            element_upper = float(matrix_upper[row, column])
            if not _projection_contains_zero(element_lower, element_upper):
                zero_free.append(True)
            if _zero_is_interior(element_lower, element_upper):
                interior_zero.append(True)
                chi_values.append(_interval_chi(element_lower, element_upper))
            if element_upper < 0.0 < element_lower:
                improper_crossing.append(True)

        solution_chi = None
        if solution_is_proper and _zero_is_interior(
            float(lower[column]), float(upper[column])
        ):
            solution_chi = _interval_chi(
                float(lower[column]), float(upper[column])
            )

        satisfied = None
        if zero_free:
            satisfied = '(i)'
        elif (
            solution_is_proper
            and not (lower[column] <= 0.0 <= upper[column])
            and interior_zero
            and improper_crossing
        ):
            satisfied = '(ii)'
        elif (
            solution_is_proper
            and lower[column] == 0.0
            and upper[column] == 0.0
            and interior_zero
        ):
            satisfied = '(iii)'
        elif (
            solution_is_proper
            and solution_chi is not None
            and interior_zero
            and any(value >= solution_chi - tolerance for value in chi_values)
        ):
            satisfied = '(iv)'

        column_certificates.append(
            ColumnMaximalityCertificate(
                column=column,
                has_zero_free_projection=bool(zero_free),
                has_interior_zero=bool(interior_zero),
                has_improper_zero_crossing=bool(improper_crossing),
                chi_values=tuple(chi_values),
                solution_chi=solution_chi,
                satisfied_condition=satisfied,
            )
        )

    zero_free_original = ()
    if original_matrix is not None:
        original = as_interval_matrix(original_matrix)
        original_lower, original_upper = _endpoints(original)
        zero_free_original = tuple(
            bool(
                any(
                    not _projection_contains_zero(
                        float(original_lower[row, column]),
                        float(original_upper[row, column]),
                    )
                    for row in range(rows)
                )
            )
            for column in range(columns)
        )

    return InnerMaximalityCertificate(
        characteristic_matrix=interval_matrix,
        characteristic_rhs=interval_rhs,
        formal_solution=solution,
        distribution=distribution,
        columns=tuple(column_certificates),
        max_abs_residual=residual,
        tolerance=tolerance,
        is_formal_solution=is_formal,
        formal_solution_is_proper=solution_is_proper,
        is_maximal=bool(
            is_formal
            and solution_is_proper
            and all(column.is_maximal for column in column_certificates)
        ),
        original_columns_zero_free=zero_free_original,
        is_maximal_for_all_distributions=bool(
            is_formal
            and solution_is_proper
            and original_matrix is not None
            and all(zero_free_original)
        ),
    )


def inner_maximality_certificate(
    matrix: object,
    right_hand_side: object,
    formal_solution: object,
    distribution: Optional[AEUncertaintyDistribution] = None,
    tolerance: float = 1e-12,
) -> InnerMaximalityCertificate:
    """Certify maximality of a formal inner estimate for an AE solution set."""
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    characteristic, characteristic_rhs, selected = characteristic_system(
        interval_matrix, interval_rhs, distribution
    )
    return characteristic_inner_maximality_certificate(
        characteristic,
        characteristic_rhs,
        formal_solution,
        distribution=selected,
        original_matrix=interval_matrix,
        tolerance=tolerance,
    )
