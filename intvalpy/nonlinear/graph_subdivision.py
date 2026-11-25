"""Interval graph subdivision for global optimization (Shary §3.7).

The algorithm subdivides bundles of lines that are parallel to one *mute*
coordinate. A bundle is described by the box

    ``Z = (Z_1, ..., Z_{μ-1}, Z_{μ+1}, ..., Z_n, L)``,

where ``Z_i`` are intervals of the non-mute coordinates and ``L`` is a level
band in the range. The bundle intersects the graph of ``f`` when the interval
level equation ``f(Z_1, ..., t, ..., Z_n) - L = 0`` has a solution in the mute
coordinate. Shary's theorem (3.50) says that the global minimum is the smallest
level of a bundle that meets the graph.

A bundle is discarded only when the equation is *proved* inconsistent. Bands
whose status is merely possible are retained, so the algorithm never loses the
minimum. Consistent bands additionally tighten the upper bound by a certified
level witness. The smallest left endpoint among retained bands is always a
rigorous lower bound.
"""

from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from typing import Optional, Tuple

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
class GraphSubdivisionResult:
    """Two-sided enclosure produced by graph subdivision."""

    enclosure: object
    lower_bound: float
    upper_bound: float
    iterations: int
    retained_bands: int
    mute_index: int
    has_certified_optimum: bool


def _validate_mute_index(domain: object, mute_index: Optional[int]) -> int:
    dimension = len(domain)
    if mute_index is None:
        return int(np.argmax(domain.wid))
    if not isinstance(mute_index, (int, np.integer)):
        raise TypeError('the mute index must be an integer')
    if mute_index < 0 or mute_index >= dimension:
        raise ValueError('the mute index is outside the domain')
    return int(mute_index)


def _mute_box(box: Tuple[object, ...], mute_index: int) -> object:
    """Build the one-dimensional box for the level equation in ``t``."""
    bound = box[mute_index]
    return asinterval([Interval(bound.a, bound.b)])


def _fixed_bindings(box: Tuple[object, ...]) -> list:
    """Freeze all coordinates at their midpoints for line probes."""
    return [Interval(bound.mid, bound.mid) for bound in box]


def _bind_mute(bindings: list, mute_index: int, value: object) -> Tuple[object, ...]:
    result = list(bindings)
    result[mute_index] = asinterval(value)
    return tuple(result)


def _line_endpoint_values(
    expression: IntervalExpression,
    box: Tuple[object, ...],
    mute_index: int,
) -> Tuple[float, float]:
    """Evaluate ``f`` at the two endpoints of the mute coordinate."""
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
    """Certify a level by monotonicity along the mute coordinate (§3.7в).

    A sign-definite derivative enclosure on the whole box makes ``f`` monotone
    in the mute direction for every fixed choice of the other coordinates. The
    endpoint values then give an exact line range, and the intermediate value
    theorem certifies every level between its endpoints.
    """
    certificate = monotonicity_test(expression, box, mute_index)
    if not certificate.excludes_interior_extremum:
        return None

    line_lower, line_upper = _line_endpoint_values(expression, box, mute_index)
    witness = max(float(level_band.a), line_lower)
    if witness <= min(float(level_band.b), line_upper):
        return witness
    return None


def _sign_change_witness(
    expression: IntervalExpression,
    box: Tuple[object, ...],
    level_band: object,
    mute_index: int,
) -> Optional[float]:
    """Certify a level by a sign change at the mute-coordinate endpoints."""
    line_lower, line_upper = _line_endpoint_values(expression, box, mute_index)
    witness = max(float(level_band.a), line_lower)
    if witness <= min(float(level_band.b), line_upper):
        return witness
    return None


def _krawczyk_witness(
    expression: IntervalExpression,
    box: Tuple[object, ...],
    level_band: object,
    mute_index: int,
) -> Optional[float]:
    """Certify a simple root of the univariate level equation."""
    box = tuple(as_interval_vector(box))
    bindings = _fixed_bindings(box)
    level_width = float(level_band.b) - float(level_band.a)
    candidates = (
        float(level_band.mid),
        float(level_band.a) + 0.25 * level_width,
        float(level_band.a),
    )
    mute_box = _mute_box(box, mute_index)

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


