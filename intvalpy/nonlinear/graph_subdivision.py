"""Interval graph subdivision for global optimization (Shary §3.7).

The algorithm subdivides bundles of lines (one mute coordinate) or bundles of
planes (several mute coordinates). A bundle is described by the box

    ``Z = (Z_1, ..., Z_{n-s}, L)``,

where ``Z_i`` are intervals of the non-mute coordinates and ``L`` is a level
band in the range. The bundle meets the graph of ``f`` when the interval level
equation ``f(Z_1, ..., t, ..., Z_n) - L = 0`` has a solution in the mute
coordinates ``t``. Shary's theorems (3.50) and (3.48) say that the global
minimum is the smallest level of a bundle that meets the graph.

A bundle is discarded only when the equation is *proved* inconsistent. Bands
whose status is merely possible are retained, so the algorithm never loses the
minimum. Consistent bands additionally tighten the upper bound by a certified
level witness. The smallest left endpoint among retained bands is always a
rigorous lower bound.
"""

from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count, product
from typing import Optional, Sequence, Tuple

import numpy as np

from ..kernel.bicentric_taylor import taylor_form, univariate_taylor_form
from ..kernel.interval_expressions import (
    IntervalExpression,
    jacobian_enclosure,
    natural_form,
)
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval
from .existence_certificates import krawczyk_certificate
from .globopt import (
    MonotonicityCertificate,
    as_interval_vector,
    centered_lower_bound,
    monotonicity_test,
    natural_lower_bound,
    split_interval_box,
)
from .globopt import globopt as certified_globopt

INCONSISTENT = 'inconsistent'
CONSISTENT = 'consistent'
POSSIBLE = 'possible'


@dataclass(frozen=True)
class LevelStatus:
    """Solvability status of an interval level equation.

    ``witness`` is a certified attainable level when ``status`` is
    ``CONSISTENT`` and ``None`` otherwise. ``reason`` records which certificate
    was used: monotonicity, an interval Newton/Krawczyk test, the intermediate
    value theorem, or range exclusion.
    """

    status: str
    witness: Optional[float]
    reason: str

    @property
    def is_inconsistent(self) -> bool:
        return self.status == INCONSISTENT

    @property
    def is_consistent(self) -> bool:
        return self.status == CONSISTENT


@dataclass(frozen=True)
class MuteGradientReduction:
    """Faces of a mute bundle that can still contain its minimum (§3.7в).

    A mute coordinate with a sign-definite derivative enclosure is fixed at its
    minimizing endpoint; coordinates with indefinite derivative stay intervals.
    The original mute box always reaches the domain boundary, so this is a
    dimension reduction rather than a pruning of the whole bundle.
    """

    box: Tuple[object, ...]
    mute_indices: Tuple[int, ...]
    fixed_directions: Tuple[int, ...]
    certificates: Tuple[MonotonicityCertificate, ...]

    @property
    def is_reduced(self) -> bool:
        return bool(self.fixed_directions)


@dataclass(frozen=True)
class GraphSubdivisionResult:
    """Two-sided enclosure produced by graph subdivision."""

    enclosure: object
    lower_bound: float
    upper_bound: float
    iterations: int
    retained_bands: int
    mute_index: int
    mute_indices: Tuple[int, ...]
    has_certified_optimum: bool


def _validate_mute_indices(
    box: object,
    mute_index: Optional[int] = None,
    mute_indices: Optional[Sequence[int]] = None,
) -> Tuple[int, ...]:
    """Normalize one or several mute coordinates to a sorted unique tuple."""
    dimension = len(box)
    if mute_indices is not None:
        if isinstance(mute_indices, (int, np.integer)):
            raw_indices = (int(mute_indices),)
        else:
            try:
                raw_indices = tuple(int(index) for index in mute_indices)
            except (TypeError, ValueError) as exc:
                raise TypeError('mute indices must be integers') from exc
        if not raw_indices:
            raise ValueError('at least one mute coordinate is required')
        if len(set(raw_indices)) != len(raw_indices):
            raise ValueError('mute indices must be distinct')
    elif mute_index is None:
        raw_indices = (int(np.argmax(asinterval(box).wid)),)
    elif isinstance(mute_index, (int, np.integer)):
        raw_indices = (int(mute_index),)
    else:
        raise TypeError('the mute index must be an integer')

    for index in raw_indices:
        if index < 0 or index >= dimension:
            raise ValueError('a mute index is outside the domain')
    return tuple(sorted(raw_indices))


