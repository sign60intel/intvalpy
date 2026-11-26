"""Correction certificates for inner estimates (Shary §11.5).

Theorems 11.5.1 and 11.5.2 say that an already proven inner estimate remains
an inner estimate when universal parameters are shrunk and existential
parameters are expanded. For linear systems the same conclusion follows from
the weaker Kaucher inclusions ``Ãᶜ ⊆ Aᶜ`` and ``bᶜ ⊆ b̃ᶜ`` of the
characteristic matrix and right-hand side.
"""

from dataclasses import dataclass
from typing import Optional

import numpy as np

from .ae_uncertainty import (
    AEUncertaintyDistribution,
    ae_distribution_from_kind,
    split_ae_parameters,
)
from .inner_maximality import characteristic_system
from .regularity import as_interval_matrix
from .solution_set_enumeration import UNITED_SOLUTION_SET, as_interval_vector


@dataclass(frozen=True)
class ParameterCorrectionCertificate:
    """Checkable conditions (11.19), (11.20) and theorem 11.5.2."""

    distribution: AEUncertaintyDistribution
    universal_parameters_shrunk: bool
    existential_parameters_expanded: bool
    characteristic_matrix_shrunk: bool
    characteristic_rhs_expanded: bool
    original_inner_is_proven: bool
    matrix_lower_violation: float
    matrix_upper_violation: float
    rhs_lower_violation: float
    rhs_upper_violation: float
    tolerance: float

    def __post_init__(self):
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('tolerance must be finite and nonnegative')
        violations = (
            self.matrix_lower_violation,
            self.matrix_upper_violation,
            self.rhs_lower_violation,
            self.rhs_upper_violation,
        )
        if any(not np.isfinite(value) or value < 0.0 for value in violations):
            raise ValueError('inclusion violations must be finite and nonnegative')

    @property
    def parameters_correction_certified(self) -> bool:
        """Whether theorem 11.5.1's parameter inclusions hold."""
        return bool(
            self.universal_parameters_shrunk
            and self.existential_parameters_expanded
        )

    @property
    def characteristic_correction_certified(self) -> bool:
        """Whether theorem 11.5.2's characteristic inclusions hold."""
        return bool(
            self.characteristic_matrix_shrunk
            and self.characteristic_rhs_expanded
        )

    @property
    def is_correction_certified(self) -> bool:
        """Whether the inner estimate is certified for the corrected system."""
        return bool(
            self.original_inner_is_proven and self.characteristic_correction_certified
        )


def _inclusion_violations(inner: object, outer: object):
    """Return endpoint violations of ``inner ⊆ outer`` in Kaucher order."""
    lower_violation = float(np.max(outer.a - inner.a))
    upper_violation = float(np.max(inner.b - outer.b))
    return max(lower_violation, 0.0), max(upper_violation, 0.0)


def _all_inclusions_hold(inner: object, outer: object, tolerance: float) -> bool:
    """Check an interval inclusion componentwise with a tolerance."""
    lower_violation, upper_violation = _inclusion_violations(inner, outer)
    return bool(
        lower_violation <= tolerance and upper_violation <= tolerance
    )


def parameter_correction_certificate(
    matrix: object,
    right_hand_side: object,
    corrected_matrix: object,
    corrected_rhs: object,
    distribution: Optional[AEUncertaintyDistribution] = None,
    original_inner_is_proven: bool = False,
    tolerance: float = 1e-12,
) -> ParameterCorrectionCertificate:
    """Certify that a proven inner estimate survives a parameter correction."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    if not isinstance(original_inner_is_proven, (bool, np.bool_)):
        raise ValueError('original_inner_is_proven must be a boolean')

    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    corrected_interval_matrix = as_interval_matrix(corrected_matrix)
    corrected_interval_rhs = as_interval_vector(corrected_rhs)
    if corrected_interval_matrix.shape != interval_matrix.shape:
        raise ValueError('corrected matrix must have the original shape')
    if corrected_interval_rhs.shape[0] != interval_rhs.shape[0]:
        raise ValueError('corrected right-hand side has a different dimension')

    rows, columns = interval_matrix.shape
    if distribution is None:
        distribution = ae_distribution_from_kind(
            UNITED_SOLUTION_SET, columns, rows
        )
    original_parts = split_ae_parameters(
        interval_matrix, interval_rhs, distribution
    )
    corrected_parts = split_ae_parameters(
        corrected_interval_matrix, corrected_interval_rhs, distribution
    )

    universal_parameters_shrunk = bool(
        _all_inclusions_hold(
            corrected_parts.a_forall, original_parts.a_forall, tolerance
        )
        and _all_inclusions_hold(
            corrected_parts.b_forall, original_parts.b_forall, tolerance
        )
    )
    existential_parameters_expanded = bool(
        _all_inclusions_hold(
            original_parts.a_exists, corrected_parts.a_exists, tolerance
        )
        and _all_inclusions_hold(
            original_parts.b_exists, corrected_parts.b_exists, tolerance
        )
    )

    characteristic, characteristic_rhs, _ = characteristic_system(
        interval_matrix, interval_rhs, distribution
    )
    corrected_characteristic, corrected_characteristic_rhs, _ = characteristic_system(
        corrected_interval_matrix, corrected_interval_rhs, distribution
    )
    matrix_lower_violation, matrix_upper_violation = _inclusion_violations(
        corrected_characteristic, characteristic
    )
    rhs_lower_violation, rhs_upper_violation = _inclusion_violations(
        characteristic_rhs, corrected_characteristic_rhs
    )

    return ParameterCorrectionCertificate(
        distribution=distribution,
        universal_parameters_shrunk=universal_parameters_shrunk,
        existential_parameters_expanded=existential_parameters_expanded,
        characteristic_matrix_shrunk=bool(
            matrix_lower_violation <= tolerance
            and matrix_upper_violation <= tolerance
        ),
        characteristic_rhs_expanded=bool(
            rhs_lower_violation <= tolerance
            and rhs_upper_violation <= tolerance
        ),
        original_inner_is_proven=bool(original_inner_is_proven),
        matrix_lower_violation=matrix_lower_violation,
        matrix_upper_violation=matrix_upper_violation,
        rhs_lower_violation=rhs_lower_violation,
        rhs_upper_violation=rhs_upper_violation,
        tolerance=tolerance,
    )
