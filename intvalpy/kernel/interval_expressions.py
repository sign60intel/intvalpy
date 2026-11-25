"""Interval expressions with forward-mode derivatives and tighter enclosures.

The module keeps an expression tree instead of evaluating a Python function
immediately.  This makes it possible to evaluate the same expression as a
natural interval extension, as a centered form, and as a slope form, and to
obtain interval enclosures of its Jacobian.

The AD layer is intentionally small: exponents must be constants, and the
slope form requires finite bounds.  These restrictions are checked explicitly
instead of being silently ignored.
"""

import itertools
import math
import operator
from dataclasses import dataclass
from numbers import Number
from typing import Callable, Optional, Sequence, Tuple

from .elementary_functions import cos, exp, log, sin
from .preprocessing import asinterval
from .real_intervals import ArrayInterval, INTERVAL_CLASSES, Interval, is_proper


class DualInterval:
    """An interval value together with interval partial derivatives."""

    __slots__ = ('value', 'partials')

    def __init__(self, value: object, partials: Sequence[object]) -> None:
        self.value = asinterval(value)
        self.partials = tuple(asinterval(partial) for partial in partials)

    @classmethod
    def constant(cls, value: object, dimension: int) -> 'DualInterval':
        """Return a constant dual interval with zero partial derivatives."""
        return cls(value, [0] * dimension)

    @classmethod
    def variable(cls, value: object, index: int, dimension: int) -> 'DualInterval':
        """Return a dual interval whose ``index``-th partial derivative is one."""
        partials = [0] * dimension
        partials[index] = 1
        return cls(value, partials)

    def _coerce(self, other: object) -> 'DualInterval':
        if isinstance(other, DualInterval):
            if len(other.partials) != len(self.partials):
                raise ValueError('dual intervals must have the same number of variables')
            return other
        if isinstance(other, Number) or isinstance(other, INTERVAL_CLASSES):
            return DualInterval.constant(other, len(self.partials))
        raise TypeError(f'unsupported operand type: {type(other).__name__}')

    def __add__(self, other: object) -> 'DualInterval':
        other_dual = self._coerce(other)
        return DualInterval(
            self.value + other_dual.value,
            tuple(left + right for left, right in zip(self.partials, other_dual.partials)),
        )

    def __radd__(self, other: object) -> 'DualInterval':
        return self._coerce(other) + self

    def __neg__(self) -> 'DualInterval':
        return DualInterval(-self.value, tuple(-partial for partial in self.partials))

    def __sub__(self, other: object) -> 'DualInterval':
        return self + (-self._coerce(other))

    def __rsub__(self, other: object) -> 'DualInterval':
        return self._coerce(other) - self

    def __mul__(self, other: object) -> 'DualInterval':
        other_dual = self._coerce(other)
        return DualInterval(
            self.value * other_dual.value,
            tuple(
                left * other_dual.value + self.value * right
                for left, right in zip(self.partials, other_dual.partials)
            ),
        )

    def __rmul__(self, other: object) -> 'DualInterval':
        return self._coerce(other) * self

    def __truediv__(self, other: object) -> 'DualInterval':
        other_dual = self._coerce(other)
        quotient = self.value / other_dual.value
        return DualInterval(
            quotient,
            tuple(
                (left - quotient * right) / other_dual.value
                for left, right in zip(self.partials, other_dual.partials)
            ),
        )

    def __rtruediv__(self, other: object) -> 'DualInterval':
        return self._coerce(other) / self

    def __pow__(self, exponent: object) -> 'DualInterval':
        if isinstance(exponent, DualInterval):
            raise TypeError('variable exponents are not supported by the interval AD layer')
        if not isinstance(exponent, Number) and not isinstance(exponent, INTERVAL_CLASSES):
            raise TypeError(f'unsupported exponent type: {type(exponent).__name__}')

        exponent_interval = asinterval(exponent)
        derivative_factor = exponent_interval * (self.value ** (exponent_interval - 1))
        return DualInterval(
            self.value ** exponent_interval,
            tuple(derivative_factor * partial for partial in self.partials),
        )

    def exp(self) -> 'DualInterval':
        """Return the exponential of the value with propagated derivatives."""
        value = exp(self.value)
        return DualInterval(value, tuple(value * partial for partial in self.partials))

    def log(self) -> 'DualInterval':
        """Return the natural logarithm with propagated derivatives."""
        return DualInterval(
            log(self.value),
            tuple(partial / self.value for partial in self.partials),
        )

    def sin(self) -> 'DualInterval':
        """Return the sine with propagated derivatives."""
        return DualInterval(
            sin(self.value),
            tuple(cos(self.value) * partial for partial in self.partials),
        )

    def cos(self) -> 'DualInterval':
        """Return the cosine with propagated derivatives."""
        return DualInterval(
            cos(self.value),
            tuple(-sin(self.value) * partial for partial in self.partials),
        )


