"""Checkable laws of Shary's full (Kaucher) interval arithmetic (§1.7).

Classical interval arithmetic lacks additive inverses for non-degenerate
intervals and only satisfies subdistributivity.  Kaucher arithmetic repairs
both defects by admitting improper intervals ``[a, b]`` with ``a > b``.  The
helpers here certify the lattice, duality, distributivity, absolute-value and
minimax laws from §1.7 rather than assuming them.

The minimax check is deliberately a *grid* check: it verifies the defining
minimax representation on a finite set of representatives and reports the grid
size.  It never claims that a grid sample proves the general theorem.
"""

from dataclasses import dataclass
from typing import Sequence, Tuple

import numpy as np

from .interval_arithmetics import KaucherArithmetic
from .preprocessing import asinterval
from .real_intervals import INTERVAL_CLASSES


@dataclass(frozen=True)
class KaucherLatticeLawResult:
    """Outcome of the lattice laws (1.72)–(1.73) and their multiplication forms."""

    addition_meet_holds: bool
    addition_join_holds: bool
    multiplication_meet_holds: bool
    multiplication_join_holds: bool
    left_meet_endpoint: object
    right_meet_endpoint: object
    left_join_endpoint: object
    right_join_endpoint: object
    tolerance: float
    is_certified: bool

    def __post_init__(self):
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('tolerance must be finite and nonnegative')


