"""Finite constructive certificates for the remaining parts of Shary chapter 12.

Earlier steps already cover §§12.3–12.6 (SubDiff1/SubDiff2 and the narrowness
condition (12.59)) and the classical Jacobi/Gauss-Seidel splittings of §12.7a.
This module closes the constructive gaps:

* §12.1 — the scalar formal equation and triangular back/forward substitution;
* §12.2 — the standard embedding, sign-block matrices, absolute regularity and
  the exact formal solution of a point matrix system;
* §12.7 — floor/ceil point splittings (including ARSplit), the spectral bound
  ``rho(|V| |H|_e) < 1`` of theorem 12.7.2, and the mignitude permutation
  preprocessing of §12.7в.

No general convergence theorem is asserted without its hypotheses.  Splitting
certificates check the distributive decomposition on explicit Kaucher
witnesses; convergence claims additionally require the theorem 12.7.2 bound.
The book's printed (12.90) reads ``H = ⌈C⌉ − G`` with ``G = ⌈C⌉``; that is a
typo.  Here ``H = C − G`` is used, which is the only choice consistent with
(12.83), (12.88) and the dual rule (12.89).
"""

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import numpy as np

from ..kernel.interval_arithmetics import KaucherArithmetic
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval
from .formal_kaucher import (
    as_interval_vector,
    as_kaucher_interval,
    inner_division,
    inner_subtraction,
    zero_outside_projection,
)
from .regularity import as_interval_matrix, spectral_radius_upper_bound
from .subdiff_certificates import SUBDIFF2_INTERNAL, formal_residual_certificate, interval_bounds


__all__ = [
    'FLOOR_SPLITTING',
    'CEIL_SPLITTING',
    'POINT_SPLITTING_STRATEGIES',
    'SCALAR_DIVISOR_EXCLUDES_ZERO',
    'SCALAR_ZERO_RHS_WITNESS',
    'SCALAR_NECESSARY_CONDITION_FAILED',
    'SCALAR_INCONCLUSIVE',
    'ScalarFormalSolution',
    'TriangularSubstitutionCertificate',
    'AbsoluteRegularityCertificate',
    'PointMatrixFormalSolution',
    'PointSplittingCertificate',
    'PointSplittingResult',
    'DiagonalPermutationCertificate',
    'standard_embedding',
    'inverse_standard_embedding',
    'sign_block_matrix',
    'absolute_regularity_certificate',
    'scalar_formal_solution',
    'triangular_formal_solution',
    'point_matrix_formal_solution',
    'nearest_zero_endpoint',
    'farthest_zero_endpoint',
    'point_splitting_matrices',
    'point_splitting_certificate',
    'point_splitting_iteration',
    'diagonal_permutation_certificate',
    'preprocess_diagonal_system',
]


FLOOR_SPLITTING = 'floor'
CEIL_SPLITTING = 'ceil'
POINT_SPLITTING_STRATEGIES = (FLOOR_SPLITTING, CEIL_SPLITTING)

SCALAR_DIVISOR_EXCLUDES_ZERO = 'divisor projection excludes zero'
SCALAR_ZERO_RHS_WITNESS = 'zero right-hand side witness'
SCALAR_NECESSARY_CONDITION_FAILED = 'necessary zero condition failed'
SCALAR_INCONCLUSIVE = 'inconclusive zero divisor case'


@dataclass(frozen=True)
class ScalarFormalSolution:
    """The §12.1 scalar equation ``c x = d`` with explicit solvability status."""

    candidate: Optional[object]
    residual: float
    reason: str
    is_solved: bool
    is_unique_certified: bool


@dataclass(frozen=True)
class TriangularSubstitutionCertificate:
    """Back/forward substitution for a triangular formal system from §12.1."""

    orientation: str
    is_triangular: bool
    diagonal_admissible: bool
    candidate: Optional[object]
    residual: Optional[float]
    substitutions: int
    reason: str
    is_solved: bool
    is_unique_certified: bool


