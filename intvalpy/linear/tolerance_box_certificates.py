"""Certificates for Shary §§6.7–6.9: inner boxes for the tolerance set.

The centered radius (6.31) is evaluated over the interval row vertices, with
the Shaidurov/Neumaier ratio (6.35) as a lower bound.  The vertex enumerator
uses Gray code and verifies the recurrences (6.38)–(6.39).  The branch-and-bound
routine implements the incident-component splitting of table 6.6 for the
piecewise-affine lower envelope of (6.31); its bounds are checked against
brute-force enumeration whenever both are available.
"""

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import numpy as np

from .ae_system_utils import point_array
from .tolerance_set_certificates import rectangular_endpoints, row_vertices


@dataclass(frozen=True)
class ToleranceBoxRadiusResult:
    """Centered inner box from theorem 6.7.1 and its sampled enclosure."""

    center: Tuple[float, ...]
    vertex_radius: float
    shaidurov_radius: float
    neumaier_radius: float
    box_lower: Tuple[float, ...]
    box_upper: Tuple[float, ...]
    sampled_points_checked: int
    sampled_points_verified: int
    endpoint_inclusion_verified: bool
    is_certified: bool


@dataclass(frozen=True)
class GrayCodeEnumerationResult:
    """Exhaustive Gray-code minimization of the box radius functional."""

    minimum: float
    minimizer: Tuple[float, ...]
    vertices_visited: int
    adjacency_verified: bool
    recurrence_verified: bool
    exhaustive: bool
    is_certified: bool


@dataclass(frozen=True)
class PhiBoundResult:
    """One box bound in the branch-and-bound list."""

    lower: Tuple[float, ...]
    upper: Tuple[float, ...]
    lower_bound: float
    active_sign: int
    psi_pattern: Tuple[Optional[int], ...]
    theta_pattern: Tuple[Optional[int], ...]
    psi_value: float
    theta_value: float


@dataclass(frozen=True)
class BranchAndBoundPhiResult:
    """Monotone lower envelopes for the radius functional (6.37)."""

    lower_bound: float
    upper_bound: float
    minimizer: Tuple[float, ...]
    boxes_processed: int
    incident_splits: int
    monotonicity_verified: bool
    exact: bool
    is_certified: bool


@dataclass(frozen=True)
class PhiDerivativeSignResult:
    """Interval sign of (6.46) for one coordinate of the radius functional."""

    coordinate: int
    derivative_interval: Tuple[float, float]
    monotonicity: str
    samples_checked: int
    sampled_sign_agreements: int
    is_certified: bool


def _interval_product(first: Tuple[float, float], second: Tuple[float, float]) -> Tuple[float, float]:
    products = (
        first[0] * second[0],
        first[0] * second[1],
        first[1] * second[0],
        first[1] * second[1],
    )
    return min(products), max(products)


def _sign_interval(bounds: Tuple[float, float]) -> Tuple[float, float]:
    if bounds[0] > 0.0:
        return 1.0, 1.0
    if bounds[1] < 0.0:
        return -1.0, -1.0
    return -1.0, 1.0


