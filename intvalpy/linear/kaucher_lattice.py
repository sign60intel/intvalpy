"""Lattice operations, inclusion and zero divisors in Kaucher arithmetic."""

from dataclasses import dataclass

import numpy as np

from ..kernel.interval_arithmetics import KaucherArithmetic
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS
from .formal_kaucher import as_kaucher_interval, proper_projection


@dataclass(frozen=True)
class KaucherLatticeResult:
    """Lattice facts about two Kaucher interval values."""

    meet: object
    join: object
    is_included: bool
    is_zero_divisor: bool
    projection: object


def as_kaucher_array(value: object) -> object:
    """Normalize an interval value to an array of Kaucher intervals."""
    kaucher_value = as_kaucher_interval(value)
    if isinstance(kaucher_value, ARITHMETICS):
        return asinterval([kaucher_value])
    return kaucher_value


def _check_shapes(left: object, right: object) -> None:
    """Reject operands whose interval shapes do not match."""
    if left.shape != right.shape:
        raise ValueError('Kaucher lattice operands must have matching shapes')


def kaucher_meet(left: object, right: object) -> object:
    """Return the infimum of two Kaucher interval values componentwise."""
    left_value = as_kaucher_array(left)
    right_value = as_kaucher_array(right)
    _check_shapes(left_value, right_value)

    result_data = np.vectorize(
        lambda first, second: KaucherArithmetic(
            max(first.a, second.a), min(first.b, second.b)
        )
    )(left_value.data, right_value.data)
    return asinterval(result_data)


def kaucher_join(left: object, right: object) -> object:
    """Return the supremum of two Kaucher interval values componentwise."""
    left_value = as_kaucher_array(left)
    right_value = as_kaucher_array(right)
    _check_shapes(left_value, right_value)

    result_data = np.vectorize(
        lambda first, second: KaucherArithmetic(
            min(first.a, second.a), max(first.b, second.b)
        )
    )(left_value.data, right_value.data)
    return asinterval(result_data)


def kaucher_inclusion(left: object, right: object, tolerance: float = 0.0) -> bool:
    """Check ``left <= right`` in the Kaucher lattice order componentwise."""
    left_value = as_kaucher_array(left)
    right_value = as_kaucher_array(right)
    _check_shapes(left_value, right_value)

    included = np.vectorize(
        lambda first, second: first.a >= second.a - tolerance
        and first.b <= second.b + tolerance
    )(left_value.data, right_value.data)
    return bool(included.all())


def is_kaucher_zero_divisor(left: object, right: object) -> bool:
    """Check whether a nonzero Kaucher pair multiplies to the zero interval."""
    left_value = as_kaucher_array(left)
    right_value = as_kaucher_array(right)
    _check_shapes(left_value, right_value)

    def product_is_zero(first, second):
        product = first * second
        product_is_null = product.a == 0.0 and product.b == 0.0
        first_is_nonzero = not (first.a == 0.0 and first.b == 0.0)
        second_is_nonzero = not (second.a == 0.0 and second.b == 0.0)
        return product_is_null and first_is_nonzero and second_is_nonzero

    detects_zero_divisor = np.vectorize(product_is_zero)(
        left_value.data, right_value.data
    )
    return bool(detects_zero_divisor.all())


def kaucher_lattice(left: object, right: object) -> KaucherLatticeResult:
    """Compute meet, join, inclusion and zero-divisor facts for a Kaucher pair."""
    meet_value = kaucher_meet(left, right)
    join_value = kaucher_join(left, right)
    return KaucherLatticeResult(
        meet=meet_value,
        join=join_value,
        is_included=kaucher_inclusion(left, right),
        is_zero_divisor=is_kaucher_zero_divisor(left, right),
        projection=proper_projection(join_value),
    )