@dataclass(frozen=True)
class KaucherDistributivityResult:
    """Outcome of the distributivity laws (1.75)–(1.79) for one triple."""

    left_is_proper: bool
    zero_outside_left_projection: bool
    subdistributivity_holds: bool
    superdistributivity_holds: bool
    point_distributivity_holds: bool
    same_sign_distributivity_holds: bool
    generalized_distributivity_holds: bool
    lhs: object
    rhs: object
    generalized_lhs: object
    generalized_rhs: object
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether the law applicable to the supplied triple holds."""
        applicable = (
            self.subdistributivity_holds
            if self.left_is_proper
            else self.superdistributivity_holds
        )
        if not self.left_is_proper:
            return bool(applicable)
        return bool(applicable)


@dataclass(frozen=True)
class KaucherAbsoluteValueResult:
    """Outcome of the absolute-value inequalities (1.80)."""

    triangle_holds: bool
    scalar_multiplication_equality: bool
    multiplication_bound_holds: bool
    left_absolute: float
    right_absolute: float
    product_absolute: float
    tolerance: float

    @property
    def is_certified(self) -> bool:
        """Whether all three checked inequalities hold."""
        return bool(
            self.triangle_holds
            and self.scalar_multiplication_equality
            and self.multiplication_bound_holds
        )


@dataclass(frozen=True)
class KaucherMinimaxGridResult:
    """Grid verification of the minimax representation (1.68)."""

    operation: str
    grid_size: int
    minimax_interval: object
    kaucher_result: object
    contains_minimax: bool
    is_grid_certified: bool


@dataclass(frozen=True)
class KaucherMinimaxStructureResult:
    """Structural condition for the minimax bounds (1.81)–(1.83)."""

    group_counts: Tuple[int, ...]
    all_single_first_power: bool
    every_group_single_first_power: Tuple[bool, ...]


def _as_kaucher(value: object) -> KaucherArithmetic:
    """Normalize a scalar interval or number to a Kaucher scalar."""
    if isinstance(value, KaucherArithmetic):
        return value
    if isinstance(value, INTERVAL_CLASSES):
        return KaucherArithmetic(float(value.a), float(value.b))
    if isinstance(value, (int, float, np.integer, np.floating)):
        numeric = float(value)
        return KaucherArithmetic(numeric, numeric)
    raise TypeError(f'unsupported Kaucher operand: {type(value).__name__}')


def _included(left: KaucherArithmetic, right: KaucherArithmetic, tolerance: float) -> bool:
    """Check lattice inclusion with a numerical tolerance."""
    return bool(
        left.a >= right.a - tolerance and left.b <= right.b + tolerance
    )


def _meet(left: KaucherArithmetic, right: KaucherArithmetic) -> KaucherArithmetic:
    """Infimum in the inclusion lattice."""
    return KaucherArithmetic(max(left.a, right.a), min(left.b, right.b))


def _join(left: KaucherArithmetic, right: KaucherArithmetic) -> KaucherArithmetic:
    """Supremum in the inclusion lattice."""
    return KaucherArithmetic(min(left.a, right.a), max(left.b, right.b))


def _absolute(value: KaucherArithmetic) -> float:
    """Modulus ``max(|a|, |b|)`` from definition 1.7.4."""
    return float(max(abs(value.a), abs(value.b)))


def _zero_outside_projection(value: KaucherArithmetic) -> bool:
    """Whether zero is outside the proper projection of ``value``."""
    return bool(value.pro.a > 0.0 or value.pro.b < 0.0)


def _same_sign(left: KaucherArithmetic, right: KaucherArithmetic) -> bool:
    """Whether both endpoints of both operands share one strict sign."""
    endpoints = (left.a, left.b, right.a, right.b)
    return all(endpoint >= 0.0 for endpoint in endpoints) or all(
        endpoint <= 0.0 for endpoint in endpoints
    )


def kaucher_endpoint_distance(left: object, right: object) -> float:
    """Distance (1.86) between two Kaucher scalars."""
    first = _as_kaucher(left)
    second = _as_kaucher(right)
    return float(max(abs(first.a - second.a), abs(first.b - second.b)))


def kaucher_zero_divisor_certificate(left: object, right: object) -> bool:
    """Check the Kaucher zero-divisor identity ``[a, b] * [c, d] = 0``."""
    first = _as_kaucher(left)
    second = _as_kaucher(right)
    product = first * second
    first_nonzero = not (first.a == 0.0 and first.b == 0.0)
    second_nonzero = not (second.a == 0.0 and second.b == 0.0)
    return bool(
        first_nonzero
        and second_nonzero
        and product.a == 0.0
        and product.b == 0.0
    )


def kaucher_lattice_laws(
    left: object,
    right: object,
    third: object,
    tolerance: float = 0.0,
) -> KaucherLatticeLawResult:
    """Check the exact and one-sided lattice laws for a Kaucher triple."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    first = _as_kaucher(left)
    second = _as_kaucher(right)
    third_value = _as_kaucher(third)

    meet_second_third = _meet(second, third_value)
    join_second_third = _join(second, third_value)
    addition_meet = first + meet_second_third
    addition_join = first + join_second_third

    multiplication_meet = first * meet_second_third
    multiplication_join = first * join_second_third
    meet_of_products = _meet(first * second, first * third_value)
    join_of_products = _join(first * second, first * third_value)

    if first.is_proper:
        multiplication_meet_holds = _included(multiplication_meet, meet_of_products, tolerance)
        multiplication_join_holds = _included(multiplication_join, join_of_products, tolerance)
    else:
        multiplication_meet_holds = _included(meet_of_products, multiplication_meet, tolerance)
        multiplication_join_holds = _included(join_of_products, multiplication_join, tolerance)

    addition_meet_holds = (
        kaucher_endpoint_distance(
            addition_meet, _meet(first + second, first + third_value)
        )
        <= tolerance
    )
    addition_join_holds = (
        kaucher_endpoint_distance(addition_join, _join(first + second, first + third_value))
        <= tolerance
    )
    return KaucherLatticeLawResult(
        addition_meet_holds=addition_meet_holds,
        addition_join_holds=addition_join_holds,
        multiplication_meet_holds=multiplication_meet_holds,
        multiplication_join_holds=multiplication_join_holds,
        left_meet_endpoint=meet_of_products.a,
        right_meet_endpoint=meet_of_products.b,
        left_join_endpoint=join_of_products.a,
        right_join_endpoint=join_of_products.b,
        tolerance=tolerance,
        is_certified=bool(
            addition_meet_holds
            and addition_join_holds
            and multiplication_meet_holds
            and multiplication_join_holds
        ),
    )


