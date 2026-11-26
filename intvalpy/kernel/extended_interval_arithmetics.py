"""Other interval arithmetics from Shary §1.11.

The module collects four families:

* Kahan's extended arithmetic with unbounded and disconnected sets (§1.11a);
* multiinterval arithmetic over finite unions of intervals (§1.11b);
* segment arithmetic over open and half-open intervals (§1.11в);
* an executable distributivity checker for §1.11г.

The available book text names distributive interval arithmetics but gives no
formulas for them.  This module therefore supplies a checker for a caller's
operations instead of inventing a specific algebra and claiming theorems about
it.  All other certificates report only what they actually verify.
"""

from dataclasses import dataclass
from typing import Callable, Iterable, Sequence, Tuple

import numpy as np

from .preprocessing import asinterval
from .real_intervals import Interval
from .utils import dist, subset


_POSITIVE_INFINITY = float('inf')
_NEGATIVE_INFINITY = float('-inf')


def _merge_bounds(pieces: Iterable[Tuple[float, float, bool, bool]]) -> list:
    """Merge overlapping or touching extended pieces."""
    ordered = sorted((low, high, left_open, right_open) for low, high, left_open, right_open in pieces)
    merged = []
    for low, high, left_open, right_open in ordered:
        if high < low:
            continue
        if not merged:
            merged.append([low, high, left_open, right_open])
            continue
        previous = merged[-1]
        if low < previous[1]:
            previous_high = previous[1]
            previous[1] = max(previous_high, high)
            if high > previous_high:
                previous[3] = right_open
            elif high == previous_high:
                previous[3] = previous[3] and right_open
        else:
            merged.append([low, high, left_open, right_open])
    return [tuple(piece) for piece in merged]


@dataclass(frozen=True)
class KahanPiece:
    """One extended real piece, possibly unbounded and possibly open."""

    low: float
    high: float
    left_open: bool = False
    right_open: bool = False

    def __post_init__(self):
        low = float(self.low)
        high = float(self.high)
        if high < low:
            raise ValueError('Kahan piece endpoints must be ordered')
        object.__setattr__(self, 'low', low)
        object.__setattr__(self, 'high', high)
        object.__setattr__(self, 'left_open', bool(self.left_open))
        object.__setattr__(self, 'right_open', bool(self.right_open))

    def contains(self, point: float) -> bool:
        """Whether a finite point belongs to the piece."""
        lower_ok = point > self.low if self.left_open else point >= self.low
        upper_ok = point < self.high if self.right_open else point <= self.high
        return bool(lower_ok and upper_ok)

    def __repr__(self) -> str:
        left = ']' if self.left_open else '['
        right = '[' if self.right_open else ']'
        return f'{left}{self.low}, {self.high}{right}'