@dataclass(frozen=True)
class AbsoluteRegularityCertificate:
    """Theorem 12.2.2 tests for a point matrix ``Q``."""

    point_matrix: np.ndarray
    sign_block_matrix: np.ndarray
    determinant: float
    absolute_determinant: float
    sign_block_determinant: float
    determinant_identity_gap: float
    tolerance: float

    @property
    def is_regular(self) -> bool:
        return bool(self.determinant > self.tolerance)

    @property
    def is_absolutely_regular(self) -> bool:
        return bool(
            self.is_regular
            and self.absolute_determinant > self.tolerance
            and self.sign_block_determinant > self.tolerance
        )


@dataclass(frozen=True)
class PointMatrixFormalSolution:
    """Exact formal solution of ``Ax = b`` for absolutely regular point ``A``."""

    candidate: Optional[object]
    regularity: AbsoluteRegularityCertificate
    residual: Optional[object]
    markov_gap: float
    is_solved: bool
    markov_verified: bool


@dataclass(frozen=True)
class PointSplittingCertificate:
    """Splitting and theorem 12.7.2 contraction data for a point splitting."""

    strategy: str
    point_part: np.ndarray
    remainder: object
    regularity: AbsoluteRegularityCertificate
    embedding_inverse: np.ndarray
    distribution_witnesses: int
    distribution_failures: int
    iteration_matrix_bound: float
    tolerance: float

    @property
    def is_distribution_certified(self) -> bool:
        return bool(self.distribution_witnesses and not self.distribution_failures)

    @property
    def is_convergence_certified(self) -> bool:
        return bool(
            self.is_distribution_certified
            and self.regularity.is_absolutely_regular
            and np.isfinite(self.iteration_matrix_bound)
            and self.iteration_matrix_bound < 1.0
        )


@dataclass(frozen=True)
class PointSplittingResult:
    """Result of the point-splitting iteration with its residual certificate."""

    certificate: PointSplittingCertificate
    solution: Optional[object]
    residual: Optional[object]
    iterations: int
    converged: bool
    is_certified: bool


@dataclass(frozen=True)
class DiagonalPermutationCertificate:
    """Mignitude preprocessing of §12.7в as a row permutation."""

    permutation: Tuple[int, ...]
    permuted_matrix: object
    permuted_rhs: object
    diagonal_mignitudes: np.ndarray
    min_diagonal_mignitude: float
    admissible: bool
    optimal_certified: bool
    nodes_visited: int
    tolerance: float

    @property
    def is_preprocessing_certified(self) -> bool:
        return bool(self.admissible and self.optimal_certified)


def _validate_tolerance(tolerance: float) -> None:
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')


def _kaucher_bounds(value: object) -> np.ndarray:
    """Return endpoint pairs in Kaucher order without sorting them."""
    return interval_bounds(as_kaucher_interval(value))


def _residual_magnitude(residual: object) -> float:
    bounds = _kaucher_bounds(residual)
    return float(np.max(np.abs(bounds)))


def _zero_kaucher() -> KaucherArithmetic:
    return KaucherArithmetic(0.0, 0.0)


def standard_embedding(vector: object) -> np.ndarray:
    """Apply the standard embedding ``sti`` of (12.16) to an interval vector."""
    bounds = interval_bounds(as_interval_vector(vector))
    return np.concatenate((-bounds[:, 0], bounds[:, 1]))


def inverse_standard_embedding(coordinates: Sequence[float]) -> object:
    """Invert ``sti`` from (12.16), preserving improper intervals."""
    embedded = np.asarray(coordinates, dtype=np.float64).reshape(-1)
    if embedded.size % 2:
        raise ValueError('embedded coordinates must have even length')
    dimension = embedded.size // 2
    return Interval(
        -embedded[:dimension].copy(), embedded[dimension:].copy(), sortQ=False
    )


def sign_block_matrix(point_matrix: object) -> np.ndarray:
    """Build the nonnegative sign-block matrix ``Q^e`` of (12.18)."""
    if hasattr(point_matrix, 'mid'):
        point_matrix = point_matrix.mid
    point = np.asarray(point_matrix, dtype=np.float64)
    if point.ndim != 2 or point.shape[0] != point.shape[1]:
        raise ValueError('sign-block construction requires a square point matrix')
    positive = np.maximum(point, 0.0)
    negative = np.maximum(-point, 0.0)
    return np.block([[positive, negative], [negative, positive]])


