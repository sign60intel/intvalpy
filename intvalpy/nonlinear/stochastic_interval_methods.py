"""Stochastic interval optimization methods (Shary §3.8).

Tables 3.6 and 3.7 of §3.8 are implemented by ``randomized_globopt`` and
``interval_annealing_globopt`` in :mod:`intvalpy.nonlinear.globopt`. This module
covers the two further ideas stated in the same section:

* a *continuous interval continuation* may replace a full interval extension
  when the enclosure guarantee is too expensive. It remains consistent
  (its radius tends to zero with the box), but its lower endpoint is no longer
  guaranteed to lie below the global minimum;
* an *interval genetic algorithm* evolves a covering partition of the domain
  with tournament selection, crossover and mutation, while preserving the
  rigorous lower bound of the partition and the sampled upper bound.

Both algorithms keep the partition of the original box, so the ``lower_bound``
reported by them is always rigorous. The optimistic estimate of a continuation
is reported separately and is never used as a certificate.
"""

from dataclasses import dataclass
from typing import Callable, Optional, Tuple

import numpy as np

from ..kernel.interval_expressions import IntervalExpression, centered_form
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import Interval
from .globopt import (
    as_interval_vector,
    derivative_weighted_split_coordinate,
    natural_lower_bound,
    split_interval_box,
)


@dataclass(frozen=True)
class ContinuousIntervalResult:
    """Result of minimization guided by a continuous interval continuation.

    ``estimate`` is the minimum of the continuation lower endpoints; it is
    consistent but not rigorous when ``continuation_scale`` is below one.
    ``lower_bound`` is computed from the genuine interval extension over the
    same covering partition and therefore remains a certified lower bound.
    """

    box: object
    enclosure: object
    estimate: float
    lower_bound: float
    incumbent: float
    gap: float
    trials: int
    partition_size: int
    is_certified: bool
    continuation_scale: float

    @property
    def estimate_is_rigorous(self) -> bool:
        """Whether the optimistic estimate is also a valid lower bound."""
        return self.continuation_scale >= 1.0


@dataclass(frozen=True)
class IntervalGeneticResult:
    """Result of a partition-preserving interval genetic search."""

    box: object
    enclosure: object
    lower_bound: float
    incumbent: float
    gap: float
    generations: int
    trials: int
    population_size: int
    has_certified_optimum: bool


def continuous_interval_continuation(
    extension: Callable[[object], object], scale: float = 0.5
) -> Callable[[object], object]:
    """Shrink the radius of an interval extension by ``scale``.

    With ``scale == 1`` the original enclosure is returned. For ``scale < 1``
    the result is a continuous interval continuation: it agrees with ``f`` at
    points and its width tends to zero, but it need not enclose ``f(X)``.
    """
    if not 0.0 <= scale <= 1.0:
        raise ValueError('continuation scale must lie in [0, 1]')

    def continuation(bounds):
        value = asinterval(extension(tuple(as_interval_vector(bounds))))
        return Interval(
            float(value.mid) - scale * float(value.rad),
            float(value.mid) + scale * float(value.rad),
        )

    return continuation


def _extension_from(
    func: Callable[[object], object], expression: Optional[IntervalExpression]
) -> Callable[[object], object]:
    """Build the rigorous interval extension used by the stochastic methods."""
    if expression is None:
        return lambda bounds: asinterval(func(bounds))
    return lambda bounds: centered_form(expression, tuple(bounds))


def _sample_midpoint(
    func: Callable[[object], object],
    box: object,
    incumbent: float,
    best_box: object,
) -> Tuple[float, object]:
    """Sample the box midpoint and keep a certified attainable upper bound."""
    center = as_interval_vector(box.mid)
    sample = float(asinterval(func(tuple(center))).b)
    if sample < incumbent:
        return sample, center
    return incumbent, best_box


def _softmax_index(values, rng: np.random.Generator) -> int:
    """Draw an index with probability decreasing in the stored bound."""
    array = np.asarray(values, dtype=float)
    spread = float(np.max(array) - np.min(array))
    if spread <= 0.0:
        return int(rng.integers(len(array)))
    weights = np.exp(-(array - np.min(array)) / spread)
    return int(rng.choice(len(array), p=weights / weights.sum()))


