"""Oettli predicates, Rohn orthant enumeration and Jansson stop guarantees."""

from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import product
from typing import List, Optional, Tuple

import cvxopt
import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.proof_carrying import CERTIFICATE_CHECKER_VERSION
from ..kernel.proof_carrying import OETTLI_MEMBERSHIP_CLAIM
from ..kernel.proof_carrying import ORTHANT_CELL_CLAIM, CELL_ENUMERATION_CLAIM
from ..kernel.proof_carrying import Certificate, canonical_digest
from ..kernel.proof_carrying import check_oettli_proof
from ..kernel.proof_carrying import check_rohn_cell_proof
from ..kernel.proof_carrying import check_jansson_guarantee_proof
from ..kernel.proof_carrying import check_certificate_by_trusted_base
from ..kernel.real_intervals import ARITHMETICS, Interval
from .regularity import as_interval_matrix


UNITED_SOLUTION_SET = 'united'
TOLERANCE_SOLUTION_SET = 'tolerance'
CONTROLLED_SOLUTION_SET = 'controlled'
AE_SOLUTION_SET = 'ae'
SOLUTION_SET_KINDS = (
    UNITED_SOLUTION_SET,
    TOLERANCE_SOLUTION_SET,
    CONTROLLED_SOLUTION_SET,
    AE_SOLUTION_SET,
)
OETTLI_SOLUTION_SET_KINDS = (
    UNITED_SOLUTION_SET,
    TOLERANCE_SOLUTION_SET,
    CONTROLLED_SOLUTION_SET,
)

cvxopt.solvers.options['show_progress'] = False


@dataclass(frozen=True)
class OrthantCell:
    """One sign-pattern cell of an interval linear solution set."""

    sign_pattern: Tuple[int, ...]
    enclosure: object
    is_feasible: bool
    is_decided: bool


@dataclass(frozen=True)
class RohnEnumerationResult:
    """Cells discovered by orthant enumeration with an exhaustiveness flag."""

    cells: List[OrthantCell]
    solution_set_kind: str
    is_exhaustive: bool
    dimension: int
    total_orthants: int


@dataclass(frozen=True)
class JanssonGuarantee:
    """Distinction between safe interruption and complete enumeration."""

    is_sequentially_guaranteed: bool
    is_finally_guaranteed: bool
    processed_cells: int
    total_cells: int


@dataclass(frozen=True)
class RohnCellCertificate(Certificate):
    """Proof-carrying feasibility decision for one Rohn orthant cell.

    The checker validates a rational point witness or a Fourier--Motzkin trace
    that derives a contradiction. The interval ``enclosure`` is produced by the
    floating-point LP routine and is carried for compatibility; it is not part
    of the machine-checked proof.
    """

    claim: str = ORTHANT_CELL_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    sign_pattern: Tuple[int, ...] = ()
    enclosure: object = None
    is_feasible: bool = False
    is_decided: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the checker accepts the cell witness."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> object:
        """Return the report of the independent cell checker."""
        return check_certificate_by_trusted_base(self)


@dataclass(frozen=True)
class JanssonGuaranteeCertificate(Certificate):
    """Proof-carrying distinction between safe interruption and completion."""

    claim: str = CELL_ENUMERATION_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    is_sequentially_guaranteed: bool = False
    is_finally_guaranteed: bool = False
    processed_cells: int = 0
    total_cells: int = 0
    cells: Tuple[RohnCellCertificate, ...] = ()

    @property
    def is_certified(self) -> bool:
        """True only when every processed cell has a checked witness."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> object:
        """Return the report of the independent guarantee checker."""
        return check_certificate_by_trusted_base(self)


@dataclass(frozen=True)
class ProofCarryingRohnEnumeration:
    """Rohn cells with witnesses and a checked Jansson guarantee."""

    cells: List[RohnCellCertificate]
    solution_set_kind: str
    dimension: int
    total_orthants: int
    guarantee: JanssonGuaranteeCertificate


@dataclass(frozen=True)
class OettliMembershipCertificate(Certificate):
    """Proof-carrying Oettli membership result for one point."""

    claim: str = OETTLI_MEMBERSHIP_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    solution_set_kind: str = UNITED_SOLUTION_SET
    point: object = None
    left_side: object = None
    right_side: object = None
    is_member: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts the membership proof."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> object:
        """Return the full report of the independent proof checker."""
        return check_certificate_by_trusted_base(self)


def as_interval_vector(values: object) -> object:
    """Normalize a scalar interval or an interval array to a vector."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