def absolute_regularity_certificate(
    matrix: object,
    tolerance: float = 1e-12,
) -> AbsoluteRegularityCertificate:
    """Check theorem 12.2.2 condition (в) for a point matrix."""
    _validate_tolerance(tolerance)
    if hasattr(matrix, 'mid'):
        point = np.asarray(matrix.mid, dtype=np.float64)
    else:
        point = np.asarray(matrix, dtype=np.float64)
    sign_block = sign_block_matrix(point)
    determinant = float(abs(np.linalg.det(point)))
    absolute_determinant = float(abs(np.linalg.det(np.abs(point))))
    sign_determinant = float(abs(np.linalg.det(sign_block)))
    return AbsoluteRegularityCertificate(
        point_matrix=point,
        sign_block_matrix=sign_block,
        determinant=determinant,
        absolute_determinant=absolute_determinant,
        sign_block_determinant=sign_determinant,
        determinant_identity_gap=float(
            abs(sign_determinant - determinant * absolute_determinant)
        ),
        tolerance=tolerance,
    )


def scalar_formal_solution(
    divisor: object,
    right_hand_side: object,
    tolerance: float = 1e-12,
) -> ScalarFormalSolution:
    """Solve the §12.1 equation ``c x = d`` with honest solvability status."""
    _validate_tolerance(tolerance)
    divisor_kaucher = as_kaucher_interval(divisor)
    rhs_kaucher = as_kaucher_interval(right_hand_side)
    if zero_outside_projection(divisor_kaucher):
        candidate = inner_division(rhs_kaucher, divisor_kaucher)
        residual = _residual_magnitude(
            inner_subtraction(divisor_kaucher * candidate, rhs_kaucher)
        )
        return ScalarFormalSolution(
            candidate=candidate,
            residual=residual,
            reason=SCALAR_DIVISOR_EXCLUDES_ZERO,
            is_solved=bool(residual <= tolerance),
            is_unique_certified=bool(residual <= tolerance),
        )
    if not zero_outside_projection(rhs_kaucher):
        rhs_bounds = _kaucher_bounds(rhs_kaucher)[0]
        if rhs_bounds[0] == 0.0 and rhs_bounds[1] == 0.0:
            candidate = _zero_kaucher()
            residual = _residual_magnitude(
                inner_subtraction(divisor_kaucher * candidate, rhs_kaucher)
            )
            return ScalarFormalSolution(
                candidate=candidate,
                residual=residual,
                reason=SCALAR_ZERO_RHS_WITNESS,
                is_solved=bool(residual <= tolerance),
                is_unique_certified=False,
            )
        return ScalarFormalSolution(
            candidate=None,
            residual=float('inf'),
            reason=SCALAR_INCONCLUSIVE,
            is_solved=False,
            is_unique_certified=False,
        )
    return ScalarFormalSolution(
        candidate=None,
        residual=float('inf'),
        reason=SCALAR_NECESSARY_CONDITION_FAILED,
        is_solved=False,
        is_unique_certified=False,
    )