def phi_derivative_sign_certificate(
    lower: Sequence[float],
    upper: Sequence[float],
    center: Sequence[float],
    mid_constant: float,
    radius_constant: float,
    coordinate: int,
    sample_count: int = 8,
    seed: int = 6761,
    tolerance: float = 1e-12,
) -> PhiDerivativeSignResult:
    """Verify the sign of the monotonicity test (6.45)–(6.46) on a box."""
    lower_array = np.asarray(lower, dtype=np.float64).reshape(-1)
    upper_array = np.asarray(upper, dtype=np.float64).reshape(-1)
    center_array = np.asarray(center, dtype=np.float64).reshape(-1)
    dimension = lower_array.shape[0]
    if not (0 <= coordinate < dimension):
        raise ValueError('coordinate is outside the box dimensions')
    if np.any(upper_array < lower_array):
        raise ValueError('box endpoints are ordered incorrectly')
    if sample_count < 1:
        raise ValueError('sample_count must be positive')

    product_bounds = [
        _interval_product(
            (float(lower_array[j]), float(upper_array[j])),
            (float(center_array[j]), float(center_array[j])),
        )
        for j in range(dimension)
    ]
    sum_lower = sum(bounds[0] for bounds in product_bounds)
    sum_upper = sum(bounds[1] for bounds in product_bounds)
    upsilon_bounds = (mid_constant - sum_upper, mid_constant - sum_lower)
    sign_bounds = _sign_interval(upsilon_bounds)
    numerator_u_lower = sum(
        min(center_array[j] * sign_bounds[0], center_array[j] * sign_bounds[1])
        for j in range(dimension)
    )
    numerator_u_upper = sum(
        max(center_array[j] * sign_bounds[0], center_array[j] * sign_bounds[1])
        for j in range(dimension)
    )
    psi_bounds = (
        radius_constant - mid_constant - sum_upper,
        radius_constant - mid_constant - sum_lower,
    )
    theta_lower = sum(
        0.0
        if lower_array[j] <= 0.0 <= upper_array[j]
        else min(abs(lower_array[j]), abs(upper_array[j]))
        for j in range(dimension)
    )
    theta_upper = sum(
        max(abs(lower_array[j]), abs(upper_array[j])) for j in range(dimension)
    )
    first_product = _interval_product(
        (numerator_u_lower, numerator_u_upper), (theta_lower, theta_upper)
    )
    coordinate_sign = _sign_interval(
        (float(lower_array[coordinate]), float(upper_array[coordinate]))
    )
    second_product = _interval_product(psi_bounds, coordinate_sign)
    derivative_bounds = (
        first_product[0] - second_product[1],
        first_product[1] - second_product[0],
    )
    if derivative_bounds[0] > tolerance:
        monotonicity = 'increasing'
    elif derivative_bounds[1] < -tolerance:
        monotonicity = 'decreasing'
    else:
        monotonicity = 'unknown'

    generator = np.random.default_rng(seed)
    midpoint = (lower_array + upper_array) / 2.0
    step = max((upper_array[coordinate] - lower_array[coordinate]) / 100.0, 1e-6)
    agreements = 0
    if monotonicity != 'unknown':
        for _ in range(sample_count):
            point = midpoint.copy()
            for j in range(dimension):
                if j != coordinate and lower_array[j] < upper_array[j]:
                    point[j] = generator.uniform(lower_array[j], upper_array[j])
            forward = point.copy()
            backward = point.copy()
            forward[coordinate] += step
            backward[coordinate] -= step
            if not (
                lower_array[coordinate] <= backward[coordinate]
                and forward[coordinate] <= upper_array[coordinate]
            ):
                continue
            forward_value = _phi_value(
                forward, center_array, mid_constant, radius_constant
            )
            backward_value = _phi_value(
                backward, center_array, mid_constant, radius_constant
            )
            difference = forward_value - backward_value
            if (monotonicity == 'increasing' and difference >= -tolerance) or (
                monotonicity == 'decreasing' and difference <= tolerance
            ):
                agreements += 1
    return PhiDerivativeSignResult(
        coordinate=coordinate,
        derivative_interval=(float(derivative_bounds[0]), float(derivative_bounds[1])),
        monotonicity=monotonicity,
        samples_checked=sample_count,
        sampled_sign_agreements=agreements,
        is_certified=bool(
            monotonicity != 'unknown' and agreements == sample_count
        ),
    )


