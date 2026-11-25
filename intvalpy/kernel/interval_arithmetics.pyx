# cython: language_level=3
# distutils: language = c++

import numpy as np
import math
import mpmath as _mpmath
import threading
from enum import IntEnum
from libc.math cimport fabs, exp, log, sin, cos, ceil, floor, isnan, isinf, INFINITY, NAN
from numbers import Number
cimport cython

import math
cimport cython
from libc.math cimport nextafter, nexttoward
from libc.float cimport DBL_MAX, DBL_MIN
from cython cimport fused_type


# Типы для Cython
ctypedef double double_t
ctypedef bint bool_t

# Константы
cdef double PI = 3.14159265358979323846
cdef double INF = float('inf')
cdef double NEGINF = float('-inf')
ARITHMETICS = (ClassicalArithmetic, KaucherArithmetic)


# ``DEF`` is a Cython compile-time keyword, so the enum is built through the
# functional API rather than a class body.
Decoration = IntEnum(
    'Decoration',
    (('ILL', 0), ('TRV', 1), ('DEF', 2), ('DAC', 3), ('COM', 4)),
    module=__name__,
)
Decoration.__doc__ = 'IEEE 1788 decorations, ordered from weakest to strongest.'


#######################################################################################
# import tounding dunction
cdef extern from "fenv.h":
    int fegetround()
    int fesetround(int rounding_mode)
    int FE_DOWNWARD
    int FE_UPWARD
    int FE_TONEAREST
    int FE_TOWARDZERO

# A reentrant lock serializes changes of the floating-point rounding mode.
# Nested contexts in one thread reuse the lock and restore the previous mode.
_rounding_mode_lock = threading.RLock()

ROUND_DOWNWARD = FE_DOWNWARD
ROUND_UPWARD = FE_UPWARD
ROUND_TO_NEAREST = FE_TONEAREST
ROUND_TOWARD_ZERO = FE_TOWARDZERO


def current_rounding_mode():
    """Return the rounding mode currently active in the calling thread."""
    return fegetround()


cdef class RoundingContext:
    cdef int previous_mode
    cdef int requested_mode

    def __init__(self, int mode):
        self.requested_mode = mode

    def __enter__(self):
        _rounding_mode_lock.acquire()
        self.previous_mode = fegetround()
        fesetround(self.requested_mode)
        return self

    def __exit__(self, *args):
        try:
            fesetround(self.previous_mode)
        finally:
            _rounding_mode_lock.release()

# libm's final digit is occasionally one ulp off for transcendental functions
# (sin(pi), cos(pi/2), exp(x), ...).  Compute the value at high precision and
# round it outwards ourselves.  mpmath is imported lazily by the package's
# dependency list; using it here keeps IEEE 1788's outward-rounding guarantee.
_MP_DPS = 350


def _mp_outward(object value, bint upward):
    cdef double nearest
    if _mpmath.isnan(value):
        return NAN
    if _mpmath.isinf(value):
        return INF if value > 0 else NEGINF

    with RoundingContext(ROUND_TO_NEAREST):
        nearest = float(value)

    if isinf(nearest):
        if nearest > 0:
            return INF if upward else DBL_MAX
        return NEGINF if not upward else -DBL_MAX

    exact = _mpmath.mpf(nearest)
    if exact > value and not upward:
        return nextafter(nearest, NEGINF)
    if exact < value and upward:
        return nextafter(nearest, INF)
    return nearest


def _mp_sin(object x, bint upward):
    if isnan(float(x)) or isinf(float(x)):
        return NAN
    with _mpmath.workdps(_MP_DPS):
        value = _mpmath.sin(_mpmath.mpf(x))
    return _mp_outward(value, upward)


def _mp_sin_nearest(object x):
    with _mpmath.workdps(_MP_DPS):
        return float(_mpmath.sin(_mpmath.mpf(x)))


def _mp_cos(object x, bint upward):
    if isnan(float(x)) or isinf(float(x)):
        return NAN
    with _mpmath.workdps(_MP_DPS):
        value = _mpmath.cos(_mpmath.mpf(x))
    return _mp_outward(value, upward)


def _mp_cos_nearest(object x):
    with _mpmath.workdps(_MP_DPS):
        return float(_mpmath.cos(_mpmath.mpf(x)))


def _mp_exp(object x, bint upward):
    x = float(x)
    if isnan(x):
        return NAN
    if isinf(x):
        return INF if x > 0 else 0.0
    # Avoid building an astronomically large mpmath value for huge inputs.
    if x > 710:
        return INF if upward else DBL_MAX
    if x < -750:
        return 0.0 if not upward else nextafter(0.0, INF)
    with _mpmath.workdps(_MP_DPS):
        value = _mpmath.exp(_mpmath.mpf(x))
    return _mp_outward(value, upward)


def _mp_sqrt(object x, bint upward):
    x = float(x)
    if isnan(x):
        return NAN
    if isinf(x):
        return INF if x > 0 else NAN
    with _mpmath.workdps(_MP_DPS):
        value = _mpmath.sqrt(_mpmath.mpf(x))
    return _mp_outward(value, upward)


