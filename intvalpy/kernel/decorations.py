"""IEEE 1788 decorations, exception flags and empty/NaI propagation.

Bare intervals keep their classical arithmetic untouched.  This module adds a
decorated layer that records the history of a computation and propagates the
two distinct non-interval states explicitly:

* the empty interval is absorbing and carries the ``trv`` decoration;
* NaI (``[nan, nan]``) is invalid and carries the ``ill`` decoration.

Exception flags are thread-local and accrue until explicitly cleared.  Unlike
global floating-point flags, they cannot be perturbed by unrelated code.
"""

import math
import threading
from collections import namedtuple
from numbers import Number

from .interval_arithmetics import Decoration
from .real_intervals import INTERVAL_CLASSES, Interval


IntervalExceptionFlags = namedtuple(
    'IntervalExceptionFlags',
    ('underflow', 'overflow', 'division_by_zero', 'invalid'),
)

_EXCEPTION_BITS = {
    'underflow': 1,
    'overflow': 2,
    'division_by_zero': 4,
    'invalid': 8,
}
_FLAG_ORDER = ('underflow', 'overflow', 'division_by_zero', 'invalid')

_exception_state = threading.local()


def _current_bits():
    if not hasattr(_exception_state, 'bits'):
        _exception_state.bits = 0
    return _exception_state.bits


def current_exception_flags():
    """Return the exception flags accrued in the calling thread."""
    bits = _current_bits()
    return IntervalExceptionFlags(*(bool(bits & _EXCEPTION_BITS[name]) for name in _FLAG_ORDER))


def clear_exception_flags():
    """Reset the current thread's flags and return the previous state."""
    previous = current_exception_flags()
    _exception_state.bits = 0
    return previous


def raise_interval_exception(name):
    """Raise one of the four IEEE 1788 interval exception flags."""
    if name not in _EXCEPTION_BITS:
        raise ValueError(f'unknown interval exception flag: {name}')
    _exception_state.bits = _current_bits() | _EXCEPTION_BITS[name]


class exception_flags:
    """Context manager that isolates exception flags to a computation."""

    def __enter__(self):
        self._previous_bits = _current_bits()
        _exception_state.bits = 0
        return self

    @property
    def flags(self):
        if hasattr(self, '_captured_flags'):
            return self._captured_flags
        return current_exception_flags()

    def __exit__(self, *exc_info):
        self._captured_flags = current_exception_flags()
        _exception_state.bits = self._previous_bits
        return False


def _empty_interval():
    return Interval(float('inf'), float('-inf'), sortQ=False)


def _nai_interval():
    return Interval(float('nan'), float('nan'))


def _interval_of(value):
    if isinstance(value, DecoratedInterval):
        return value.interval
    if isinstance(value, INTERVAL_CLASSES):
        return value
    if isinstance(value, Number):
        number = float(value)
        return Interval(number, number)
    raise TypeError(f'expected an interval or number, got {type(value).__name__}')


def _decoration_of(value):
    if isinstance(value, DecoratedInterval):
        return value.decoration
    if isinstance(value, INTERVAL_CLASSES):
        return value.decoration
    if isinstance(value, Number):
        return Decoration.COM
    raise TypeError(f'expected an interval or number, got {type(value).__name__}')


def bare_decoration(value):
    """Strongest decoration justified by an interval's bounds alone."""
    return _interval_of(value).decoration


def _combine(decoration, operands):
    return min((decoration,) + tuple(_decoration_of(operand) for operand in operands))


def _make_result(interval, decoration, operands, division_by_zero=False):
    """Apply min-rule, flags and the explicit empty/NaI propagation rules."""
    decorations = tuple(_decoration_of(operand) for operand in operands)
    intervals = tuple(_interval_of(operand) for operand in operands)

    if Decoration.ILL in decorations:
        raise_interval_exception('invalid')
        return DecoratedInterval(_nai_interval(), Decoration.ILL)

    if any(candidate.is_empty for candidate in intervals):
        return DecoratedInterval(_empty_interval(), Decoration.TRV)

    if division_by_zero:
        raise_interval_exception('division_by_zero')

    if interval.is_nai:
        raise_interval_exception('invalid')
        return DecoratedInterval(_nai_interval(), Decoration.ILL)

    if interval.is_empty:
        return DecoratedInterval(_empty_interval(), Decoration.TRV)

    if all(not _is_infinite_endpoint(candidate) for candidate in intervals):
        if _is_infinite_endpoint(interval):
            raise_interval_exception('overflow')

    final_decoration = min((decoration,) + decorations)
    if _is_infinite_endpoint(interval):
        final_decoration = min(final_decoration, Decoration.DAC)
    return DecoratedInterval(interval, final_decoration)


