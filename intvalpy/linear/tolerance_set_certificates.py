"""Certificates for Shary §§6.1–6.3: the tolerance solution set.

The tolerance set is ``Ξtol(A, b) = {x | A · x ⊆ b}``.  The contracts below
check the finite characterizations (6.10)–(6.13) and the unboundedness
criterion (theorem 6.3.1).  Rank and endpoint calculations are reported as
 computations; no sampled check is presented as a proof of a general theorem.
"""

from dataclasses import dataclass
from itertools import product
from typing import List, Optional, Sequence, Tuple

import numpy as np

from .ae_system_utils import interval_endpoints, point_array
from .regularity import as_interval_matrix
from .solution_set_enumeration import as_interval_vector


@dataclass(frozen=True)
class ToleranceMembershipResult:
    """Direct checks of ``A · x ⊆ b`` on vertices and sampled matrices."""

    candidate: Tuple[float, ...]
    row_vertices_checked: int
    row_vertices_verified: int
    matrices_checked: int
    matrices_verified: int
    is_certified: bool


@dataclass(frozen=True)
class ToleranceRowVertexResult:
    """Contract for Shary's row-vertex description (6.12)."""

    inequality_count: int
    inequality_bound: int
    sampled_points: int
    agreements: int
    maximum_violation: float
    enumeration_exhaustive: bool
    is_certified: bool


@dataclass(frozen=True)
class RohnToleranceResult:
    """Agreement of the modulus inequality and (6.13) with tolerance membership."""

    sampled_points: int
    modulus_agreements: int
    rohn_inequality_agreements: int
    maximum_residual: float
    is_certified: bool


@dataclass(frozen=True)
class ToleranceBoundednessResult:
    """Witness for theorem 6.3.1 on a nonempty tolerance set."""

    point_column_count: int
    point_column_rank: int
    direction: Tuple[float, ...]
    interval_direction_residual: float
    sampled_scales_checked: int
    sampled_scales_verified: int
    center_verified: bool
    conclusion: str
    is_certified: bool


