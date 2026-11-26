"""Bicentric and Taylor interval forms from Shary's finite-dimensional IA.

This module implements two higher-order enclosures for interval expressions:

* the **bicentric form** (Shary §3.5, Baumann's theorem 3.5.1) evaluates the
  mean-value (or slope) form at two optimal centers and intersects the results.
  For monotone functions with a derivative enclosure excluding zero this gives
  the exact range;
* the **Taylor form** (Shary §1.2) uses a truncated Taylor polynomial at a
  center and encloses the remainder with an interval evaluation of the highest
  derivative over the whole box.

Both constructions live on top of :mod:`interval_expressions`; the natural,
centered and slope forms keep their existing behaviour untouched.
"""

import math
from numbers import Number
from typing import Optional, Sequence, Tuple

from .interval_expressions import (
    IntervalExpression,
    IntervalVariable,
    _BinaryExpression,
    _ConstantExpression,
    _UnaryExpression,
    _prepare_box,
    _normalize_bounds,
    _validate_expression,
    centered_form,
    slope_form,
)
from .preprocessing import asinterval
from .real_intervals import INTERVAL_CLASSES, Interval


def _cut_to_unit(value: float) -> float:
    """Shary's cut function: project a real onto ``[-1, 1]``."""
    if value < -1.0:
        return -1.0
    if value > 1.0:
        return 1.0
    return value


def _mid_rad(bound: object) -> Tuple[float, float]:
    """Return midpoint and radius of a proper scalar interval."""
    return (float(bound.a) + float(bound.b)) / 2.0, (float(bound.b) - float(bound.a)) / 2.0


def baumann_centers(
    expression: IntervalExpression,
    bounds: Sequence[object],
    use_slopes: bool = False,
) -> Tuple[Tuple[float, ...], Tuple[float, ...]]:
    """Return the two optimal centers ``c*`` and ``c̄*`` of theorem 3.5.1.

    The projection coefficient is ``cut(mid(g)/rad(g), [-1, 1])`` where ``g`` is
    either the Jacobian or a slope enclosure of the corresponding coordinate.
    Degenerate derivative enclosures use the sign of the midpoint.
    """
    normalized_bounds = _normalize_bounds(bounds)
    _validate_expression(expression, len(normalized_bounds))

    if use_slopes:
        from .interval_expressions import _vertex_slope_enclosure

        context = _prepare_box(normalized_bounds, None)
        partials = expression.dual_at(normalized_bounds).partials
        derivative_enclosures = [
            _vertex_slope_enclosure(expression, context, index, partials[index])
            for index in range(len(normalized_bounds))
        ]
    else:
        derivative_enclosures = expression.dual_at(normalized_bounds).partials

    lower_center = []
    upper_center = []
    for bound, derivative in zip(normalized_bounds, derivative_enclosures):
        bound_mid, bound_rad = _mid_rad(bound)
        derivative_mid, derivative_rad = _mid_rad(derivative)
        if derivative_rad == 0.0:
            projection = 1.0 if derivative_mid >= 0.0 else -1.0
        else:
            projection = _cut_to_unit(derivative_mid / derivative_rad)
        # The projected endpoints can miss the box by a rounding-sized amount;
        # clamp them so centered_form always accepts the Baumann centers.
        lower_center.append(
            min(max(bound_mid - projection * bound_rad, float(bound.a)), float(bound.b))
        )
        upper_center.append(
            min(max(bound_mid + projection * bound_rad, float(bound.a)), float(bound.b))
        )
    return tuple(lower_center), tuple(upper_center)


def _intersect_intervals(first: object, second: object) -> object:
    """Intersect two scalar intervals, tolerating rounding-sized gaps."""
    lower = max(float(first.a), float(second.a))
    upper = min(float(first.b), float(second.b))
    if lower <= upper:
        return Interval(lower, upper)
    tolerance = 4.0 * math.ulp(max(abs(lower), abs(upper), 1.0))
    if lower - upper <= tolerance:
        midpoint = (lower + upper) / 2.0
        return Interval(midpoint - tolerance, midpoint + tolerance)
    raise ValueError('bicentric forms require overlapping centered enclosures')


def bicentric_form(
    expression: IntervalExpression,
    bounds: Sequence[object],
    use_slopes: bool = False,
) -> object:
    """Evaluate the bicentric mean-value (or slope) form ``f_bic(X)``."""
    lower_center, upper_center = baumann_centers(
        expression, bounds, use_slopes=use_slopes
    )
    evaluator = slope_form if use_slopes else centered_form
    first = evaluator(expression, bounds, center=lower_center)
    second = evaluator(expression, bounds, center=upper_center)
    return _intersect_intervals(first, second)