def _is_infinite_endpoint(interval):
    return math.isinf(float(interval.a)) or math.isinf(float(interval.b))


class DecoratedInterval:
    """An interval paired with an IEEE 1788 decoration."""

    __slots__ = ('_interval', '_decoration')

    def __init__(self, value, decoration=None):
        self._interval = _interval_of(value)
        self._decoration = (
            bare_decoration(self._interval)
            if decoration is None
            else Decoration(decoration)
        )

    @property
    def interval(self):
        return self._interval

    @property
    def decoration(self):
        return self._decoration

    @property
    def a(self):
        return self._interval.a

    @property
    def b(self):
        return self._interval.b

    @property
    def inf(self):
        return self._interval.a

    @property
    def sup(self):
        return self._interval.b

    @property
    def is_nai(self):
        return self._interval.is_nai

    @property
    def is_empty(self):
        return self._interval.is_empty

    @property
    def is_proper(self):
        return self._interval.is_proper

    @property
    def is_improper(self):
        return self._interval.is_improper

    def __repr__(self):
        return f'DecoratedInterval({self._interval!r}, {self._decoration.name})'

    def __eq__(self, other):
        if not isinstance(other, DecoratedInterval):
            return NotImplemented
        return self._interval == other._interval and self._decoration == other._decoration

    def __neg__(self):
        return _make_result(-self._interval, Decoration.COM, (self,))

    def __abs__(self):
        return _make_result(abs(self._interval), Decoration.COM, (self,))

    def __add__(self, other):
        return _make_result(self._interval + _interval_of(other), Decoration.COM, (self, other))

    def __radd__(self, other):
        return _make_result(_interval_of(other) + self._interval, Decoration.COM, (other, self))

    def __sub__(self, other):
        return _make_result(self._interval - _interval_of(other), Decoration.COM, (self, other))

    def __rsub__(self, other):
        return _make_result(_interval_of(other) - self._interval, Decoration.COM, (other, self))

    def __mul__(self, other):
        return _make_result(self._interval * _interval_of(other), Decoration.COM, (self, other))

    def __rmul__(self, other):
        return _make_result(_interval_of(other) * self._interval, Decoration.COM, (other, self))

    def __truediv__(self, other):
        divisor = _interval_of(other)
        zero_in_divisor = bool(0.0 in divisor.pro)
        return _make_result(
            self._interval / divisor,
            Decoration.TRV if zero_in_divisor else Decoration.COM,
            (self, other),
            division_by_zero=zero_in_divisor,
        )

    def __rtruediv__(self, other):
        return DecoratedInterval(other, Decoration.COM).__truediv__(self)

    def __pow__(self, other):
        exponent = _interval_of(other) if isinstance(other, (DecoratedInterval,) + INTERVAL_CLASSES) else other
        try:
            powered = self._interval ** exponent
        except ValueError:
            raise_interval_exception('invalid')
            return DecoratedInterval(_nai_interval(), Decoration.ILL)
        return _make_result(powered, Decoration.COM, (self, other))

    def sqrt(self):
        projection = self._interval.pro
        local = Decoration.COM if projection.a >= 0.0 else Decoration.TRV
        return _make_result(self._interval.sqrt(), local, (self,))

    def exp(self):
        result = self._interval.exp()
        projection = self._interval.pro
        if (not projection.is_empty and not result.is_nai
                and (result.a == 0.0 or result.b == 0.0)
                and projection.a != 0.0 and projection.b != 0.0):
            raise_interval_exception('underflow')
        return _make_result(result, Decoration.COM, (self,))

    def log(self):
        projection = self._interval.pro
        local = Decoration.COM if projection.a > 0.0 else Decoration.TRV
        return _make_result(self._interval.log(), local, (self,))

    def sin(self):
        return _make_result(self._interval.sin(), Decoration.COM, (self,))

    def cos(self):
        return _make_result(self._interval.cos(), Decoration.COM, (self,))


def decorate(value, decoration=None):
    """Wrap an interval (or number) in a :class:`DecoratedInterval`."""
    return DecoratedInterval(value, decoration)