def _exact_endpoint_matrix(interval_matrix: object):
    """Exact rational endpoint pairs of an interval matrix."""
    lower = np.asarray(interval_matrix.a, dtype=np.float64)
    upper = np.asarray(interval_matrix.b, dtype=np.float64)
    return [
        [
            (Fraction(float(lower[row, column])),
             Fraction(float(upper[row, column])))
            for column in range(lower.shape[1])
        ]
        for row in range(lower.shape[0])
    ]


def _exact_endpoint_vector(interval_vector: object):
    """Exact rational endpoint pairs of an interval vector."""
    lower = np.asarray(interval_vector.a, dtype=np.float64).reshape(-1)
    upper = np.asarray(interval_vector.b, dtype=np.float64).reshape(-1)
    return [
        (Fraction(float(lower[index])), Fraction(float(upper[index])))
        for index in range(lower.shape[0])
    ]


def numerical_system(matrix: object, right_hand_side: object):
    """Return midpoint and radius data of an interval linear system."""
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    if interval_matrix.shape[0] != interval_matrix.shape[1]:
        raise ValueError('solution-set enumeration requires a square matrix')
    if interval_rhs.shape[0] != interval_matrix.shape[0]:
        raise ValueError('right-hand side dimension must match the matrix order')
    return (
        np.asarray(interval_matrix.mid, dtype=np.float64),
        np.asarray(interval_matrix.rad, dtype=np.float64),
        np.asarray(interval_rhs.mid, dtype=np.float64),
        np.asarray(interval_rhs.rad, dtype=np.float64),
    )


def oettli_residuals(
    matrix: object,
    right_hand_side: object,
    point: object,
    solution_set_kind: str = UNITED_SOLUTION_SET,
) -> Tuple[np.ndarray, np.ndarray]:
    """Return left and right sides of the Oettli inequality at ``point``."""
    if solution_set_kind not in OETTLI_SOLUTION_SET_KINDS:
        raise ValueError(f'Oettli characterization is unavailable for {solution_set_kind}')

    center_matrix, radius_matrix, center_rhs, radius_rhs = numerical_system(
        matrix, right_hand_side
    )
    coordinates = np.asarray(point, dtype=np.float64).reshape(-1)
    if coordinates.shape[0] != center_matrix.shape[0]:
        raise ValueError('point dimension must match the matrix order')

    left_side = np.abs(center_matrix @ coordinates - center_rhs)
    absolute_point = np.abs(coordinates)
    if solution_set_kind == UNITED_SOLUTION_SET:
        right_side = radius_matrix @ absolute_point + radius_rhs
    elif solution_set_kind == TOLERANCE_SOLUTION_SET:
        right_side = radius_rhs - radius_matrix @ absolute_point
    else:
        right_side = radius_matrix @ absolute_point - radius_rhs
    return left_side, right_side


def is_united_solution(
    matrix: object,
    right_hand_side: object,
    point: object,
    tolerance: float = 1e-12,
) -> bool:
    """Check whether a point belongs to the united solution set."""
    left_side, right_side = oettli_residuals(
        matrix, right_hand_side, point, UNITED_SOLUTION_SET
    )
    return bool(np.all(left_side <= right_side + tolerance))


def is_tolerance_solution(
    matrix: object,
    right_hand_side: object,
    point: object,
    tolerance: float = 1e-12,
) -> bool:
    """Check whether a point belongs to the tolerance solution set."""
    left_side, right_side = oettli_residuals(
        matrix, right_hand_side, point, TOLERANCE_SOLUTION_SET
    )
    return bool(np.all(right_side >= -tolerance) and np.all(left_side <= right_side + tolerance))


def is_controlled_solution(
    matrix: object,
    right_hand_side: object,
    point: object,
    tolerance: float = 1e-12,
) -> bool:
    """Check whether a point belongs to the controlled solution set."""
    left_side, right_side = oettli_residuals(
        matrix, right_hand_side, point, CONTROLLED_SOLUTION_SET
    )
    return bool(np.all(right_side >= -tolerance) and np.all(left_side <= right_side + tolerance))