class JetInterval:
    """A univariate jet: normalized Taylor coefficients at a single point."""

    __slots__ = ('coefficients', 'order')

    def __init__(self, coefficients: Sequence[object], order: int) -> None:
        if order < 0:
            raise ValueError('jet order must be non-negative')
        if len(coefficients) != order + 1:
            raise ValueError('jet needs one coefficient per order')
        self.order = order
        self.coefficients = tuple(asinterval(coefficient) for coefficient in coefficients)

    @classmethod
    def constant(cls, value: object, order: int) -> 'JetInterval':
        return cls([value] + [0] * order, order)

    @classmethod
    def variable(cls, value: object, order: int) -> 'JetInterval':
        if order < 1:
            raise ValueError('a variable jet needs order at least one')
        return cls([value, 1] + [0] * (order - 1), order)

    def _coerce(self, other: object) -> 'JetInterval':
        if isinstance(other, JetInterval):
            if other.order != self.order:
                raise ValueError('jets must have the same order')
            return other
        if isinstance(other, Number) or isinstance(other, INTERVAL_CLASSES):
            return JetInterval.constant(other, self.order)
        raise TypeError(f'unsupported operand type: {type(other).__name__}')

    def __add__(self, other: object) -> 'JetInterval':
        other_jet = self._coerce(other)
        return JetInterval(
            [left + right for left, right in zip(self.coefficients, other_jet.coefficients)],
            self.order,
        )

    def __radd__(self, other: object) -> 'JetInterval':
        return self._coerce(other) + self

    def __neg__(self) -> 'JetInterval':
        return JetInterval([-coefficient for coefficient in self.coefficients], self.order)

    def __sub__(self, other: object) -> 'JetInterval':
        return self + (-self._coerce(other))

    def __rsub__(self, other: object) -> 'JetInterval':
        return self._coerce(other) - self

    def __mul__(self, other: object) -> 'JetInterval':
        other_jet = self._coerce(other)
        coefficients = []
        for index in range(self.order + 1):
            total = 0
            for left_index in range(index + 1):
                total = total + (
                    self.coefficients[left_index] * other_jet.coefficients[index - left_index]
                )
            coefficients.append(total)
        return JetInterval(coefficients, self.order)

    def __rmul__(self, other: object) -> 'JetInterval':
        return self._coerce(other) * self

    def __truediv__(self, other: object) -> 'JetInterval':
        other_jet = self._coerce(other)
        quotient = [self.coefficients[0] / other_jet.coefficients[0]]
        for index in range(1, self.order + 1):
            residual = self.coefficients[index]
            for inner in range(1, index + 1):
                residual = residual - other_jet.coefficients[inner] * quotient[index - inner]
            quotient.append(residual / other_jet.coefficients[0])
        return JetInterval(quotient, self.order)

    def __rtruediv__(self, other: object) -> 'JetInterval':
        return self._coerce(other) / self

    def __pow__(self, exponent: object) -> 'JetInterval':
        if isinstance(exponent, (JetInterval, IntervalExpression)):
            raise TypeError('variable exponents are not supported by the jet layer')
        if not isinstance(exponent, Number):
            raise TypeError(f'unsupported exponent type: {type(exponent).__name__}')
        integer_exponent = int(exponent)
        if integer_exponent != exponent:
            raise ValueError('jet powers require integer exponents')
        if integer_exponent < 0:
            inverse = JetInterval.constant(1, self.order) / self
            return inverse ** (-integer_exponent)
        result = JetInterval.constant(1, self.order)
        for _ in range(integer_exponent):
            result = result * self
        return result

    def exp(self) -> 'JetInterval':
        """Jet of ``exp(self)`` via ``E' = E * self'``."""
        coefficients = [self.coefficients[0].exp()]
        for index in range(1, self.order + 1):
            total = 0
            for inner in range(1, index + 1):
                total = total + (inner * self.coefficients[inner] * coefficients[index - inner])
            coefficients.append(total / index)
        return JetInterval(coefficients, self.order)

    def log(self) -> 'JetInterval':
        """Jet of ``log(self)`` via ``L' = self' / self``."""
        inverse = JetInterval.constant(1, self.order) / self
        coefficients = [self.coefficients[0].log()]
        for index in range(1, self.order + 1):
            total = 0
            for inner in range(1, index + 1):
                total = total + (
                    inner * self.coefficients[inner] * inverse.coefficients[index - inner]
                )
            coefficients.append(total / index)
        return JetInterval(coefficients, self.order)

    def sin(self) -> 'JetInterval':
        """Jet of ``sin(self)`` using coupled sine/cosine recurrences."""
        return self._trigonometric()[0]

    def cos(self) -> 'JetInterval':
        """Jet of ``cos(self)`` using coupled sine/cosine recurrences."""
        return self._trigonometric()[1]

    def _trigonometric(self) -> Tuple['JetInterval', 'JetInterval']:
        sine = [self.coefficients[0].sin()]
        cosine = [self.coefficients[0].cos()]
        for index in range(1, self.order + 1):
            sine_sum = 0
            cosine_sum = 0
            for inner in range(1, index + 1):
                weighted = inner * self.coefficients[inner]
                sine_sum = sine_sum + weighted * cosine[index - inner]
                cosine_sum = cosine_sum + weighted * sine[index - inner]
            sine.append(sine_sum / index)
            cosine.append(-cosine_sum / index)
        return JetInterval(sine, self.order), JetInterval(cosine, self.order)


