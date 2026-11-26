"""Oettli predicates, Rohn orthant enumeration and Jansson stop guarantees."""

from dataclasses import dataclass, replace
from itertools import product
from typing import List, Optional, Tuple

import cvxopt
import numpy as np

from ..kernel.preprocessing import asinterval
from ..kernel.proof_carrying import CERTIFICATE_CHECKER_VERSION
from ..kernel.proof_carrying import OETTLI_MEMBERSHIP_CLAIM
from ..kernel.proof_carrying import Certificate, canonical_digest
from ..kernel.proof_carrying import check_oettli_proof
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
        return check_oettli_proof(self)


def as_interval_vector(values: object) -> object:
    """Normalize a scalar interval or an interval array to a vector."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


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
    tolerance: float = 1e-12,
) -> OettliMembershipCertificate:
    """Build a proof-carrying Oettli membership result for ``point``."""
    if solution_set_kind not in OETTLI_SOLUTION_SET_KINDS:
        raise ValueError(f'Oettli characterization is unavailable for {solution_set_kind}')
    if not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError('tolerance must be a nonnegative finite number')

    center_matrix, radius_matrix, center_rhs, radius_rhs = numerical_system(
        matrix, right_hand_side
    )
    coordinates = np.asarray(point, dtype=np.float64).reshape(-1)
    left_side, right_side = oettli_residuals(
        matrix, right_hand_side, coordinates, solution_set_kind
    )
    inputs = {
        'center_matrix': center_matrix.tolist(),
        'radius_matrix': radius_matrix.tolist(),
        'rhs_center': center_rhs.tolist(),
        'rhs_radius': radius_rhs.tolist(),
        'point': coordinates.tolist(),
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
    report = check_oettli_proof(certificate)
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
