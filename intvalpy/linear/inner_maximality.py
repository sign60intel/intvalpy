"""Maximality certificates for formal inner estimates (Shary §11.4).

Theorem 11.2.2 says that a proper formal solution of the characteristic
equation ``Aᶜ x = bᶜ`` is an inner estimate of the corresponding AE solution
set. Theorem 11.4.2 gives a necessary and sufficient column-wise criterion for
that inner estimate to be maximal by inclusion. This module implements that
criterion, together with the sufficient column condition of theorem 11.4.3.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Optional, Tuple

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.proof_carrying import CERTIFICATE_CHECKER_VERSION
from ..kernel.proof_carrying import FORMAL_AE_CLAIMS, FORMAL_AE_INNER_CLAIM
from ..kernel.proof_carrying import FORMAL_AE_MAXIMALITY_CLAIM
from ..kernel.proof_carrying import Certificate, canonical_digest
from ..kernel.proof_carrying import check_formal_ae_proof, formal_ae_proof_facts
from ..kernel.proof_carrying import check_certificate_by_trusted_base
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
    has_zero_proper_subset: bool
    has_proper_subset_of_zero: bool
    chi_values: Tuple[float, ...]
    solution_chi: Optional[float]
    satisfied_condition: Optional[str]

    @property
    def has_interior_zero(self) -> bool:
        """Compatibility alias for ``0 ⊂ a`` (proper subset, not interior)."""
        return self.has_zero_proper_subset

    @property
    def has_improper_zero_crossing(self) -> bool:
        """Compatibility alias for ``a ⊂ 0`` (proper subset)."""
        return self.has_proper_subset_of_zero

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


def _zero_is_proper_subset(lower: float, upper: float) -> bool:
    """Whether ``[0,0] ⊂ a`` in the Kaucher inclusion order (1.59)."""
    return bool(lower <= 0.0 <= upper and (lower < 0.0 or upper > 0.0))


def _is_proper_subset_of_zero(lower: float, upper: float) -> bool:
    """Whether ``a ⊂ [0,0]`` in the Kaucher inclusion order (1.59)."""
    return bool(lower >= 0.0 >= upper and (lower > 0.0 or upper < 0.0))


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
        zero_proper_subset = []
        proper_subset_of_zero = []
        chi_values = []
        for row in range(rows):
            element_lower = float(matrix_lower[row, column])
            element_upper = float(matrix_upper[row, column])
            if not _projection_contains_zero(element_lower, element_upper):
                zero_free.append(True)
            if _zero_is_proper_subset(element_lower, element_upper):
                zero_proper_subset.append(True)
                chi_values.append(_interval_chi(element_lower, element_upper))
            if _is_proper_subset_of_zero(element_lower, element_upper):
                proper_subset_of_zero.append(True)

        solution_chi = None
        if solution_is_proper and _zero_is_proper_subset(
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
            and zero_proper_subset
            and proper_subset_of_zero
        ):
            satisfied = '(ii)'
        elif (
            solution_is_proper
            and lower[column] == 0.0
            and upper[column] == 0.0
            and zero_proper_subset
        ):
            satisfied = '(iii)'
        elif (
            solution_is_proper
            and solution_chi is not None
            and zero_proper_subset
            and any(value >= solution_chi - tolerance for value in chi_values)
        ):
            satisfied = '(iv)'

        column_certificates.append(
            ColumnMaximalityCertificate(
                column=column,
                has_zero_free_projection=bool(zero_free),
                has_zero_proper_subset=bool(zero_proper_subset),
                has_proper_subset_of_zero=bool(proper_subset_of_zero),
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


@dataclass(frozen=True)
class ProofCarryingFormalAECertificate(Certificate):
    """Proof-carrying formal AE solution with exact maximality facts."""

    claim: str = FORMAL_AE_INNER_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    a_quantifiers: Tuple[str, ...] = ()
    b_quantifiers: Tuple[str, ...] = ()
    a_quantifier_matrix: Tuple[Tuple[str, ...], ...] = ()
    formal_solution: Tuple[Tuple[str, str], ...] = ()
    characteristic_matrix: Tuple[Tuple[Tuple[str, str], ...], ...] = ()
    characteristic_rhs: Tuple[Tuple[str, str], ...] = ()
    inner_box: Optional[Tuple[Tuple[str, str], ...]] = None
    max_abs_residual: str = '0'
    tolerance: str = '0'
    is_formal_solution: bool = False
    is_proper: bool = False
    is_inner_estimate: bool = False
    column_conditions: Tuple[Optional[str], ...] = ()
    is_maximal: bool = False
    is_maximal_for_all_distributions: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts the claimed theorem."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> object:
        """Return the report of the independent formal AE checker."""
        return check_certificate_by_trusted_base(self)


def _rational_endpoint_text(value: object) -> str:
    if isinstance(value, bool):
        raise ValueError('boolean endpoints are not interval bounds')
    if isinstance(value, (str, Fraction, int)):
        return str(Fraction(value))
    return str(Fraction(float(value)))


def _rational_pair_text(value: object) -> Tuple[str, str]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError('formal solution endpoints must be pairs')
    return _rational_endpoint_text(value[0]), _rational_endpoint_text(value[1])


def _interval_endpoint_text(value: object) -> Tuple[str, str]:
    return _rational_endpoint_text(value.a), _rational_endpoint_text(value.b)


def _pair_sequence(value: object) -> bool:
    return (
        isinstance(value, (list, tuple))
        and len(value) > 0
        and all(isinstance(item, (list, tuple)) and len(item) == 2 for item in value)
    )


def _formal_solution_document(value: object) -> Tuple[Tuple[str, str], ...]:
    if _pair_sequence(value):
        return tuple(_rational_pair_text(item) for item in value)
    vector = as_interval_vector(value)
    return tuple(_interval_endpoint_text(vector[index]) for index in range(len(vector)))


def _system_documents(
    matrix: object,
    right_hand_side: object,
) -> Tuple[Tuple[Tuple[Tuple[str, str], ...], ...], Tuple[Tuple[str, str], ...]]:
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    rows, columns = interval_matrix.shape
    if interval_rhs.shape[0] != rows:
        raise ValueError('right-hand side dimension must match the matrix order')
    matrix_document = tuple(
        tuple(_interval_endpoint_text(interval_matrix[row, column]) for column in range(columns))
        for row in range(rows)
    )
    rhs_document = tuple(
        _interval_endpoint_text(interval_rhs[row]) for row in range(rows)
    )
    return matrix_document, rhs_document


def _quantifier_documents(
    distribution: object,
    columns: int,
    rows: int,
) -> Tuple[Tuple[str, ...], Tuple[str, ...], Tuple[Tuple[str, ...], ...]]:
    if distribution is None:
        distribution = ae_distribution_from_kind(UNITED_SOLUTION_SET, columns, rows)
    if isinstance(distribution, dict):
        a_quantifiers = tuple(distribution.get('a_quantifiers', ()))
        b_quantifiers = tuple(distribution['b_quantifiers'])
        matrix_value = distribution.get('a_quantifier_matrix')
        a_quantifier_matrix = (
            tuple(tuple(row) for row in matrix_value) if matrix_value else ()
        )
    else:
        matrix_value = getattr(distribution, 'a_quantifier_matrix', None)
        a_quantifier_matrix = (
            tuple(tuple(row) for row in matrix_value) if matrix_value else ()
        )
        a_quantifiers = (
            () if a_quantifier_matrix else tuple(distribution.a_quantifiers)
        )
        b_quantifiers = tuple(distribution.b_quantifiers)
    return a_quantifiers, b_quantifiers, a_quantifier_matrix


def _pairs_document(value: object) -> Tuple[Tuple[str, str], ...]:
    return tuple(_rational_pair_text(item) for item in value)


def _matrix_document(value: object) -> Tuple[Tuple[Tuple[str, str], ...], ...]:
    return tuple(tuple(_rational_pair_text(item) for item in row) for row in value)


def _build_formal_ae_certificate(
    matrix: object,
    right_hand_side: object,
    formal_solution: object,
    distribution: object = None,
    claim: str = FORMAL_AE_INNER_CLAIM,
    tolerance: object = Fraction(0),
) -> ProofCarryingFormalAECertificate:
    if claim not in FORMAL_AE_CLAIMS:
        raise ValueError(f'unknown formal AE claim: {claim}')
    matrix_document, rhs_document = _system_documents(matrix, right_hand_side)
    a_quantifiers, b_quantifiers, a_quantifier_matrix = _quantifier_documents(
        distribution, len(matrix_document[0]), len(rhs_document)
    )
    solution_document = _formal_solution_document(formal_solution)
    tolerance_document = _rational_endpoint_text(tolerance)
    inputs = {
        'matrix_endpoints': [list(row) for row in matrix_document],
        'rhs_endpoints': [list(pair) for pair in rhs_document],
        'formal_solution_endpoints': [list(pair) for pair in solution_document],
        'a_quantifiers': list(a_quantifiers),
        'b_quantifiers': list(b_quantifiers),
        'tolerance': tolerance_document,
    }
    if a_quantifier_matrix:
        inputs['a_quantifier_matrix'] = [list(row) for row in a_quantifier_matrix]
    facts = formal_ae_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    return ProofCarryingFormalAECertificate(
        claim=claim,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        a_quantifiers=a_quantifiers,
        b_quantifiers=b_quantifiers,
        a_quantifier_matrix=a_quantifier_matrix,
        formal_solution=solution_document,
        characteristic_matrix=_matrix_document(facts['characteristic_matrix']),
        characteristic_rhs=_pairs_document(facts['characteristic_rhs']),
        inner_box=_pairs_document(facts['inner_box'])
        if facts['inner_box'] is not None
        else None,
        max_abs_residual=str(facts['max_abs_residual']),
        tolerance=tolerance_document,
        is_formal_solution=facts['is_formal_solution'],
        is_proper=facts['is_proper'],
        is_inner_estimate=facts['is_inner_estimate'],
        column_conditions=facts['column_conditions'],
        is_maximal=facts['is_maximal'],
        is_maximal_for_all_distributions=facts[
            'is_maximal_for_all_distributions'
        ],
    )


def proof_carrying_formal_ae_inner_certificate(
    matrix: object,
    right_hand_side: object,
    formal_solution: object,
    distribution: object = None,
    tolerance: object = Fraction(0),
) -> ProofCarryingFormalAECertificate:
    """Certify that a proper formal AE solution is an inner estimate (§11.2.2)."""
    return _build_formal_ae_certificate(
        matrix,
        right_hand_side,
        formal_solution,
        distribution=distribution,
        claim=FORMAL_AE_INNER_CLAIM,
        tolerance=tolerance,
    )


def proof_carrying_formal_ae_maximality_certificate(
    matrix: object,
    right_hand_side: object,
    formal_solution: object,
    distribution: object = None,
    tolerance: object = Fraction(0),
) -> ProofCarryingFormalAECertificate:
    """Certify that a formal AE inner estimate is maximal (§11.4.2)."""
    return _build_formal_ae_certificate(
        matrix,
        right_hand_side,
        formal_solution,
        distribution=distribution,
        claim=FORMAL_AE_MAXIMALITY_CLAIM,
        tolerance=tolerance,
    )