class IntervalExpression:
    """Base class for nodes of an interval expression tree."""

    def variable_indices(self) -> Tuple[int, ...]:
        """Return the indices of variables used by this expression."""
        raise NotImplementedError

    def value_at(self, bindings: Sequence[object]) -> object:
        """Evaluate the natural interval extension at ``bindings``."""
        raise NotImplementedError

    def dual_at(self, bindings: Sequence[object]) -> DualInterval:
        """Evaluate the expression together with its partial derivatives."""
        raise NotImplementedError

    def _as_expression(self, other: object) -> 'IntervalExpression':
        if isinstance(other, IntervalExpression):
            return other
        if isinstance(other, Number) or isinstance(other, INTERVAL_CLASSES):
            return _ConstantExpression(other)
        raise TypeError(f'unsupported operand type: {type(other).__name__}')

    def __add__(self, other: object) -> 'IntervalExpression':
        return _BinaryExpression(self, self._as_expression(other), operator.add, '+', 'addition')

    def __radd__(self, other: object) -> 'IntervalExpression':
        return self._as_expression(other) + self

    def __neg__(self) -> 'IntervalExpression':
        return _UnaryExpression(self, operator.neg, _dual_negate, 'negation')

    def __sub__(self, other: object) -> 'IntervalExpression':
        return _BinaryExpression(self, self._as_expression(other), operator.sub, '-', 'subtraction')

    def __rsub__(self, other: object) -> 'IntervalExpression':
        return self._as_expression(other) - self

    def __mul__(self, other: object) -> 'IntervalExpression':
        return _BinaryExpression(
            self, self._as_expression(other), operator.mul, '*', 'multiplication'
        )

    def __rmul__(self, other: object) -> 'IntervalExpression':
        return self._as_expression(other) * self

    def __truediv__(self, other: object) -> 'IntervalExpression':
        return _BinaryExpression(
            self, self._as_expression(other), operator.truediv, '/', 'division'
        )

    def __rtruediv__(self, other: object) -> 'IntervalExpression':
        return self._as_expression(other) / self

    def __pow__(self, exponent: object) -> 'IntervalExpression':
        if isinstance(exponent, IntervalExpression) or isinstance(exponent, DualInterval):
            raise TypeError('variable exponents are not supported by the interval expression layer')
        if not isinstance(exponent, Number) and not isinstance(exponent, INTERVAL_CLASSES):
            raise TypeError(f'unsupported exponent type: {type(exponent).__name__}')

        exponent_expression = _ConstantExpression(exponent)
        return _BinaryExpression(self, exponent_expression, _power_value, '**', 'power')

    def exp(self) -> 'IntervalExpression':
        """Build the expression ``exp(self)``."""
        return _UnaryExpression(self, exp, _dual_exp, 'exp')

    def log(self) -> 'IntervalExpression':
        """Build the expression ``log(self)``."""
        return _UnaryExpression(self, log, _dual_log, 'log')

    def sin(self) -> 'IntervalExpression':
        """Build the expression ``sin(self)``."""
        return _UnaryExpression(self, sin, _dual_sin, 'sin')

    def cos(self) -> 'IntervalExpression':
        """Build the expression ``cos(self)``."""
        return _UnaryExpression(self, cos, _dual_cos, 'cos')


@dataclass(frozen=True)
class IntervalVariable(IntervalExpression):
    """A named coordinate of an interval vector."""

    name: str
    index: int

    def variable_indices(self) -> Tuple[int, ...]:
        return (self.index,)

    def value_at(self, bindings: Sequence[object]) -> object:
        return asinterval(bindings[self.index])

    def dual_at(self, bindings: Sequence[object]) -> DualInterval:
        if self.index >= len(bindings):
            raise ValueError(f'variable {self.name!r} has no corresponding bound')
        return DualInterval.variable(bindings[self.index], self.index, len(bindings))

    def __repr__(self) -> str:
        return f'IntervalVariable({self.name!r}, index={self.index})'