def triangular_formal_solution(
    matrix: object,
    right_hand_side: object,
    orientation: str = 'upper',
    tolerance: float = 1e-12,
) -> TriangularSubstitutionCertificate:
    """Apply the §12.1 substitution with Kaucher ``⊖`` and ``⊘`` operations."""
    _validate_tolerance(tolerance)
    if orientation not in ('upper', 'lower'):
        raise ValueError('orientation must be "upper" or "lower"')
    interval_matrix = as_interval_matrix(matrix)
    rhs = as_interval_vector(right_hand_side)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('triangular substitution requires a square matrix')
    if rhs.shape[0] != interval_matrix.shape[0]:
        raise ValueError('right-hand side dimension must match the matrix order')

    bounds = interval_bounds(interval_matrix)
    dimension = bounds.shape[0]
    forbidden = np.tril_indices(dimension, -1) if orientation == 'upper' else np.triu_indices(dimension, 1)
    is_triangular = bool(
        np.all(bounds[forbidden] == 0.0)
    )
    if not is_triangular:
        return TriangularSubstitutionCertificate(
            orientation=orientation,
            is_triangular=False,
            diagonal_admissible=False,
            candidate=None,
            residual=None,
            substitutions=0,
            reason=f'matrix is not {orientation} triangular',
            is_solved=False,
            is_unique_certified=False,
        )

    kaucher_matrix = as_kaucher_interval(interval_matrix)
    kaucher_rhs = as_kaucher_interval(rhs)
    components: List[KaucherArithmetic] = [_zero_kaucher() for _ in range(dimension)]
    row_order = range(dimension - 1, -1, -1) if orientation == 'upper' else range(dimension)
    completed = 0
    for row in row_order:
        diagonal = kaucher_matrix[row, row]
        if not zero_outside_projection(diagonal):
            return TriangularSubstitutionCertificate(
                orientation=orientation,
                is_triangular=True,
                diagonal_admissible=False,
                candidate=None,
                residual=None,
                substitutions=completed,
                reason='a diagonal projection contains zero',
                is_solved=False,
                is_unique_certified=False,
            )
        neighbours = (
            range(row + 1, dimension) if orientation == 'upper' else range(row)
        )
        contribution = _zero_kaucher()
        for column in neighbours:
            contribution = contribution + kaucher_matrix[row, column] * components[column]
        numerator = inner_subtraction(kaucher_rhs[row], contribution)
        components[row] = inner_division(numerator, diagonal)
        completed += 1

    candidate = asinterval(np.array(components, dtype=object))
    residual = formal_residual_certificate(
        interval_matrix, rhs, candidate, tolerance, SUBDIFF2_INTERNAL
    )
    return TriangularSubstitutionCertificate(
        orientation=orientation,
        is_triangular=True,
        diagonal_admissible=True,
        candidate=candidate,
        residual=residual.max_abs,
        substitutions=dimension,
        reason='all diagonal projections exclude zero',
        is_solved=bool(residual.is_zero),
        is_unique_certified=bool(residual.is_zero),
    )


def point_matrix_formal_solution(
    matrix: object,
    right_hand_side: object,
    tolerance: float = 1e-12,
) -> PointMatrixFormalSolution:
    """Solve point-matrix systems by the exact embedding inverse (12.24)."""
    _validate_tolerance(tolerance)
    interval_matrix = as_interval_matrix(matrix)
    rhs = as_interval_vector(right_hand_side)
    matrix_bounds = interval_bounds(interval_matrix)
    if not np.all(matrix_bounds[..., 0] == matrix_bounds[..., 1]):
        raise ValueError('point matrix solution requires a point matrix')
    if interval_matrix.shape[0] != interval_matrix.shape[1] or rhs.shape[0] != interval_matrix.shape[0]:
        raise ValueError('matrix and right-hand side dimensions must agree')
    regularity = absolute_regularity_certificate(interval_matrix, tolerance)
    if not regularity.is_absolutely_regular:
        return PointMatrixFormalSolution(
            candidate=None,
            regularity=regularity,
            residual=None,
            markov_gap=float('inf'),
            is_solved=False,
            markov_verified=False,
        )

    embedded_rhs = standard_embedding(as_kaucher_interval(rhs))
    embedded_solution = np.linalg.solve(regularity.sign_block_matrix, embedded_rhs)
    candidate = inverse_standard_embedding(embedded_solution)
    residual = formal_residual_certificate(
        interval_matrix, rhs, candidate, tolerance, SUBDIFF2_INTERNAL
    )

    candidate_bounds = _kaucher_bounds(as_kaucher_interval(candidate))
    rhs_bounds = _kaucher_bounds(as_kaucher_interval(rhs))
    midpoint = 0.5 * (candidate_bounds[:, 0] + candidate_bounds[:, 1])
    radius = 0.5 * (candidate_bounds[:, 1] - candidate_bounds[:, 0])
    rhs_midpoint = 0.5 * (rhs_bounds[:, 0] + rhs_bounds[:, 1])
    rhs_radius = 0.5 * (rhs_bounds[:, 1] - rhs_bounds[:, 0])
    point = regularity.point_matrix
    midpoint_gap = float(np.max(np.abs(point @ midpoint - rhs_midpoint)))
    radius_gap = float(np.max(np.abs(np.abs(point) @ radius - rhs_radius)))
    markov_gap = max(midpoint_gap, radius_gap)
    return PointMatrixFormalSolution(
        candidate=candidate,
        regularity=regularity,
        residual=residual.residual,
        markov_gap=markov_gap,
        is_solved=bool(residual.is_zero),
        markov_verified=bool(markov_gap <= tolerance),
    )