def continuous_interval_globopt(
    func: Callable[[object], object],
    x0: object,
    trials: int = 200,
    seed: Optional[int] = None,
    tol: float = 1e-12,
    expression: Optional[IntervalExpression] = None,
    continuation_scale: float = 0.5,
) -> ContinuousIntervalResult:
    """Minimize with a consistent, possibly non-enclosing interval estimator.

    The guiding lower endpoint comes from a scaled interval continuation
    (Shary §3.8). The same covering partition is also evaluated with the
    genuine extension, so ``lower_bound`` and ``incumbent`` remain rigorous
    and ``is_certified`` has the usual meaning. ``estimate`` may exceed the
    true minimum when ``continuation_scale`` is below one; it is an adaptive
    search statistic, not a certificate.
    """
    if trials < 0:
        raise ValueError('the number of trials must be non-negative')
    if tol < 0.0:
        raise ValueError('tolerance must be non-negative')
    if not 0.0 <= continuation_scale <= 1.0:
        raise ValueError('continuation scale must lie in [0, 1]')

    box = as_interval_vector(x0)
    extension = _extension_from(func, expression)
    continuation = continuous_interval_continuation(extension, continuation_scale)
    rigorous_lower = lambda bounds: float(asinterval(extension(bounds)).a)
    optimistic_lower = lambda bounds: float(asinterval(continuation(bounds)).a)

    rng = np.random.default_rng(seed)
    partition = [(optimistic_lower(box), rigorous_lower(box), box)]
    incumbent, best_box = _sample_midpoint(func, box, float('inf'), box)
    performed = 0

    if incumbent - partition[0][1] <= tol:
        return ContinuousIntervalResult(
            box=best_box,
            enclosure=asinterval(func(tuple(best_box))),
            estimate=partition[0][0],
            lower_bound=partition[0][1],
            incumbent=incumbent,
            gap=max(0.0, incumbent - partition[0][1]),
            trials=0,
            partition_size=1,
            is_certified=True,
            continuation_scale=continuation_scale,
        )

    for _ in range(trials):
        index = _softmax_index([entry[0] for entry in partition], rng)
        _, _, parent = partition.pop(index)
        if expression is not None:
            coordinate = derivative_weighted_split_coordinate(expression, parent)
        else:
            coordinate = int(np.argmax(parent.wid))
        first_child, second_child = split_interval_box(parent, coordinate)
        for child in (first_child, second_child):
            incumbent, best_box = _sample_midpoint(
                func, child, incumbent, best_box
            )
            partition.append(
                (optimistic_lower(child), rigorous_lower(child), child)
            )
        performed += 1
        if incumbent - min(entry[1] for entry in partition) <= tol:
            break

    lower_bound = min(entry[1] for entry in partition)
    estimate = min(entry[0] for entry in partition)
    gap = max(0.0, incumbent - lower_bound)
    return ContinuousIntervalResult(
        box=best_box,
        enclosure=asinterval(func(tuple(best_box))),
        estimate=estimate,
        lower_bound=lower_bound,
        incumbent=incumbent,
        gap=gap,
        trials=performed,
        partition_size=len(partition),
        is_certified=gap <= tol,
        continuation_scale=continuation_scale,
    )


def _initial_population(
    domain: object,
    size: int,
    lower_bound: Callable[[object], float],
) -> list:
    """Split the domain into ``size`` boxes that still cover it."""
    population = [(lower_bound(domain), domain)]
    while len(population) < size:
        index = max(
            range(len(population)),
            key=lambda i: float(np.max(population[i][1].wid)),
        )
        _, parent = population.pop(index)
        coordinate = int(np.argmax(parent.wid))
        first_child, second_child = split_interval_box(parent, coordinate)
        for child in (first_child, second_child):
            population.append((lower_bound(child), child))
    return population


def _tournament_entry(population: list, rng: np.random.Generator, size: int):
    """Select the fittest entry from a random tournament."""
    draws = min(max(1, size), len(population))
    indices = rng.choice(len(population), size=draws, replace=False)
    return min((population[int(index)] for index in indices), key=lambda e: e[0])


