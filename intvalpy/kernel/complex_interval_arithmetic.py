"""Rectangular and circular complex interval arithmetic (Shary §1.8).

A rectangular complex interval ``a + i b`` is the Cartesian product of two real
intervals.  A circular complex interval ``(center, radius)`` is a closed disc.
Both models are enclosure arithmetic: operations over-approximate the exact
image of the point operation, and the fundamental theorem of interval analysis
therefore holds for rational complex functions.

All checks are explicit.  In particular, rectangular multiplication is *not*
associative while circular multiplication is; the module reports this fact
instead of hiding it.
"""

from dataclasses import dataclass
from typing import Callable, Sequence, Tuple

import numpy as np

from .preprocessing import asinterval
from .real_intervals import Interval, is_proper


@dataclass(frozen=True)
class RectangularComplexInterval:
    """A complex interval whose real and imaginary parts are real intervals."""

    real: object
    imag: object

    def __post_init__(self):
        real_part = asinterval(self.real)
        imag_part = asinterval(self.imag)
        if not is_proper(real_part) or not is_proper(imag_part):
            raise ValueError('rectangular complex interval parts must be proper')
        object.__setattr__(self, 'real', real_part)
        object.__setattr__(self, 'imag', imag_part)

    @classmethod
    def from_point(cls, value: complex) -> 'RectangularComplexInterval':
        """Build a degenerate rectangle from a complex number."""
        return cls(float(np.real(value)), float(np.imag(value)))

    def contains(self, value: complex) -> bool:
        """Whether a complex point belongs to the rectangle."""
        return bool(
            float(np.real(value)) >= self.real.a
            and float(np.real(value)) <= self.real.b
            and float(np.imag(value)) >= self.imag.a
            and float(np.imag(value)) <= self.imag.b
        )

    def modulus(self) -> float:
        """Maximum modulus over all representatives (definition 1.8.1)."""
        real_bound = max(abs(float(self.real.a)), abs(float(self.real.b)))
        imag_bound = max(abs(float(self.imag.a)), abs(float(self.imag.b)))
        return float(np.hypot(real_bound, imag_bound))

    def is_included(self, other: 'RectangularComplexInterval') -> bool:
        """Inclusion of rectangles componentwise."""
        return bool(
            other.real.a <= self.real.a
            and self.real.b <= other.real.b
            and other.imag.a <= self.imag.a
            and self.imag.b <= other.imag.b
        )

    def __add__(self, other: 'RectangularComplexInterval') -> 'RectangularComplexInterval':
        return type(self)(self.real + other.real, self.imag + other.imag)

    def __sub__(self, other: 'RectangularComplexInterval') -> 'RectangularComplexInterval':
        return type(self)(self.real - other.real, self.imag - other.imag)

    def __mul__(self, other: 'RectangularComplexInterval') -> 'RectangularComplexInterval':
        return type(self)(
            self.real * other.real - self.imag * other.imag,
            self.real * other.imag + self.imag * other.real,
        )

    def __truediv__(self, other: 'RectangularComplexInterval') -> 'RectangularComplexInterval':
        denominator = other.real * other.real + other.imag * other.imag
        if denominator.a <= 0.0 <= denominator.b:
            raise ValueError('complex division requires a zero-free denominator')
        return type(self)(
            (self.real * other.real + self.imag * other.imag) / denominator,
            (other.real * self.imag - self.real * other.imag) / denominator,
        )

    def __repr__(self) -> str:
        return f'RectangularComplexInterval({self.real}, {self.imag})'