@dataclass(frozen=True)
class KahanInterval:
    """A finite union of extended real pieces as used by Kahan arithmetic."""

    pieces: Tuple[KahanPiece, ...]

    def __post_init__(self):
        normalized = _merge_bounds(
            (piece.low, piece.high, piece.left_open, piece.right_open)
            for piece in self.pieces
        )
        object.__setattr__(
            self,
            'pieces',
            tuple(KahanPiece(*piece) for piece in normalized),
        )

    @classmethod
    def point(cls, value: float) -> 'KahanInterval':
        """Build a closed degenerate extended interval."""
        numeric = float(value)
        return cls((KahanPiece(numeric, numeric),))

    @classmethod
    def whole_line(cls) -> 'KahanInterval':
        """Return the whole extended real line."""
        return cls((KahanPiece(_NEGATIVE_INFINITY, _POSITIVE_INFINITY, True, True),))

    def contains(self, point: float) -> bool:
        """Whether a finite point belongs to the extended set."""
        return any(piece.contains(float(point)) for piece in self.pieces)

    def intersect(self, other: object) -> 'KahanInterval':
        """Intersect with another extended set, modelling (1.101) post-processing."""
        other_value = (
            other if isinstance(other, KahanInterval) else KahanInterval.point(other)
        )
        resulting = []
        for first in self.pieces:
            for second in other_value.pieces:
                low = max(first.low, second.low)
                high = min(first.high, second.high)
                if high < low:
                    continue
                left_open = first.left_open if first.low >= second.low else second.left_open
                right_open = first.right_open if first.high <= second.high else second.right_open
                if low == high and (left_open or right_open):
                    continue
                resulting.append(KahanPiece(low, high, left_open, right_open))
        return type(self)(tuple(resulting))

    def reciprocal(self) -> 'KahanInterval':
        """Reciprocal according to Kahan's division rules (1.101)."""
        resulting = []
        for piece in self.pieces:
            includes_zero = piece.low <= 0.0 <= piece.high and not (
                piece.high == 0.0 and piece.right_open
            )
            zero_as_closed_endpoint = (
                piece.low == 0.0 and not piece.left_open
            ) or (piece.high == 0.0 and not piece.right_open)
            if includes_zero and (piece.low < 0.0 < piece.high or zero_as_closed_endpoint):
                return type(self).whole_line()
            if piece.high < 0.0 or (piece.high == 0.0 and piece.right_open):
                low = (
                    1.0 / piece.high
                    if np.isfinite(piece.high) and piece.high != 0.0
                    else (_NEGATIVE_INFINITY if piece.high == 0.0 else 0.0)
                )
                high = (
                    1.0 / piece.low if np.isfinite(piece.low) else 0.0
                )
                resulting.append(
                    KahanPiece(low, high, piece.right_open, piece.left_open)
                )
                continue
            if piece.low > 0.0 or (piece.low == 0.0 and piece.left_open):
                low = 1.0 / piece.high if np.isfinite(piece.high) else 0.0
                high = (
                    1.0 / piece.low
                    if np.isfinite(piece.low) and piece.low > 0.0
                    else _POSITIVE_INFINITY
                )
                if piece.low == 0.0:
                    high = _POSITIVE_INFINITY
                resulting.append(
                    KahanPiece(low, high, piece.right_open, piece.left_open)
                )
                continue
            return type(self).whole_line()
        return type(self)(tuple(resulting))

    def __mul__(self, other: object) -> 'KahanInterval':
        other_value = (
            other if isinstance(other, KahanInterval) else KahanInterval.point(other)
        )
        resulting = []
        for first in self.pieces:
            for second in other_value.pieces:
                corners = (
                    (first.low, second.low),
                    (first.low, second.high),
                    (first.high, second.low),
                    (first.high, second.high),
                )
                values = []
                for left, right in corners:
                    if (np.isinf(left) and right == 0.0) or (
                        np.isinf(right) and left == 0.0
                    ):
                        return type(self).whole_line()
                    values.append(left * right)
                if any(np.isnan(value) for value in values):
                    return type(self).whole_line()
                resulting.append(KahanPiece(min(values), max(values)))
        return type(self)(tuple(resulting))

    def __truediv__(self, other: object) -> 'KahanInterval':
        other_value = (
            other if isinstance(other, KahanInterval) else KahanInterval.point(other)
        )
        return self * other_value.reciprocal()

    def __repr__(self) -> str:
        return f'KahanInterval({self.pieces})'


@dataclass(frozen=True)
class KahanDivisionResult:
    """Outcome of Kahan division (1.101) on finite samples."""

    numerator: KahanInterval
    denominator: KahanInterval
    quotient: KahanInterval
    sample_count: int
    contained_count: int
    is_whole_line: bool
    is_certified: bool


def kahan_division_certificate(
    numerator: KahanInterval,
    denominator: KahanInterval,
    samples: Sequence[float],
) -> KahanDivisionResult:
    """Check Kahan division on sampled representatives and endpoints."""
    values = tuple(float(value) for value in samples)
    if not values:
        raise ValueError('at least one division sample is required')
    quotient = numerator / denominator
    contained = sum(
        1
        for numerator_sample in values
        for denominator_sample in values
        if denominator_sample != 0.0
        and numerator.contains(numerator_sample)
        and denominator.contains(denominator_sample)
        and quotient.contains(numerator_sample / denominator_sample)
    )
    candidates = sum(
        1
        for numerator_sample in values
        for denominator_sample in values
        if denominator_sample != 0.0
        and numerator.contains(numerator_sample)
        and denominator.contains(denominator_sample)
    )
    if candidates == 0:
        raise ValueError('no valid quotient representatives in the supplied samples')
    return KahanDivisionResult(
        numerator=numerator,
        denominator=denominator,
        quotient=quotient,
        sample_count=candidates,
        contained_count=contained,
        is_whole_line=bool(
            quotient.pieces
            == (KahanPiece(_NEGATIVE_INFINITY, _POSITIVE_INFINITY, True, True),)
        ),
        is_certified=bool(contained == candidates),
    )


