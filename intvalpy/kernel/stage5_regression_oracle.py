"""Regression oracle comparing Stage 5 rational endpoints with Cython arithmetic.

This module observes the *real* compiled kernel through one narrow operation:
the point division of two exactly representable integer operands. It compares
the observed outward endpoints with the Stage 5 exact rational reference. It is
a regression detector only: a passing report is not evidence of binary64
conformance, Cython conformance, or a machine-checked compiled kernel.

Scope of every case:
  * numerator, denominator and their quotient must be exactly representable as
    Python floats;
  * the quotient must lie inside the finite reference format;
  * only point division under ``ClassicalArithmetic`` is observed; no Cython
    source or arithmetic behavior is changed by this module.
"""

from dataclasses import dataclass
from fractions import Fraction
import math
from typing import Iterable, Tuple, Type

from .interval_arithmetics import ClassicalArithmetic
from .stage5_reference import ReferenceFormat, reference_rounding


__all__ = [
    'ORACLE_NON_CLAIMS',
    'Stage5RegressionCase',
    'Stage5RegressionReport',
    'compare_cython_point_endpoints',
    'observe_point_division',
    'run_stage5_regression_cases',
]


ORACLE_NON_CLAIMS = (
    'cython_conformance',
    'compiled_binary64_conformance',
    'verified_kernel_implementation',
    'full_binary64_coverage',
    'out_of_range_enclosure',
)


@dataclass(frozen=True)
class Stage5RegressionCase:
    """One exactly representable rational case inside a finite reference format."""

    reference_format: ReferenceFormat
    numerator: int
    denominator: int

    @property
    def exact_value(self) -> Fraction:
        """The exact rational value observed by the oracle."""
        return Fraction(self.numerator, self.denominator)

    @property
    def represented_operands(self) -> Tuple[float, float]:
        """The binary64 operands used to call the Cython kernel."""
        return float(self.numerator), float(self.denominator)


@dataclass(frozen=True)
class Stage5RegressionReport:
    """Result of one oracle comparison, with structured discrepancy reasons."""

    case: Stage5RegressionCase
    reference_down: Fraction
    reference_up: Fraction
    kernel_down: float
    kernel_up: float
    is_enclosed: bool
    is_on_quantum_grid: bool
    matches: bool
    discrepancies: Tuple[str, ...]


def _validated_value(case: Stage5RegressionCase) -> Fraction:
    """Reject cases outside the oracle's explicit finite rational scope."""
    reference_format = case.reference_format
    if not isinstance(reference_format, ReferenceFormat):
        raise TypeError('reference_format must be a ReferenceFormat')
    for name, value in (
        ('numerator', case.numerator), ('denominator', case.denominator)
    ):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(name + ' must be an integer')
    if case.denominator <= 0:
        raise ValueError('denominator must be positive')
    try:
        numerator_float, denominator_float = case.represented_operands
    except OverflowError:
        raise ValueError('operands are not exactly representable as floats') from None
    if (
        not math.isfinite(numerator_float)
        or not math.isfinite(denominator_float)
        or Fraction(numerator_float) != case.numerator
        or Fraction(denominator_float) != case.denominator
    ):
        raise ValueError('operands are not exactly representable as floats')
    value = case.exact_value
    quotient = numerator_float / denominator_float
    if not math.isfinite(quotient) or Fraction(quotient) != value:
        raise ValueError('quotient is not exactly representable as a float')
    if not reference_format.contains(value):
        raise ValueError('value is outside the finite reference range')
    return value


def observe_point_division(
    case: Stage5RegressionCase,
    arithmetic_class: Type = ClassicalArithmetic,
) -> Tuple[float, float]:
    """Observe outward endpoints of one point division in the real kernel.

    ``arithmetic_class`` exists solely so tests can inject a deliberately wrong
    observer and confirm that the oracle detects it. Production callers should
    keep the default ``ClassicalArithmetic``.
    """
    numerator_float, denominator_float = case.represented_operands
    numerator_interval = arithmetic_class(numerator_float, numerator_float)
    denominator_interval = arithmetic_class(denominator_float, denominator_float)
    result = numerator_interval / denominator_interval
    return float(result.a), float(result.b)


def compare_cython_point_endpoints(
    case: Stage5RegressionCase,
    arithmetic_class: Type = ClassicalArithmetic,
) -> Stage5RegressionReport:
    """Compare one Cython point-division result with the rational reference."""
    value = _validated_value(case)
    reference_format = case.reference_format
    down_scaled, up_scaled = reference_rounding(
        reference_format, case.numerator, case.denominator
    )
    reference_down = Fraction(down_scaled, reference_format.unit_den)
    reference_up = Fraction(up_scaled, reference_format.unit_den)
    kernel_down, kernel_up = observe_point_division(case, arithmetic_class)

    discrepancies = []
    if not (math.isfinite(kernel_down) and math.isfinite(kernel_up)):
        discrepancies.append('kernel endpoints are not finite')
    if kernel_down > kernel_up:
        discrepancies.append('kernel endpoints are not ordered')
    is_enclosed = (
        not discrepancies
        and reference_down <= Fraction(kernel_down)
        and Fraction(kernel_up) <= reference_up
    )
    if not is_enclosed and 'kernel endpoints are not finite' not in discrepancies:
        discrepancies.append('kernel endpoints leave the rational reference enclosure')

    is_on_quantum_grid = (value / reference_format.unit).denominator == 1
    observations_are_finite = (
        math.isfinite(kernel_down) and math.isfinite(kernel_up)
    )
    if is_on_quantum_grid and observations_are_finite:
        if Fraction(kernel_down) != reference_down:
            discrepancies.append('aligned downward endpoint differs from the quantum grid')
        if Fraction(kernel_up) != reference_up:
            discrepancies.append('aligned upward endpoint differs from the quantum grid')

    return Stage5RegressionReport(
        case=case,
        reference_down=reference_down,
        reference_up=reference_up,
        kernel_down=kernel_down,
        kernel_up=kernel_up,
        is_enclosed=is_enclosed,
        is_on_quantum_grid=is_on_quantum_grid,
        matches=not discrepancies,
        discrepancies=tuple(discrepancies),
    )


def run_stage5_regression_cases(
    cases: Iterable[Stage5RegressionCase],
) -> Tuple[Stage5RegressionReport, ...]:
    """Run a batch of oracle cases and return one report per case."""
    return tuple(compare_cython_point_endpoints(case) for case in cases)
