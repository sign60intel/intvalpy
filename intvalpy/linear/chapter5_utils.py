"""Shared numeric helpers for the chapter-5 solution-set certificates."""

from typing import Tuple

import numpy as np

from .regularity import as_interval_matrix
from .solution_set_enumeration import as_interval_vector


def interval_endpoints(interval_value: object) -> Tuple[np.ndarray, np.ndarray]:
    """Return float lower and upper endpoint arrays of an interval array."""
    entries = np.asarray(
        getattr(interval_value, 'data', interval_value), dtype=object
    )
    lower = np.empty(entries.shape, dtype=np.float64)
    upper = np.empty(entries.shape, dtype=np.float64)
    for index, entry in np.ndenumerate(entries):
        lower[index] = float(np.ravel(entry.a)[0])
        upper[index] = float(np.ravel(entry.b)[0])
    return lower, upper


def system_endpoints(
    matrix: object, right_hand_side: object
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return endpoints of a normalized interval linear system."""
    interval_matrix = as_interval_matrix(matrix)
    interval_rhs = as_interval_vector(right_hand_side)
    lower_a, upper_a = interval_endpoints(interval_matrix)
    lower_b, upper_b = interval_endpoints(interval_rhs)
    if lower_a.ndim != 2 or lower_a.shape[0] != lower_a.shape[1]:
        raise ValueError('chapter-5 certificates require square interval matrices')
    lower_b = lower_b.reshape(-1)
    upper_b = upper_b.reshape(-1)
    if lower_b.shape[0] != lower_a.shape[0]:
        raise ValueError('right-hand side dimension must match the matrix order')
    return lower_a, upper_a, lower_b, upper_b


def center_radius_system(
    matrix: object, right_hand_side: object
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return midpoint and radius arrays of a normalized interval system."""
    lower_a, upper_a, lower_b, upper_b = system_endpoints(matrix, right_hand_side)
    return (
        (lower_a + upper_a) / 2.0,
        (upper_a - lower_a) / 2.0,
        (lower_b + upper_b) / 2.0,
        (upper_b - lower_b) / 2.0,
    )


def rachek_chi(lower: float, upper: float, tolerance: float = 1e-15) -> float:
    """Rachek's relative narrowness (1.38): ``chi = (|mid| - rad)/(|mid| + rad)``.

    The value lies in ``[-1, 1]``: it equals 1 for nonzero points and -1 for
    intervals balanced about zero.  It is undefined for the zero interval; the
    sentinel ``-inf`` is returned so that the strict theorem conditions fail.
    """
    lower_value = float(lower)
    upper_value = float(upper)
    if lower_value > upper_value + tolerance:
        raise ValueError('interval endpoints are ordered incorrectly')
    midpoint = (lower_value + upper_value) / 2.0
    radius = (upper_value - lower_value) / 2.0
    magnitude = abs(midpoint) + radius
    if magnitude <= tolerance:
        return -np.inf
    return (abs(midpoint) - radius) / magnitude


def point_array(point: object, dimension: int, name: str = 'point') -> np.ndarray:
    """Normalize a point to a one-dimensional float array."""
    values = np.asarray(point, dtype=np.float64).reshape(-1)
    if values.shape[0] != dimension:
        raise ValueError(f'{name} dimension must match the system order')
    if not np.isfinite(values).all():
        raise ValueError(f'{name} must contain only finite values')
    return values


def sample_uniform_matrix(
    lower: np.ndarray, upper: np.ndarray, generator: np.random.Generator
) -> np.ndarray:
    """Sample one point matrix uniformly from an interval matrix."""
    return generator.uniform(lower, upper)


def sample_uniform_vector(
    lower: np.ndarray, upper: np.ndarray, generator: np.random.Generator
) -> np.ndarray:
    """Sample one point vector uniformly from an interval vector."""
    return generator.uniform(lower, upper).reshape(-1)