def _mp_log(object x, bint upward):
    x = float(x)
    if isnan(x) or x <= 0.0:
        return NAN if isnan(x) or x < 0.0 else NEGINF
    if isinf(x):
        return INF
    with _mpmath.workdps(_MP_DPS):
        value = _mpmath.log(_mpmath.mpf(x))
    return _mp_outward(value, upward)
#######################################################################################


# NaI is a single value: two NaN bounds denote the same interval.
cdef bint _bounds_equal(x, y) except *:
    if math.isnan(x) and math.isnan(y):
        return True
    return x == y


# Division by an interval containing zero. IEEE 1788 requires an unbounded
# result instead of an exception; 0/0 and NaI operands produce NaI.
cdef inline double_t _safe_mul(double_t x, double_t y) nogil:
    if isnan(x) or isnan(y):
        return NAN
    if x == 0.0 or y == 0.0:
        return 0.0
    return x * y


cdef tuple _reciprocal_bounds(double_t c, double_t d):
    cdef double_t rinf, rsup
    if isnan(c) or isnan(d) or (c == 0.0 and d == 0.0):
        return (NAN, NAN)
    if c > 0.0:
        rinf = 0.0 if d == INF else 1.0 / d
        rsup = 1.0 / c
    elif d < 0.0:
        rinf = 1.0 / d
        rsup = 0.0 if c == -INF else 1.0 / c
    elif c == 0.0:
        rinf = 0.0 if d == INF else 1.0 / d
        rsup = INF
    elif d == 0.0:
        rinf = -INF
        rsup = 0.0 if c == -INF else 1.0 / c
    else:
        rinf = -INF
        rsup = INF
    return (rinf, rsup)


cdef tuple _divide_bounds(double_t a, double_t b, double_t c, double_t d):
    cdef double_t rinf, rsup, p1, p2, p3, p4, inf_, sup_
    if isnan(a) or isnan(b) or isnan(c) or isnan(d):
        return (NAN, NAN)
    rinf, rsup = _reciprocal_bounds(c, d)
    if isnan(rinf) or isnan(rsup):
        return (NAN, NAN)
    # Finite reciprocal bounds are used as divisors directly to avoid
    # double rounding; zero/infinite reciprocal bounds keep the 0*inf = 0
    # convention required by the interval division tables.
    with RoundingContext(ROUND_DOWNWARD):
        if rinf != 0.0 and not isinf(rinf):
            p1, p3 = a / d, b / d
        else:
            p1, p3 = _safe_mul(a, rinf), _safe_mul(b, rinf)
        if rsup != 0.0 and not isinf(rsup):
            p2, p4 = a / c, b / c
        else:
            p2, p4 = _safe_mul(a, rsup), _safe_mul(b, rsup)
        inf_ = min(p1, p2, p3, p4)
    with RoundingContext(ROUND_UPWARD):
        if rinf != 0.0 and not isinf(rinf):
            p1, p3 = a / d, b / d
        else:
            p1, p3 = _safe_mul(a, rinf), _safe_mul(b, rinf)
        if rsup != 0.0 and not isinf(rsup):
            p2, p4 = a / c, b / c
        else:
            p2, p4 = _safe_mul(a, rsup), _safe_mul(b, rsup)
        sup_ = max(p1, p2, p3, p4)
    return (inf_, sup_)