def kahan_classical_agreement_certificate(
    numerator: object, denominator: object
) -> bool:
    """Kahan and classical division agree when the divisor excludes zero."""
    numerator_interval = asinterval(numerator)
    denominator_interval = asinterval(denominator)
    if denominator_interval.a <= 0.0 <= denominator_interval.b:
        return False
    kahan_result = KahanInterval(
        (KahanPiece(float(numerator_interval.a), float(numerator_interval.b)),)
    ) / KahanInterval(
        (KahanPiece(float(denominator_interval.a), float(denominator_interval.b)),)
    )
    classical_result = numerator_interval / denominator_interval
    return bool(
        len(kahan_result.pieces) == 1
        and np.isclose(kahan_result.pieces[0].low, float(classical_result.a))
        and np.isclose(kahan_result.pieces[0].high, float(classical_result.b))
    )


def _as_interval_piece(value: object) -> Tuple[float, float]:
    interval_value = asinterval(value)
    return float(interval_value.a), float(interval_value.b)


@dataclass(frozen=True)
class MultiInterval:
    """A finite union of proper intervals, normalized to disjoint pieces."""

    components: Tuple[object, ...]

    def __post_init__(self):
        bounds = [
            (low, high, False, False)
            for low, high in (_as_interval_piece(value) for value in self.components)
        ]
        merged = _merge_bounds(bounds)
        object.__setattr__(
            self,
            'components',
            tuple(Interval(low, high) for low, high, _, _ in merged),
        )

    @classmethod
    def from_values(cls, values: Iterable[object]) -> 'MultiInterval':
        """Build a multiinterval from scalars and intervals."""
        return cls(tuple(asinterval(value) for value in values))

    def contains(self, point: float) -> bool:
        """Whether a point belongs to any component."""
        return any(float(component.a) <= point <= float(component.b) for component in self.components)

    def is_included(self, other: 'MultiInterval') -> bool:
        """Whether every component is covered by the other multiinterval."""
        return all(
            any(
                float(component.a) >= float(candidate.a)
                and float(component.b) <= float(candidate.b)
                for candidate in other.components
            )
            for component in self.components
        )

    def hull(self) -> object:
        """Smallest ordinary interval containing all components."""
        return Interval(
            min(float(component.a) for component in self.components),
            max(float(component.b) for component in self.components),
        )

    def _operate(self, other: 'MultiInterval', operation: str) -> 'MultiInterval':
        if operation == '+':
            combine = lambda left, right: left + right
        elif operation == '-':
            combine = lambda left, right: left - right
        elif operation == '*':
            combine = lambda left, right: left * right
        elif operation == '/':
            if any(
                float(component.a) <= 0.0 <= float(component.b)
                for component in other.components
            ):
                raise ValueError('multiinterval division requires zero-free components')
            combine = lambda left, right: left / right
        else:
            raise ValueError(f'unsupported multiinterval operation: {operation}')
        return type(self)(
            tuple(
                combine(left, right)
                for left in self.components
                for right in other.components
            )
        )

    def __add__(self, other: 'MultiInterval') -> 'MultiInterval':
        return self._operate(other, '+')

    def __sub__(self, other: 'MultiInterval') -> 'MultiInterval':
        return self._operate(other, '-')

    def __mul__(self, other: 'MultiInterval') -> 'MultiInterval':
        return self._operate(other, '*')

    def __truediv__(self, other: 'MultiInterval') -> 'MultiInterval':
        return self._operate(other, '/')

    def __repr__(self) -> str:
        return f'MultiInterval({self.components})'


@dataclass(frozen=True)
class MultiIntervalCancellationResult:
    """Shary's counterexample to cancellation in multiinterval arithmetic."""

    left_disconnected: MultiInterval
    left_hull: MultiInterval
    addend: MultiInterval
    disconnected_sum: MultiInterval
    hull_sum: MultiInterval
    cancellation_fails: bool


@dataclass(frozen=True)
class MultiIntervalGrowthResult:
    """Component count before and after a multiinterval operation."""

    operation: str
    left_components: int
    right_components: int
    result_components: int
    maximum_expected_components: int


