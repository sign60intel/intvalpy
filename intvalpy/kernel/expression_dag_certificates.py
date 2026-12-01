"""Proof-carrying inclusion witnesses for rational expression DAGs.

The natural interval extension is inclusion isotone for a fixed expression tree.
A certificate records a serialized DAG and one pair of nested boxes; the
independent checker in :mod:`intvalpy.kernel.proof_carrying` re-evaluates the DAG
with exact rational interval arithmetic on both boxes and recomputes the
inclusion relation. Only the rational fragment is serialized: addition,
subtraction, multiplication, division, negation and constant integer powers.
Transcendental operations are rejected instead of being silently approximated.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import isfinite
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .interval_expressions import (
    IntervalExpression,
    IntervalVariable,
    _BinaryExpression,
    _ConstantExpression,
    _UnaryExpression,
)
from .preprocessing import asinterval
from .proof_carrying import CERTIFICATE_CHECKER_VERSION
from .proof_carrying import EXPRESSION_INCLUSION_CLAIM
from .proof_carrying import Certificate, CertificateCheck, canonical_digest
from .proof_carrying import check_expression_inclusion_proof
from .proof_carrying import check_certificate_by_trusted_base
from .real_intervals import INTERVAL_CLASSES, is_proper


__all__ = [
    'ExpressionInclusionCertificate',
    'serialize_expression_dag',
    'expression_inclusion_certificate',
]


_SERIALIZABLE_BINARY_OPERATIONS = frozenset(
    ('addition', 'subtraction', 'multiplication', 'division', 'power')
)
_SERIALIZABLE_UNARY_OPERATIONS = frozenset(('negation',))


def _rational_endpoint(value: Any) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, bool):
        raise ValueError('boolean endpoints are not supported')
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, float):
        if not isfinite(value):
            raise ValueError('expression constants must be finite')
        return Fraction(value)
    raise TypeError(f'unsupported constant endpoint type: {type(value).__name__}')


def _constant_endpoints(value: Any) -> Tuple[Fraction, Fraction]:
    if isinstance(value, INTERVAL_CLASSES):
        lower = _rational_endpoint(float(value.a))
        upper = _rational_endpoint(float(value.b))
        if lower > upper:
            raise ValueError('expression constants must be proper intervals')
        return lower, upper
    point = _rational_endpoint(value)
    return point, point


def serialize_expression_dag(expression: IntervalExpression) -> Dict[str, Any]:
    """Serialize an interval expression tree into a canonical rational DAG."""
    if isinstance(expression, IntervalVariable):
        return {'kind': 'variable', 'index': expression.index}
    if isinstance(expression, _ConstantExpression):
        lower, upper = _constant_endpoints(expression.value)
        return {
            'kind': 'constant',
            'endpoints': [str(lower), str(upper)],
        }
    if isinstance(expression, _BinaryExpression):
        operation = expression.operation_name
        if operation not in _SERIALIZABLE_BINARY_OPERATIONS:
            raise ValueError(
                f'operation {operation!r} has no exact rational DAG representation'
            )
        return {
            'kind': 'binary',
            'operation': operation,
            'left': serialize_expression_dag(expression.left),
            'right': serialize_expression_dag(expression.right),
        }
    if isinstance(expression, _UnaryExpression):
        operation = expression.operation_name
        if operation not in _SERIALIZABLE_UNARY_OPERATIONS:
            raise ValueError(
                f'operation {operation!r} has no exact rational DAG representation'
            )
        return {
            'kind': 'unary',
            'operation': operation,
            'operand': serialize_expression_dag(expression.operand),
        }
    raise TypeError(f'unsupported expression node: {type(expression).__name__}')


def _box_endpoints(bounds: Sequence[object]) -> List[List[str]]:
    normalized = tuple(asinterval(bound) for bound in bounds)
    if not normalized:
        raise ValueError('at least one box coordinate is required')
    endpoints = []
    for bound in normalized:
        if not is_proper(bound):
            raise ValueError('box coordinates must be proper intervals')
        lower = float(bound.a)
        upper = bound.b
        if not isfinite(lower) or not isfinite(float(upper)):
            raise ValueError('box coordinates must be finite')
        endpoints.append([str(_rational_endpoint(lower)), str(_rational_endpoint(float(upper)))])
    return endpoints


def _interval_negate(value: Tuple[Fraction, Fraction]) -> Tuple[Fraction, Fraction]:
    return -value[1], -value[0]


def _interval_mul(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    products = [
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    ]
    return min(products), max(products)


def _interval_div(
    left: Tuple[Fraction, Fraction],
    right: Tuple[Fraction, Fraction],
) -> Tuple[Fraction, Fraction]:
    if right[0] <= 0 <= right[1]:
        raise ValueError('division by an interval containing zero is not certified')
    return _interval_mul(left, (Fraction(1) / right[1], Fraction(1) / right[0]))


def _interval_power(
    base: Tuple[Fraction, Fraction],
    exponent: int,
) -> Tuple[Fraction, Fraction]:
    if exponent < 0:
        return _interval_power(_interval_div((Fraction(1), Fraction(1)), base), -exponent)
    result = (Fraction(1), Fraction(1))
    for _ in range(exponent):
        result = _interval_mul(result, base)
    return result


def _evaluate_dag(
    node: Dict[str, Any],
    box: Sequence[Tuple[Fraction, Fraction]],
) -> Tuple[Fraction, Fraction]:
    """Evaluate a serialized DAG using rational interval arithmetic."""
    kind = node['kind']
    if kind == 'variable':
        return box[node['index']]
    if kind == 'constant':
        lower, upper = node['endpoints']
        return Fraction(lower), Fraction(upper)
    if kind == 'unary':
        if node.get('operation') != 'negation':
            raise ValueError(
                f"unknown unary expression operation: {node.get('operation')!r}"
            )
        operand = _evaluate_dag(node['operand'], box)
        return _interval_negate(operand)
    left = _evaluate_dag(node['left'], box)
    right = _evaluate_dag(node['right'], box)
    operation = node['operation']
    if operation not in _SERIALIZABLE_BINARY_OPERATIONS:
        raise ValueError(
            f"unknown binary expression operation: {operation!r}"
        )
    if operation == 'addition':
        return left[0] + right[0], left[1] + right[1]
    if operation == 'subtraction':
        return left[0] - right[1], left[1] - right[0]
    if operation == 'multiplication':
        return _interval_mul(left, right)
    if operation == 'division':
        return _interval_div(left, right)
    exponent = right[0]
    if right[1] != exponent or exponent.denominator != 1:
        raise ValueError('DAG power exponents must be integers')
    return _interval_power(left, int(exponent))


@dataclass(frozen=True)
class ExpressionInclusionCertificate(Certificate):
    """A serialized expression DAG and one checked nested-box pair."""

    claim: str = EXPRESSION_INCLUSION_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    inner_value: Tuple[str, str] = ()
    outer_value: Tuple[str, str] = ()
    inclusion_preserved: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts every recomputed fact."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent expression inclusion checker."""
        return check_certificate_by_trusted_base(self)