def _jet_at(expression: IntervalExpression, point: object, order: int) -> JetInterval:
    """Evaluate the jet of ``expression`` at a scalar point or point interval."""
    if isinstance(expression, IntervalVariable):
        if order < 1:
            return JetInterval.constant(point, order)
        return JetInterval.variable(point, order)
    if isinstance(expression, _ConstantExpression):
        return JetInterval.constant(expression.value, order)
    if isinstance(expression, _BinaryExpression):
        left = _jet_at(expression.left, point, order)
        right = _jet_at(expression.right, point, order)
        operation = expression.operation_name
        if operation == 'addition':
            return left + right
        if operation == 'subtraction':
            return left - right
        if operation == 'multiplication':
            return left * right
        if operation == 'division':
            return left / right
        if operation == 'power':
            exponent = expression.right.value
            return left ** exponent
        raise TypeError(f'unknown binary expression operation: {operation!r}')
    if isinstance(expression, _UnaryExpression):
        operand = _jet_at(expression.operand, point, order)
        operation = expression.operation_name
        if operation == 'negation':
            return -operand
        if operation in ('exp', 'log', 'sin', 'cos'):
            return getattr(operand, operation)()
        raise TypeError(f'unknown unary expression operation: {operation!r}')
    raise TypeError(f'unsupported interval expression node: {type(expression).__name__}')


def _center_point(center: object, bound: object) -> object:
    if isinstance(center, Number):
        point = float(center)
    elif isinstance(center, INTERVAL_CLASSES):
        point = float(center.a)
    else:
        raise TypeError('the center must be a number or a scalar interval')
    if not (point in bound):
        raise ValueError('the Taylor center must belong to the bound')
    return Interval(point, point)


def univariate_taylor_form(
    expression: IntervalExpression,
    bound: object,
    center: Optional[object] = None,
    order: int = 2,
) -> object:
    """Evaluate a univariate Taylor form with an interval remainder.

    The polynomial part uses derivatives at ``center``; the remainder encloses
    the ``order``-th derivative over the whole bound (Shary §1.2).
    """
    if order < 1:
        raise ValueError('Taylor order must be at least one')
    normalized_bound = _normalize_bounds((bound,))[0]
    _validate_expression(expression, 1)
    center_point = (
        normalized_bound.mid
        if center is None
        else _center_point(center, normalized_bound)
    )

    centered = normalized_bound - center_point
    jet_at_center = _jet_at(expression, center_point, order)
    polynomial = 0
    for index in range(order):
        power = Interval(1, 1) if index == 0 else centered ** index
        polynomial = polynomial + jet_at_center.coefficients[index] * power

    # ``JetInterval`` stores normalized derivatives ``f^(k)/k!``, so the
    # remainder coefficient over the box is already divided by ``order!``.
    derivative_over_box = _jet_at(expression, normalized_bound, order).coefficients[order]
    remainder = derivative_over_box * (centered ** order)
    return polynomial + remainder


