"""AE uncertainty distributions for interval systems (Shary §4.2в).

An interval system ``A x = b`` is not a single algebraic object until the
quantifiers attached to its parameters are fixed. Shary describes the same
information in three equivalent ways: quantifier vectors ``alpha`` and ``beta``,
partitions of the coefficient and right-hand-side index sets, and disjoint
interval decompositions ``a = a_forall + a_exists``, ``b = b_forall + b_exists``.
This module implements those contracts and the conversions between them.
"""

from dataclasses import dataclass
from typing import Optional, Sequence, Tuple, Union

import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval
from .regularity import as_interval_matrix
from .solution_set_enumeration import (
    CONTROLLED_SOLUTION_SET,
    TOLERANCE_SOLUTION_SET,
    UNITED_SOLUTION_SET,
    as_interval_vector,
)

FOR_ALL = 'forall'
EXISTS = 'exists'
QUANTIFIERS = (FOR_ALL, EXISTS)
QUANTIFIER_SYMBOLS = {FOR_ALL: '∀', EXISTS: '∃'}


def quantifier_symbol(quantifier: str) -> str:
    """Return the logical symbol of a quantifier."""
    if quantifier not in QUANTIFIERS:
        raise ValueError(f'unknown quantifier: {quantifier}')
    return QUANTIFIER_SYMBOLS[quantifier]


def _validate_quantifiers(values: Sequence[str], name: str) -> Tuple[str, ...]:
    quantifiers = tuple(values)
    for quantifier in quantifiers:
        if quantifier not in QUANTIFIERS:
            raise ValueError(f'unknown quantifier in {name}: {quantifier}')
    return quantifiers


@dataclass(frozen=True)
class AEUncertaintyDistribution:
    """Quantifier vectors ``alpha`` and ``beta`` of an interval system."""

    a_quantifiers: Tuple[str, ...]
    b_quantifiers: Tuple[str, ...]

    def __post_init__(self):
        object.__setattr__(
            self, 'a_quantifiers', _validate_quantifiers(self.a_quantifiers, 'alpha')
        )
        object.__setattr__(
            self, 'b_quantifiers', _validate_quantifiers(self.b_quantifiers, 'beta')
        )

    @property
    def a_forall_indices(self) -> Tuple[int, ...]:
        return tuple(
            index for index, value in enumerate(self.a_quantifiers)
            if value == FOR_ALL
        )

    @property
    def a_exists_indices(self) -> Tuple[int, ...]:
        return tuple(
            index for index, value in enumerate(self.a_quantifiers)
            if value == EXISTS
        )

    @property
    def b_forall_indices(self) -> Tuple[int, ...]:
        return tuple(
            index for index, value in enumerate(self.b_quantifiers)
            if value == FOR_ALL
        )

    @property
    def b_exists_indices(self) -> Tuple[int, ...]:
        return tuple(
            index for index, value in enumerate(self.b_quantifiers)
            if value == EXISTS
        )

    @property
    def quantifier_order(self) -> Tuple[str, ...]:
        """Quantifiers in the order (4.5) of the defining predicate."""
        return self.a_quantifiers + self.b_quantifiers

    @property
    def is_ae_form(self) -> bool:
        """Whether all universal quantifiers precede all existential ones."""
        order = self.quantifier_order
        seen_exists = False
        for quantifier in order:
            if quantifier == EXISTS:
                seen_exists = True
            elif seen_exists:
                return False
        return True

    @property
    def canonical_kind(self) -> Optional[str]:
        """Name of a classical solution set, if this distribution defines one."""
        a_all_forall = all(q == FOR_ALL for q in self.a_quantifiers)
        a_all_exists = all(q == EXISTS for q in self.a_quantifiers)
        b_all_forall = all(q == FOR_ALL for q in self.b_quantifiers)
        b_all_exists = all(q == EXISTS for q in self.b_quantifiers)
        if a_all_exists and b_all_exists:
            return UNITED_SOLUTION_SET
        if a_all_forall and b_all_exists:
            return TOLERANCE_SOLUTION_SET
        if a_all_exists and b_all_forall:
            return CONTROLLED_SOLUTION_SET
        return None

    def __str__(self) -> str:
        symbols = ' '.join(
            quantifier_symbol(value) for value in self.quantifier_order
        )
        return symbols if symbols else '(no parameters)'