def nearest_zero_endpoint(value: object) -> float:
    """Return ``⌊a⌋`` from definition 12.7.2 for one interval."""
    bounds = _kaucher_bounds(value)[0]
    lower, upper = float(bounds[0]), float(bounds[1])
    if lower <= 0.0 <= upper:
        return 0.0
    if lower > 0.0:
        return min(lower, upper)
    return max(lower, upper)


def farthest_zero_endpoint(value: object) -> float:
    """Return ``⌈a⌉`` from definition 12.7.3 for one interval."""
    bounds = _kaucher_bounds(value)[0]
    lower, upper = float(bounds[0]), float(bounds[1])
    if lower <= 0.0 <= upper:
        return 0.0
    if lower > 0.0:
        return max(lower, upper)
    return min(lower, upper)


def _point_part_and_remainder(matrix: object, strategy: str):
    bounds = interval_bounds(as_interval_matrix(matrix))
    selector = nearest_zero_endpoint if strategy == FLOOR_SPLITTING else farthest_zero_endpoint
    point_part = np.array(
        [[selector(Interval(bounds[row, column, 0], bounds[row, column, 1], sortQ=False))
          for column in range(bounds.shape[1])]
         for row in range(bounds.shape[0])],
        dtype=np.float64,
    )
    remainder = Interval(
        bounds[..., 0] - point_part, bounds[..., 1] - point_part, sortQ=False
    )
    return point_part, remainder


def point_splitting_matrices(matrix: object, strategy: str = CEIL_SPLITTING):
    """Return the point part ``G`` and the interval remainder ``H = C − G``."""
    if strategy not in POINT_SPLITTING_STRATEGIES:
        raise ValueError(f'unknown point splitting strategy: {strategy}')
    return _point_part_and_remainder(as_interval_matrix(matrix), strategy)


def _remainder_action(
    remainder: object,
    point_part: np.ndarray,
    vector: object,
    strategy: str,
) -> object:
    """Evaluate ``H(x)`` from (12.86) or (12.89) in Kaucher arithmetic."""
    remainder_bounds = interval_bounds(remainder)
    kaucher_vector = as_kaucher_interval(vector)
    dimension = point_part.shape[0]
    output = []
    for row in range(dimension):
        accumulator = _zero_kaucher()
        for column in range(dimension):
            term = KaucherArithmetic(
                float(remainder_bounds[row, column, 0]),
                float(remainder_bounds[row, column, 1]),
            )
            factor = kaucher_vector[column]
            if strategy == CEIL_SPLITTING and point_part[row, column] != 0.0:
                factor = factor.dual
            accumulator = accumulator + term * factor
        output.append(accumulator)
    return asinterval(np.array(output, dtype=object))


def _distribution_witnesses(dimension: int) -> List[object]:
    patterns = (
        ((-2.0, 1.0), (3.0, 5.0)),
        ((1.0, -2.0), (-1.0, -3.0)),
        ((-1.0, 1.0), (0.0, 2.0)),
    )
    witnesses = []
    for pattern in patterns:
        lower = np.array([pattern[index % 2][0] for index in range(dimension)])
        upper = np.array([pattern[index % 2][1] for index in range(dimension)])
        witnesses.append(Interval(lower, upper, sortQ=False))
    return witnesses