class SecondOrderInterval:
    """Value, gradient and Hessian of an expression, all as intervals."""

    __slots__ = ('value', 'gradient', 'hessian')

    def __init__(
        self,
        value: object,
        gradient: Sequence[object],
        hessian: Sequence[Sequence[object]],
        dimension: int,
    ) -> None:
        if len(gradient) != dimension or len(hessian) != dimension:
            raise ValueError('gradient and Hessian must match the variable count')
        if any(len(row) != dimension for row in hessian):
            raise ValueError('the Hessian must be square')
        self.value = asinterval(value)
        self.gradient = tuple(asinterval(component) for component in gradient)
        self.hessian = tuple(
            tuple(asinterval(entry) for entry in row) for row in hessian
        )

    @classmethod
    def constant(cls, value: object, dimension: int) -> 'SecondOrderInterval':
        return cls(
            value, [0] * dimension, [[0] * dimension for _ in range(dimension)], dimension
        )

    @classmethod
    def variable(cls, value: object, index: int, dimension: int) -> 'SecondOrderInterval':
        gradient = [0] * dimension
        gradient[index] = 1
        hessian = [[0] * dimension for _ in range(dimension)]
        return cls(value, gradient, hessian, dimension)

    def _coerce(self, other: object) -> 'SecondOrderInterval':
        if isinstance(other, SecondOrderInterval):
            if len(other.gradient) != len(self.gradient):
                raise ValueError('jets must have the same dimension')
            return other
        if isinstance(other, Number) or isinstance(other, INTERVAL_CLASSES):
            return SecondOrderInterval.constant(other, len(self.gradient))
        raise TypeError(f'unsupported operand type: {type(other).__name__}')

    def __add__(self, other: object) -> 'SecondOrderInterval':
        other_jet = self._coerce(other)
        dimension = len(self.gradient)
        return SecondOrderInterval(
            self.value + other_jet.value,
            [left + right for left, right in zip(self.gradient, other_jet.gradient)],
            [
                [left + right for left, right in zip(row_self, row_other)]
                for row_self, row_other in zip(self.hessian, other_jet.hessian)
            ],
            dimension,
        )

    def __radd__(self, other: object) -> 'SecondOrderInterval':
        return self._coerce(other) + self

    def __neg__(self) -> 'SecondOrderInterval':
        dimension = len(self.gradient)
        return SecondOrderInterval(
            -self.value,
            [-component for component in self.gradient],
            [[-entry for entry in row] for row in self.hessian],
            dimension,
        )

    def __sub__(self, other: object) -> 'SecondOrderInterval':
        return self + (-self._coerce(other))

    def __rsub__(self, other: object) -> 'SecondOrderInterval':
        return self._coerce(other) - self

    def __mul__(self, other: object) -> 'SecondOrderInterval':
        other_jet = self._coerce(other)
        dimension = len(self.gradient)
        gradient = [
            self.gradient[index] * other_jet.value + self.value * other_jet.gradient[index]
            for index in range(dimension)
        ]
        hessian = []
        for row_index in range(dimension):
            row = []
            for column_index in range(dimension):
                row.append(
                    self.hessian[row_index][column_index] * other_jet.value
                    + self.gradient[row_index] * other_jet.gradient[column_index]
                    + self.gradient[column_index] * other_jet.gradient[row_index]
                    + self.value * other_jet.hessian[row_index][column_index]
                )
            hessian.append(row)
        return SecondOrderInterval(self.value * other_jet.value, gradient, hessian, dimension)

    def __rmul__(self, other: object) -> 'SecondOrderInterval':
        return self._coerce(other) * self

    def __truediv__(self, other: object) -> 'SecondOrderInterval':
        other_jet = self._coerce(other)
        quotient = self.value / other_jet.value
        dimension = len(self.gradient)
        gradient = []
        for index in range(dimension):
            numerator = self.gradient[index] - quotient * other_jet.gradient[index]
            gradient.append(numerator / other_jet.value)
        hessian = []
        for row_index in range(dimension):
            row = []
            for column_index in range(dimension):
                numerator = self.hessian[row_index][column_index]
                numerator = numerator - gradient[row_index] * other_jet.gradient[column_index]
                numerator = numerator - quotient * other_jet.hessian[row_index][column_index]
                row.append(numerator / other_jet.value)
            hessian.append(row)
        return SecondOrderInterval(quotient, gradient, hessian, dimension)

    def __rtruediv__(self, other: object) -> 'SecondOrderInterval':
        return self._coerce(other) / self

    def __pow__(self, exponent: object) -> 'SecondOrderInterval':
        if isinstance(exponent, (SecondOrderInterval, IntervalExpression)):
            raise TypeError('variable exponents are not supported by the jet layer')
        if not isinstance(exponent, Number):
            raise TypeError(f'unsupported exponent type: {type(exponent).__name__}')
        integer_exponent = int(exponent)
        if integer_exponent != exponent or integer_exponent < 0:
            raise ValueError('second-order powers require non-negative integer exponents')
        result = SecondOrderInterval.constant(1, len(self.gradient))
        for _ in range(integer_exponent):
            result = result * self
        return result

    def exp(self) -> 'SecondOrderInterval':
        value = self.value.exp()
        dimension = len(self.gradient)
        gradient = [value * component for component in self.gradient]
        hessian = []
        for row_index in range(dimension):
            row = []
            for column_index in range(dimension):
                row.append(
                    value
                    * (
                        self.hessian[row_index][column_index]
                        + self.gradient[row_index] * self.gradient[column_index]
                    )
                )
            hessian.append(row)
        return SecondOrderInterval(value, gradient, hessian, dimension)

    def log(self) -> 'SecondOrderInterval':
        value = self.value.log()
        dimension = len(self.gradient)
        gradient = [component / self.value for component in self.gradient]
        hessian = []
        for row_index in range(dimension):
            row = []
            for column_index in range(dimension):
                numerator = (
                    self.hessian[row_index][column_index]
                    - gradient[row_index] * self.gradient[column_index]
                )
                row.append(numerator / self.value)
            hessian.append(row)
        return SecondOrderInterval(value, gradient, hessian, dimension)

    def sin(self) -> 'SecondOrderInterval':
        value = self.value.sin()
        cosine = self.value.cos()
        dimension = len(self.gradient)
        gradient = [cosine * component for component in self.gradient]
        hessian = []
        for row_index in range(dimension):
            row = []
            for column_index in range(dimension):
                row.append(
                    -value * self.gradient[row_index] * self.gradient[column_index]
                    + cosine * self.hessian[row_index][column_index]
                )
            hessian.append(row)
        return SecondOrderInterval(value, gradient, hessian, dimension)

    def cos(self) -> 'SecondOrderInterval':
        value = self.value.cos()
        sine = self.value.sin()
        dimension = len(self.gradient)
        gradient = [-sine * component for component in self.gradient]
        hessian = []
        for row_index in range(dimension):
            row = []
            for column_index in range(dimension):
                row.append(
                    -value * self.gradient[row_index] * self.gradient[column_index]
                    - sine * self.hessian[row_index][column_index]
                )
            hessian.append(row)
        return SecondOrderInterval(value, gradient, hessian, dimension)