@dataclass(frozen=True)
class _ConstantExpression(IntervalExpression):
    value: object

    def variable_indices(self) -> Tuple[int, ...]:
        return ()

    def value_at(self, bindings: Sequence[object]) -> object:
        return asinterval(self.value)

    def dual_at(self, bindings: Sequence[object]) -> DualInterval:
        return DualInterval.constant(self.value, len(bindings))

    def __repr__(self) -> str:
        return f'ConstantExpression({self.value!r})'


@dataclass(frozen=True)
class _BinaryExpression(IntervalExpression):
    left: IntervalExpression
    right: IntervalExpression
    value_operation: Callable[[object, object], object]
    symbol: str
    operation_name: str

    def variable_indices(self) -> Tuple[int, ...]:
        return self.left.variable_indices() + self.right.variable_indices()

    def value_at(self, bindings: Sequence[object]) -> object:
        return self.value_operation(self.left.value_at(bindings), self.right.value_at(bindings))

    def dual_at(self, bindings: Sequence[object]) -> DualInterval:
        left_dual = self.left.dual_at(bindings)
        right_dual = self.right.dual_at(bindings)
        if self.operation_name == 'power':
            return left_dual ** right_dual.value
        return self.value_operation(left_dual, right_dual)

    def __repr__(self) -> str:
        return f'({self.left!r} {self.symbol} {self.right!r})'


@dataclass(frozen=True)
class _UnaryExpression(IntervalExpression):
    operand: IntervalExpression
    value_operation: Callable[[object], object]
    dual_operation: Callable[[DualInterval], DualInterval]
    operation_name: str

    def variable_indices(self) -> Tuple[int, ...]:
        return self.operand.variable_indices()

    def value_at(self, bindings: Sequence[object]) -> object:
        return self.value_operation(self.operand.value_at(bindings))

    def dual_at(self, bindings: Sequence[object]) -> DualInterval:
        return self.dual_operation(self.operand.dual_at(bindings))

    def __repr__(self) -> str:
        return f'{self.operation_name}({self.operand!r})'


def _dual_negate(value: DualInterval) -> DualInterval:
    return -value


def _dual_exp(value: DualInterval) -> DualInterval:
    return value.exp()


def _dual_log(value: DualInterval) -> DualInterval:
    return value.log()


def _dual_sin(value: DualInterval) -> DualInterval:
    return value.sin()


def _dual_cos(value: DualInterval) -> DualInterval:
    return value.cos()


def _power_value(base: object, exponent: object) -> object:
    return base ** exponent


def interval_variables(*names: str) -> tuple[IntervalVariable, ...]:
    """Create named interval variables in the order of the supplied names."""
    if not names:
        raise ValueError('at least one variable name is required')
    if not all(isinstance(name, str) and name for name in names):
        raise TypeError('variable names must be non-empty strings')
    if len(set(names)) != len(names):
        raise ValueError('variable names must be unique')
    return tuple(IntervalVariable(name, index) for index, name in enumerate(names))


@dataclass(frozen=True)
class _BoxEvaluationContext:
    bounds: tuple[object, ...]
    centers: tuple[object, ...]


def _normalize_bounds(bounds: Sequence[object]) -> tuple[object, ...]:
    normalized = tuple(asinterval(bound) for bound in bounds)
    if not normalized:
        raise ValueError('at least one bound is required')
    for bound in normalized:
        if isinstance(bound, ArrayInterval):
            raise TypeError('each bound must be a scalar interval')
        if not is_proper(bound):
            raise ValueError('each bound must be a proper interval')
        if not math.isfinite(float(bound.a)) or not math.isfinite(float(bound.b)):
            raise ValueError('interval expressions require finite bounds')
    return normalized