def oettli_membership_certificate(
    matrix: object,
    right_hand_side: object,
    point: object,
    solution_set_kind: str = UNITED_SOLUTION_SET,
    tolerance: float = 0.0,
) -> OettliMembershipCertificate:
    """Build an exact proof-carrying Oettli membership result for ``point``.

    The claim is exact set membership, so an approximate tolerance would make
    the certificate assert a weaker statement than its claim.  Numerical
    helpers below keep their tolerance parameters for backward compatibility;
    the proof-carrying path deliberately does not.
    """
    if solution_set_kind not in OETTLI_SOLUTION_SET_KINDS:
        raise ValueError(f'Oettli characterization is unavailable for {solution_set_kind}')
    if not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError('tolerance must be a nonnegative finite number')
    if tolerance != 0:
        raise ValueError('Oettli membership proof requires zero tolerance')

    # Shape validation and the numerical public residuals.
    numerical_system(matrix, right_hand_side)
    coordinates = np.asarray(point, dtype=np.float64).reshape(-1)
    left_side, right_side = oettli_residuals(
        matrix, right_hand_side, coordinates, solution_set_kind
    )
    # Exact serialization: the supplied interval system is stored as rational
    # endpoint pairs, and the center/radius data are derived from it in exact
    # rational arithmetic (no binary64 midpoint rounding).
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    source_matrix = _exact_endpoint_matrix(interval_matrix)
    source_rhs = _exact_endpoint_vector(interval_rhs)
    point_fraction = [Fraction(float(value)) for value in coordinates]
    inputs = {
        'center_matrix': [
            [str((lower + upper) / 2) for lower, upper in row]
            for row in source_matrix
        ],
        'radius_matrix': [
            [str((upper - lower) / 2) for lower, upper in row]
            for row in source_matrix
        ],
        'rhs_center': [str((lower + upper) / 2) for lower, upper in source_rhs],
        'rhs_radius': [str((upper - lower) / 2) for lower, upper in source_rhs],
        'point': [str(value) for value in point_fraction],
        'source_matrix': [
            [[str(lower), str(upper)] for lower, upper in row]
            for row in source_matrix
        ],
        'source_rhs': [
            [str(lower), str(upper)] for lower, upper in source_rhs
        ],
        'solution_set_kind': solution_set_kind,
        'tolerance': float(tolerance),
    }
    proof = {
        'inputs': inputs,
        'left_side': left_side.tolist(),
        'right_side': right_side.tolist(),
    }
    if solution_set_kind == UNITED_SOLUTION_SET:
        membership = bool(np.all(left_side <= right_side + tolerance))
    else:
        membership = bool(
            np.all(right_side >= -tolerance)
            and np.all(left_side <= right_side + tolerance)
        )
    certificate = OettliMembershipCertificate(
        claim=OETTLI_MEMBERSHIP_CLAIM,
        proof=proof,
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        solution_set_kind=solution_set_kind,
        point=coordinates.copy(),
        left_side=left_side.copy(),
        right_side=right_side.copy(),
        is_member=membership,
    )
    report = check_certificate_by_trusted_base(certificate)
    verified = report.is_valid and report.claim_holds
    return replace(certificate, is_member=verified)


def orthant_constraints(
    center_matrix: np.ndarray,
    radius_matrix: np.ndarray,
    center_rhs: np.ndarray,
    radius_rhs: np.ndarray,
    sign_pattern: Tuple[int, ...],
    solution_set_kind: str,
) -> Tuple[np.ndarray, np.ndarray]:
    """Build the linear inequalities describing one Rohn orthant cell."""
    sign_diagonal = np.diag(np.asarray(sign_pattern, dtype=np.float64))

    if solution_set_kind == UNITED_SOLUTION_SET:
        upper_matrix = center_matrix - radius_matrix @ sign_diagonal
        upper_rhs = center_rhs + radius_rhs
        lower_matrix = -center_matrix - radius_matrix @ sign_diagonal
        lower_rhs = -center_rhs + radius_rhs
    elif solution_set_kind == TOLERANCE_SOLUTION_SET:
        upper_matrix = center_matrix + radius_matrix @ sign_diagonal
        upper_rhs = center_rhs + radius_rhs
        lower_matrix = -center_matrix + radius_matrix @ sign_diagonal
        lower_rhs = -center_rhs + radius_rhs
    elif solution_set_kind == CONTROLLED_SOLUTION_SET:
        upper_matrix = center_matrix - radius_matrix @ sign_diagonal
        upper_rhs = center_rhs - radius_rhs
        lower_matrix = -center_matrix - radius_matrix @ sign_diagonal
        lower_rhs = -center_rhs - radius_rhs
    else:
        raise ValueError(f'unsupported solution set kind: {solution_set_kind}')

    sign_matrix = -sign_diagonal
    sign_rhs = np.zeros(center_matrix.shape[0])
    constraint_matrix = np.vstack([upper_matrix, lower_matrix, sign_matrix])
    constraint_rhs = np.concatenate([upper_rhs, lower_rhs, sign_rhs])
    return constraint_matrix, constraint_rhs