def _mute_box(box: Tuple[object, ...], mute_indices: Tuple[int, ...]) -> object:
    """Build the interval vector for the level equation in ``t``."""
    return asinterval([Interval(box[index].a, box[index].b) for index in mute_indices])


def _fixed_bindings(box: Tuple[object, ...]) -> list:
    """Freeze all coordinates at their midpoints for line probes."""
    return [Interval(bound.mid, bound.mid) for bound in box]


def _bind_mute(bindings: list, index: int, value: object) -> Tuple[object, ...]:
    result = list(bindings)
    result[index] = asinterval(value)
    return tuple(result)


def _rounding_tolerance(*values: float) -> float:
    """Scale for the tiny outward rounding introduced by interval endpoints."""
    return 1e-12 * max(1.0, *(abs(float(value)) for value in values))


def _levels_may_intersect(value_range: object, level_band: object) -> bool:
    """Test overlap of a range enclosure and a level band up to rounding."""
    difference = value_range - level_band
    lower, upper = float(difference.a), float(difference.b)
    tolerance = _rounding_tolerance(lower, upper)
    return lower <= tolerance and upper >= -tolerance


def _attainable_level(
    level_band: object, attainable_lower: float, attainable_upper: float
) -> Optional[float]:
    """Pick an attainable level covered by the band, allowing for rounding."""
    band_lower, band_upper = float(level_band.a), float(level_band.b)
    lower, upper = float(attainable_lower), float(attainable_upper)
    candidate = max(band_lower, lower)
    limit = min(band_upper, upper)
    if candidate > limit + _rounding_tolerance(candidate, limit):
        return None
    return min(max(candidate, lower), upper)


def _line_endpoint_values(
    expression: IntervalExpression,
    box: Tuple[object, ...],
    mute_index: int,
) -> Tuple[float, float]:
    """Evaluate ``f`` at the two endpoints of one mute coordinate."""
    box = tuple(as_interval_vector(box))
    bindings = _fixed_bindings(box)
    mute_bound = box[mute_index]
    left_value = float(
        natural_form(expression, _bind_mute(bindings, mute_index, mute_bound.a)).a
    )
    right_value = float(
        natural_form(expression, _bind_mute(bindings, mute_index, mute_bound.b)).a
    )
    return min(left_value, right_value), max(left_value, right_value)


def monotone_level_witness(
    expression: IntervalExpression,
    box: Tuple[object, ...],
    level_band: object,
    mute_index: int,
) -> Optional[float]:
    """Certify a level by monotonicity along one mute coordinate (§3.7в).

    A sign-definite derivative enclosure on the whole box makes ``f`` monotone
    in that direction for every fixed choice of the other coordinates. The
    endpoint values then give an exact line range, and the intermediate value
    theorem certifies every level between its endpoints.
    """
    certificate = monotonicity_test(expression, box, mute_index)
    if not certificate.excludes_interior_extremum:
        return None

    line_lower, line_upper = _line_endpoint_values(expression, box, mute_index)
    return _attainable_level(level_band, line_lower, line_upper)