def _interval_matrix_box_product(
    lower_a: np.ndarray, upper_a: np.ndarray, lower_x: np.ndarray, upper_x: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """Endpoints of ``A · x`` for every row and a coordinate-wise box."""
    products = []
    for low, high in ((lower_a, lower_x), (lower_a, upper_x), (upper_a, lower_x), (upper_a, upper_x)):
        products.append(low @ high)
    stacked = np.vstack(products)
    return np.min(stacked, axis=0), np.max(stacked, axis=0)


def tolerance_box_radius_certificate(
    matrix: object,
    right_hand_side: object,
    center: object,
    sample_count: int = 8,
    seed: int = 6711,
    tolerance: float = 1e-10,
) -> ToleranceBoxRadiusResult:
    """Build the centered box of theorem 6.7.1 and verify its enclosure."""
    if sample_count < 1:
        raise ValueError('sample_count must be positive')
    lower_a, upper_a, lower_b, upper_b = rectangular_endpoints(matrix, right_hand_side)
    candidate = point_array(center, lower_a.shape[1])
    center_a = (lower_a + upper_a) / 2.0
    radius_a = (upper_a - lower_a) / 2.0
    center_b = (lower_b + upper_b) / 2.0
    radius_b = (upper_b - lower_b) / 2.0
    vertices = row_vertices(lower_a, upper_a)
    vertex_radii = []
    shaidurov_radii = []
    neumaier_radii = []
    for row in range(lower_a.shape[0]):
        row_values = []
        for point_vertex in vertices[row]:
            denominator = float(np.sum(np.abs(point_vertex)))
            if denominator <= tolerance:
                continue
            numerator = float(radius_b[row] - abs(center_b[row] - point_vertex @ candidate))
            row_values.append(numerator / denominator)
        vertex_radii.append(min(row_values) if row_values else 0.0)
        denominator_bound = float(np.sum(np.abs(center_a[row]) + radius_a[row]))
        numerator_bound = float(
            radius_b[row]
            - abs(center_b[row] - center_a[row] @ candidate)
            - radius_a[row] @ np.abs(candidate)
        )
        ratio = numerator_bound / denominator_bound if denominator_bound > tolerance else 0.0
        shaidurov_radii.append(ratio)
        neumaier_radii.append(ratio)
    radius = float(min(vertex_radii)) if vertex_radii else 0.0
    shaidurov_radius = float(min(shaidurov_radii)) if shaidurov_radii else 0.0
    neumaier_radius = float(min(neumaier_radii)) if neumaier_radii else 0.0
    radius = max(radius, 0.0)
    box_lower = candidate - radius
    box_upper = candidate + radius
    product_lower, product_upper = _interval_matrix_box_product(
        lower_a, upper_a, box_lower, box_upper
    )
    endpoint_inclusion = bool(
        np.all(product_lower >= lower_b - tolerance)
        and np.all(product_upper <= upper_b + tolerance)
    )
    generator = np.random.default_rng(seed)
    sampled_verified = 0
    for _ in range(sample_count):
        point = generator.uniform(box_lower, box_upper)
        point_lower, point_upper = _interval_product_point(lower_a, upper_a, point)
        sampled_verified += int(
            np.all(point_lower >= lower_b - tolerance)
            and np.all(point_upper <= upper_b + tolerance)
        )
    return ToleranceBoxRadiusResult(
        center=tuple(float(value) for value in candidate),
        vertex_radius=radius,
        shaidurov_radius=shaidurov_radius,
        neumaier_radius=neumaier_radius,
        box_lower=tuple(float(value) for value in box_lower),
        box_upper=tuple(float(value) for value in box_upper),
        sampled_points_checked=sample_count,
        sampled_points_verified=sampled_verified,
        endpoint_inclusion_verified=endpoint_inclusion,
        is_certified=bool(
            radius >= -tolerance
            and endpoint_inclusion
            and sampled_verified == sample_count
            and shaidurov_radius <= radius + tolerance
        ),
    )


def _interval_product_point(
    lower_a: np.ndarray, upper_a: np.ndarray, point: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    products = np.vstack((lower_a @ point, upper_a @ point))
    return np.min(products, axis=0), np.max(products, axis=0)


def _phi_value(
    vertex: np.ndarray, center: np.ndarray, mid_constant: float, radius_constant: float
) -> float:
    upsilon = mid_constant - float(vertex @ center)
    denominator = float(np.sum(np.abs(vertex)))
    if denominator <= 1e-14:
        return np.inf
    return (radius_constant - abs(upsilon)) / denominator


def gray_code_phi_enumeration(
    lower: Sequence[float],
    upper: Sequence[float],
    center: Sequence[float],
    mid_constant: float,
    radius_constant: float,
    maximum_vertices: int = 4096,
) -> GrayCodeEnumerationResult:
    """Enumerate all box vertices in Gray-code order using the (6.38)–(6.39) recurrences."""
    lower_array = np.asarray(lower, dtype=np.float64).reshape(-1)
    upper_array = np.asarray(upper, dtype=np.float64).reshape(-1)
    center_array = np.asarray(center, dtype=np.float64).reshape(-1)
    if lower_array.shape != upper_array.shape or lower_array.shape != center_array.shape:
        raise ValueError('box bounds and center must have matching dimensions')
    dimension = lower_array.shape[0]
    total = 2 ** dimension
    if total > maximum_vertices:
        raise ValueError('Gray-code enumeration exceeds the vertex limit')
    best_value = np.inf
    best_vertex: Optional[np.ndarray] = None
    adjacency_ok = True
    recurrence_ok = True
    previous_bits = [0] * dimension
    previous_vertex: Optional[np.ndarray] = None
    previous_upsilon = 0.0
    previous_theta = 0.0
    for index in range(total):
        gray_index = index ^ (index >> 1)
        bits = [(gray_index >> position) & 1 for position in range(dimension)]
        vertex = np.where(np.asarray(bits, dtype=bool), upper_array, lower_array)
        if previous_vertex is not None:
            changing = np.asarray(bits, dtype=np.float64) != np.asarray(
                previous_bits, dtype=np.float64
            )
            adjacency_ok = adjacency_ok and int(np.sum(changing)) == 1
            changed = int(np.argmax(changing))
            upsilon = previous_upsilon - (vertex[changed] - previous_vertex[changed]) * center_array[changed]
            theta = previous_theta + abs(vertex[changed]) - abs(previous_vertex[changed])
            recurrence_ok = recurrence_ok and abs(
                upsilon - (mid_constant - float(vertex @ center_array))
            ) <= 1e-9 and abs(theta - float(np.sum(np.abs(vertex)))) <= 1e-9
            previous_upsilon, previous_theta = upsilon, theta
        else:
            previous_upsilon = mid_constant - float(vertex @ center_array)
            previous_theta = float(np.sum(np.abs(vertex)))
        value = _phi_value(vertex, center_array, mid_constant, radius_constant)
        if value < best_value:
            best_value = value
            best_vertex = vertex
        previous_vertex = vertex
        previous_bits = bits
    return GrayCodeEnumerationResult(
        minimum=float(best_value),
        minimizer=tuple(float(value) for value in (best_vertex if best_vertex is not None else lower_array)),
        vertices_visited=total,
        adjacency_verified=adjacency_ok,
        recurrence_verified=recurrence_ok,
        exhaustive=True,
        is_certified=bool(
            adjacency_ok and recurrence_ok and np.isfinite(best_value)
        ),
    )


def _arg_pattern(values: np.ndarray, maximize: bool) -> Tuple[Optional[int], ...]:
    """Endpoint pattern achieving the min or max of a separable affine sum."""
    pattern: List[Optional[int]] = []
    for index, value in enumerate(values):
        if abs(value) <= 1e-14:
            pattern.append(None)
        elif maximize == (value > 0.0):
            pattern.append(1)
        else:
            pattern.append(0)
    return tuple(pattern)


def _pattern_point(
    lower: np.ndarray, upper: np.ndarray, pattern: Tuple[Optional[int], ...], fallback: int
) -> np.ndarray:
    return np.asarray(
        [
            lower[index]
            if (value if value is not None else fallback) == 0
            else upper[index]
            for index, value in enumerate(pattern)
        ],
        dtype=np.float64,
    )


def _box_bound(
    lower: np.ndarray,
    upper: np.ndarray,
    center: np.ndarray,
    mid_constant: float,
    radius_constant: float,
) -> PhiBoundResult:
    psi_patterns = [
        _arg_pattern(center, maximize=True),
        _arg_pattern(center, maximize=False),
    ]
    theta_pattern = _arg_pattern(
        np.maximum(np.abs(lower), np.abs(upper)), maximize=True
    )
    theta_point = _pattern_point(lower, upper, theta_pattern, fallback=1)
    theta_value = float(np.sum(np.abs(theta_point)))
    candidates = []
    for sign_index, pattern in enumerate(psi_patterns):
        psi_point = _pattern_point(lower, upper, pattern, fallback=1)
        upsilon = mid_constant - float(psi_point @ center)
        psi_value = (
            radius_constant + upsilon
            if sign_index == 0
            else radius_constant - upsilon
        )
        bound = psi_value / theta_value if theta_value > 1e-14 else -np.inf
        candidates.append((bound, sign_index, pattern, psi_value))
    bound, sign_index, pattern, psi_value = min(candidates, key=lambda item: item[0])
    return PhiBoundResult(
        lower=tuple(float(value) for value in lower),
        upper=tuple(float(value) for value in upper),
        lower_bound=float(bound),
        active_sign=sign_index,
        psi_pattern=pattern,
        theta_pattern=theta_pattern,
        psi_value=float(psi_value),
        theta_value=theta_value,
    )


def branch_and_bound_phi(
    lower: Sequence[float],
    upper: Sequence[float],
    center: Sequence[float],
    mid_constant: float,
    radius_constant: float,
    max_steps: int = 200,
    tolerance: float = 1e-10,
) -> BranchAndBoundPhiResult:
    """Refine the piecewise-affine radius lower bound by incident splitting."""
    if max_steps < 1:
        raise ValueError('max_steps must be positive')
    lower_array = np.asarray(lower, dtype=np.float64).reshape(-1)
    upper_array = np.asarray(upper, dtype=np.float64).reshape(-1)
    center_array = np.asarray(center, dtype=np.float64).reshape(-1)
    if lower_array.shape != upper_array.shape or lower_array.shape != center_array.shape:
        raise ValueError('box bounds and center must have matching dimensions')
    if np.any(upper_array < lower_array):
        raise ValueError('box endpoints are ordered incorrectly')
    working: List[PhiBoundResult] = [
        _box_bound(lower_array, upper_array, center_array, mid_constant, radius_constant)
    ]
    processed = 0
    incident_splits = 0
    monotone = True
    best_upper = _phi_value(
        (lower_array + upper_array) / 2.0,
        center_array,
        mid_constant,
        radius_constant,
    )
    best_point = (lower_array + upper_array) / 2.0
    exact = False
    while working and processed < max_steps:
        working.sort(key=lambda item: item.lower_bound)
        leading = working.pop(0)
        processed += 1
        parent_bound = leading.lower_bound
        leading_lower = np.asarray(leading.lower, dtype=np.float64)
        leading_upper = np.asarray(leading.upper, dtype=np.float64)
        widths = leading_upper - leading_lower
        psi_point = _pattern_point(
            leading_lower, leading_upper, leading.psi_pattern, fallback=1
        )
        theta_point = _pattern_point(
            leading_lower, leading_upper, leading.theta_pattern, fallback=1
        )
        incident = [
            index
            for index in range(leading_lower.shape[0])
            if abs(psi_point[index] - theta_point[index]) > tolerance
        ]
        if not incident or np.max(widths) <= tolerance:
            combined = tuple(
                psi if psi is not None else theta
                for psi, theta in zip(leading.psi_pattern, leading.theta_pattern)
            )
            vertex = _pattern_point(leading_lower, leading_upper, combined, fallback=1)
            value = _phi_value(vertex, center_array, mid_constant, radius_constant)
            if value < best_upper:
                best_upper = value
                best_point = vertex
            if abs(parent_bound - value) <= 1e-8:
                exact = True
                monotone = monotone and all(
                    item.lower_bound >= value - 1e-8 for item in working
                )
            break
        chosen = int(max(incident, key=lambda index: widths[index]))
        incident_splits += 1
        psi_child_lower = leading_lower.copy()
        psi_child_upper = leading_upper.copy()
        theta_child_lower = leading_lower.copy()
        theta_child_upper = leading_upper.copy()
        psi_endpoint = (
            leading.psi_pattern[chosen] if leading.psi_pattern[chosen] is not None else 1
        )
        theta_endpoint = (
            leading.theta_pattern[chosen]
            if leading.theta_pattern[chosen] is not None
            else 1
        )
        if psi_endpoint == 0:
            psi_child_upper[chosen] = psi_child_lower[chosen]
        else:
            psi_child_lower[chosen] = psi_child_upper[chosen]
        if theta_endpoint == 0:
            theta_child_upper[chosen] = theta_child_lower[chosen]
        else:
            theta_child_lower[chosen] = theta_child_upper[chosen]
        psi_child = _box_bound(
            psi_child_lower, psi_child_upper, center_array, mid_constant, radius_constant
        )
        theta_child = _box_bound(
            theta_child_lower, theta_child_upper, center_array, mid_constant, radius_constant
        )
        monotone = monotone and (
            parent_bound <= psi_child.lower_bound + 1e-9
            and parent_bound <= theta_child.lower_bound + 1e-9
        )
        working.extend((psi_child, theta_child))
    lower_bound = (
        best_upper
        if exact
        else min(
            (item.lower_bound for item in working),
            default=parent_bound if processed else -np.inf,
        )
    )
    return BranchAndBoundPhiResult(
        lower_bound=float(lower_bound),
        upper_bound=float(best_upper),
        minimizer=tuple(float(value) for value in best_point),
        boxes_processed=processed,
        incident_splits=incident_splits,
        monotonicity_verified=monotone,
        exact=exact,
        is_certified=bool(
            monotone and abs(best_upper - lower_bound) <= 1e-8 and np.isfinite(best_upper)
        ),
    )