def multiinterval_cancellation_counterexample() -> MultiIntervalCancellationResult:
    """Reproduce ``([1,2] ∪ [4,5]) + [0,2.5] = [1,5] + [0,2.5]``."""
    disconnected = MultiInterval.from_values((Interval(1, 2), Interval(4, 5)))
    hull = MultiInterval.from_values((Interval(1, 5),))
    addend = MultiInterval.from_values((Interval(0, 2.5),))
    disconnected_sum = disconnected + addend
    hull_sum = hull + addend
    return MultiIntervalCancellationResult(
        left_disconnected=disconnected,
        left_hull=hull,
        addend=addend,
        disconnected_sum=disconnected_sum,
        hull_sum=hull_sum,
        cancellation_fails=bool(
            disconnected.components != hull.components
            and disconnected_sum.components == hull_sum.components
        ),
    )


def multiinterval_growth_certificate(
    left: MultiInterval, right: MultiInterval, operation: str
) -> MultiIntervalGrowthResult:
    """Report the component growth caused by a multiinterval operation."""
    result = left._operate(right, operation)
    return MultiIntervalGrowthResult(
        operation=operation,
        left_components=len(left.components),
        right_components=len(right.components),
        result_components=len(result.components),
        maximum_expected_components=len(left.components) * len(right.components),
    )


@dataclass(frozen=True)
class Segment:
    """An open, half-open or closed real segment."""

    low: float
    high: float
    left_closed: bool = True
    right_closed: bool = True

    def __post_init__(self):
        low = float(self.low)
        high = float(self.high)
        if high < low:
            raise ValueError('segment endpoints must be ordered')
        object.__setattr__(self, 'low', low)
        object.__setattr__(self, 'high', high)
        object.__setattr__(self, 'left_closed', bool(self.left_closed))
        object.__setattr__(self, 'right_closed', bool(self.right_closed))

    def contains(self, point: float) -> bool:
        """Whether a point belongs to the segment."""
        numeric = float(point)
        lower_ok = numeric >= self.low if self.left_closed else numeric > self.low
        upper_ok = numeric <= self.high if self.right_closed else numeric < self.high
        return bool(lower_ok and upper_ok)

    def closure(self) -> object:
        """Closed interval with the same endpoints."""
        return Interval(self.low, self.high)

    def reciprocal(self) -> 'Segment':
        """Reciprocal segment, excluding zero when it is an open endpoint."""
        if self.low < 0.0 < self.high or (
            self.low == 0.0 and self.left_closed
        ) or (self.high == 0.0 and self.right_closed):
            raise ValueError('segment reciprocal requires zero outside the segment')
        if self.high == 0.0 and self.right_open():
            return Segment(
                _NEGATIVE_INFINITY,
                1.0 / self.low,
                True,
                self.left_closed,
            )
        if self.low == 0.0 and self.left_open():
            return Segment(
                1.0 / self.high,
                _POSITIVE_INFINITY,
                self.right_closed,
                True,
            )
        from math import isfinite

        low = 1.0 / self.high if isfinite(self.high) else 0.0
        high = 1.0 / self.low if isfinite(self.low) else 0.0
        return Segment(
            min(low, high), max(low, high), self.right_closed, self.left_closed
        )

    def right_open(self) -> bool:
        """Whether the right endpoint is excluded."""
        return not self.right_closed

    def left_open(self) -> bool:
        """Whether the left endpoint is excluded."""
        return not self.left_closed

    def __add__(self, other: 'Segment') -> 'Segment':
        return Segment(
            self.low + other.low,
            self.high + other.high,
            self.left_closed and other.left_closed,
            self.right_closed and other.right_closed,
        )

    def __sub__(self, other: 'Segment') -> 'Segment':
        return Segment(
            self.low - other.high,
            self.high - other.low,
            self.left_closed and other.right_closed,
            self.right_closed and other.left_closed,
        )

    def __mul__(self, other: 'Segment') -> 'Segment':
        corner_flags = (
            (self.low * other.low, self.left_closed and other.left_closed),
            (self.low * other.high, self.left_closed and other.right_closed),
            (self.high * other.low, self.right_closed and other.left_closed),
            (self.high * other.high, self.right_closed and other.right_closed),
        )
        minimum_value = min(value for value, _ in corner_flags)
        maximum_value = max(value for value, _ in corner_flags)
        minimum_closed = all(
            closed for value, closed in corner_flags if value == minimum_value
        )
        maximum_closed = all(
            closed for value, closed in corner_flags if value == maximum_value
        )
        return Segment(
            minimum_value,
            maximum_value,
            minimum_closed,
            maximum_closed,
        )

    def __truediv__(self, other: 'Segment') -> 'Segment':
        return self * other.reciprocal()

    def __repr__(self) -> str:
        return f'Segment({self.low}, {self.high}, {self.left_closed}, {self.right_closed})'


