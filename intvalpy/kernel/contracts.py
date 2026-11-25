"""Executable contracts for interval extensions."""

from .real_intervals import INTERVAL_CLASSES
from .utils import subset


class InclusionMonotonicityError(AssertionError):
    """Raised when an interval extension violates inclusion monotonicity."""


def check_inclusion_monotonicity(func, pairs):
    """Check that ``func`` preserves inclusion on the supplied pairs.

    Each item in ``pairs`` must be ``(inner, outer)`` with ``inner`` included
    in ``outer``. The function returns ``True`` when every corresponding
    result pair preserves that inclusion.
    """
    checked = 0
    for inner, outer in pairs:
        if not isinstance(inner, INTERVAL_CLASSES) or not isinstance(outer, INTERVAL_CLASSES):
            raise TypeError('pairs must contain intervals')
        if not subset(inner, outer):
            raise ValueError('each pair must satisfy inner ⊆ outer')

        result_inner = func(inner)
        result_outer = func(outer)
        if not isinstance(result_inner, INTERVAL_CLASSES):
            raise TypeError('interval extension must return intervals')
        if not isinstance(result_outer, INTERVAL_CLASSES):
            raise TypeError('interval extension must return intervals')
        if not subset(result_inner, result_outer):
            raise InclusionMonotonicityError(
                f'inclusion violated for {inner!r} and {outer!r}: '
                f'{result_inner!r} is not included in {result_outer!r}'
            )
        checked += 1

    if checked == 0:
        raise ValueError('no pairs were supplied')
    return True
