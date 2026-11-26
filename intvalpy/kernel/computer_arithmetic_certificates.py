"""Certificates for computer implementations of interval arithmetic (§1.13).

A machine interval operation is sound only when the exact real result lies
inside the returned interval.  The certificates below check that property for
rational inputs with exact ``Fraction`` arithmetic, verify decoration min-rule
propagation, distinguish the empty interval from NaI, and check that rounding
contexts restore the caller's mode.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence, Tuple

import numpy as np

from .decorations import DecoratedInterval, decorate
from .interval_arithmetics import (
    ROUND_DOWNWARD,
    ROUND_UPWARD,
    Decoration,
    RoundingContext,
    current_rounding_mode,
)
from .real_intervals import Interval, is_empty, is_nai
from .utils import dist


@dataclass(frozen=True)
class DirectedRoundingResult:
    """Exact-rational enclosure of one machine interval operation."""

    operation: str
    exact_value: Fraction
    enclosure: object
    lower_bound: float
    upper_bound: float
    is_enclosing: bool


@dataclass(frozen=True)
class DecorationMinRuleResult:
    """Propagation of IEEE 1788 decorations through one operation."""

    operation: str
    left_input: object
    right_input: object
    result: object
    weaker_input: Decoration
    result_decoration: Decoration
    min_rule_holds: bool


@dataclass(frozen=True)
class NonIntervalStateResult:
    """Distinction between the empty interval and NaI."""

    empty_is_empty: bool
    nai_is_nai: bool
    states_are_distinct: bool
    is_certified: bool


@dataclass(frozen=True)
class RoundingRestorationResult:
    """Rounding mode before, inside and after nested contexts."""

    initial_mode: int
    inner_mode: int
    final_mode: int
    is_restored: bool


def _fraction(value: float) -> Fraction:
    """Convert a float to the exact rational it represents."""
    return Fraction(float(value))


def _exact_operation(
    operation: str, lower: Fraction, upper: Fraction
) -> Fraction:
    """Compute the exact endpoint-to-endpoint rational result."""
    if operation == '+':
        return lower + upper
    if operation == '-':
        return lower - upper
    if operation == '*':
        return lower * upper
    if operation == '/':
        if upper == 0:
            raise ValueError('exact division by zero is undefined')
        return lower / upper
    raise ValueError(f'unsupported directed rounding operation: {operation}')


def _interval_operation(operation: str, left: object, right: object) -> object:
    """Apply the interval operation under test to two proper intervals."""
    if operation == '+':
        return left + right
    if operation == '-':
        return left - right
    if operation == '*':
        return left * right
    if operation == '/':
        return left / right
    raise ValueError(f'unsupported directed rounding operation: {operation}')


def directed_rounding_certificate(
    lower: float, upper: float, operation: str
) -> DirectedRoundingResult:
    """Check that an interval operation encloses the exact endpoint result."""
    exact = _exact_operation(operation, _fraction(lower), _fraction(upper))
    left = Interval(lower, lower)
    right = Interval(upper, upper)
    enclosure = _interval_operation(operation, left, right)
    lower_bound = float(enclosure.a)
    upper_bound = float(enclosure.b)
    return DirectedRoundingResult(
        operation=operation,
        exact_value=exact,
        enclosure=enclosure,
        lower_bound=lower_bound,
        upper_bound=upper_bound,
        is_enclosing=bool(
            _fraction(lower_bound) <= exact <= _fraction(upper_bound)
        ),
    )


def outward_rounding_certificate(
    pairs: Sequence[Tuple[float, float]], operation: str
) -> bool:
    """Check every supplied pair for exact enclosure by the interval operation."""
    if not pairs:
        raise ValueError('at least one rounding pair is required')
    return all(
        directed_rounding_certificate(lower, upper, operation).is_enclosing
        for lower, upper in pairs
    )


def decoration_min_rule_certificate(
    left: object, right: object, operation: str
) -> DecorationMinRuleResult:
    """Check the IEEE 1788 min-rule for a decorated binary operation."""
    left_value = left if isinstance(left, DecoratedInterval) else decorate(left)
    right_value = right if isinstance(right, DecoratedInterval) else decorate(right)
    if operation == '+':
        result = left_value + right_value
    elif operation == '-':
        result = left_value - right_value
    elif operation == '*':
        result = left_value * right_value
    elif operation == '/':
        result = left_value / right_value
    else:
        raise ValueError(f'unsupported decoration operation: {operation}')
    weaker = min(left_value.decoration, right_value.decoration)
    return DecorationMinRuleResult(
        operation=operation,
        left_input=left_value,
        right_input=right_value,
        result=result,
        weaker_input=weaker,
        result_decoration=result.decoration,
        min_rule_holds=bool(result.decoration <= weaker),
    )


def non_interval_state_certificate() -> NonIntervalStateResult:
    """Verify that NaI and the empty interval are distinct IEEE states."""
    empty = Interval(float('inf'), float('-inf'), sortQ=False)
    nai = Interval(float('nan'), float('nan'), sortQ=False)
    empty_is_empty = bool(is_empty(empty))
    nai_is_nai = bool(is_nai(nai))
    separation = float(dist(empty, nai))
    states_are_distinct = bool(
        not is_empty(nai)
        and not is_nai(empty)
        and (separation != 0.0 or np.isnan(separation))
    )
    return NonIntervalStateResult(
        empty_is_empty=empty_is_empty,
        nai_is_nai=nai_is_nai,
        states_are_distinct=states_are_distinct,
        is_certified=bool(empty_is_empty and nai_is_nai and states_are_distinct),
    )


def rounding_context_restoration_certificate() -> RoundingRestorationResult:
    """Check that nested rounding contexts restore the outer mode."""
    initial_mode = current_rounding_mode()
    with RoundingContext(ROUND_DOWNWARD):
        inner_mode = current_rounding_mode()
        with RoundingContext(ROUND_UPWARD):
            pass
    final_mode = current_rounding_mode()
    return RoundingRestorationResult(
        initial_mode=int(initial_mode),
        inner_mode=int(inner_mode),
        final_mode=int(final_mode),
        is_restored=bool(
            inner_mode == ROUND_DOWNWARD and final_mode == initial_mode
        ),
    )
