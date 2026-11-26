"""Formal nonlinear inner estimates (Shary §11.3).

Theorem 11.3.1 turns a proper formal solution of ``F(dual a, x) = b`` into an
inner estimate of the united solution set, and a proper formal solution of
``F(dual a, x) = dual b`` into an inner estimate of the controlled solution
set.  The condition on ``F`` is that every interval parameter occurs at most
once and only in the first power in each component expression.  Theorem 11.3.2
uses ``F(a, x) = b`` for the tolerance solution set and does not need that
single-occurrence restriction.

The module works with the expression tree from
:mod:`intvalpy.kernel.interval_expressions`; that tree is already a natural
interval extension, so the certificate only has to check the theorem's
structural condition and the formal residual.
"""

from dataclasses import dataclass
from typing import Sequence, Tuple

import numpy as np

from ..kernel.interval_expressions import (
    IntervalExpression,
    IntervalVariable,
    _BinaryExpression,
    _ConstantExpression,
    _UnaryExpression,
)
from ..kernel.preprocessing import asinterval
from ..kernel.real_intervals import ARITHMETICS, is_proper
from .solution_set_enumeration import (
    CONTROLLED_SOLUTION_SET,
    TOLERANCE_SOLUTION_SET,
    UNITED_SOLUTION_SET,
    as_interval_vector,
)


FORMAL_INNER_SOLUTION_SET_KINDS = (
    UNITED_SOLUTION_SET,
    TOLERANCE_SOLUTION_SET,
    CONTROLLED_SOLUTION_SET,
)


@dataclass(frozen=True)
class NonlinearFormalCertificate:
    """Checkable conditions of theorems 11.3.1 and 11.3.2."""

    solution_set_kind: str
    parameter_occurrences: Tuple[int, ...]
    parameters_single_first_power: bool
    has_natural_extension: bool
    formal_solution_is_proper: bool
    max_abs_residual: float
    tolerance: float
    is_formal_solution: bool
    evaluated_values: object
    is_inner_certified: bool

    def __post_init__(self):
        if self.solution_set_kind not in FORMAL_INNER_SOLUTION_SET_KINDS:
            raise ValueError(f'unknown solution set kind: {self.solution_set_kind}')
        if not np.isfinite(self.tolerance) or self.tolerance < 0.0:
            raise ValueError('tolerance must be finite and nonnegative')
        if not np.isfinite(self.max_abs_residual) or self.max_abs_residual < 0.0:
            raise ValueError('max_abs_residual must be finite and nonnegative')
        if any(count < 0 for count in self.parameter_occurrences):
            raise ValueError('parameter occurrence counts cannot be negative')


def _scalar_intervals(values: object, name: str) -> object:
    """Normalize a scalar interval or a sequence of scalar intervals."""
    intervals = as_interval_vector(values)
    if not is_proper(intervals) and name != 'right-hand side':
        raise ValueError(f'{name} must contain only proper intervals')
    endpoints_a = np.array(
        [float(value.a) for value in intervals.data.reshape(-1)], dtype=np.float64
    )
    endpoints_b = np.array(
        [float(value.b) for value in intervals.data.reshape(-1)], dtype=np.float64
    )
    if not np.isfinite(endpoints_a).all() or not np.isfinite(endpoints_b).all():
        raise ValueError(f'{name} must have finite endpoints')
    return intervals


def _constant_is_one(expression: object) -> bool:
    """Whether a constant expression is exactly the number one."""
    if not isinstance(expression, _ConstantExpression):
        return False
    value = asinterval(expression.value)
    if not is_proper(value):
        return False
    return bool(value.a == 1.0 and value.b == 1.0)


def _collect_parameter_indices(expression: IntervalExpression) -> Tuple[int, ...]:
    """Collect all parameter variable indices from an expression subtree."""
    if isinstance(expression, IntervalExpression):
        return tuple(index for index in expression.variable_indices())
    return ()