cdef class BaseTools:
    cdef object _a_int, _b_int
    cdef double_t _a_double, _b_double
    cdef bint _a_doubleQ, _b_doubleQ
   
    
    def __cinit__(self, left, right):
        cdef double_t left_bound = float(left)
        cdef double_t right_bound = float(right)

        if isinstance(left, int):
            self._a_int = left
            self._a_doubleQ = False
        else:
            self._a_double = left
            self._a_doubleQ = True
            
        if isinstance(right, int):
            self._b_int = right
            self._b_doubleQ = False
        else:
            self._b_double = right
            self._b_doubleQ = True

        # Classical intervals must not encode an improper pair.  NaI and the
        # empty interval are the two IEEE 1788 states that keep reversed or
        # unordered endpoints and are intentionally admitted here.
        if (isinstance(self, ClassicalArithmetic)
                and left_bound > right_bound
                and not (isnan(left_bound) and isnan(right_bound))
                and not (left_bound == INF and right_bound == NEGINF)):
            raise ValueError(
                'ClassicalArithmetic requires ordered endpoints; use '
                'KaucherArithmetic for improper intervals'
            )
    
    @property
    def a(self):
        """
        The largest number that is less than or equal to each of a given
        set of real numbers of an interval.
        """
        return self._a_double if self._a_doubleQ else self._a_int
    
    @property
    def b(self):
        """
        The smallest number that is greater than or equal to each of a given
        set of real numbers of an interval.
        """
        return self._b_double if self._b_doubleQ else self._b_int
    
    @property
    def inf(self):
        """
        The largest number that is less than or equal to each of a given
        set of real numbers of an interval.
        """
        return self.a
    
    @property
    def sup(self):
        """
        The smallest number that is greater than or equal to each of a given
        set of real numbers of an interval.
        """
        return self.b
    
    @property
    def is_nai(self):
        """Whether the interval is the IEEE 1788 not-an-interval value."""
        return isnan(self.a) and isnan(self.b)

    @property
    def is_empty(self):
        """Whether the interval is the empty Kaucher interval."""
        return self.a == INF and self.b == NEGINF

    @property
    def is_proper(self):
        """Whether both endpoints are ordered and finite or semi-finite."""
        if self.is_nai or self.is_empty:
            return False
        return self.a <= self.b

    @property
    def is_improper(self):
        """Whether the interval is a non-empty Kaucher improper interval."""
        if self.is_nai or self.is_empty:
            return False
        return self.a > self.b

    @property
    def decoration(self):
        """Default IEEE 1788 decoration inferred from the bounds alone.

        A decorated computation can only weaken this value; see
        :class:`intvalpy.kernel.decorations.DecoratedInterval`.
        """
        if self.is_nai:
            return Decoration.ILL
        if self.is_empty or self.is_improper:
            return Decoration.TRV
        if isinf(self.a) or isinf(self.b):
            return Decoration.DAC
        return Decoration.COM

    def copy(self, deep=True):
        if deep:
            return type(self)(self.a, self.b)
        else:
            return self

    def to_float(self):
        """Return the interval with plain ``float`` endpoints.

        Kept for compatibility with the pre-Cython API, where endpoints
        could be mpmath values. Cython stores C doubles, so the conversion
        is explicit but cheap.
        """
        return type(self)(float(self.a), float(self.b))

    @property
    def wid(self):
        """Width of the non-empty interval."""
        return self.b - self.a
    
    @property
    def rad(self):
        """Radius of the non-empty interval.

        IEEE 1788 derives the radius from the midpoint rounded to nearest,
        not directly from the exact half-width.
        """
        if math.isnan(self.a) or math.isnan(self.b):
            return NAN
        with RoundingContext(ROUND_TO_NEAREST):
            mid = self.mid
        with RoundingContext(ROUND_UPWARD):
            return max(mid - self.a, self.b - mid)
    
    @property
    def mid(self):
        """Midpoint of the non-empty interval."""
        a, b = self.a, self.b
        if isnan(a) or isnan(b):
            return NAN
        if isinf(a) and isinf(b) and (a < 0.0) and (b > 0.0):
            return 0.0
        # IEEE 1788 maps a half-infinite interval to the largest finite
        # value in that direction; summing the bounds first would overflow.
        if isinf(a):
            return -DBL_MAX if a < 0.0 else DBL_MAX
        if isinf(b):
            return DBL_MAX if b > 0.0 else -DBL_MAX
        total = a + b
        # Keep the usual formula for subnormal sums; split only when it overflows.
        if isinf(total):
            return 0.5 * a + 0.5 * b
        return 0.5 * total
    
    @property
    def mig(self):
        """The smallest absolute value in the non-empty interval."""
        if 0 in self:
            return 0.0
        else:
            return min(fabs(self.a), fabs(self.b))
    
    @property
    def mag(self):
        """The greatest absolute value in the non-empty interval."""
        return max(fabs(self.a), fabs(self.b))
    
    @property
    def dual(self):
        if self.b <= self.a:
            return ClassicalArithmetic(self.b, self.a)
        else:
            return KaucherArithmetic(self.b, self.a)
    
    @property
    def pro(self):
        if isinstance(self, ClassicalArithmetic):
            return ClassicalArithmetic(self.a, self.b)
        else:
            return ClassicalArithmetic(min(self.a, self.b), max(self.a, self.b))
    
    @property
    def opp(self):
        """Additive inverse in ``KR``; flips the proper/improper kind."""
        if isnan(self.a) or isnan(self.b):
            return type(self)(NAN, NAN)
        if self.is_empty:
            return type(self)(INF, NEGINF)
        if self.b <= self.a:
            return ClassicalArithmetic(-self.a, -self.b)
        else:
            return KaucherArithmetic(-self.a, -self.b)
    
    @property
    def inv(self):
        """Multiplicative inverse in ``KR``.

        The algebraic inverse exists only when ``0`` is outside the projected
        interval.  It reverses the proper/improper kind, so the rounding
        direction for each endpoint is chosen from the *result* ordering.
        """
        cdef double_t inf, sup
        if isnan(self.a) or isnan(self.b):
            return type(self)(NAN, NAN)
        if self.is_empty:
            return type(self)(INF, NEGINF)
        if 0.0 in self.pro:
            raise ValueError('inverse is undefined when zero belongs to pro(self)')

        if self.a == self.b:
            with RoundingContext(ROUND_DOWNWARD):
                inf = 1.0 / self.a
            with RoundingContext(ROUND_UPWARD):
                sup = 1.0 / self.b
            return ClassicalArithmetic(inf, sup)
        elif self.a < self.b:
            # Proper input gives an improper inverse [1/a, 1/b]: its first
            # endpoint must be rounded up and the second one rounded down.
            with RoundingContext(ROUND_UPWARD):
                inf = 1.0 / self.a
            with RoundingContext(ROUND_DOWNWARD):
                sup = 1.0 / self.b
            return KaucherArithmetic(inf, sup)
        else:
            with RoundingContext(ROUND_DOWNWARD):
                inf = 1.0 / self.a
            with RoundingContext(ROUND_UPWARD):
                sup = 1.0 / self.b
            return ClassicalArithmetic(inf, sup)
    
    @property
    def khi(self):
        if fabs(self.a) <= fabs(self.b):
            return self.a / self.b
        else:
            return self.b / self.a
    
    def __repr__(self):
        return "'[%.6g, %.6g]'" % (self.a, self.b)
    
    # Unary operations
    def __neg__(self):
        return type(self)(-self.b, -self.a)
    
    def __abs__(self):
        return type(self)(self.mig, self.mag)
    
    def __contains__(self, other):
        if isinstance(other, Number):
            if isnan(self.a) or isnan(self.b) or self.is_empty:
                return False
            # Following Shary (1.67), a point belongs to an improper interval
            # through its proper projection, not through the reversed bounds.
            if self.a > self.b:
                return (self.b <= other) and (other <= self.a)
            return (self.a <= other) and (other <= self.b)
        elif isinstance(other, ARITHMETICS):
            # Kaucher inclusion: other <= self iff self.inf <= other.inf and
            # other.sup <= self.sup.  This also gives empty <= X and NaI <= X
            # the correct semantics without special cases.
            return (self.a <= other.a) and (other.b <= self.b)
        else:
            raise TypeError('Not supported type.')
                        
    def __lt__(self, other):
        if isinstance(other, Number):
            return (self.a < other) and (self.b < other)
        elif isinstance(other, ARITHMETICS):
            return (self.a < other.a) and (self.b < other.b)
        else:
            raise TypeError('Not supported type.')
    
    def __le__(self, other):
        if isinstance(other, Number):
            return (self.a <= other) and (self.b <= other)
        elif isinstance(other, ARITHMETICS):
            return (self.a <= other.a) and (self.b <= other.b)
        else:
            raise TypeError('Not supported type.')
    
    def __eq__(self, other):
        if isinstance(other, Number):
            return _bounds_equal(self.a, other) and _bounds_equal(self.b, other)
        elif isinstance(other, ARITHMETICS):
            return _bounds_equal(self.a, other.a) and _bounds_equal(self.b, other.b)
        else:
            raise TypeError('Not supported type.')
    
    def __ne__(self, other):
        return not self.__eq__(other)
    
    def __gt__(self, other):
        if isinstance(other, Number):
            return (self.a > other) and (self.b > other)
        elif isinstance(other, ARITHMETICS):
            return (self.a > other.a) and (self.b > other.b)
        else:
            raise TypeError('Not supported type.')
    
    def __ge__(self, other):
        if isinstance(other, Number):
            return (self.a >= other) and (self.b >= other)
        elif isinstance(other, ARITHMETICS):
            return (self.a >= other.a) and (self.b >= other.b)
        else:
            raise TypeError('Not supported type.')
    
    def sqrt(self):
        pro = self.pro
        if isnan(pro.a) or isnan(pro.b) or pro.b < 0.0:
            return type(self)(NAN, NAN)
        lower = 0.0 if pro.a < 0.0 else pro.a
        return type(self)(_mp_sqrt(lower, False), _mp_sqrt(pro.b, True))

    def exp(self):
        cdef double_t inf, sup
        if isnan(self.a) or isnan(self.b):
            return type(self)(NAN, NAN)
        inf = _mp_exp(self.a, False)
        sup = _mp_exp(self.b, True)
        return type(self)(inf, sup)

    def log(self):
        cdef double_t inf, sup
        pro = self.pro
        # The real logarithm is undefined for non-positive intervals:
        # IEEE 1788 maps those inputs to NaI.
        if isnan(pro.a) or isnan(pro.b) or pro.b <= 0.0:
            return type(self)(NAN, NAN)
        _max, _min = max(pro.a, 0.0), pro.b
        if _max <= _min:
            if self.a <= self.b:
                inf = NEGINF if _max == 0.0 else _mp_log(_max, False)
                sup = NEGINF if _min == 0.0 else _mp_log(_min, True)
                return type(self)(inf, sup)
            else:
                sup = NEGINF if _min == 0.0 else _mp_log(_min, False)
                inf = NEGINF if _max == 0.0 else _mp_log(_max, True)
                return type(self)(sup, inf)
        else:
            return type(self)(NAN, NAN)


    def sin(self):
        cdef double_t inf, sup
        x = self.pro
        if isnan(x.a) or isnan(x.b):
            return type(self)(NAN, NAN)
        # An unbounded interval (or one covering a whole period) always
        # contains every sine value.  computing sin(INF) directly raises.
        if isinf(x.a) or isinf(x.b) or x.b - x.a >= 2 * PI:
            return type(self)(-1.0, 1.0)

        a_nearest, b_nearest = _mp_sin_nearest(x.a), _mp_sin_nearest(x.b)
        if a_nearest <= b_nearest:
            low, high = _mp_sin(x.a, False), _mp_sin(x.b, True)
        else:
            low, high = _mp_sin(x.b, False), _mp_sin(x.a, True)

        if self.a <= self.b:
            if ceil((x.a + PI/2) / (2*PI)) <= floor((x.b + PI/2) / (2*PI)):
                inf = -1.0
            else:
                inf = low
            if ceil((x.a - PI/2) / (2*PI)) <= floor((x.b - PI/2) / (2*PI)):
                sup = 1.0
            else:
                sup = high
            return type(self)(inf, sup)
        else:
            if ceil((x.a - PI/2) / (2*PI)) <= floor((x.b - PI/2) / (2*PI)):
                sup = 1.0
            else:
                sup = high
            if ceil((x.a + PI/2) / (2*PI)) <= floor((x.b + PI/2) / (2*PI)):
                inf = -1.0
            else:
                inf = low
            return type(self)(sup, inf)


    def cos(self):
        cdef double_t inf, sup
        x = self.pro
        if isnan(x.a) or isnan(x.b):
            return type(self)(NAN, NAN)
        # An unbounded interval (or one covering a whole period) always
        # contains every cosine value.  computing cos(INF) directly raises.
        if isinf(x.a) or isinf(x.b) or x.b - x.a >= 2 * PI:
            return type(self)(-1.0, 1.0)

        a_nearest, b_nearest = _mp_cos_nearest(x.a), _mp_cos_nearest(x.b)
        if a_nearest <= b_nearest:
            low, high = _mp_cos(x.a, False), _mp_cos(x.b, True)
        else:
            low, high = _mp_cos(x.b, False), _mp_cos(x.a, True)

        if self.a <= self.b:
            if ceil((x.a - PI) / (2*PI)) <= floor((x.b - PI) / (2*PI)):
                inf = -1.0
            else:
                inf = low
            if ceil(x.a / (2*PI)) <= floor(x.b / (2*PI)):
                sup = 1.0
            else:
                sup = high
            return type(self)(inf, sup)
        else:
            if ceil(x.a / (2*PI)) <= floor(x.b / (2*PI)):
                sup = 1.0
            else:
                sup = high
            if ceil((x.a - PI) / (2*PI)) <= floor((x.b - PI) / (2*PI)):
                inf = -1.0
            else:
                inf = low
            return type(self)(sup, inf)


    def __array_ufunc__(self, *args):
        cdef double_t inf, sup
        if args[0].__name__ in ['add']:
            return self.__radd__(args[2])

        elif args[0].__name__ in ['subtract']:
            return type(self)(-self.b, -self.a).__radd__(args[2])

        elif args[0].__name__ in ['multiply']:
            return self.__rmul__(args[2])

        elif args[0].__name__ in ['true_divide', 'divide']:
            with RoundingContext(ROUND_DOWNWARD):
                inf = 1/self.b
            with RoundingContext(ROUND_UPWARD):
                sup = 1/self.a
            return type(self)(inf, sup).__rmul__(args[2])

        elif args[0].__name__ in ['sqrt']: 
            return self.sqrt()

        elif args[0].__name__ in ['exp']:
            return self.exp()

        elif args[0].__name__ in ['log']: 
            return self.log()

        elif args[0].__name__ in ['sin']:
            return self.sin()

        elif args[0].__name__ in ['cos']:
            return self.cos()

        else:
            raise NotImplementedError(f"Calculation of the {args[0].__name__} function is not provided!")