def _split_with_mutation(
    box: object,
    rng: np.random.Generator,
    mutation_rate: float,
    expression: Optional[IntervalExpression],
) -> Tuple[object, object]:
    """Bisect a box, optionally at a mutated rather than central split point."""
    if expression is not None:
        coordinate = derivative_weighted_split_coordinate(expression, box)
    else:
        coordinate = int(np.argmax(box.wid))
    left = float(box[coordinate].a)
    right = float(box[coordinate].b)
    fraction = (
        float(rng.uniform(0.1, 0.9))
        if rng.random() < mutation_rate
        else 0.5
    )
    split_point = left + fraction * (right - left)
    lower_half = box.copy()
    upper_half = box.copy()
    lower_half[coordinate] = Interval(left, split_point)
    upper_half[coordinate] = Interval(split_point, right)
    return lower_half, upper_half


def interval_genetic_globopt(
    func: Callable[[object], object],
    x0: object,
    generations: int = 30,
    initial_population: int = 4,
    seed: Optional[int] = None,
    tol: float = 1e-12,
    lower_bound: Optional[Callable[[object], float]] = None,
    expression: Optional[IntervalExpression] = None,
    crossover_rate: float = 0.8,
    mutation_rate: float = 0.2,
    tournament_size: int = 3,
) -> IntervalGeneticResult:
    """Interval genetic search over a covering partition (Shary §3.8).

    Individuals are boxes of a partition of the initial domain. Tournament
    selection favors boxes with small interval lower bounds; crossover splits
    two selected parents and mutation moves a split away from the midpoint.
    Every offspring pair replaces its parent, so the population continues to
    cover the domain and the reported lower bound stays rigorous.
    """
    if generations < 0:
        raise ValueError('the number of generations must be non-negative')
    if initial_population < 1:
        raise ValueError('the initial population must contain at least one box')
    if not 0.0 <= crossover_rate <= 1.0:
        raise ValueError('crossover rate must lie in [0, 1]')
    if not 0.0 <= mutation_rate <= 1.0:
        raise ValueError('mutation rate must lie in [0, 1]')
    if tournament_size < 1:
        raise ValueError('tournament size must be positive')
    if tol < 0.0:
        raise ValueError('tolerance must be non-negative')

    box = as_interval_vector(x0)
    lower_bound_function = lower_bound or natural_lower_bound(func)
    population = _initial_population(box, initial_population, lower_bound_function)
    rng = np.random.default_rng(seed)
    incumbent, best_box = _sample_midpoint(func, box, float('inf'), box)
    completed_generations = 0
    performed_trials = 0

    for _ in range(generations):
        if incumbent - min(entry[0] for entry in population) <= tol:
            break
        offspring_events = max(1, len(population) // 2)
        for _ in range(offspring_events):
            first_parent = _tournament_entry(population, rng, tournament_size)
            alternatives = [
                entry for entry in population if entry is not first_parent
            ]
            second_parent = (
                _tournament_entry(alternatives, rng, tournament_size)
                if alternatives
                else first_parent
            )
            parents = [first_parent]
            if crossover_rate > 0.0 and second_parent is not first_parent:
                if rng.random() < crossover_rate:
                    parents.append(second_parent)

            for parent in parents:
                population.remove(parent)
                children = _split_with_mutation(
                    parent[1], rng, mutation_rate, expression
                )
                for child in children:
                    incumbent, best_box = _sample_midpoint(
                        func, child, incumbent, best_box
                    )
                    population.append((lower_bound_function(child), child))
                performed_trials += 1
        completed_generations += 1
        if incumbent - min(entry[0] for entry in population) <= tol:
            break

    lower_bound_value = min(entry[0] for entry in population)
    gap = max(0.0, incumbent - lower_bound_value)
    return IntervalGeneticResult(
        box=best_box,
        enclosure=asinterval(func(tuple(best_box))),
        lower_bound=lower_bound_value,
        incumbent=incumbent,
        gap=gap,
        generations=completed_generations,
        trials=performed_trials,
        population_size=len(population),
        has_certified_optimum=gap <= tol,
    )