def point_splitting_certificate(
    matrix: object,
    strategy: str = CEIL_SPLITTING,
    tolerance: float = 1e-12,
) -> PointSplittingCertificate:
    """Build a point splitting and check its decomposition and contraction."""
    _validate_tolerance(tolerance)
    if strategy not in POINT_SPLITTING_STRATEGIES:
        raise ValueError(f'unknown point splitting strategy: {strategy}')
    interval_matrix = as_interval_matrix(matrix)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('point splitting requires a square matrix')
    point_part, remainder = _point_part_and_remainder(interval_matrix, strategy)
    regularity = absolute_regularity_certificate(point_part, tolerance)
    if not regularity.is_absolutely_regular:
        return PointSplittingCertificate(
            strategy=strategy,
            point_part=point_part,
            remainder=remainder,
            regularity=regularity,
            embedding_inverse=np.full((2 * interval_matrix.shape[0],) * 2, np.inf),
            distribution_witnesses=0,
            distribution_failures=0,
            iteration_matrix_bound=float('inf'),
            tolerance=tolerance,
        )

    embedding_inverse = np.linalg.inv(regularity.sign_block_matrix)
    kaucher_matrix = as_kaucher_interval(interval_matrix)
    kaucher_point = as_kaucher_interval(asinterval(point_part))
    failures = 0
    witnesses = _distribution_witnesses(interval_matrix.shape[0])
    witness_count = len(witnesses)
    for witness in witnesses:
        kaucher_witness = as_kaucher_interval(witness)
        direct = _kaucher_bounds(kaucher_matrix @ kaucher_witness)
        split = _kaucher_bounds(
            kaucher_point @ kaucher_witness + _remainder_action(
                remainder, point_part, kaucher_witness, strategy
            )
        )
        if not np.allclose(direct, split, atol=tolerance, rtol=0.0):
            failures += 1

    remainder_magnitude = np.abs(interval_bounds(remainder)).max(axis=2)
    extended_remainder = np.block([
        [remainder_magnitude, np.zeros_like(remainder_magnitude)],
        [np.zeros_like(remainder_magnitude), remainder_magnitude],
    ])
    iteration_matrix = np.abs(embedding_inverse) @ extended_remainder
    bound = spectral_radius_upper_bound(iteration_matrix, tolerance=tolerance)
    return PointSplittingCertificate(
        strategy=strategy,
        point_part=point_part,
        remainder=remainder,
        regularity=regularity,
        embedding_inverse=embedding_inverse,
        distribution_witnesses=witness_count,
        distribution_failures=failures,
        iteration_matrix_bound=bound,
        tolerance=tolerance,
    )


def point_splitting_iteration(
    matrix: object,
    right_hand_side: object,
    strategy: str = CEIL_SPLITTING,
    initial_guess: object = None,
    tolerance: float = 1e-12,
    maxiter: int = 100,
) -> PointSplittingResult:
    """Iterate (12.86) or (12.91) and certify the resulting Kaucher residual."""
    _validate_tolerance(tolerance)
    if maxiter < 0:
        raise ValueError('maxiter must be nonnegative')
    certificate = point_splitting_certificate(matrix, strategy, tolerance)
    interval_matrix = as_interval_matrix(matrix)
    rhs = as_interval_vector(right_hand_side)
    if rhs.shape[0] != interval_matrix.shape[0]:
        raise ValueError('right-hand side dimension must match the matrix order')
    if not certificate.is_distribution_certified or not certificate.regularity.is_absolutely_regular:
        return PointSplittingResult(
            certificate=certificate,
            solution=None,
            residual=None,
            iterations=0,
            converged=False,
            is_certified=False,
        )

    kaucher_rhs = as_kaucher_interval(rhs)
    if initial_guess is None:
        initial_guess = asinterval(np.zeros(interval_matrix.shape[0]))
    current = as_kaucher_interval(initial_guess)
    separation = float('inf')
    for iteration in range(1, maxiter + 1):
        remainder_term = _remainder_action(
            certificate.remainder, certificate.point_part, current, strategy
        )
        conditioned_rhs = standard_embedding(inner_subtraction(kaucher_rhs, remainder_term))
        embedded_next = certificate.embedding_inverse @ conditioned_rhs
        next_solution = inverse_standard_embedding(embedded_next)
        separation = _residual_magnitude(
            inner_subtraction(as_kaucher_interval(next_solution), current)
        )
        current = as_kaucher_interval(next_solution)
        if separation <= tolerance:
            break

    residual = formal_residual_certificate(
        interval_matrix, rhs, current, tolerance, SUBDIFF2_INTERNAL
    )
    is_certified = bool(
        residual.is_zero
        and certificate.is_convergence_certified
        and separation <= tolerance
    )
    return PointSplittingResult(
        certificate=certificate,
        solution=current,
        residual=residual.residual,
        iterations=iteration if maxiter else 0,
        converged=bool(separation <= tolerance),
        is_certified=is_certified,
    )