@dataclass(frozen=True)
class AEMatrixQuantifierDistribution:
    """Quantifier matrix and right-hand-side vector of definition 5.2.1.

    For an interval linear system ``A x = b`` the uncertainty types are
    attached to the individual coefficients ``a_ij``, so the book specifies
    an ``m x n`` quantifier matrix ``(alpha_ij)`` together with an ``m``-vector
    ``beta``.  The column-vector distribution above is only the special case
    in which every column of that matrix is constant.
    """

    a_quantifier_matrix: Tuple[Tuple[str, ...], ...]
    b_quantifiers: Tuple[str, ...]

    def __post_init__(self):
        if not isinstance(self.a_quantifier_matrix, (list, tuple)) or not self.a_quantifier_matrix:
            raise ValueError('coefficient quantifier matrix must be nonempty')
        rows: list = []
        width = None
        for row in self.a_quantifier_matrix:
            parsed = _validate_quantifiers(row, 'alpha matrix row')
            if not parsed:
                raise ValueError('coefficient quantifier matrix rows must be nonempty')
            if width is None:
                width = len(parsed)
            elif len(parsed) != width:
                raise ValueError('coefficient quantifier matrix rows must have equal width')
            rows.append(parsed)
        object.__setattr__(self, 'a_quantifier_matrix', tuple(rows))
        object.__setattr__(
            self, 'b_quantifiers', _validate_quantifiers(self.b_quantifiers, 'beta')
        )

    @property
    def shape(self) -> Tuple[int, int]:
        """Shape ``(m, n)`` of the coefficient quantifier matrix."""
        return len(self.a_quantifier_matrix), len(self.a_quantifier_matrix[0])

    @property
    def is_column_uniform(self) -> bool:
        """Whether the matrix collapses to a column quantifier vector."""
        columns = self.shape[1]
        return all(
            all(row[column] == self.a_quantifier_matrix[0][column] for row in self.a_quantifier_matrix)
            for column in range(columns)
        )

    def column_quantifiers(self) -> Tuple[str, ...]:
        """Column vector, valid only when :attr:`is_column_uniform` holds."""
        if not self.is_column_uniform:
            raise ValueError('quantifier matrix is not constant by column')
        return self.a_quantifier_matrix[0]

    def __str__(self) -> str:
        matrix = '; '.join(
            ' '.join(quantifier_symbol(value) for value in row)
            for row in self.a_quantifier_matrix
        )
        rhs = ' '.join(quantifier_symbol(value) for value in self.b_quantifiers)
        return f'[{matrix}] / {rhs}'


AEQuantifierDistribution = Union['AEUncertaintyDistribution', 'AEMatrixQuantifierDistribution']


@dataclass(frozen=True)
class AEDecomposition:
    """Disjoint interval decomposition (4.15)--(4.16) of a linear system."""

    a_forall: object
    a_exists: object
    b_forall: object
    b_exists: object

    @property
    def is_disjoint(self) -> bool:
        """Whether corresponding pieces are disjoint as in (4.15)--(4.16)."""
        pairs = (
            (self.a_forall, self.a_exists),
            (self.b_forall, self.b_exists),
        )
        return all(
            bool(np.all(np.isclose(first.a * second.a, 0.0)))
            and bool(np.all(np.isclose(first.b * second.b, 0.0)))
            for first, second in pairs
        )

    def reconstructs(
        self, matrix: object, right_hand_side: object, tolerance: float = 1e-12
    ) -> bool:
        """Check that the three decompositions rebuild the original system."""
        interval_matrix = as_interval_matrix(matrix)
        interval_rhs = as_interval_vector(right_hand_side)
        if interval_rhs.shape[0] != interval_matrix.shape[0]:
            return False
        tests = (
            (self.a_forall.a + self.a_exists.a, interval_matrix.a),
            (self.a_forall.b + self.a_exists.b, interval_matrix.b),
            (self.b_forall.a + self.b_exists.a, interval_rhs.a),
            (self.b_forall.b + self.b_exists.b, interval_rhs.b),
        )
        return all(
            bool(np.all(np.abs(first - second) <= tolerance))
            for first, second in tests
        )


