"""Certified interval branch-and-bound minimization."""

import math
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from typing import Callable, Optional, Tuple

import numpy as np

from ..kernel.interval_expressions import (
    IntervalExpression,
    centered_form,
    jacobian_enclosure,
)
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
    lower_bound: float = float('inf')
    pruned_boxes: int = 0
    monotone_reductions: int = 0


@dataclass(frozen=True)
class MonotonicityCertificate:
    """Certificate that a coordinate derivative excludes zero on a box.

    ``direction`` is ``'increasing'``, ``'decreasing'`` or ``'unknown'``. A
    non-zero derivative enclosure rules out an interior stationary point; for
    a box strictly inside the domain this permits pruning, and otherwise the
    coordinate may be fixed at the minimizing endpoint without losing the
    global minimum (Shary §3.6г, §3.7в).
    """

    coordinate: int
    derivative: object
    direction: str
    minimizing_endpoint: Optional[str]
    interior_to_domain: bool

    @property
    def excludes_interior_extremum(self) -> bool:
        return self.direction in ('increasing', 'decreasing')

    @property
    def permits_pruning(self) -> bool:
        return self.excludes_interior_extremum and self.interior_to_domain


@dataclass(frozen=True)
class MonotonicityReduction:
    """Result of dimension reduction by the monotonicity test.

    ``box`` is ``None`` when the whole box may be discarded.
    """

    box: Optional[object]
    certificates: Tuple[MonotonicityCertificate, ...]
    pruned: bool


@dataclass(frozen=True)
class RandomizedOptimizationResult:
    """Two-sided bounds produced by a randomized interval partition.

    The partition always covers the initial box, so ``lower_bound`` is a
    rigorous lower bound on the global minimum while ``incumbent`` is a
    sampled upper bound. ``has_certified_optimum`` records whether their gap
    was driven below the requested tolerance.
    """

    box: object
    enclosure: object
    incumbent: float
    lower_bound: float
    gap: float
    trials: int
    partition_size: int
    has_certified_optimum: bool
    temperature_steps: int = 0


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


def monotonicity_test(
    expression: IntervalExpression,
    box: object,
    coordinate: int,
    domain: Optional[object] = None,
) -> MonotonicityCertificate:
    """Enclose one partial derivative and classify monotonicity.

    When ``domain`` is supplied, ``interior_to_domain`` records whether both
    faces of the coordinate lie strictly inside the original domain, which is
    the condition for discarding a monotone box (Shary §3.7в).
    """
    candidate = as_interval_vector(box)
    if coordinate < 0 or coordinate >= len(candidate):
        raise ValueError('monotonicity coordinate is outside the box')
    derivative = jacobian_enclosure(expression, tuple(candidate))[coordinate]
    lower, upper = float(derivative.a), float(derivative.b)
    if lower > 0.0:
        direction, endpoint = 'increasing', 'a'
    elif upper < 0.0:
        direction, endpoint = 'decreasing', 'b'
    else:
        direction, endpoint = 'unknown', None

    interior = False
    if domain is not None:
        original = as_interval_vector(domain)
        if len(original) != len(candidate):
            raise ValueError('domain must have the same dimension as the box')
        interior = (
            candidate[coordinate].a > original[coordinate].a
            and candidate[coordinate].b < original[coordinate].b
        )

    return MonotonicityCertificate(
        coordinate=coordinate,
        derivative=derivative,
        direction=direction,
        minimizing_endpoint=endpoint,
        interior_to_domain=interior,
    )


def reduce_monotone_box(
    expression: IntervalExpression,
    box: object,
    domain: Optional[object] = None,
) -> MonotonicityReduction:
    """Apply the monotonicity test along every coordinate of a box.

    An interior monotone box is discarded entirely. Otherwise each monotone
    coordinate is replaced by its minimizing endpoint, which reduces the
    dimension of the box without losing the global minimum.
    """
    candidate = as_interval_vector(box)
    reduced = candidate.copy()
    certificates = []
    for coordinate in range(len(candidate)):
        certificate = monotonicity_test(expression, candidate, coordinate, domain)
        certificates.append(certificate)
        if certificate.permits_pruning:
            return MonotonicityReduction(None, tuple(certificates), True)
        if certificate.minimizing_endpoint == 'a':
            endpoint = candidate[coordinate].a
            reduced[coordinate] = Interval(endpoint, endpoint)
        elif certificate.minimizing_endpoint == 'b':
            endpoint = candidate[coordinate].b
            reduced[coordinate] = Interval(endpoint, endpoint)
    return MonotonicityReduction(reduced, tuple(certificates), False)


def derivative_weighted_split_coordinate(
    expression: IntervalExpression,
    box: object,
) -> int:
    """Choose the splitting coordinate maximizing ``|f'_i(X)| · wid X_i``.

    This is Shary's mnemonic rule (3.43): it spends a bisection where the
    interval estimate of the function can improve the most. When every
    sensitivity is zero (a constant expression) the widest coordinate is used.
    """
    candidate = as_interval_vector(box)
    widths = np.asarray(candidate.wid, dtype=float)
    derivatives = jacobian_enclosure(expression, tuple(candidate))
    sensitivities = np.array(
        [max(abs(float(part.a)), abs(float(part.b))) for part in derivatives],
        dtype=float,
    )
    scores = widths * sensitivities
    if not np.any(scores > 0.0):
        return int(np.argmax(widths))
    return int(np.argmax(scores))