def _krawczyk_witness(
    expression: IntervalExpression,
    box: Tuple[object, ...],
    level_band: object,
    mute_index: int,
) -> Optional[float]:
    """Certify a simple root of the level equation along one mute line."""
    box = tuple(as_interval_vector(box))
    bindings = _fixed_bindings(box)
    level_width = float(level_band.b) - float(level_band.a)
    candidates = (
        float(level_band.mid),
        float(level_band.a) + 0.25 * level_width,
        float(level_band.a),
    )
    mute_box = _mute_box(box, (mute_index,))

    for level in candidates:
        def residual(t):
            point_bindings = _bind_mute(bindings, mute_index, t[0])
            return natural_form(expression, point_bindings) - Interval(level, level)

        def jacobian(t):
            point_bindings = _bind_mute(bindings, mute_index, t[0])
            return jacobian_enclosure(expression, point_bindings)

        try:
            certificate = krawczyk_certificate(residual, jacobian, mute_box)
        except (ValueError, ZeroDivisionError, FloatingPointError):
            continue
        if certificate.has_solution:
            return level
    return None


def _corner_bindings(
    box: Tuple[object, ...],
    mute_indices: Tuple[int, ...],
    bindings: Tuple[object, ...],
) -> list:
    """Return point bindings at up to ``2**s`` corners of the mute bundle."""
    choices = [(box[index].a, box[index].b) for index in mute_indices]
    points = []
    for combination in product(*choices):
        point = list(bindings)
        for index, value in zip(mute_indices, combination):
            point[index] = Interval(value, value)
        points.append(tuple(point))
    return points


def _mute_probe_points(
    box: Tuple[object, ...], mute_indices: Tuple[int, ...]
) -> list:
    """Return point bindings inside the mute bundle for IVT certificates."""
    bindings = tuple(_fixed_bindings(box))
    if len(mute_indices) <= 4:
        return _corner_bindings(box, mute_indices, bindings)
    points = [bindings]
    for index in mute_indices:
        for endpoint in (box[index].a, box[index].b):
            point = list(bindings)
            point[index] = Interval(endpoint, endpoint)
            points.append(tuple(point))
    return points


def multidimensional_level_witness(
    expression: IntervalExpression,
    box: Tuple[object, ...],
    level_band: object,
    mute_indices: Tuple[int, ...],
) -> Optional[float]:
    """Certify a level by the intermediate value theorem on a mute bundle.

    The mute bundle is connected, so the set of its attainable values is an
    interval. Evaluating ``f`` at several of its points gives a proved
    subinterval of that value set; any level in the intersection with the level
    band is therefore attainable. For one mute coordinate this reduces to the
    usual endpoint sign test.
    """
    box = tuple(as_interval_vector(box))
    indices = _validate_mute_indices(box, mute_indices=mute_indices)
    values = [
        float(natural_form(expression, point).a)
        for point in _mute_probe_points(box, indices)
    ]
    if not values:
        return None
    line_lower, line_upper = min(values), max(values)
    return _attainable_level(level_band, line_lower, line_upper)


def reduce_mute_directions(
    expression: IntervalExpression,
    box: object,
    mute_indices: Tuple[int, ...],
    domain: Optional[object] = None,
) -> MuteGradientReduction:
    """Collapse mute directions whose gradient excludes a stationary point.

    This is the graph-subdivision form of Shary's gradient test (§3.7в): mute
    boxes always touch the domain boundary, so a sign-definite derivative fixes
    the coordinate at its minimizing endpoint instead of pruning the bundle.
    """
    candidate = tuple(as_interval_vector(box))
    indices = _validate_mute_indices(candidate, mute_indices=mute_indices)
    reference = tuple(as_interval_vector(domain)) if domain is not None else candidate
    reduced = [bound.copy() for bound in candidate]
    fixed_directions = []
    certificates = []

    for index in indices:
        certificate = monotonicity_test(expression, candidate, index, reference)
        certificates.append(certificate)
        endpoint = certificate.minimizing_endpoint
        if endpoint is not None:
            value = candidate[index].a if endpoint == 'a' else candidate[index].b
            reduced[index] = Interval(value, value)
            fixed_directions.append(index)

    return MuteGradientReduction(
        tuple(reduced), indices, tuple(fixed_directions), tuple(certificates)
    )