@dataclass(frozen=True)
class CircularComplexInterval:
    """A closed disc ``{z : |z - center| <= radius}``."""

    center: complex
    radius: float

    def __post_init__(self):
        radius = float(self.radius)
        if not np.isfinite(radius) or radius < 0.0:
            raise ValueError('circle radius must be finite and nonnegative')
        object.__setattr__(self, 'center', complex(self.center))
        object.__setattr__(self, 'radius', radius)

    @classmethod
    def from_point(cls, value: complex) -> 'CircularComplexInterval':
        """Build a zero-radius disc from a complex number."""
        return cls(complex(value), 0.0)

    def contains(self, value: complex) -> bool:
        """Whether a complex point belongs to the disc."""
        return bool(abs(complex(value) - self.center) <= self.radius + 1e-12)

    def modulus(self) -> float:
        """Maximum modulus over all representatives: ``|center| + radius``."""
        return float(abs(self.center) + self.radius)

    def is_included(self, other: 'CircularComplexInterval') -> bool:
        """Inclusion of discs via center distance and radius."""
        return bool(abs(self.center - other.center) + self.radius <= other.radius + 1e-12)

    def inverse(self) -> 'CircularComplexInterval':
        """Reciprocal disc from §1.8, defined when the disc excludes zero."""
        denominator = abs(self.center) ** 2 - self.radius ** 2
        if denominator <= 0.0:
            raise ValueError('complex circle inverse requires zero outside the disc')
        conjugate = complex(np.real(self.center), -np.imag(self.center))
        return type(self)(
            conjugate / denominator,
            self.radius / denominator,
        )

    def __add__(self, other: 'CircularComplexInterval') -> 'CircularComplexInterval':
        return type(self)(self.center + other.center, self.radius + other.radius)

    def __sub__(self, other: 'CircularComplexInterval') -> 'CircularComplexInterval':
        return type(self)(self.center - other.center, self.radius + other.radius)

    def __mul__(self, other: 'CircularComplexInterval') -> 'CircularComplexInterval':
        radius = (
            abs(self.center) * other.radius
            + abs(other.center) * self.radius
            + self.radius * other.radius
        )
        return type(self)(self.center * other.center, radius)

    def __truediv__(self, other: 'CircularComplexInterval') -> 'CircularComplexInterval':
        return self * other.inverse()

    def __repr__(self) -> str:
        return f'CircularComplexInterval({self.center}, {self.radius})'


@dataclass(frozen=True)
class ComplexEnclosureResult:
    """Sample-based verification of the complex fundamental theorem."""

    sample_count: int
    enclosed_count: int
    maximum_modulus: float
    is_enclosure_certified: bool


@dataclass(frozen=True)
class ComplexAssociativityResult:
    """Associativity facts for rectangular and circular complex arithmetic."""

    rectangular_left: object
    rectangular_right: object
    rectangular_associative: bool
    circular_left: object
    circular_right: object
    circular_associative: bool


@dataclass(frozen=True)
class ComplexDistributivityResult:
    """Subdistributivity fact ``u * (v + w) <= u*v + u*w``."""

    lhs: object
    rhs: object
    subdistributive: bool


def _as_rectangular(value: object) -> RectangularComplexInterval:
    if isinstance(value, RectangularComplexInterval):
        return value
    if isinstance(value, complex):
        return RectangularComplexInterval.from_point(value)
    if isinstance(value, (int, float, np.integer, np.floating)):
        return RectangularComplexInterval.from_point(complex(float(value)))
    raise TypeError(f'unsupported rectangular complex value: {type(value).__name__}')


def _as_circular(value: object) -> CircularComplexInterval:
    if isinstance(value, CircularComplexInterval):
        return value
    if isinstance(value, complex):
        return CircularComplexInterval.from_point(value)
    if isinstance(value, (int, float, np.integer, np.floating)):
        return CircularComplexInterval.from_point(complex(float(value)))
    raise TypeError(f'unsupported circular complex value: {type(value).__name__}')


def rectangular_inclusion_monotonicity_certificate(
    first_inner: object,
    first_outer: object,
    second_inner: object,
    second_outer: object,
    operation: str,
) -> bool:
    """Check inclusion monotonicity of one rectangular complex operation."""
    inner_left = _as_rectangular(first_inner)
    outer_left = _as_rectangular(first_outer)
    inner_right = _as_rectangular(second_inner)
    outer_right = _as_rectangular(second_outer)
    if not (
        inner_left.is_included(outer_left) and inner_right.is_included(outer_right)
    ):
        raise ValueError('inner operands must be included in outer operands')
    if operation == '+':
        return bool((inner_left + inner_right).is_included(outer_left + outer_right))
    if operation == '-':
        return bool((inner_left - inner_right).is_included(outer_left - outer_right))
    if operation == '*':
        return bool((inner_left * inner_right).is_included(outer_left * outer_right))
    if operation == '/':
        try:
            enclosed = inner_left / inner_right
        except ValueError:
            return False
        outer_result = outer_left / outer_right
        return bool(enclosed.is_included(outer_result))
    raise ValueError(f'unsupported complex operation: {operation}')


def circular_inclusion_monotonicity_certificate(
    first_inner: object,
    first_outer: object,
    second_inner: object,
    second_outer: object,
    operation: str,
) -> bool:
    """Check inclusion monotonicity of one circular complex operation."""
    inner_left = _as_circular(first_inner)
    outer_left = _as_circular(first_outer)
    inner_right = _as_circular(second_inner)
    outer_right = _as_circular(second_outer)
    if not (
        inner_left.is_included(outer_left) and inner_right.is_included(outer_right)
    ):
        raise ValueError('inner operands must be included in outer operands')
    if operation == '+':
        return bool((inner_left + inner_right).is_included(outer_left + outer_right))
    if operation == '-':
        return bool((inner_left - inner_right).is_included(outer_left - outer_right))
    if operation == '*':
        return bool((inner_left * inner_right).is_included(outer_left * outer_right))
    if operation == '/':
        try:
            enclosed = inner_left / inner_right
        except ValueError:
            return False
        outer_result = outer_left / outer_right
        return bool(enclosed.is_included(outer_result))
    raise ValueError(f'unsupported complex operation: {operation}')