def expression_inclusion_certificate(
    expression: IntervalExpression,
    inner_box: Sequence[object],
    outer_box: Sequence[object],
) -> ExpressionInclusionCertificate:
    """Build an inclusion witness for ``expression`` on a nested box pair."""
    dag = serialize_expression_dag(expression)
    inner_inputs = _box_endpoints(inner_box)
    outer_inputs = _box_endpoints(outer_box)
    if len(inner_inputs) != len(outer_inputs):
        raise ValueError('the boxes must have the same dimension')

    inner_rational = [
        (Fraction(lower), Fraction(upper)) for lower, upper in inner_inputs
    ]
    outer_rational = [
        (Fraction(lower), Fraction(upper)) for lower, upper in outer_inputs
    ]
    for index, (inner, outer) in enumerate(zip(inner_rational, outer_rational)):
        if not (outer[0] <= inner[0] and inner[1] <= outer[1]):
            raise ValueError(
                f'the inner box is not included in the outer box at coordinate {index}'
            )

    inner_value = _evaluate_dag(dag, inner_rational)
    outer_value = _evaluate_dag(dag, outer_rational)
    inclusion_preserved = bool(
        outer_value[0] <= inner_value[0] and inner_value[1] <= outer_value[1]
    )
    inputs = {
        'dag': dag,
        'inner_box': inner_inputs,
        'outer_box': outer_inputs,
    }
    return ExpressionInclusionCertificate(
        claim=EXPRESSION_INCLUSION_CLAIM,
        proof={'inputs': inputs},
        inputs_hash=canonical_digest(inputs),
        inner_value=(str(inner_value[0]), str(inner_value[1])),
        outer_value=(str(outer_value[0]), str(outer_value[1])),
        inclusion_preserved=inclusion_preserved,
    )