def _tight_range(expression: IntervalExpression, box: Tuple[object, ...]) -> object:
    """Enclose a function range with a second-order form (Shary §3.6г)."""
    if len(box) == 1:
        return univariate_taylor_form(expression, box[0], order=2)
    return taylor_form(expression, box)


def _mute_subboxes(
    box: Tuple[object, ...], mute_indices: Tuple[int, ...], splits: int
) -> list:
    """Adaptively partition a mute bundle into at most ``splits`` subboxes."""
    subboxes = [tuple(box)]
    while len(subboxes) < splits:
        target_index = None
        target_subbox = None
        target_width = 0.0
        for candidate in subboxes:
            for index in mute_indices:
                width = float(candidate[index].b) - float(candidate[index].a)
                if width > target_width:
                    target_width = width
                    target_index = index
                    target_subbox = candidate
        if target_subbox is None:
            break
        lower_half, upper_half = split_interval_box(
            asinterval(target_subbox), target_index
        )
        subboxes.remove(target_subbox)
        subboxes.extend((tuple(lower_half), tuple(upper_half)))
    return subboxes


def level_equation_status(
    expression: IntervalExpression,
    box: object,
    level_band: object,
    mute_index: int = 0,
    mute_indices: Optional[Sequence[int]] = None,
    use_gradient: bool = True,
    mute_splits: int = 32,
    domain: Optional[object] = None,
    use_mute_gradient: bool = False,
    lower_floor: Optional[float] = None,
) -> LevelStatus:
    """Classify ``f(x) - l = 0`` for ``l`` in the level band.

    The three outcomes follow Shary §3.7: ``INCONSISTENT`` (proved by range
    exclusion over every subbundle of the mute coordinates), ``CONSISTENT``
    (a level is certified attainable) and ``POSSIBLE`` (no definitive
    conclusion, so the band must be retained). With several mute coordinates
    the test probes bundles of planes (3.55) instead of single lines.
    """
    if mute_splits < 1:
        raise ValueError('mute_splits must be positive')

    normalized = tuple(as_interval_vector(box))
    indices = _validate_mute_indices(normalized, mute_index, mute_indices)
    level_interval = asinterval(level_band)
    normalized_level = Interval(level_interval.a, level_interval.b)

    if lower_floor is not None and float(normalized_level.b) <= lower_floor:
        return LevelStatus(INCONSISTENT, None, 'certified lower bound')

    if use_gradient and use_mute_gradient:
        reduction = reduce_mute_directions(
            expression, normalized, indices, domain=domain
        )
        normalized = reduction.box

    possibly_consistent = False
    for sub_box in _mute_subboxes(normalized, indices, mute_splits):
        if _levels_may_intersect(_tight_range(expression, sub_box), normalized_level):
            possibly_consistent = True

        if use_gradient:
            for index in indices:
                witness = monotone_level_witness(
                    expression, sub_box, normalized_level, index
                )
                if witness is not None:
                    return LevelStatus(CONSISTENT, witness, 'monotonicity')
                witness = _krawczyk_witness(
                    expression, sub_box, normalized_level, index
                )
                if witness is not None:
                    return LevelStatus(CONSISTENT, witness, 'krawczyk')

        witness = multidimensional_level_witness(
            expression, sub_box, normalized_level, indices
        )
        if witness is not None:
            return LevelStatus(CONSISTENT, witness, 'intermediate value')

    if possibly_consistent:
        return LevelStatus(POSSIBLE, None, 'undecided')
    return LevelStatus(INCONSISTENT, None, 'range exclusion')


def _evaluation_box(
    band: list, domain: object, mute_indices: Tuple[int, ...]
) -> Tuple[object, ...]:
    """Replace the non-mute bundle coordinates into the original domain box."""
    other_indices = [
        index for index in range(len(domain)) if index not in mute_indices
    ]
    box = [domain[index] for index in range(len(domain))]
    for component, coordinate in enumerate(other_indices):
        box[coordinate] = band[component]
    return tuple(box)