def solve_linear_objective(
    constraint_matrix: np.ndarray,
    constraint_rhs: np.ndarray,
    objective: np.ndarray,
) -> Tuple[str, Optional[np.ndarray]]:
    """Minimize a linear objective under ``G x <= h`` with cvxopt."""
    try:
        result = cvxopt.solvers.lp(
            cvxopt.matrix(objective, tc='d'),
            cvxopt.matrix(constraint_matrix, tc='d'),
            cvxopt.matrix(constraint_rhs, tc='d'),
        )
    except (ArithmeticError, ValueError) as error:
        return 'error:' + str(error), None

    status = result['status']
    if status == 'optimal':
        return status, np.asarray(result['x']).reshape(-1).copy()
    return status, None


def orthant_enclosure(
    constraint_matrix: np.ndarray,
    constraint_rhs: np.ndarray,
    dimension: int,
) -> Tuple[Optional[object], bool, bool]:
    """Return the interval hull of one cell together with decision flags."""
    lower_bounds = []
    upper_bounds = []
    for coordinate in range(dimension):
        unit_objective = np.zeros(dimension)
        unit_objective[coordinate] = 1.0
        min_status, minimizer = solve_linear_objective(
            constraint_matrix, constraint_rhs, unit_objective
        )
        if 'infeasible' in min_status:
            return None, False, True
        min_unbounded = min_status == 'dual infeasible' or 'unbounded' in min_status
        if min_status != 'optimal' and not min_unbounded:
            return None, False, False

        unit_objective[coordinate] = -1.0
        max_status, maximizer = solve_linear_objective(
            constraint_matrix, constraint_rhs, unit_objective
        )
        if 'infeasible' in max_status:
            return None, False, True
        max_unbounded = max_status == 'dual infeasible' or 'unbounded' in max_status
        if max_status != 'optimal' and not max_unbounded:
            return None, False, False

        lower_bounds.append(
            float(minimizer[coordinate]) if min_status == 'optimal' else -np.inf
        )
        upper_bounds.append(
            float(maximizer[coordinate]) if max_status == 'optimal' else np.inf
        )

    bounds = [
        Interval(lower, upper, sortQ=False)
        for lower, upper in zip(lower_bounds, upper_bounds)
    ]
    return asinterval(bounds), True, True


def enumerate_solution_cells(
    matrix: object,
    right_hand_side: object,
    solution_set_kind: str = UNITED_SOLUTION_SET,
    max_cells: Optional[int] = None,
) -> RohnEnumerationResult:
    """Enumerate Rohn orthant cells, optionally stopping after ``max_cells``."""
    if solution_set_kind not in OETTLI_SOLUTION_SET_KINDS:
        raise ValueError(f'enumeration is unavailable for {solution_set_kind}')

    center_matrix, radius_matrix, center_rhs, radius_rhs = numerical_system(
        matrix, right_hand_side
    )
    dimension = center_matrix.shape[0]
    if dimension > 8:
        raise ValueError('orthant enumeration is limited to dimension eight')

    all_patterns = list(product((-1, 1), repeat=dimension))
    total_orthants = len(all_patterns)
    processed_limit = total_orthants if max_cells is None else max(0, int(max_cells))
    cells = []

    for sign_pattern in all_patterns[:processed_limit]:
        constraint_matrix, constraint_rhs = orthant_constraints(
            center_matrix,
            radius_matrix,
            center_rhs,
            radius_rhs,
            sign_pattern,
            solution_set_kind,
        )
        enclosure, is_feasible, is_decided = orthant_enclosure(
            constraint_matrix, constraint_rhs, dimension
        )
        cells.append(
            OrthantCell(
                sign_pattern=sign_pattern,
                enclosure=enclosure,
                is_feasible=is_feasible,
                is_decided=is_decided,
            )
        )

    return RohnEnumerationResult(
        cells=cells,
        solution_set_kind=solution_set_kind,
        is_exhaustive=len(cells) == total_orthants,
        dimension=dimension,
        total_orthants=total_orthants,
    )