def _second_order_at(
    expression: IntervalExpression, bindings: Sequence[object]
) -> SecondOrderInterval:
    """Evaluate an expression with gradient and Hessian at interval bindings."""
    dimension = len(bindings)
    if isinstance(expression, IntervalVariable):
        return SecondOrderInterval.variable(
            bindings[expression.index], expression.index, dimension
        )
    if isinstance(expression, _ConstantExpression):
        return SecondOrderInterval.constant(expression.value, dimension)
    if isinstance(expression, _BinaryExpression):
        left = _second_order_at(expression.left, bindings)
        right = _second_order_at(expression.right, bindings)
        operation = expression.operation_name
        if operation == 'addition':
            return left + right
        if operation == 'subtraction':
            return left - right
        if operation == 'multiplication':
            return left * right
        if operation == 'division':
            return left / right
        if operation == 'power':
            return left ** expression.right.value
        raise TypeError(f'unknown binary expression operation: {operation!r}')
    if isinstance(expression, _UnaryExpression):
        operand = _second_order_at(expression.operand, bindings)
        operation = expression.operation_name
        if operation == 'negation':
            return -operand
        if operation in ('exp', 'log', 'sin', 'cos'):
            return getattr(operand, operation)()
        raise TypeError(f'unknown unary expression operation: {operation!r}')
    raise TypeError(f'unsupported interval expression node: {type(expression).__name__}')


def hessian_enclosure(expression: IntervalExpression, bounds: Sequence[object]) -> object:
    """Return an interval enclosure of the Hessian over the supplied box."""
    normalized_bounds = _normalize_bounds(bounds)
    _validate_expression(expression, len(normalized_bounds))
    return _second_order_at(expression, normalized_bounds).hessian


def taylor_form(
    expression: IntervalExpression,
    bounds: Sequence[object],
    center: Optional[object] = None,
) -> object:
    """Evaluate the second-order Taylor form with an interval Hessian remainder.

    ``f(X) ⊆ f(c) + ∇f(c)·(X−c) + ½·Σᵢⱼ Hᵢⱼ(X)·(Xᵢ−cᵢ)(Xⱼ−cⱼ)``.
    """
    context = _prepare_box(bounds, center)
    _validate_expression(expression, len(context.bounds))

    constant_jet = _second_order_at(expression, context.centers)
    hessian_over_box = hessian_enclosure(expression, context.bounds)
    result = constant_jet.value

    for row_index, (bound, point) in enumerate(zip(context.bounds, context.centers)):
        difference = bound - point
        result = result + constant_jet.gradient[row_index] * difference
        for column_index, other_point in enumerate(context.centers):
            other_difference = context.bounds[column_index] - other_point
            quadratic = hessian_over_box[row_index][column_index] * difference * other_difference
            result = result + quadratic / 2.0
    return result