def _inspect_parameters(
    expressions: Sequence[IntervalExpression],
    parameter_count: int,
    solution_count: int,
) -> Tuple[int, ...]:
    """Count parameter occurrences and reject nonlinear parameter powers."""
    counts = [0] * parameter_count
    invalid_powers = set()
    total_variables = parameter_count + solution_count

    def visit(node: object) -> None:
        if isinstance(node, IntervalVariable):
            index = node.index
            if index < 0 or index >= total_variables:
                raise ValueError(f'variable index {index} is outside the supplied data')
            if index < parameter_count:
                counts[index] += 1
            return
        if isinstance(node, _BinaryExpression):
            if node.operation_name == 'power' and not _constant_is_one(node.right):
                invalid_powers.update(
                    index for index in _collect_parameter_indices(node.left)
                    if index < parameter_count
                )
            visit(node.left)
            visit(node.right)
            return
        if isinstance(node, _UnaryExpression):
            visit(node.operand)
            return
        if isinstance(node, _ConstantExpression):
            return
        raise TypeError(f'unsupported expression node: {type(node).__name__}')

    for expression in expressions:
        if not isinstance(expression, IntervalExpression):
            raise TypeError('each component must be an IntervalExpression')
        visit(expression)

    if invalid_powers:
        bad_parameters = ', '.join(str(index) for index in sorted(invalid_powers))
        raise ValueError(f'parameters occur with a power other than one: {bad_parameters}')
    return tuple(counts)


def _dualized_parameters(bounds: object, solution_set_kind: str) -> Tuple[object, ...]:
    """Return parameter bindings, dualized except for tolerance systems."""
    values = list(_scalar_intervals(bounds, 'parameter bounds').data.reshape(-1))
    if solution_set_kind == TOLERANCE_SOLUTION_SET:
        return tuple(values)
    return tuple(value.dual for value in values)


def _endpoint_residual(left: object, right: object) -> float:
    """Maximum endpoint difference between two scalar interval values."""
    return float(
        max(abs(float(left.a) - float(right.a)), abs(float(left.b) - float(right.b)))
    )


def formal_inner_certificate(
    expressions: object,
    parameter_bounds: object,
    solution: object,
    right_hand_side: object,
    solution_set_kind: str = UNITED_SOLUTION_SET,
    tolerance: float = 1e-12,
) -> NonlinearFormalCertificate:
    """Certify a proper formal solution of a nonlinear equation in dualizations."""
    if solution_set_kind not in FORMAL_INNER_SOLUTION_SET_KINDS:
        raise ValueError(f'unknown solution set kind: {solution_set_kind}')
    if not np.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError('tolerance must be finite and nonnegative')

    if isinstance(expressions, IntervalExpression):
        component_expressions = (expressions,)
    else:
        component_expressions = tuple(expressions)
    if not component_expressions:
        raise ValueError('at least one component expression is required')

    parameters = _scalar_intervals(parameter_bounds, 'parameter bounds')
    parameter_count = int(np.asarray(parameters.a).reshape(-1).size)
    formal_solution = _scalar_intervals(solution, 'formal solution')
    solution_count = int(np.asarray(formal_solution.a).reshape(-1).size)
    rhs = _scalar_intervals(right_hand_side, 'right-hand side')
    if int(np.asarray(rhs.a).reshape(-1).size) != len(component_expressions):
        raise ValueError('right-hand side dimension must match the expression count')

    occurrences = _inspect_parameters(
        component_expressions, parameter_count, solution_count
    )
    parameters_single_first_power = all(count <= 1 for count in occurrences)

    bindings = _dualized_parameters(parameters, solution_set_kind) + tuple(
        formal_solution.data.reshape(-1)
    )
    evaluated = []
    residuals = []
    for expression, rhs_value in zip(component_expressions, rhs.data.reshape(-1)):
        value = expression.value_at(bindings)
        if not isinstance(value, ARITHMETICS):
            value = asinterval(value)
        evaluated.append(value)
        residuals.append(_endpoint_residual(value, rhs_value))

    max_abs_residual = max(residuals)
    formal_solution_is_proper = bool(is_proper(formal_solution))
    is_formal_solution = bool(max_abs_residual <= tolerance)
    is_inner_certified = bool(
        is_formal_solution
        and formal_solution_is_proper
        and (
            solution_set_kind == TOLERANCE_SOLUTION_SET
            or parameters_single_first_power
        )
    )

    return NonlinearFormalCertificate(
        solution_set_kind=solution_set_kind,
        parameter_occurrences=occurrences,
        parameters_single_first_power=parameters_single_first_power,
        has_natural_extension=True,
        formal_solution_is_proper=formal_solution_is_proper,
        max_abs_residual=max_abs_residual,
        tolerance=tolerance,
        is_formal_solution=is_formal_solution,
        evaluated_values=asinterval(np.array(evaluated, dtype=object)),
        is_inner_certified=is_inner_certified,
    )