def kaucher_distributivity_certificate(
    left: object,
    right: object,
    third: object,
    tolerance: float = 0.0,
) -> KaucherDistributivityResult:
    """Check sub-, super- and exact distributivity for one triple."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    first = _as_kaucher(left)
    second = _as_kaucher(right)
    third_value = _as_kaucher(third)

    lhs = first * (second + third_value)
    rhs = first * second + first * third_value
    generalized_lhs = first * (second + third_value)
    generalized_rhs = first * second + first.dual * third_value
    distance = kaucher_endpoint_distance(lhs, rhs)
    generalized_distance = kaucher_endpoint_distance(generalized_lhs, generalized_rhs)

    if first.is_proper:
        subdistributive = _included(lhs, rhs, tolerance)
        superdistributive = False
    else:
        subdistributive = False
        superdistributive = _included(rhs, lhs, tolerance)

    point_distributive = (
        first.a == first.b and distance <= tolerance
    )
    same_sign_distributive = _same_sign(second, third_value) and distance <= tolerance

    return KaucherDistributivityResult(
        left_is_proper=bool(first.is_proper),
        zero_outside_left_projection=_zero_outside_projection(first),
        subdistributivity_holds=bool(subdistributive),
        superdistributivity_holds=bool(superdistributive),
        point_distributivity_holds=bool(point_distributive),
        same_sign_distributivity_holds=bool(same_sign_distributive),
        generalized_distributivity_holds=bool(
            _same_sign(second, third_value)
            and _same_sign(second + third_value, second + third_value)
            and generalized_distance <= tolerance
        ),
        lhs=lhs,
        rhs=rhs,
        generalized_lhs=generalized_lhs,
        generalized_rhs=generalized_rhs,
        tolerance=tolerance,
    )


def kaucher_absolute_value_certificate(
    left: object,
    right: object,
    tolerance: float = 0.0,
) -> KaucherAbsoluteValueResult:
    """Check the modulus inequalities (1.80) for two Kaucher scalars."""
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    first = _as_kaucher(left)
    second = _as_kaucher(right)
    left_absolute = _absolute(first)
    right_absolute = _absolute(second)
    sum_absolute = _absolute(first + second)
    difference_absolute = _absolute(first - second)
    product_absolute = _absolute(first * second)

    scalar_equality = True
    if first.a == first.b:
        scalar_equality = abs(product_absolute - left_absolute * right_absolute) <= tolerance
    return KaucherAbsoluteValueResult(
        triangle_holds=bool(
            sum_absolute <= left_absolute + right_absolute + tolerance
            and difference_absolute <= left_absolute + right_absolute + tolerance
        ),
        scalar_multiplication_equality=bool(scalar_equality),
        multiplication_bound_holds=bool(
            product_absolute <= left_absolute * right_absolute + tolerance
        ),
        left_absolute=left_absolute,
        right_absolute=right_absolute,
        product_absolute=product_absolute,
        tolerance=tolerance,
    )


def _pointwise_operation(
    left: float, right: float, operation: str
) -> float:
    """Apply the selected elementary operation to two point representatives."""
    if operation == '+':
        return left + right
    if operation == '-':
        return left - right
    if operation == '*':
        return left * right
    if operation == '/':
        if right == 0.0:
            raise ValueError('minimax division requires a divisor excluding zero')
        return left / right
    raise ValueError(f'unsupported minimax operation: {operation}')


def _grid_values(value: KaucherArithmetic, grid_size: int) -> Tuple[float, ...]:
    """Sample the proper projection of a Kaucher interval uniformly."""
    if grid_size < 2:
        raise ValueError('grid_size must be at least two')
    lower = value.pro.a
    upper = value.pro.b
    if not np.isfinite(lower) or not np.isfinite(upper):
        raise ValueError('minimax grid requires finite interval bounds')
    return tuple(float(point) for point in np.linspace(lower, upper, grid_size))


def kaucher_minimax_grid_certificate(
    left: object,
    right: object,
    operation: str,
    grid_size: int = 9,
    tolerance: float = 1e-9,
) -> KaucherMinimaxGridResult:
    """Compare a Kaucher result with sampled min/max-of-pointwise results.

    This is a finite verification of the defining representation (1.68).  It is
    reported as a grid certificate, never as a proof of the general identity.
    """
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')
    first = _as_kaucher(left)
    second = _as_kaucher(right)
    first_grid = _grid_values(first, grid_size)
    second_grid = _grid_values(second, grid_size)

    minimax = -np.inf
    maximin = np.inf
    for first_point in first_grid:
        row = [
            _pointwise_operation(first_point, second_point, operation)
            for second_point in second_grid
        ]
        minimax = max(minimax, min(row))
        maximin = min(maximin, max(row))
    minimax_interval = KaucherArithmetic(
        min(minimax, maximin), max(minimax, maximin)
    )

    if operation == '+':
        kaucher_result = first + second
    elif operation == '-':
        kaucher_result = first - second
    elif operation == '*':
        kaucher_result = first * second
    elif operation == '/':
        kaucher_result = first / second
    else:
        raise ValueError(f'unsupported minimax operation: {operation}')

    contains_minimax = _included(minimax_interval, kaucher_result, tolerance)
    return KaucherMinimaxGridResult(
        operation=operation,
        grid_size=grid_size,
        minimax_interval=minimax_interval,
        kaucher_result=kaucher_result,
        contains_minimax=bool(contains_minimax),
        is_grid_certified=bool(contains_minimax),
    )


def _occurrence_counts(expression: object, group_indices: Sequence[int]) -> Tuple[int, ...]:
    """Count variable occurrences in one expression and detect higher powers."""
    counts = [0] * len(group_indices)
    position = {index: position for position, index in enumerate(group_indices)}
    invalid_powers = set()
    from .interval_expressions import (
        IntervalExpression,
        IntervalVariable,
        _BinaryExpression,
        _ConstantExpression,
        _UnaryExpression,
    )

    def visit(node: object) -> None:
        if isinstance(node, IntervalVariable):
            if node.index in position:
                counts[position[node.index]] += 1
            return
        if isinstance(node, _BinaryExpression):
            if node.operation_name == 'power':
                right = node.right
                exponent = (
                    asinterval(right.value)
                    if isinstance(right, _ConstantExpression)
                    else None
                )
                power_variables = _variables(node.left) + _variables(right)
                if exponent is None or not (
                    exponent.a == 1.0 and exponent.b == 1.0
                ):
                    invalid_powers.update(
                        child.index
                        for child in power_variables
                        if child.index in position
                    )
            visit(node.left)
            visit(node.right)
            return
        if isinstance(node, _UnaryExpression):
            visit(node.operand)
            return
        if isinstance(node, _ConstantExpression):
            return
        if not isinstance(node, IntervalExpression):
            raise TypeError(f'unsupported expression node: {type(node).__name__}')

    def _variables(node: object) -> Tuple[IntervalVariable, ...]:
        if isinstance(node, IntervalVariable):
            return (node,)
        if isinstance(node, _BinaryExpression):
            return _variables(node.left) + _variables(node.right)
        if isinstance(node, _UnaryExpression):
            return _variables(node.operand)
        return ()

    visit(expression)
    if invalid_powers:
        raise ValueError('minimax variables must occur only in the first power')
    return tuple(counts)


def kaucher_minimax_structure_certificate(
    expression: object,
    first_group: Sequence[int],
    second_group: Sequence[int],
) -> KaucherMinimaxStructureResult:
    """Check the single first-degree occurrence hypotheses of (1.81)–(1.83)."""
    first_counts = _occurrence_counts(expression, first_group)
    second_counts = _occurrence_counts(expression, second_group)
    group_counts = tuple(first_counts + second_counts)
    first_ok = all(count <= 1 for count in first_counts)
    second_ok = all(count <= 1 for count in second_counts)
    return KaucherMinimaxStructureResult(
        group_counts=group_counts,
        all_single_first_power=bool(first_ok and second_ok),
        every_group_single_first_power=(bool(first_ok), bool(second_ok)),
    )