@dataclass(frozen=True)
class SegmentClosureResult:
    """Difference between a segment operation and the operation on closures."""

    segment_result: Segment
    closure_result: object
    low_difference: float
    high_difference: float
    endpoints_coincide: bool


@dataclass(frozen=True)
class NestedSegmentResult:
    """Nested segments with an empty intersection, as in §1.11в."""

    is_nested: bool
    intersection_is_empty: bool
    metric_collision: bool
    is_certified: bool


def segment_closure_certificate(
    left: Segment, right: Segment, operation: str
) -> SegmentClosureResult:
    """Compare a segment operation with the same operation on closed intervals."""
    if operation == '+':
        segment_result = left + right
        closure_result = left.closure() + right.closure()
    elif operation == '-':
        segment_result = left - right
        closure_result = left.closure() - right.closure()
    elif operation == '*':
        segment_result = left * right
        closure_result = left.closure() * right.closure()
    elif operation == '/':
        segment_result = left / right
        closure_result = left.closure() / right.closure()
    else:
        raise ValueError(f'unsupported segment operation: {operation}')
    low_difference = abs(segment_result.low - float(closure_result.a))
    high_difference = abs(segment_result.high - float(closure_result.b))
    return SegmentClosureResult(
        segment_result=segment_result,
        closure_result=closure_result,
        low_difference=low_difference,
        high_difference=high_difference,
        endpoints_coincide=bool(
            low_difference <= 1e-12 and high_difference <= 1e-12
        ),
    )


def nested_segment_emptiness_certificate(segments: Sequence[Segment]) -> NestedSegmentResult:
    """Check nesting, empty intersection and zero closure distance."""
    values = tuple(segments)
    if not values:
        raise ValueError('at least one segment is required')
    is_nested = all(
        values[index + 1].low >= values[index].low
        and values[index + 1].high <= values[index].high
        for index in range(len(values) - 1)
    )
    lower_bound = max(value.low for value in values)
    upper_bound = min(value.high for value in values)
    intersection_is_empty = bool(
        lower_bound > upper_bound
        or (
            lower_bound == upper_bound
            and (any(value.left_open() and value.low == lower_bound for value in values)
                 or any(value.right_open() and value.high == upper_bound for value in values))
        )
    )
    last = values[-1]
    closed_twin = Segment(last.low, last.high, True, True)
    metric_collision = bool(
        float(dist(last.closure(), closed_twin.closure())) == 0.0
        and (last.left_open() or last.right_open())
    )
    return NestedSegmentResult(
        is_nested=is_nested,
        intersection_is_empty=intersection_is_empty,
        metric_collision=metric_collision,
        is_certified=bool(is_nested and intersection_is_empty and metric_collision),
    )


@dataclass(frozen=True)
class DistributivityCertificate:
    """Check of distributivity and inclusion monotonicity for supplied operations."""

    operation: str
    lhs: object
    rhs: object
    is_distributive: bool
    inclusion_monotone: bool
    tolerance: float


def distributivity_certificate(
    left: object,
    right: object,
    third: object,
    add: Callable[[object, object], object],
    multiply: Callable[[object, object], object],
    tolerance: float = 0.0,
) -> DistributivityCertificate:
    """Check ``a*(b+c) = a*b + a*c`` for arbitrary binary operations."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    lhs = multiply(left, add(right, third))
    rhs = add(multiply(left, right), multiply(left, third))
    if hasattr(lhs, 'a') and hasattr(rhs, 'a'):
        difference = float(dist(lhs, rhs))
    else:
        difference = abs(float(lhs) - float(rhs))
    if all(hasattr(value, 'a') for value in (right, third)):
        inputs_nested = bool(subset(right, third))
        outputs_nested = bool(
            subset(multiply(left, right), multiply(left, third))
        )
    else:
        inputs_nested = bool(right <= third)
        outputs_nested = bool(
            multiply(left, right) <= multiply(left, third)
        )
    return DistributivityCertificate(
        operation='multiplication over addition',
        lhs=lhs,
        rhs=rhs,
        is_distributive=bool(difference <= tolerance),
        inclusion_monotone=bool(not inputs_nested or outputs_nested),
        tolerance=tolerance,
    )