cdef class ClassicalArithmetic(BaseTools):
    def __add__(self, other):
        cdef double_t inf, sup
        if isinstance(other, (ClassicalArithmetic, KaucherArithmetic)):
            with RoundingContext(ROUND_DOWNWARD):
                inf = self.a + other.a
            with RoundingContext(ROUND_UPWARD):
                sup = self.b + other.b
            return type(other)(inf, sup)
        else:
            return other + self
    
    def __sub__(self, other):
        cdef double_t inf, sup
        if isinstance(other, (ClassicalArithmetic, KaucherArithmetic)):
            with RoundingContext(ROUND_DOWNWARD):
                inf = self.a - other.b
            with RoundingContext(ROUND_UPWARD):
                sup = self.b - other.a
            return type(other)(inf, sup)
        else:
            return -other + self
    
    def __mul__(self, other):
        cdef double_t inf, sup
        cdef double_t selfInfPlus, selfSupPlus, otherInfPlus, otherSupPlus
        cdef double_t selfInfMinus, selfSupMinus, otherInfMinus, otherSupMinus
        
        if isinstance(other, ClassicalArithmetic):
            # IEEE 1788 defines 0 * INF as 0; plain C multiplication returns NaN.
            with RoundingContext(ROUND_DOWNWARD):
                inf = min(_safe_mul(self.a, other.a), _safe_mul(self.a, other.b),
                          _safe_mul(self.b, other.a), _safe_mul(self.b, other.b))
            with RoundingContext(ROUND_UPWARD):
                sup = max(_safe_mul(self.a, other.a), _safe_mul(self.a, other.b),
                          _safe_mul(self.b, other.a), _safe_mul(self.b, other.b))
            return ClassicalArithmetic(inf, sup)
        
        elif isinstance(other, KaucherArithmetic):
            selfInfPlus = max(self.a, 0.0)
            selfSupPlus = max(self.b, 0.0)
            selfInfMinus = selfInfPlus - self.a
            selfSupMinus = selfSupPlus - self.b
            
            otherInfPlus = max(other.a, 0.0)
            otherSupPlus = max(other.b, 0.0)
            otherInfMinus = otherInfPlus - other.a
            otherSupMinus = otherSupPlus - other.b
            
            with RoundingContext(ROUND_DOWNWARD):
                inf = selfInfPlus * otherInfPlus + selfSupMinus * otherSupMinus - selfSupPlus * otherInfMinus - selfInfMinus * otherSupPlus
            with RoundingContext(ROUND_UPWARD):
                sup = selfSupPlus * otherSupPlus + selfInfMinus * otherInfMinus - selfInfPlus * otherSupMinus - selfSupMinus * otherInfPlus
            return KaucherArithmetic(inf, sup)
        
        else:
            return other * self
    
    def __truediv__(self, other):
        cdef double_t inf, sup, rinf, rsup
        if isinstance(other, ClassicalArithmetic):
            if (0.0 in other or isnan(self.a) or isnan(self.b)
                    or isnan(other.a) or isnan(other.b)
                    or isinf(other.a) or isinf(other.b)):
                inf, sup = _divide_bounds(self.a, self.b, other.a, other.b)
                return ClassicalArithmetic(inf, sup)
            with RoundingContext(ROUND_DOWNWARD):
                inf = min(self.a / other.a, self.a / other.b, self.b / other.a, self.b / other.b)
            with RoundingContext(ROUND_UPWARD):
                sup = max(self.a / other.a, self.a / other.b, self.b / other.a, self.b / other.b)
            return ClassicalArithmetic(inf, sup)
        
        if isinstance(other, KaucherArithmetic):
            if (0.0 in other or isnan(self.a) or isnan(self.b)
                    or isnan(other.a) or isnan(other.b)
                    or isinf(other.a) or isinf(other.b)):
                rinf, rsup = _reciprocal_bounds(other.a, other.b)
                if isnan(rinf):
                    return ClassicalArithmetic(NAN, NAN)
                return self.__mul__(KaucherArithmetic(rinf, rsup))
            with RoundingContext(ROUND_DOWNWARD):
                inf = 1.0/other.b
            with RoundingContext(ROUND_UPWARD):
                sup = 1.0/other.a
            return self.__mul__(KaucherArithmetic(inf, sup))
        
        else:
            if other == 0:
                return ClassicalArithmetic(NAN, NAN)
            return 1.0/other * self
    
    def __pow__(self, other):
        if isinstance(other, (int, np.int_)) and other >= 0:
            with RoundingContext(ROUND_DOWNWARD):
                inf = min(self.a ** other, self.b ** other)
            with RoundingContext(ROUND_UPWARD):
                sup = max(self.a ** other, self.b ** other)
            if (other % 2 == 0) and (0 in self):
                return ClassicalArithmetic(0.0, sup)
            else:
                return ClassicalArithmetic(inf, sup)
        elif self >= 0:
            return np.exp(other * np.log(self))
        else:
            raise ValueError('If the base contains negative numbers, then the degree can only be a natural number.')
    
    def __radd__(self, other):
        cdef double_t inf, sup
        if isinstance(other, Number):
            with RoundingContext(ROUND_DOWNWARD):
                inf = self.a + other
            with RoundingContext(ROUND_UPWARD):
                sup = self.b + other
            return ClassicalArithmetic(inf, sup)
        else:
            # Для массивов
            return np.vectorize(lambda o: o + self)(other)
    
    def __rsub__(self, other):
        cdef double_t inf, sup
        if isinstance(other, Number):
            with RoundingContext(ROUND_DOWNWARD):
                inf = other - self.b
            with RoundingContext(ROUND_UPWARD):
                sup = other - self.a
            return ClassicalArithmetic(inf, sup)
        else:
            return np.vectorize(lambda o: o - self)(other)
    
    def __rmul__(self, other):
        cdef double_t inf, sup
        if isinstance(other, Number):
            with RoundingContext(ROUND_DOWNWARD):
                inf = min(other * self.a, other * self.b)
            with RoundingContext(ROUND_UPWARD):
                sup = max(other * self.a, other * self.b)
            return ClassicalArithmetic(inf, sup)
        else:
            return np.vectorize(lambda o: o * self)(other)
    
    def __rtruediv__(self, other):
        cdef double_t inf, sup, rinf, rsup
        if 0.0 in self or isnan(self.a) or isnan(self.b):
            rinf, rsup = _reciprocal_bounds(self.a, self.b)
            if isnan(rinf):
                return ClassicalArithmetic(NAN, NAN)
            with RoundingContext(ROUND_DOWNWARD):
                inf = min(_safe_mul(other, rinf), _safe_mul(other, rsup))
            with RoundingContext(ROUND_UPWARD):
                sup = max(_safe_mul(other, rinf), _safe_mul(other, rsup))
            return ClassicalArithmetic(inf, sup)
        with RoundingContext(ROUND_DOWNWARD):
            inf = 1.0/self.b
        with RoundingContext(ROUND_UPWARD):
            sup = 1.0/self.a
        return other * ClassicalArithmetic(inf, sup)