def rectangular_endpoints(
    matrix: object, right_hand_side: object
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return endpoints of an interval system of any rectangular shape."""
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    lower_a, upper_a = interval_endpoints(interval_matrix)
    lower_b, upper_b = interval_endpoints(interval_rhs)
    if lower_a.ndim != 2:
        raise ValueError('tolerance certificates require a matrix')
    lower_b = lower_b.reshape(-1)
    upper_b = upper_b.reshape(-1)
    if lower_b.shape[0] != lower_a.shape[0]:
        raise ValueError('right-hand side dimension must match the row count')
    return lower_a, upper_a, lower_b, upper_b


def row_vertices(
    lower_a: np.ndarray, upper_a: np.ndarray
) -> Tuple[np.ndarray, ...]:
    """Enumerate the endpoint combinations of every interval row."""
    dimension = lower_a.shape[1]
    if dimension > 12:
        raise ValueError('row-vertex enumeration is limited to 12 columns')
    return tuple(
        np.asarray(
            list(
                product(
                    *[
                        (lower_a[row, column], upper_a[row, column])
                        for column in range(dimension)
                    ]
                )
            ),
            dtype=np.float64,
        ).reshape(-1, dimension)
        for row in range(lower_a.shape[0])
    )


def is_tolerance_point(matrix: object, right_hand_side: object, point: object, tolerance: float = 1e-12) -> bool:
    """Tolerance membership for rectangular systems, from the modulus inequality."""
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    candidate = point_array(point, lower_a.shape[1])
    center_a = (lower_a + upper_a) / 2.0
    radius_a = (upper_a - lower_a) / 2.0
    center_b = (lower_b + upper_b) / 2.0
    radius_b = (upper_b - lower_b) / 2.0
    residual = radius_b - radius_a @ np.abs(candidate) - np.abs(center_a @ candidate - center_b)
    return bool(np.all(residual >= -tolerance))


def _product_inclusion(
    lower_a: np.ndarray,
    upper_a: np.ndarray,
    lower_b: np.ndarray,
    upper_b: np.ndarray,
    point: np.ndarray,
    tolerance: float,
) -> bool:
    products = np.vstack((lower_a @ point, upper_a @ point))
    lower_product = np.min(products, axis=0)
    upper_product = np.max(products, axis=0)
    return bool(
        np.all(lower_product >= lower_b - tolerance)
        and np.all(upper_product <= upper_b + tolerance)
    )


def tolerance_membership_certificate(
    matrix: object,
    right_hand_side: object,
    point: object,
    sample_count: int = 8,
    seed: int = 6111,
    tolerance: float = 1e-12,
) -> ToleranceMembershipResult:
    """Check ``A · x ⊆ b`` on row vertices and sampled point matrices."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    candidate = point_array(point, lower_a.shape[1])
    generators = row_vertices(lower_a, upper_a)
    vertex_ok = [
        all(
            lower_b[row] - tolerance <= float(vertex @ candidate) <= upper_b[row] + tolerance
            for vertex in row_vertices_of_row
        )
        for row, row_vertices_of_row in enumerate(generators)
    ]
    generator = np.random.default_rng(seed)
    sampled_ok = [
        _product_inclusion(
            generator.uniform(lower_a, upper_a),
            generator.uniform(lower_a, upper_a),
            lower_b,
            upper_b,
            candidate,
            tolerance,
        )
        for _ in range(sample_count)
    ]
    return ToleranceMembershipResult(
        candidate=tuple(float(value) for value in candidate),
        row_vertices_checked=len(generators),
        row_vertices_verified=sum(vertex_ok),
        matrices_checked=len(sampled_ok),
        matrices_verified=sum(sampled_ok),
        is_certified=bool(
            all(vertex_ok) and all(sampled_ok)
        ),
    )


def tolerance_row_vertex_certificate(
    matrix: object,
    right_hand_side: object,
    points: Sequence[object],
    tolerance: float = 1e-12,
) -> ToleranceRowVertexResult:
    """Check theorem 6.2.1: row vertices suffice to describe ``Ξtol``."""
    if not points:
        raise ValueError('at least one point is required')
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    dimension = lower_a.shape[1]
    vertices = row_vertices(lower_a, upper_a)
    agreements = 0
    maximum_violation = 0.0
    for point in points:
        candidate = point_array(point, dimension)
        strip_ok = True
        for row, row_vertices_of_row in enumerate(vertices):
            values = row_vertices_of_row @ candidate
            strip_ok = strip_ok and bool(
                np.all(values >= lower_b[row] - tolerance)
                and np.all(values <= upper_b[row] + tolerance)
            )
            maximum_violation = max(
                maximum_violation,
                float(np.max(np.maximum(lower_b[row] - values, values - upper_b[row]))),
            )
        membership_ok = is_tolerance_point(matrix, right_hand_side, candidate, tolerance)
        agreements += int(strip_ok == membership_ok)
    return ToleranceRowVertexResult(
        inequality_count=2 * sum(len(row_vertices_of_row) for row_vertices_of_row in vertices),
        inequality_bound=2 * lower_a.shape[0] * (2 ** dimension),
        sampled_points=len(points),
        agreements=agreements,
        maximum_violation=maximum_violation,
        enumeration_exhaustive=True,
        is_certified=agreements == len(points),
    )


def rohn_tolerance_certificate(
    matrix: object,
    right_hand_side: object,
    points: Sequence[object],
    tolerance: float = 1e-12,
) -> RohnToleranceResult:
    """Check the modulus inequality and Rohn's system (6.13)."""
    if not points:
        raise ValueError('at least one point is required')
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    center_a = (lower_a + upper_a) / 2.0
    radius_a = (upper_a - lower_a) / 2.0
    center_b = (lower_b + upper_b) / 2.0
    radius_b = (upper_b - lower_b) / 2.0
    dimension = lower_a.shape[1]
    modulus_agreements = 0
    rohn_agreements = 0
    maximum_residual = 0.0
    for point in points:
        candidate = point_array(point, dimension)
        tolerance_member = is_tolerance_point(matrix, right_hand_side, candidate, tolerance)
        residual = (
            radius_b
            - radius_a @ np.abs(candidate)
            - np.abs(center_a @ candidate - center_b)
        )
        modulus_agreements += int(
            (bool(np.all(residual >= -tolerance))) == tolerance_member
        )
        maximum_residual = max(maximum_residual, float(np.max(np.abs(residual))))
        positive = np.maximum(candidate, 0.0)
        negative = np.maximum(-candidate, 0.0)
        interval_lower = lower_a @ positive + upper_a @ negative
        interval_upper = upper_a @ positive + lower_a @ negative
        rohn_ok = bool(
            np.all(interval_upper <= upper_b + tolerance)
            and np.all(interval_lower >= lower_b - tolerance)
        )
        rohn_agreements += int(rohn_ok == tolerance_member)
    return RohnToleranceResult(
        sampled_points=len(points),
        modulus_agreements=modulus_agreements,
        rohn_inequality_agreements=rohn_agreements,
        maximum_residual=maximum_residual,
        is_certified=bool(
            modulus_agreements == len(points) and rohn_agreements == len(points)
        ),
    )


def _point_columns(lower_a: np.ndarray, upper_a: np.ndarray, tolerance: float) -> Tuple[np.ndarray, np.ndarray]:
    centers = (lower_a + upper_a) / 2.0
    radii = (upper_a - lower_a) / 2.0
    point_indices = np.asarray(
        [column for column in range(centers.shape[1]) if np.all(radii[:, column] <= tolerance)],
        dtype=int,
    )
    return point_indices, centers[:, point_indices]


def tolerance_unboundedness_certificate(
    matrix: object,
    right_hand_side: object,
    center: Optional[object] = None,
    tolerance: float = 1e-12,
    scale_count: int = 6,
) -> ToleranceBoundednessResult:
    """Certify theorem 6.3.1's direction on a supplied nonempty tolerance set."""
    if scale_count < 1:
        raise ValueError('scale_count must be positive')
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    indices, point_columns = _point_columns(lower_a, upper_a, tolerance)
    dimension = lower_a.shape[1]
    rank = int(np.linalg.matrix_rank(point_columns, tol=1e-10)) if point_columns.size else 0
    dependent = point_columns.shape[1] > rank
    center_verified = False
    if center is not None:
        center_verified = bool(
            is_tolerance_point(matrix, right_hand_side, center, tolerance)
        )
    direction = np.zeros(dimension)
    interval_residual = 0.0
    verified_scales = 0
    checked_scales = 0
    if dependent:
        _, singular_values, transpose = np.linalg.svd(point_columns)
        null_vector = transpose[-1]
        direction[indices] = null_vector
        products = np.vstack((lower_a @ direction, upper_a @ direction))
        interval_residual = float(np.max(np.abs(products)))
        if center_verified and interval_residual <= tolerance:
            base = point_array(center, dimension)
            for scale in np.linspace(-10.0, 10.0, 2 * scale_count + 1):
                checked_scales += 1
                if _product_inclusion(
                    lower_a, upper_a, lower_b, upper_b, base + scale * direction, tolerance
                ):
                    verified_scales += 1
    conclusion = 'unknown'
    if center_verified:
        conclusion = 'unbounded' if dependent else 'bounded'
    return ToleranceBoundednessResult(
        point_column_count=int(point_columns.shape[1]),
        point_column_rank=rank,
        direction=tuple(float(value) for value in direction),
        interval_direction_residual=interval_residual,
        sampled_scales_checked=checked_scales,
        sampled_scales_verified=verified_scales,
        center_verified=center_verified,
        conclusion=conclusion,
        is_certified=bool(
            center_verified
            and (
                (dependent and interval_residual <= tolerance and verified_scales == checked_scales)
                or (not dependent)
            )
        ),
    )