def jansson_guarantee(enumeration_result: RohnEnumerationResult) -> JanssonGuarantee:
    """Report whether interruption was safe and whether enumeration is complete."""
    sequential_guarantee = all(cell.is_decided for cell in enumeration_result.cells)
    final_guarantee = (
        enumeration_result.is_exhaustive
        and sequential_guarantee
        and len(enumeration_result.cells) == enumeration_result.total_orthants
    )
    return JanssonGuarantee(
        is_sequentially_guaranteed=sequential_guarantee,
        is_finally_guaranteed=final_guarantee,
        processed_cells=len(enumeration_result.cells),
        total_cells=enumeration_result.total_orthants,
    )


def _exact_system_data(matrix: object, right_hand_side: object):
    """Return midpoint/radius data as exact rational numbers."""
    center_matrix, radius_matrix, center_rhs, radius_rhs = numerical_system(
        matrix, right_hand_side
    )
    center = [
        [Fraction(float(value)) for value in row] for row in center_matrix
    ]
    radius = [
        [Fraction(float(value)) for value in row] for row in radius_matrix
    ]
    rhs_center = [Fraction(float(value)) for value in center_rhs]
    rhs_radius = [Fraction(float(value)) for value in radius_rhs]
    return center, radius, rhs_center, rhs_radius


def _enumeration_inputs(
    matrix: object,
    right_hand_side: object,
    solution_set_kind: str,
) -> dict:
    """Serialize the exact system shared by all cell certificates."""
    center, radius, rhs_center, rhs_radius = _exact_system_data(
        matrix, right_hand_side
    )
    return {
        'center_matrix': [[str(value) for value in row] for row in center],
        'radius_matrix': [[str(value) for value in row] for row in radius],
        'rhs_center': [str(value) for value in rhs_center],
        'rhs_radius': [str(value) for value in rhs_radius],
        'solution_set_kind': solution_set_kind,
    }