cdef class KaucherArithmetic(BaseTools):
    def __add__(self, other):
        cdef double_t inf, sup
        if isinstance(other, (ClassicalArithmetic, KaucherArithmetic)):
            with RoundingContext(ROUND_DOWNWARD):
                inf = self.a + other.a
            with RoundingContext(ROUND_UPWARD):
                sup = self.b + other.b
            return KaucherArithmetic(inf, sup)
        else:
            return other + self
    
    def __sub__(self, other):
        cdef double_t inf, sup
        if isinstance(other, (ClassicalArithmetic, KaucherArithmetic)):
            with RoundingContext(ROUND_DOWNWARD):
                inf = self.a - other.b
            with RoundingContext(ROUND_UPWARD):
                sup = self.b - other.a
            return KaucherArithmetic(inf, sup)
        else:
            return -other + self
    
    def __mul__(self, other):
        cdef double_t inf, sup
        cdef double_t selfInfPlus, selfSupPlus, otherInfPlus, otherSupPlus
        cdef double_t selfInfMinus, selfSupMinus, otherInfMinus, otherSupMinus
        
        if isinstance(other, (ClassicalArithmetic, KaucherArithmetic)):
            selfInfPlus = max(self.a, 0.0)
            selfSupPlus = max(self.b, 0.0)
            selfInfMinus = selfInfPlus - self.a
            selfSupMinus = selfSupPlus - self.b
            
            otherInfPlus = max(other.a, 0.0)
            otherSupPlus = max(other.b, 0.0)
            otherInfMinus = otherInfPlus - other.a
            otherSupMinus = otherSupPlus - other.b
            
            with RoundingContext(ROUND_DOWNWARD):
                inf = max(selfInfPlus * otherInfPlus, selfSupMinus * otherSupMinus) - max(selfSupPlus * otherInfMinus, selfInfMinus * otherSupPlus)
            with RoundingContext(ROUND_UPWARD):
                sup = max(selfSupPlus * otherSupPlus, selfInfMinus * otherInfMinus) - max(selfInfPlus * otherSupMinus, selfSupMinus * otherInfPlus)
            return KaucherArithmetic(inf, sup)
        
        else:
            return other * self
    
    def __truediv__(self, other):
        cdef double_t inf, sup, rinf, rsup
        cdef double_t selfInfPlus, selfSupPlus, otherInfPlus, otherSupPlus
        cdef double_t selfInfMinus, selfSupMinus, otherInfMinus, otherSupMinus
        
        if isinstance(other, ClassicalArithmetic):
            if (0.0 in other or isnan(self.a) or isnan(self.b)
                    or isnan(other.a) or isnan(other.b)
                    or isinf(other.a) or isinf(other.b)):
                rinf, rsup = _reciprocal_bounds(other.a, other.b)
                if isnan(rinf):
                    return KaucherArithmetic(NAN, NAN)
                return self.__mul__(KaucherArithmetic(rinf, rsup))
            
            with RoundingContext(ROUND_DOWNWARD):
                inf = 1.0/other.b
            with RoundingContext(ROUND_UPWARD):
                sup = 1.0/other.a
            other = ClassicalArithmetic(inf, sup)
            
            selfInfPlus = max(self.a, 0.0)
            selfSupPlus = max(self.b, 0.0)
            selfInfMinus = selfInfPlus - self.a
            selfSupMinus = selfSupPlus - self.b
            
            otherInfPlus = max(other.a, 0.0)
            otherSupPlus = max(other.b, 0.0)
            otherInfMinus = otherInfPlus - other.a
            otherSupMinus = otherSupPlus - other.b
            
            with RoundingContext(ROUND_DOWNWARD):
                inf = selfInfPlus * otherInfPlus + selfSupMinus * otherSupMinus - selfSupPlus * otherInfMinus - selfInfMinus * otherSupPlus
            with RoundingContext(ROUND_UPWARD):
                sup = selfSupPlus * otherSupPlus + selfInfMinus * otherInfMinus - selfInfPlus * otherSupMinus - selfSupMinus * otherInfPlus
            return KaucherArithmetic(inf, sup)
        
        if isinstance(other, KaucherArithmetic):
            if (0.0 in other or isnan(self.a) or isnan(self.b)
                    or isnan(other.a) or isnan(other.b)
                    or isinf(other.a) or isinf(other.b)):
                rinf, rsup = _reciprocal_bounds(other.a, other.b)
                if isnan(rinf):
                    return KaucherArithmetic(NAN, NAN)
                return self.__mul__(KaucherArithmetic(rinf, rsup))
            with RoundingContext(ROUND_DOWNWARD):
                inf = 1.0/other.b
            with RoundingContext(ROUND_UPWARD):
                sup = 1.0/other.a
            return self.__mul__(KaucherArithmetic(inf, sup))
        
        else:
            if other == 0:
                return KaucherArithmetic(NAN, NAN)
            return 1/other * self
    
    def __pow__(self, other):
        """Power in ``KR`` with dual symmetry ``(dual a)**n == dual(a**n)``."""
        cdef double_t lower, upper, left_power, right_power
        if isnan(self.a) or isnan(self.b):
            return KaucherArithmetic(NAN, NAN)
        if self.is_empty:
            return KaucherArithmetic(INF, NEGINF)

        if isinstance(other, (int, np.int_)):
            exponent = int(other)
            if exponent < 0:
                return self.inv ** (-exponent)

            projection = self.pro
            with RoundingContext(ROUND_DOWNWARD):
                left_power = projection.a ** exponent
                right_power = projection.b ** exponent
                lower = min(left_power, right_power)
            with RoundingContext(ROUND_UPWARD):
                left_power = projection.a ** exponent
                right_power = projection.b ** exponent
                upper = max(left_power, right_power)
            if exponent % 2 == 0 and 0.0 in projection:
                lower = 0.0

            if self.a > self.b:
                return KaucherArithmetic(upper, lower)
            return ClassicalArithmetic(lower, upper)

        if self >= 0:
            return np.exp(other * np.log(self))
        raise ValueError(
            'If the base contains negative numbers, then the degree can only '
            'be an integer number.'
        )
    
    def __radd__(self, other):
        cdef double_t inf, sup
        if isinstance(other, Number):
            with RoundingContext(ROUND_DOWNWARD):
                inf = self.a + other
            with RoundingContext(ROUND_UPWARD):
                sup = self.b + other
            return KaucherArithmetic(inf, sup)
        else:
            return np.vectorize(lambda o: o + self)(other)
    
    def __rsub__(self, other):
        cdef double_t inf, sup
        if isinstance(other, Number):
            with RoundingContext(ROUND_DOWNWARD):
                inf = other - self.b
            with RoundingContext(ROUND_UPWARD):
                sup = other - self.a
            return KaucherArithmetic(inf, sup)
        else:
            return np.vectorize(lambda o: o - self)(other)
    
    def __rmul__(self, other):
        cdef double_t inf, sup
        cdef double_t selfInfPlus, selfSupPlus, otherInfPlus, otherSupPlus
        cdef double_t selfInfMinus, selfSupMinus, otherInfMinus, otherSupMinus
        
        if isinstance(other, Number):
            selfInfPlus = max(self.a, 0.0)
            selfSupPlus = max(self.b, 0.0)
            selfInfMinus = selfInfPlus - self.a
            selfSupMinus = selfSupPlus - self.b
            
            otherInfPlus = max(other, 0.0)
            otherSupPlus = otherInfPlus
            otherInfMinus = otherInfPlus - other
            otherSupMinus = otherSupPlus - other
            
            with RoundingContext(ROUND_DOWNWARD):
                inf = selfInfPlus * otherInfPlus + selfSupMinus * otherSupMinus - selfSupPlus * otherInfMinus - selfInfMinus * otherSupPlus
            with RoundingContext(ROUND_UPWARD):
                sup = selfSupPlus * otherSupPlus + selfInfMinus * otherInfMinus - selfInfPlus * otherSupMinus - selfSupMinus * otherInfPlus
            return KaucherArithmetic(inf, sup)
        else:
            return np.vectorize(lambda o: o * self)(other)
    
    def __rtruediv__(self, other):
        cdef double_t inf, sup, rinf, rsup
        if 0.0 in self or isnan(self.a) or isnan(self.b):
            rinf, rsup = _reciprocal_bounds(self.a, self.b)
            if isnan(rinf):
                return KaucherArithmetic(NAN, NAN)
            with RoundingContext(ROUND_DOWNWARD):
                inf = min(_safe_mul(other, rinf), _safe_mul(other, rsup))
            with RoundingContext(ROUND_UPWARD):
                sup = max(_safe_mul(other, rinf), _safe_mul(other, rsup))
            return KaucherArithmetic(inf, sup)
        with RoundingContext(ROUND_DOWNWARD):
            inf = 1.0/self.b
        with RoundingContext(ROUND_UPWARD):
            sup = 1.0/self.a
        return other * KaucherArithmetic(inf, sup)
