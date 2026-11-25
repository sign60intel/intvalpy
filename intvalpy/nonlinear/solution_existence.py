"""Topological existence tests for interval boxes."""

from dataclasses import dataclass

from ..kernel.new_objects import zeros


@dataclass(frozen=True)
class MirandaResult:
    """Result of the Miranda test for a zero of a vector field in a box."""

    box: object
    has_zero: bool
    evidence: tuple


def _as_interval_vector(values):
    from ..kernel.preprocessing import asinterval
    from ..kernel.real_intervals import ARITHMETICS

    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


def miranda(func, x):
    """Return a Miranda certificate for a zero of ``func`` in the box ``x``."""
    box = _as_interval_vector(x)
    dimension = box.shape[0]

    def lower_face(index):
        result = zeros(dimension)
        for coordinate in range(dimension):
            result[coordinate] = box[coordinate].a if coordinate == index else box[coordinate]
        return result

    def upper_face(index):
        result = zeros(dimension)
        for coordinate in range(dimension):
            result[coordinate] = box[coordinate].b if coordinate == index else box[coordinate]
        return result

    evidence = []
    has_zero = True
    for index in range(dimension):
        lower_value = _as_interval_vector(func(lower_face(index)))[index]
        upper_value = _as_interval_vector(func(upper_face(index)))[index]
        sign_change = (
            (lower_value.b <= 0 and upper_value.a >= 0)
            or (lower_value.a >= 0 and upper_value.b <= 0)
        )
        evidence.append(sign_change)
        has_zero = has_zero and sign_change

    return MirandaResult(box=box, has_zero=has_zero, evidence=tuple(evidence))
