"""Certified interval branch-and-bound minimization."""

from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from typing import Callable, Optional, Tuple

import numpy as np

from ..kernel.interval_expressions import centered_form
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS, Interval


@dataclass(frozen=True)
class WorkingBox:
    """A box in the branch-and-bound queue with its lower bound."""

    box: object
    lower_bound: float
    width: float


@dataclass(frozen=True)
class OptimizationResult:
    """Certified or truncated result of interval global optimization."""

    box: object
    enclosure: object
    incumbent: float
    has_certified_optimum: bool
    iterations: int


def as_interval_vector(values: object) -> object:
    """Normalize a scalar interval or an interval array to a vector."""
    interval_values = asinterval(values)
    if isinstance(interval_values, ARITHMETICS):
        return asinterval([interval_values])
    return interval_values


def natural_lower_bound(func: Callable[[object], object]) -> Callable[[object], float]:
    """Build a lower-bound callable from a user objective function."""
    def lower_bound(bounds):
        return float(asinterval(func(bounds)).a)

    return lower_bound


def centered_lower_bound(expression: object) -> Callable[[object], float]:
    """Build a tighter lower-bound callable from an interval expression."""
    def lower_bound(bounds):
        return float(centered_form(expression, tuple(bounds)).a)

    return lower_bound


def split_interval_box(box: object, coordinate: int) -> Tuple[object, object]:
    """Split a box at the midpoint of one coordinate."""
    lower_half = box.copy()
    upper_half = box.copy()
    split_bound = box[coordinate]
    lower_half[coordinate] = Interval(split_bound.a, split_bound.mid, sortQ=False)
    upper_half[coordinate] = Interval(split_bound.mid, split_bound.b, sortQ=False)
    return lower_half, upper_half


def globopt(
    func: Callable[[object], object],
    x0: object,
    tol: float = 1e-12,
    maxiter: int = 2000,
    lower_bound: Optional[Callable[[object], float]] = None,
) -> OptimizationResult:
    """Minimize ``func`` over ``x0`` with pruning and certified stopping.

    The lower bound defaults to the natural interval extension. Passing
    ``centered_lower_bound(expression)`` usually prunes more boxes.
    """
    box = as_interval_vector(x0)
    lower_bound_function = lower_bound or natural_lower_bound(func)
    serial_numbers = count()

    def make_working_box(candidate):
        return WorkingBox(
            candidate,
            lower_bound_function(candidate),
            float(np.max(candidate.wid)),
        )

    initial_box = make_working_box(box)
    working_queue = [(initial_box.lower_bound, next(serial_numbers), initial_box)]
    incumbent = float('inf')
    best_box = box
    iterations = 0
    certified = False

    while working_queue and iterations < maxiter:
        smallest_lower_bound, _, current_box = heappop(working_queue)
        iterations += 1

        if smallest_lower_bound > incumbent + tol:
            continue

        center = as_interval_vector(current_box.box.mid)
        center_upper_bound = float(asinterval(func(tuple(center))).b)
        if center_upper_bound < incumbent:
            incumbent = center_upper_bound
            best_box = center

        if smallest_lower_bound >= incumbent - tol:
            certified = True
            break

        if current_box.width <= tol:
            continue

        coordinate = int(np.argmax(current_box.box.wid))
        lower_half, upper_half = split_interval_box(current_box.box, coordinate)
        for child_box in (lower_half, upper_half):
            working_child = make_working_box(child_box)
            if working_child.lower_bound <= incumbent + tol:
                heappush(
                    working_queue,
                    (working_child.lower_bound, next(serial_numbers), working_child),
                )

    if not working_queue:
        certified = True

    return OptimizationResult(
        box=best_box,
        enclosure=asinterval(func(tuple(best_box))),
        incumbent=incumbent,
        has_certified_optimum=certified,
        iterations=iterations,
    )


# def outliers(func, a, b, grad, functional='tol', weight=None, x0=None, tol=1e-12, maxiter=2000, method='standard deviations'):
#
#     def interquartile(data):
#         q25, q75 = np.percentile(data, 25), np.percentile(data, 75)
#         iqr = q75 - q25
#         cut_off = iqr * 1.5
#
#         lower, upper = q25 - cut_off, q75 + cut_off
#         return np.argwhere((data < lower) | (data > upper)).flatten()
#
#     def standard_deviations(data):
#         # Set upper and lower limit to 3 standard deviation
#         std, mean = np.std(data), np.mean(data)
#         cut_off = std * 3
#
#         lower, upper = mean - cut_off, mean + cut_off
#         return np.argwhere((data < lower) | (data > upper)).flatten()
#
#     WorkLista = asinterval(a).copy()
#     WorkListb = asinterval(b).copy()
#
#     if functional == 'tol':
#         _, _, _, tt = __tolsolvty(func, grad, a, b, weight=weight, x0=x0, maxiter=maxiter,
#                                   tol_f=tol, tol_x=tol, tol_g=tol)
#     else:
#         Exception('Данный функционал не предусмотрен.')
#
#     if method == 'standard deviations':
#         outliers_index = standard_deviations(tt)
#     elif method == 'interquartile':
#         outliers_index = interquartile(tt)
#     else:
#         Exception('Данный метод не предусмотрен.')
#
#     index = np.delete(np.arange(WorkLista.shape[0]), outliers_index)
#     WorkLista = WorkLista[index]
#     WorkListb = WorkListb[index]
#
#     return WorkLista, WorkListb, outliers_index, tt