def globopt(
    func: Callable[[object], object],
    x0: object,
    tol: float = 1e-12,
    maxiter: int = 2000,
    lower_bound: Optional[Callable[[object], float]] = None,
    *,
    expression: Optional[IntervalExpression] = None,
    use_monotonicity: bool = True,
    use_derivative_splitting: bool = True,
    use_value_pruning: bool = True,
) -> OptimizationResult:
    """Minimize ``func`` over ``x0`` with pruning and certified stopping.

    The lower bound defaults to the natural interval extension. Passing
    ``centered_lower_bound(expression)`` usually prunes more boxes. When an
    ``expression`` is supplied the monotonicity test and the derivative
    weighted splitting rule from Shary §3.6 are applied as well; both can be
    disabled with keyword switches.
    """
    box = as_interval_vector(x0)
    if lower_bound is None and expression is not None:
        lower_bound = centered_lower_bound(expression)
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
    observed_lower_bound = initial_box.lower_bound
    best_box = box
    iterations = 0
    certified = False
    pruned_boxes = 0
    monotone_reductions = 0

    while working_queue and iterations < maxiter:
        smallest_lower_bound, _, current_box = heappop(working_queue)
        iterations += 1

        candidate_box = current_box.box
        if expression is not None and use_monotonicity:
            reduction = reduce_monotone_box(expression, candidate_box, domain=box)
            if reduction.pruned:
                pruned_boxes += 1
                continue
            if not np.array_equal(reduction.box.wid, candidate_box.wid):
                monotone_reductions += 1
                candidate_box = reduction.box
                current_box = make_working_box(candidate_box)
                smallest_lower_bound = current_box.lower_bound

        observed_lower_bound = min(observed_lower_bound, smallest_lower_bound)

        if use_value_pruning and smallest_lower_bound > incumbent + tol:
            continue

        center = as_interval_vector(candidate_box.mid)
        center_upper_bound = float(asinterval(func(tuple(center))).b)
        if center_upper_bound < incumbent:
            incumbent = center_upper_bound
            best_box = center

        if smallest_lower_bound >= incumbent - tol:
            certified = True
            break

        if current_box.width <= tol:
            continue

        if expression is not None and use_derivative_splitting:
            coordinate = derivative_weighted_split_coordinate(expression, candidate_box)
        else:
            coordinate = int(np.argmax(candidate_box.wid))
        lower_half, upper_half = split_interval_box(candidate_box, coordinate)
        for child_box in (lower_half, upper_half):
            working_child = make_working_box(child_box)
            if not use_value_pruning or working_child.lower_bound <= incumbent + tol:
                heappush(
                    working_queue,
                    (working_child.lower_bound, next(serial_numbers), working_child),
                )

    if not working_queue:
        certified = True

    # The incumbent is a rigorous *upper* bound. Lower bounds come from the
    # boxes that were processed or are still queued; the processed ones must be
    # kept because a certified stop removes the leading box from the queue.
    final_lower_bound = min(
        [observed_lower_bound] + [entry[0] for entry in working_queue]
    )
    return OptimizationResult(
        box=best_box,
        enclosure=asinterval(func(tuple(best_box))),
        incumbent=incumbent,
        has_certified_optimum=certified,
        iterations=iterations,
        lower_bound=final_lower_bound,
        pruned_boxes=pruned_boxes,
        monotone_reductions=monotone_reductions,
    )


def _sample_upper_bound(
    func: Callable[[object], object],
    candidate: object,
    incumbent: float,
    best_box: object,
) -> Tuple[float, object]:
    """Evaluate ``func`` at the box midpoint and keep the best sampled value."""
    center = as_interval_vector(candidate.mid)
    sample = float(asinterval(func(tuple(center))).b)
    if sample < incumbent:
        return sample, center
    return incumbent, best_box


def _randomized_result(
    func: Callable[[object], object],
    partition,
    incumbent: float,
    best_box: object,
    trials: int,
    tol: float,
    temperature_steps: int = 0,
) -> RandomizedOptimizationResult:
    """Package a partition into provable two-sided optimization bounds."""
    lower_bound = min(entry[0] for entry in partition)
    gap = max(0.0, incumbent - lower_bound)
    return RandomizedOptimizationResult(
        box=best_box,
        enclosure=asinterval(func(tuple(best_box))),
        incumbent=incumbent,
        lower_bound=lower_bound,
        gap=gap,
        trials=trials,
        partition_size=len(partition),
        has_certified_optimum=gap <= tol,
        temperature_steps=temperature_steps,
    )