def _exact_orthant_constraints(
    center: List[List[Fraction]],
    radius: List[List[Fraction]],
    rhs_center: List[Fraction],
    rhs_radius: List[Fraction],
    sign_pattern: Tuple[int, ...],
    solution_set_kind: str,
) -> List[Tuple[List[Fraction], Fraction]]:
    """Build Rohn orthant inequalities over the rationals."""
    dimension = len(center)
    constraints: List[Tuple[List[Fraction], Fraction]] = []
    for row in range(dimension):
        if solution_set_kind == UNITED_SOLUTION_SET:
            upper = [
                center[row][column] - radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            upper_rhs = rhs_center[row] + rhs_radius[row]
            lower = [
                -center[row][column] - radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            lower_rhs = -rhs_center[row] + rhs_radius[row]
        elif solution_set_kind == TOLERANCE_SOLUTION_SET:
            upper = [
                center[row][column] + radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            upper_rhs = rhs_center[row] + rhs_radius[row]
            lower = [
                -center[row][column] + radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            lower_rhs = -rhs_center[row] + rhs_radius[row]
        else:
            upper = [
                center[row][column] - radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            upper_rhs = rhs_center[row] - rhs_radius[row]
            lower = [
                -center[row][column] - radius[row][column] * sign_pattern[column]
                for column in range(dimension)
            ]
            lower_rhs = -rhs_center[row] - rhs_radius[row]
        constraints.append((upper, upper_rhs))
        constraints.append((lower, lower_rhs))

    for column in range(dimension):
        sign_row = [Fraction(0) for _ in range(dimension)]
        sign_row[column] = -Fraction(sign_pattern[column])
        constraints.append((sign_row, Fraction(0)))
    return constraints


def _combined_row(
    upper: Tuple[List[Fraction], Fraction],
    lower: Tuple[List[Fraction], Fraction],
    variable: int,
) -> Tuple[List[Fraction], Fraction]:
    upper_coefficient = upper[0][variable]
    lower_coefficient = lower[0][variable]
    coefficients = [
        upper[0][column] / upper_coefficient
        + lower[0][column] / (-lower_coefficient)
        for column in range(len(upper[0]))
    ]
    bound = upper[1] / upper_coefficient + lower[1] / (-lower_coefficient)
    return coefficients, bound


def _infeasibility_trace(
    constraints: List[Tuple[List[Fraction], Fraction]],
    dimension: int,
) -> Optional[List[dict]]:
    """Build a Fourier--Motzkin trace ending in a rational contradiction."""
    current = [(list(row), bound) for row, bound in constraints]
    trace: List[dict] = []
    for variable in range(dimension):
        carried = []
        uppers = []
        lowers = []
        for index, (row, _) in enumerate(current):
            coefficient = row[variable]
            if coefficient == 0:
                carried.append(index)
            elif coefficient > 0:
                uppers.append(index)
            else:
                lowers.append(index)

        operations = [{'carry': index} for index in carried]
        following = [(list(current[index][0]), current[index][1]) for index in carried]
        for upper_index in uppers:
            for lower_index in lowers:
                operations.append(
                    {'upper': upper_index, 'lower': lower_index}
                )
                following.append(
                    _combined_row(current[upper_index], current[lower_index], variable)
                )
        trace.append({'variable': variable, 'operations': operations})
        current = following
        if any(
            all(coefficient == 0 for coefficient in row) and bound < 0
            for row, bound in current
        ):
            return trace
    return None


def _satisfies_constraints(
    point: List[Fraction],
    constraints: List[Tuple[List[Fraction], Fraction]],
) -> bool:
    return all(
        sum(row[column] * point[column] for column in range(len(point))) <= bound
        for row, bound in constraints
    )


def _point_witness(
    constraints: List[Tuple[List[Fraction], Fraction]],
    dimension: int,
    enclosure: object,
) -> Optional[List[Fraction]]:
    """Find an exact rational point in a feasible orthant cell."""
    candidates: List[List[Fraction]] = []
    if enclosure is not None:
        candidates.append(
            [
                Fraction(float((enclosure[index].a + enclosure[index].b) / 2.0))
                for index in range(dimension)
            ]
        )

    matrix = np.asarray(
        [[float(value) for value in row] for row, _ in constraints], dtype=np.float64
    )
    right_hand_side = np.asarray(
        [float(bound) for _, bound in constraints], dtype=np.float64
    )
    status, minimizer = solve_linear_objective(
        matrix, right_hand_side, np.zeros(dimension, dtype=np.float64)
    )
    if status == 'optimal' and minimizer is not None:
        candidates.append(
            [
                Fraction(float(value)).limit_denominator(10 ** 6)
                for value in minimizer
            ]
        )

    for candidate in candidates:
        if _satisfies_constraints(candidate, constraints):
            return candidate
    return None


def rohn_cell_certificate(
    matrix: object,
    right_hand_side: object,
    sign_pattern: Tuple[int, ...],
    solution_set_kind: str = UNITED_SOLUTION_SET,
) -> RohnCellCertificate:
    """Build a proof-carrying feasibility decision for one Rohn cell."""
    if solution_set_kind not in OETTLI_SOLUTION_SET_KINDS:
        raise ValueError(f'enumeration is unavailable for {solution_set_kind}')

    system_inputs = _enumeration_inputs(matrix, right_hand_side, solution_set_kind)
    center, radius, rhs_center, rhs_radius = _exact_system_data(
        matrix, right_hand_side
    )
    dimension = len(center)
    pattern = tuple(int(value) for value in sign_pattern)
    if len(pattern) != dimension or any(value not in (-1, 1) for value in pattern):
        raise ValueError('sign pattern must have one entry of -1 or 1 per dimension')

    constraints = _exact_orthant_constraints(
        center, radius, rhs_center, rhs_radius, pattern, solution_set_kind
    )
    trace = _infeasibility_trace(constraints, dimension)
    enclosure = None
    if trace is not None:
        witness = {'kind': 'infeasible', 'trace': trace}
        feasible = False
        decided = True
    else:
        float_matrix = np.asarray(
            [[float(value) for value in row] for row, _ in constraints],
            dtype=np.float64,
        )
        float_rhs = np.asarray(
            [float(bound) for _, bound in constraints], dtype=np.float64
        )
        enclosure, _, _ = orthant_enclosure(float_matrix, float_rhs, dimension)
        point = _point_witness(constraints, dimension, enclosure)
        if point is None:
            witness = {'kind': 'unknown'}
            feasible = False
            decided = False
        else:
            witness = {'kind': 'point', 'point': [str(value) for value in point]}
            feasible = True
            decided = True

    inputs = dict(system_inputs)
    inputs['sign_pattern'] = list(pattern)
    proof = {'inputs': inputs, 'witness': witness}
    certificate = RohnCellCertificate(
        claim=ORTHANT_CELL_CLAIM,
        proof=proof,
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        sign_pattern=pattern,
        enclosure=enclosure,
        is_feasible=feasible,
        is_decided=decided,
    )
    report = check_certificate_by_trusted_base(certificate)
    verified = report.is_valid and report.claim_holds
    return replace(
        certificate,
        is_feasible=verified and feasible,
        is_decided=verified and decided,
    )


def jansson_guarantee_certificate(
    matrix: object,
    right_hand_side: object,
    cells: List[RohnCellCertificate],
    solution_set_kind: str = UNITED_SOLUTION_SET,
    is_exhaustive: Optional[bool] = None,
) -> JanssonGuaranteeCertificate:
    """Build a proof-carrying Jansson guarantee from checked Rohn cells."""
    system_inputs = _enumeration_inputs(matrix, right_hand_side, solution_set_kind)
    system_hash = canonical_digest(system_inputs)
    dimension = len(system_inputs['center_matrix'])
    total_cells = 2 ** dimension
    processed_cells = len(cells)
    exhaustive = processed_cells == total_cells if is_exhaustive is None else bool(is_exhaustive)
    sequential = all(cell.is_decided for cell in cells)
    final = exhaustive and sequential and processed_cells == total_cells

    inputs = {
        'system_hash': system_hash,
        'system_inputs': system_inputs,
        'solution_set_kind': solution_set_kind,
        'dimension': dimension,
        'total_cells': total_cells,
        'processed_cells': processed_cells,
        'is_exhaustive': exhaustive,
        'sign_patterns': [list(cell.sign_pattern) for cell in cells],
        'cell_certificates': [
            {
                'claim': cell.claim,
                'proof': cell.proof,
                'checker_version': cell.checker_version,
                'inputs_hash': cell.inputs_hash,
                'sign_pattern': list(cell.sign_pattern),
                'is_feasible': cell.is_feasible,
                'is_decided': cell.is_decided,
            }
            for cell in cells
        ],
    }
    certificate = JanssonGuaranteeCertificate(
        claim=CELL_ENUMERATION_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        is_sequentially_guaranteed=sequential,
        is_finally_guaranteed=final,
        processed_cells=processed_cells,
        total_cells=total_cells,
        cells=tuple(cells),
    )
    return certificate


def proof_carrying_enumeration(
    matrix: object,
    right_hand_side: object,
    solution_set_kind: str = UNITED_SOLUTION_SET,
    max_cells: Optional[int] = None,
) -> ProofCarryingRohnEnumeration:
    """Enumerate Rohn cells with rational witnesses and a checked guarantee."""
    if solution_set_kind not in OETTLI_SOLUTION_SET_KINDS:
        raise ValueError(f'enumeration is unavailable for {solution_set_kind}')

    center, _, _, _ = _exact_system_data(matrix, right_hand_side)
    dimension = len(center)
    if dimension > 8:
        raise ValueError('orthant enumeration is limited to dimension eight')

    all_patterns = list(product((-1, 1), repeat=dimension))
    processed_limit = (
        len(all_patterns) if max_cells is None else max(0, int(max_cells))
    )
    cells = [
        rohn_cell_certificate(
            matrix, right_hand_side, pattern, solution_set_kind
        )
        for pattern in all_patterns[:processed_limit]
    ]
    guarantee = jansson_guarantee_certificate(
        matrix,
        right_hand_side,
        cells,
        solution_set_kind,
        is_exhaustive=processed_limit == len(all_patterns),
    )
    return ProofCarryingRohnEnumeration(
        cells=cells,
        solution_set_kind=solution_set_kind,
        dimension=dimension,
        total_orthants=len(all_patterns),
        guarantee=guarantee,
    )