def _prepare_box(bounds: Sequence[object], center: Optional[object]) -> _BoxEvaluationContext:
    normalized_bounds = _normalize_bounds(bounds)
    if center is None:
        centers = tuple(asinterval(bound.mid) for bound in normalized_bounds)
    else:
        if isinstance(center, Number) or isinstance(center, INTERVAL_CLASSES):
            supplied_centers = (asinterval(center),)
        else:
            supplied_centers = tuple(asinterval(value) for value in center)
        if len(supplied_centers) != len(normalized_bounds):
            raise ValueError('the center must have the same dimension as the bounds')
        centers = []
        for point, bound in zip(supplied_centers, normalized_bounds):
            if not is_proper(point) or point.a != point.b:
                raise ValueError('each center component must be a point interval')
            if not (point.a in bound):
                raise ValueError('the center must belong to the box')
            centers.append(point)

    return _BoxEvaluationContext(normalized_bounds, tuple(centers))


def _validate_expression(expression: IntervalExpression, dimension: int) -> None:
    if not isinstance(expression, IntervalExpression):
        raise TypeError('expected an interval expression')
    for index in expression.variable_indices():
        if index < 0 or index >= dimension:
            raise ValueError(f'variable index {index} is outside the supplied bounds')


def natural_form(expression: IntervalExpression, bounds: Sequence[object]) -> object:
    """Evaluate the expression as a natural interval extension."""
    normalized_bounds = _normalize_bounds(bounds)
    _validate_expression(expression, len(normalized_bounds))
    return expression.value_at(normalized_bounds)


def jacobian_enclosure(expression: IntervalExpression, bounds: Sequence[object]) -> object:
    """Return interval enclosures of all first partial derivatives."""
    normalized_bounds = _normalize_bounds(bounds)
    _validate_expression(expression, len(normalized_bounds))
    return asinterval(expression.dual_at(normalized_bounds).partials)


def centered_form(
    expression: IntervalExpression,
    bounds: Sequence[object],
    center: Optional[object] = None,
) -> object:
    """Evaluate ``f(c) + F'(X) * (X - c)`` over the supplied box."""
    context = _prepare_box(bounds, center)
    _validate_expression(expression, len(context.bounds))

    result = expression.value_at(context.centers)
    derivatives = expression.dual_at(context.bounds).partials
    for bound, point, derivative in zip(context.bounds, context.centers, derivatives):
        result = result + derivative * (bound - point)
    return result


def _vertex_slope_enclosure(
    expression: IntervalExpression,
    context: _BoxEvaluationContext,
    index: int,
    derivative_enclosure: object,
) -> object:
    """Enclose a coordinate slope by endpoint differences at box vertices.

    The derivative enclosure is included in the hull, which keeps the result
    rigorous even when vertex sampling alone is not sufficient.
    """
    bound = context.bounds[index]
    if bound.a == bound.b:
        return derivative_enclosure

    other_indices = [other for other in range(len(context.bounds)) if other != index]
    width = bound.b - bound.a
    candidates = []
    for endpoint_choices in itertools.product((0, 1), repeat=len(other_indices)):
        lower_bindings = list(context.bounds)
        upper_bindings = list(context.bounds)
        for other_index, endpoint_choice in zip(other_indices, endpoint_choices):
            vertex_bound = context.bounds[other_index]
            endpoint_bound = vertex_bound.b if endpoint_choice else vertex_bound.a
            lower_bindings[other_index] = asinterval(endpoint_bound)
            upper_bindings[other_index] = asinterval(endpoint_bound)
        lower_bindings[index] = asinterval(bound.a)
        upper_bindings[index] = asinterval(bound.b)
        numerator = expression.value_at(upper_bindings) - expression.value_at(lower_bindings)
        candidates.append(numerator / width)

    candidates.append(derivative_enclosure)
    lower_slope = min(candidate.a for candidate in candidates)
    upper_slope = max(candidate.b for candidate in candidates)
    return Interval(lower_slope, upper_slope)


def slope_form(
    expression: IntervalExpression,
    bounds: Sequence[object],
    center: Optional[object] = None,
) -> object:
    """Evaluate a coordinatewise slope form over the supplied box.

    Slopes are enclosed by endpoint differences at all vertices of the other
    coordinates, enclosed together with the Jacobian enclosure. A degenerate
    coordinate uses its Jacobian enclosure directly.
    """
    context = _prepare_box(bounds, center)
    _validate_expression(expression, len(context.bounds))

    result = expression.value_at(context.centers)
    derivatives = expression.dual_at(context.bounds).partials
    for index, bound in enumerate(context.bounds):
        slope = _vertex_slope_enclosure(expression, context, index, derivatives[index])
        result = result + slope * (bound - context.centers[index])
    return result