def randomized_globopt(
    func: Callable[[object], object],
    x0: object,
    trials: int = 200,
    seed: Optional[int] = None,
    tol: float = 1e-12,
    lower_bound: Optional[Callable[[object], float]] = None,
    expression: Optional[IntervalExpression] = None,
    selection: str = 'lower_bound',
) -> RandomizedOptimizationResult:
    """Shary's random interval bisection (§3.8б, table 3.6).

    A box is chosen uniformly or with a probability biased towards smaller
    lower bounds, then bisected along the widest (or derivative weighted)
    coordinate. The maintained boxes always cover the initial box, hence the
    minimum of their lower bounds is a rigorous lower bound on the global
    minimum, while the sampled midpoint values give a rigorous upper bound.
    """
    if selection not in ('uniform', 'lower_bound'):
        raise ValueError("selection must be 'uniform' or 'lower_bound'")
    if trials < 0:
        raise ValueError('the number of trials must be non-negative')

    box = as_interval_vector(x0)
    lower_bound_function = lower_bound or natural_lower_bound(func)
    rng = np.random.default_rng(seed)
    partition = [(lower_bound_function(box), box)]
    incumbent, best_box = _sample_upper_bound(func, box, float('inf'), box)
    performed = 0

    if incumbent - lower_bound_function(box) <= tol:
        return _randomized_result(func, partition, incumbent, best_box, 0, tol)

    for _ in range(trials):
        bounds = np.array([entry[0] for entry in partition], dtype=float)
        if selection == 'uniform' or len(partition) == 1:
            index = int(rng.integers(len(partition)))
        else:
            spread = float(np.max(bounds) - np.min(bounds))
            if spread <= 0.0:
                index = int(rng.integers(len(partition)))
            else:
                weights = np.exp(-(bounds - np.min(bounds)) / spread)
                index = int(rng.choice(len(partition), p=weights / weights.sum()))

        _, parent = partition.pop(index)
        if expression is not None:
            coordinate = derivative_weighted_split_coordinate(expression, parent)
        else:
            coordinate = int(np.argmax(parent.wid))
        first_child, second_child = split_interval_box(parent, coordinate)
        for child in (first_child, second_child):
            child_lower_bound = lower_bound_function(child)
            incumbent, best_box = _sample_upper_bound(
                func, child, incumbent, best_box
            )
            partition.append((child_lower_bound, child))
        performed += 1

        if incumbent - min(entry[0] for entry in partition) <= tol:
            break

    return _randomized_result(
        func, partition, incumbent, best_box, performed, tol
    )


def interval_annealing_globopt(
    func: Callable[[object], object],
    x0: object,
    trials_per_temperature: int = 20,
    initial_temperature: float = 1.0,
    final_temperature: float = 1e-6,
    cooling: float = 0.9,
    boltzmann: float = 1.0,
    seed: Optional[int] = None,
    tol: float = 1e-12,
    lower_bound: Optional[Callable[[object], float]] = None,
) -> RandomizedOptimizationResult:
    """Interval simulated annealing (Shary §3.8б, table 3.7).

    A randomly chosen box is bisected with probability
    ``exp(-(f(Z).a - f(Y).a) / (kT))`` when its lower bound is worse than the
    current one. As the temperature falls the process turns into local search.
    The partition still covers the whole domain, so both reported bounds stay
    rigorous regardless of the random choices.
    """
    if trials_per_temperature < 1:
        raise ValueError('at least one trial per temperature is required')
    if not 0.0 < cooling < 1.0:
        raise ValueError('cooling must be strictly between zero and one')
    if initial_temperature <= 0.0 or final_temperature <= 0.0:
        raise ValueError('temperatures must be positive')
    if boltzmann <= 0.0:
        raise ValueError('the Boltzmann constant must be positive')

    box = as_interval_vector(x0)
    lower_bound_function = lower_bound or natural_lower_bound(func)
    rng = np.random.default_rng(seed)
    partition = [(lower_bound_function(box), box)]
    incumbent, best_box = _sample_upper_bound(func, box, float('inf'), box)
    current_index = 0
    accepted = 0
    temperature_steps = 0
    temperature = initial_temperature

    while temperature > final_temperature:
        temperature_steps += 1
        for _ in range(trials_per_temperature):
            index = int(rng.integers(len(partition)))
            candidate_lower_bound, candidate = partition[index]
            current_lower_bound, _ = partition[current_index]
            delta = candidate_lower_bound - current_lower_bound
            if delta > 0.0:
                probability = math.exp(-delta / (boltzmann * temperature))
                if rng.random() >= probability:
                    continue

            first_child, second_child = split_interval_box(
                candidate, int(np.argmax(candidate.wid))
            )
            del partition[index]
            if current_index > index:
                current_index -= 1
            first_pair = (lower_bound_function(first_child), first_child)
            second_pair = (lower_bound_function(second_child), second_child)
            for child in (first_child, second_child):
                incumbent, best_box = _sample_upper_bound(
                    func, child, incumbent, best_box
                )
            partition.extend((first_pair, second_pair))
            current_index = (
                len(partition) - 1
                if second_pair[0] <= first_pair[0]
                else len(partition) - 2
            )
            accepted += 1
        temperature *= cooling

    return _randomized_result(
        func,
        partition,
        incumbent,
        best_box,
        accepted,
        tol,
        temperature_steps,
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
