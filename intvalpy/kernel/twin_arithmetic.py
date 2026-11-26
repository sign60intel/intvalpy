"""Interval twins and twin arithmetic (Shary §1.10).

A twin is an interval whose endpoints are intervals.  Two different partial
orders on intervals give two different twins:

* an inclusion twin contains every interval ``x`` with ``lower ⊆ x ⊆ upper``;
* an endpoint-order twin contains every interval ``x`` with componentwise
  ``lower ≤ x ≤ upper``.

The operations are defined by representatives, so the certificates below check
membership of sampled representative intervals and their sums/differences.
"""

from dataclasses import dataclass
from typing import Iterable, Tuple

import numpy as np

from .preprocessing import asinterval
from .real_intervals import Interval
from .utils import subset


@dataclass(frozen=True)
class InclusionTwin:
    """A ``⊆``-twin ``[lower, upper]`` over proper intervals."""

    lower: object
    upper: object

    def __post_init__(self):
        lower = asinterval(self.lower)
        upper = asinterval(self.upper)
        if not (hasattr(lower, 'a') and hasattr(upper, 'a')):
            raise ValueError('twin endpoints must be scalar intervals')
        if not subset(lower, upper):
            raise ValueError('inclusion twin requires lower ⊆ upper')
        object.__setattr__(self, 'lower', lower)
        object.__setattr__(self, 'upper', upper)

    def contains(self, value: object) -> bool:
        """Whether an interval lies between the twin's interval endpoints."""
        candidate = asinterval(value)
        return bool(subset(self.lower, candidate) and subset(candidate, self.upper))

    def representatives(self, grid_size: int = 3) -> Tuple[object, ...]:
        """Sample intervals with endpoints taken from the twin bounds."""
        if grid_size < 2:
            raise ValueError('grid_size must be at least two')
        lower_points = np.linspace(float(self.upper.a), float(self.lower.a), grid_size)
        upper_points = np.linspace(float(self.lower.b), float(self.upper.b), grid_size)
        result = []
        for lower_point in lower_points:
            for upper_point in upper_points:
                if lower_point <= upper_point:
                    result.append(Interval(float(lower_point), float(upper_point)))
        if not result:
            raise ValueError('the twin has no representative intervals')
        return tuple(result)

    def __add__(self, other: 'InclusionTwin') -> 'InclusionTwin':
        return type(self)(self.lower + other.lower, self.upper + other.upper)

    def __repr__(self) -> str:
        return f'InclusionTwin({self.lower}, {self.upper})'


@dataclass(frozen=True)
class EndpointOrderTwin:
    """A ``≤``-twin defined by componentwise endpoint order."""

    lower: object
    upper: object

    def __post_init__(self):
        lower = asinterval(self.lower)
        upper = asinterval(self.upper)
        if not (hasattr(lower, 'a') and hasattr(upper, 'a')):
            raise ValueError('twin endpoints must be scalar intervals')
        if not (
            float(lower.a) <= float(upper.a) and float(lower.b) <= float(upper.b)
        ):
            raise ValueError('endpoint-order twin requires componentwise lower ≤ upper')
        object.__setattr__(self, 'lower', lower)
        object.__setattr__(self, 'upper', upper)

    def contains(self, value: object) -> bool:
        """Whether an interval lies between the twin bounds endpointwise."""
        candidate = asinterval(value)
        return bool(
            float(self.lower.a) <= float(candidate.a) <= float(self.upper.a)
            and float(self.lower.b) <= float(candidate.b) <= float(self.upper.b)
        )

    def __add__(self, other: 'EndpointOrderTwin') -> 'EndpointOrderTwin':
        return type(self)(self.lower + other.lower, self.upper + other.upper)

    def __sub__(self, other: 'EndpointOrderTwin') -> 'EndpointOrderTwin':
        return type(self)(self.lower - other.upper, self.upper - other.lower)

    def __repr__(self) -> str:
        return f'EndpointOrderTwin({self.lower}, {self.upper})'


@dataclass(frozen=True)
class TwinMembershipResult:
    """Membership check of sampled intervals in a twin."""

    sample_count: int
    contained_count: int
    is_certified: bool


@dataclass(frozen=True)
class TwinArithmeticResult:
    """Representative-wise verification of a twin arithmetic operation."""

    operation: str
    representative_count: int
    enclosed_count: int
    result: object
    is_certified: bool


def inclusion_twin_membership_certificate(
    twin: InclusionTwin, representatives: Iterable[object]
) -> TwinMembershipResult:
    """Check that sampled intervals belong to an inclusion twin."""
    values = tuple(asinterval(value) for value in representatives)
    if not values:
        raise ValueError('at least one representative is required')
    contained = sum(1 for value in values if twin.contains(value))
    return TwinMembershipResult(
        sample_count=len(values),
        contained_count=contained,
        is_certified=bool(contained == len(values)),
    )


def endpoint_order_twin_membership_certificate(
    twin: EndpointOrderTwin, representatives: Iterable[object]
) -> TwinMembershipResult:
    """Check that sampled intervals belong to an endpoint-order twin."""
    values = tuple(asinterval(value) for value in representatives)
    if not values:
        raise ValueError('at least one representative is required')
    contained = sum(1 for value in values if twin.contains(value))
    return TwinMembershipResult(
        sample_count=len(values),
        contained_count=contained,
        is_certified=bool(contained == len(values)),
    )


def inclusion_twin_operation_certificate(
    left: InclusionTwin,
    right: InclusionTwin,
    operation: str,
    grid_size: int = 3,
) -> TwinArithmeticResult:
    """Check that the twin result encloses sampled representative operations."""
    if operation != '+':
        raise ValueError(f'unsupported twin operation: {operation}')
    result = left + right
    enclosed = 0
    representatives = 0
    for left_value in left.representatives(grid_size):
        for right_value in right.representatives(grid_size):
            representatives += 1
            expected = left_value + right_value
            if result.contains(expected):
                enclosed += 1
    return TwinArithmeticResult(
        operation=operation,
        representative_count=representatives,
        enclosed_count=enclosed,
        result=result,
        is_certified=bool(enclosed == representatives and representatives > 0),
    )