def graph_subdivision(
    expression: IntervalExpression,
    x0: object,
    eps: float = 1e-4,
    mute_index: Optional[int] = None,
    maxiter: int = 2000,
    use_gradient: bool = True,
    mute_splits: int = 32,
    *,
    mute_indices: Optional[Sequence[int]] = None,
    use_mute_gradient: bool = True,
) -> GraphSubdivisionResult:
    """Shary's graph subdivision algorithm (tables 3.3 and 3.4).

    The leading band has the smallest level lower endpoint. At every step its
    widest component -- possibly the level band itself -- is bisected. Children
    are kept when the corresponding level equation is consistent or possibly
    consistent and can still improve the upper bound. A consistent child yields
    a certified attainable level and tightens the upper bound.

    ``mute_index`` selects one mute direction; ``mute_indices`` selects several
    and switches to bundles of parallel planes. Mute directions are never
    bisected directly, but a sign-definite gradient may collapse them to a
    minimizing face (§3.7в).
    """
    if eps <= 0.0:
        raise ValueError('epsilon must be positive')
    if maxiter < 0:
        raise ValueError('maxiter must be non-negative')

    domain = as_interval_vector(x0)
    mute = _validate_mute_indices(domain, mute_index, mute_indices)
    initial_level = _tight_range(expression, tuple(domain))

    # A coarse certified minimization supplies a rigorous floor for the level
    # bands. It avoids spending graph subdivisions on levels that are already
    # known to lie below the global minimum (Shary §3.6г + §3.7).
    objective = lambda bounds: _tight_range(expression, tuple(bounds))
    preliminary_options = dict(
        tol=max(eps * 0.1, 1e-14),
        maxiter=min(maxiter, 500),
    )
    try:
        preliminary = certified_globopt(
            objective,
            domain,
            lower_bound=centered_lower_bound(expression),
            **preliminary_options,
        )
    except (ValueError, TypeError, ZeroDivisionError, FloatingPointError):
        try:
            preliminary = certified_globopt(
                objective,
                domain,
                lower_bound=natural_lower_bound(objective),
                **preliminary_options,
            )
        except (ValueError, TypeError, ZeroDivisionError, FloatingPointError):
            preliminary = None
    lower_floor = (
        preliminary.lower_bound if preliminary is not None else float(initial_level.a)
    )

    lower_bound = max(float(initial_level.a), lower_floor)
    upper_bound = float(initial_level.b)

    serial_numbers = count()
    initial_band = [
        domain[index]
        for index in range(len(domain))
        if index not in mute
    ]
    initial_band.append(Interval(lower_bound, upper_bound))
    working_list = [(lower_bound, next(serial_numbers), initial_band)]
    iterations = 0

    while upper_bound - lower_bound >= eps and iterations < maxiter:
        if not working_list:
            break
        iterations += 1
        _, _, band = heappop(working_list)

        split_index = int(np.argmax([bound.wid for bound in band]))
        band_vector = asinterval(band)
        first_half, second_half = split_interval_box(band_vector, split_index)

        for child in (list(first_half), list(second_half)):
            child_level = child[-1]
            if float(child_level.a) > upper_bound:
                continue

            status = level_equation_status(
                expression,
                _evaluation_box(child, domain, mute),
                child_level,
                mute_indices=mute,
                use_gradient=use_gradient,
                mute_splits=mute_splits,
                domain=domain,
                use_mute_gradient=use_mute_gradient,
                lower_floor=lower_floor,
            )
            if status.is_inconsistent:
                continue

            heappush(
                working_list,
                (float(child_level.a), next(serial_numbers), child),
            )
            if status.is_consistent:
                upper_bound = min(upper_bound, status.witness)

        lower_bound = working_list[0][0] if working_list else upper_bound

    return GraphSubdivisionResult(
        enclosure=Interval(lower_bound, upper_bound),
        lower_bound=lower_bound,
        upper_bound=upper_bound,
        iterations=iterations,
        retained_bands=len(working_list),
        mute_index=mute[0],
        mute_indices=mute,
        has_certified_optimum=upper_bound - lower_bound <= eps,
    )