def ae_distribution_from_index_sets(
    forall_a_indices: Sequence[int],
    forall_b_indices: Sequence[int],
    a_dimension: int,
    b_dimension: int,
) -> AEUncertaintyDistribution:
    """Build quantifier vectors from index partitions (4.13)--(4.14)."""
    for indices, dimension, name in (
        (forall_a_indices, a_dimension, 'a'),
        (forall_b_indices, b_dimension, 'b'),
    ):
        for index in indices:
            if index < 0 or index >= dimension:
                raise ValueError(f'{name} index outside the parameter vector')
        if len(set(indices)) != len(tuple(indices)):
            raise ValueError(f'{name} index partition contains duplicates')

    forall_a = set(int(index) for index in forall_a_indices)
    forall_b = set(int(index) for index in forall_b_indices)
    return AEUncertaintyDistribution(
        tuple(FOR_ALL if i in forall_a else EXISTS for i in range(a_dimension)),
        tuple(FOR_ALL if i in forall_b else EXISTS for i in range(b_dimension)),
    )


def ae_distribution_from_kind(
    kind: str, a_dimension: int, b_dimension: int
) -> AEUncertaintyDistribution:
    """Build the quantifier vectors of a classical solution-set kind."""
    if kind == UNITED_SOLUTION_SET:
        quantifiers = EXISTS
        a_forall, b_forall = (), ()
    elif kind == TOLERANCE_SOLUTION_SET:
        a_forall = tuple(range(a_dimension))
        b_forall = ()
        quantifiers = FOR_ALL
    elif kind == CONTROLLED_SOLUTION_SET:
        a_forall = ()
        b_forall = tuple(range(b_dimension))
        quantifiers = FOR_ALL
    else:
        raise ValueError(f'unsupported solution-set kind: {kind}')
    return ae_distribution_from_index_sets(a_forall, b_forall, a_dimension, b_dimension)


def ae_distribution_from_matrix_quantifiers(
    a_quantifier_matrix: Sequence[Sequence[str]],
    b_quantifiers: Sequence[str],
) -> AEMatrixQuantifierDistribution:
    """Build definition 5.2.1 data from a quantifier matrix and rhs vector."""
    return AEMatrixQuantifierDistribution(
        tuple(tuple(row) for row in a_quantifier_matrix), tuple(b_quantifiers)
    )


def split_ae_parameters(
    matrix: object,
    right_hand_side: object,
    distribution: AEQuantifierDistribution,
) -> AEDecomposition:
    """Split ``A`` and ``b`` into their universal and existential parts."""
    interval_matrix = as_interval_matrix(matrix)
    rhs_values = as_interval_vector(right_hand_side)
    rows, columns = interval_matrix.shape

    matrix_quantifiers = getattr(distribution, 'a_quantifier_matrix', None)
    if matrix_quantifiers is None:
        if columns != len(distribution.a_quantifiers):
            raise ValueError('coefficient quantifiers do not match the matrix columns')
        quantifier_rows = tuple(distribution.a_quantifiers for _ in range(rows))
    else:
        if len(matrix_quantifiers) != rows or any(
            len(row) != columns for row in matrix_quantifiers
        ):
            raise ValueError('coefficient quantifier matrix does not match the matrix shape')
        quantifier_rows = tuple(tuple(row) for row in matrix_quantifiers)
    if rhs_values.shape[0] != len(distribution.b_quantifiers):
        raise ValueError('right-hand-side quantifiers do not match the vector')

    a_forall_values = np.empty((rows, columns), dtype=object)
    a_exists_values = np.empty((rows, columns), dtype=object)
    for row in range(rows):
        for column in range(columns):
            quantifier = quantifier_rows[row][column]
            value = interval_matrix[row, column]
            zero = Interval(0, 0)
            a_forall_values[row, column] = value if quantifier == FOR_ALL else zero
            a_exists_values[row, column] = zero if quantifier == FOR_ALL else value

    b_forall_values = np.empty(rhs_values.shape[0], dtype=object)
    b_exists_values = np.empty(rhs_values.shape[0], dtype=object)
    for index, quantifier in enumerate(distribution.b_quantifiers):
        value = rhs_values[index]
        zero = Interval(0, 0)
        b_forall_values[index] = value if quantifier == FOR_ALL else zero
        b_exists_values[index] = zero if quantifier == FOR_ALL else value

    return AEDecomposition(
        asinterval(a_forall_values),
        asinterval(a_exists_values),
        asinterval(b_forall_values),
        asinterval(b_exists_values),
    )