def _tight_range(expression: IntervalExpression, box: Tuple[object, ...]) -> object:
    """Enclose a function range with a second-order form (Shary §3.6г)."""
    if len(box) == 1:
        return univariate_taylor_form(expression, box[0], order=2)
    return taylor_form(expression, box)


def _mute_subintervals(box: Tuple[object, ...], mute_index: int, splits: int) -> list:
    """Partition the mute coordinate for a finer level-equation probe."""
    bound = box[mute_index]
    width = float(bound.b) - float(bound.a)
    if width == 0.0 or splits <= 1:
        return [bound]
    step = width / splits
    subintervals = []
    for index in range(splits):
        left = float(bound.a) + index * step
        right = float(bound.a) + (index + 1) * step
        subintervals.append(Interval(left, right, sortQ=False))
    return subintervals


def level_equation_status(
    expression: IntervalExpression,
    box: object,
    level_band: object,
    mute_index: int,
    use_gradient: bool = True,
    mute_splits: int = 16,
    lower_floor: Optional[float] = None,
) -> LevelStatus:
    """Classify ``f(x) - l = 0`` for ``l`` in the level band.

    The three outcomes follow Shary §3.7: ``INCONSISTENT`` (proved by range
    exclusion over every subinterval of the mute coordinate), ``CONSISTENT``
    (a level is certified attainable) and ``POSSIBLE`` (no definitive
    conclusion, so the band must be retained).
    """
    if mute_splits < 1:
        raise ValueError('mute_splits must be positive')

    normalized = tuple(as_interval_vector(box))
    index = _validate_mute_index(normalized, mute_index)
    level_interval = asinterval(level_band)
    normalized_level = Interval(level_interval.a, level_interval.b)

    if lower_floor is not None and float(normalized_level.b) <= lower_floor:
        return LevelStatus(INCONSISTENT, None, 'certified lower bound')

    possibly_consistent = False
    for subinterval in _mute_subintervals(normalized, index, mute_splits):
        sub_box = list(normalized)
        sub_box[index] = subinterval
        sub_box = tuple(sub_box)

        if 0.0 in _tight_range(expression, sub_box) - normalized_level:
            possibly_consistent = True

        if use_gradient:
            witness = monotone_level_witness(
                expression, sub_box, normalized_level, index
            )
            if witness is not None:
                return LevelStatus(CONSISTENT, witness, 'monotonicity')

        witness = _krawczyk_witness(expression, sub_box, normalized_level, index)
        if witness is not None:
            return LevelStatus(CONSISTENT, witness, 'krawczyk')

        witness = _sign_change_witness(expression, sub_box, normalized_level, index)
        if witness is not None:
            return LevelStatus(CONSISTENT, witness, 'intermediate value')

    if possibly_consistent:
        return LevelStatus(POSSIBLE, None, 'undecided')
    return LevelStatus(INCONSISTENT, None, 'range exclusion')


def _evaluation_box(band: list, domain: object, mute_index: int) -> Tuple[object, ...]:
    """Replace the non-mute bundle coordinates into the original domain box."""
    other_indices = [index for index in range(len(domain)) if index != mute_index]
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
) -> GraphSubdivisionResult:
    """Shary's graph subdivision algorithm (table 3.3).

    The leading band has the smallest level lower endpoint. At every step its
    widest component -- possibly the level band itself -- is bisected. Children
    are kept when the corresponding level equation is consistent or possibly
    consistent and can still improve the upper bound. A consistent child yields
    a certified attainable level and tightens the upper bound.
    """
    if eps <= 0.0:
        raise ValueError('epsilon must be positive')
    if maxiter < 0:
        raise ValueError('maxiter must be non-negative')

    domain = as_interval_vector(x0)
    mute = _validate_mute_index(domain, mute_index)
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
    initial_band = [domain[index] for index in range(len(domain)) if index != mute]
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
                mute,
                use_gradient=use_gradient,
                mute_splits=mute_splits,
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
        mute_index=mute,
        has_certified_optimum=upper_bound - lower_bound <= eps,
    )