def complex_enclosure_certificate(
    interval_extension: Callable[..., object],
    point_function: Callable[..., complex],
    arguments: Sequence[Tuple[Sequence[float], Sequence[float]]],
    model: str = 'rectangular',
) -> ComplexEnclosureResult:
    """Check sampled point values against a complex interval extension.

    The certificate is sample-based: it verifies the fundamental theorem on the
    supplied representatives only, and its result is reported as such.
    """
    if model not in ('rectangular', 'circular'):
        raise ValueError(f'unknown complex interval model: {model}')
    enclosed = 0
    maximum_modulus = 0.0
    for real_samples, imag_samples in arguments:
        if model == 'rectangular':
            interval_argument = RectangularComplexInterval(
                Interval(min(real_samples), max(real_samples)),
                Interval(min(imag_samples), max(imag_samples)),
            )
        else:
            center = complex(
                0.5 * (min(real_samples) + max(real_samples)),
                0.5 * (min(imag_samples) + max(imag_samples)),
            )
            radius = max(
                np.hypot(
                    real_sample - np.real(center), imag_sample - np.imag(center)
                )
                for real_sample, imag_sample in zip(real_samples, imag_samples)
            )
            interval_argument = CircularComplexInterval(center, radius)
        extension_value = interval_extension(interval_argument)
        for real_sample, imag_sample in zip(real_samples, imag_samples):
            point_value = point_function(complex(real_sample, imag_sample))
            if extension_value.contains(point_value):
                enclosed += 1
            maximum_modulus = max(maximum_modulus, abs(point_value))
    total = sum(len(real_samples) for real_samples, _ in arguments)
    if total == 0:
        raise ValueError('at least one complex sample is required')
    return ComplexEnclosureResult(
        sample_count=total,
        enclosed_count=enclosed,
        maximum_modulus=float(maximum_modulus),
        is_enclosure_certified=bool(enclosed == total),
    )


def complex_associativity_certificate() -> ComplexAssociativityResult:
    """Reproduce Shary's associativity counterexample from §1.8."""
    first_rect = RectangularComplexInterval(Interval(1, 2), Interval(1, 1))
    second_rect = RectangularComplexInterval.from_point(complex(1, 1))
    third_rect = RectangularComplexInterval.from_point(complex(1, 1))
    rectangular_left = (first_rect * second_rect) * third_rect
    rectangular_right = first_rect * (second_rect * third_rect)

    first_circle = CircularComplexInterval(complex(1, 1), 0.5)
    second_circle = CircularComplexInterval(complex(2, -1), 0.25)
    third_circle = CircularComplexInterval(complex(-1, 1), 0.5)
    circular_left = (first_circle * second_circle) * third_circle
    circular_right = first_circle * (second_circle * third_circle)

    return ComplexAssociativityResult(
        rectangular_left=rectangular_left,
        rectangular_right=rectangular_right,
        rectangular_associative=bool(
            rectangular_left.real.a == rectangular_right.real.a
            and rectangular_left.real.b == rectangular_right.real.b
            and rectangular_left.imag.a == rectangular_right.imag.a
            and rectangular_left.imag.b == rectangular_right.imag.b
        ),
        circular_left=circular_left,
        circular_right=circular_right,
        circular_associative=bool(
            abs(circular_left.center - circular_right.center) <= 1e-12
            and abs(circular_left.radius - circular_right.radius) <= 1e-12
        ),
    )


def complex_subdistributivity_certificate(
    first: object, second: object, third: object, model: str = 'rectangular'
) -> ComplexDistributivityResult:
    """Check ``u*(v+w) <= u*v + u*w`` for the selected complex model."""
    if model == 'rectangular':
        first_value = _as_rectangular(first)
        second_value = _as_rectangular(second)
        third_value = _as_rectangular(third)
        lhs = first_value * (second_value + third_value)
        rhs = first_value * second_value + first_value * third_value
        return ComplexDistributivityResult(lhs, rhs, bool(lhs.is_included(rhs)))
    if model == 'circular':
        first_value = _as_circular(first)
        second_value = _as_circular(second)
        third_value = _as_circular(third)
        lhs = first_value * (second_value + third_value)
        rhs = first_value * second_value + first_value * third_value
        return ComplexDistributivityResult(lhs, rhs, bool(lhs.is_included(rhs)))
    raise ValueError(f'unknown complex interval model: {model}')