def diagonal_permutation_certificate(
    matrix: object,
    right_hand_side: object = None,
    tolerance: float = 1e-12,
    max_nodes: int = 20000,
) -> DiagonalPermutationCertificate:
    """Search for the maximin mignitude diagonal from §12.7в."""
    _validate_tolerance(tolerance)
    if max_nodes < 1:
        raise ValueError('max_nodes must be positive')
    interval_matrix = as_interval_matrix(matrix)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('permutation preprocessing requires a square matrix')
    rhs = None if right_hand_side is None else as_interval_vector(right_hand_side)
    if rhs is not None and rhs.shape[0] != interval_matrix.shape[0]:
        raise ValueError('right-hand side dimension must match the matrix order')

    bounds = interval_bounds(interval_matrix)
    dimension = bounds.shape[0]
    mignitudes = np.empty((dimension, dimension))
    for row in range(dimension):
        for column in range(dimension):
            mignitudes[row, column] = nearest_zero_endpoint(
                Interval(bounds[row, column, 0], bounds[row, column, 1], sortQ=False)
            )
    ordered_rows = [
        sorted(range(dimension), key=lambda row: -mignitudes[row, column])
        for column in range(dimension)
    ]

    best_permutation: Optional[Tuple[int, ...]] = None
    best_scores: Optional[Tuple[float, ...]] = None
    visited = 0
    exhausted = True

    def record(permutation: Tuple[int, ...], scores: Tuple[float, ...]) -> None:
        nonlocal best_permutation, best_scores
        key = (min(scores), scores)
        best_key = (
            (min(best_scores), best_scores)
            if best_scores is not None else (-float('inf'), ())
        )
        if key > best_key:
            best_permutation, best_scores = permutation, scores

    def search(column: int, used: Tuple[int, ...], scores: Tuple[float, ...]) -> None:
        nonlocal visited, exhausted
        if visited >= max_nodes:
            exhausted = False
            return
        visited += 1
        if column == dimension:
            record(tuple(used), scores)
            return
        for row in ordered_rows[column]:
            if row in used:
                continue
            search(
                column + 1,
                used + (row,),
                scores + (float(mignitudes[row, column]),),
            )

    search(0, (), ())
    if best_permutation is None:
        raise ValueError('no row permutation exists')
    permutation = best_permutation
    diagonal = np.array([mignitudes[permutation[column], column] for column in range(dimension)])
    permuted_matrix = interval_matrix[np.array(permutation, dtype=int), :]
    permuted_rhs = None if rhs is None else rhs[np.array(permutation, dtype=int)]
    min_diagonal = float(np.min(diagonal))
    return DiagonalPermutationCertificate(
        permutation=permutation,
        permuted_matrix=permuted_matrix,
        permuted_rhs=permuted_rhs,
        diagonal_mignitudes=diagonal,
        min_diagonal_mignitude=min_diagonal,
        admissible=bool(min_diagonal > tolerance),
        optimal_certified=exhausted,
        nodes_visited=visited,
        tolerance=tolerance,
    )


def preprocess_diagonal_system(
    matrix: object,
    right_hand_side: object,
    tolerance: float = 1e-12,
    max_nodes: int = 20000,
) -> DiagonalPermutationCertificate:
    """Prepare a system whose diagonal projections are mignitude-bounded."""
    return diagonal_permutation_certificate(
        matrix, right_hand_side, tolerance=tolerance, max_nodes=max_nodes
    )
