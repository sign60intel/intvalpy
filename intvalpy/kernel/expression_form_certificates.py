"""Proof-carrying centered, slope and bicentric form evaluations.

The library evaluates the forms with floating-point interval arithmetic. A
certificate records the expression DAG, the box, the center(s) and the observed
interval result. The independent checker in
:mod:`intvalpy.kernel.proof_carrying` recomputes the same form from the DAG with
exact dyadic-rational interval arithmetic and accepts the observed result only
when it encloses the recomputed enclosure.

The centered-form mean-value identity is certified algebraically from the DAG:
exact divided differences are enclosed by the jacobian intervals, and the
identity ``f(x) - f(c) = sum_i (x_i - c_i) q_i(x, c)`` is propagated through the
DAG by the sum, product, quotient and integer-power rules. The analytic mean
value theorem is still not claimed. The faithful serialization of the supplied
expression, the bicentric mean-value identity and the optimality of the
Baumann centers remain external hypotheses declared in the certificates.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import isfinite
from typing import Any, Dict, Optional, Sequence, Tuple

from .bicentric_taylor import baumann_centers, bicentric_form
from .expression_dag_certificates import _box_endpoints, serialize_expression_dag
from .interval_expressions import IntervalExpression, centered_form, slope_form
from .proof_carrying import CERTIFICATE_CHECKER_VERSION
from .proof_carrying import EXPRESSION_BICENTRIC_FORM_CLAIM
from .proof_carrying import EXPRESSION_CENTERED_FORM_CLAIM
from .proof_carrying import EXPRESSION_SLOPE_FORM_CLAIM
from .proof_carrying import Certificate, CertificateCheck, canonical_digest
from .proof_carrying import check_expression_form_proof
from .proof_carrying import check_certificate_by_trusted_base
from .proof_carrying import expression_form_proof_facts, expression_form_spec_facts


__all__ = [
    'ExpressionFormCertificate',
    'centered_form_certificate',
    'slope_form_certificate',
    'bicentric_form_certificate',
]


def _dyadic_endpoint(value: Any) -> Fraction:
    if isinstance(value, Fraction):
        result = value
    elif isinstance(value, bool):
        raise ValueError('boolean endpoints are not supported')
    elif isinstance(value, int):
        result = Fraction(value)
    elif isinstance(value, float):
        if not isfinite(value):
            raise ValueError('expression form endpoints must be finite')
        result = Fraction(value)
    else:
        raise TypeError(f'unsupported endpoint type: {type(value).__name__}')
    if result.denominator & (result.denominator - 1):
        raise ValueError('expression form proofs require dyadic-rational endpoints')
    return result


_FORM_BINARY_OPERATIONS = frozenset(
    ('addition', 'subtraction', 'multiplication', 'division', 'power')
)
_FORM_UNARY_OPERATIONS = frozenset(('negation',))


def _validate_dyadic_dag(node: Any) -> None:
    if not isinstance(node, dict):
        raise TypeError('a serialized expression DAG node must be a dictionary')
    kind = node.get('kind')
    if kind == 'constant':
        for endpoint in node.get('endpoints', ()):
            _dyadic_endpoint(Fraction(str(endpoint)))
    elif kind == 'binary':
        if node.get('operation') not in _FORM_BINARY_OPERATIONS:
            raise ValueError(
                f"unknown binary expression operation: {node.get('operation')!r}"
            )
        _validate_dyadic_dag(node.get('left'))
        _validate_dyadic_dag(node.get('right'))
    elif kind == 'unary':
        if node.get('operation') not in _FORM_UNARY_OPERATIONS:
            raise ValueError(
                f"unknown unary expression operation: {node.get('operation')!r}"
            )
        _validate_dyadic_dag(node.get('operand'))
    elif kind != 'variable':
        raise ValueError(f'unknown serialized expression node: {kind!r}')


def _center_from_input(value: Any, box: Sequence[Tuple[Fraction, Fraction]]) -> Tuple[Fraction, ...]:
    if isinstance(value, (int, float, Fraction)) and not isinstance(value, bool):
        supplied = (value,)
    else:
        supplied = tuple(value)
    if len(supplied) != len(box):
        raise ValueError('the center must have the same dimension as the box')
    center = tuple(_dyadic_endpoint(item) for item in supplied)
    for index, (coordinate, bound) in enumerate(zip(center, box)):
        if not (bound[0] <= coordinate <= bound[1]):
            raise ValueError(f'the center is outside box coordinate {index}')
    return center


def _default_center(box: Sequence[Tuple[Fraction, Fraction]]) -> Tuple[Fraction, ...]:
    return tuple((bound[0] + bound[1]) / 2 for bound in box)


@dataclass(frozen=True)
class ExpressionFormCertificate(Certificate):
    """One form evaluation joined to its external hypotheses and checked facts."""

    claim: str = ''
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    exact_value: Tuple[str, str] = ()
    jacobian_value: Tuple[Tuple[str, str], ...] = ()
    observed_value: Tuple[float, float] = ()
    external_hypotheses: Tuple[str, ...] = ()
    checked_facts: Tuple[str, ...] = ()
    excluded_claims: Tuple[str, ...] = ()
    conclusion: str = ''

    @property
    def is_certified(self) -> bool:
        """True only when the independent form checker accepts every fact."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent expression form checker."""
        return check_certificate_by_trusted_base(self)


def _build_form_certificate(
    expression: IntervalExpression,
    box: Sequence[object],
    claim: str,
    center: Optional[object] = None,
    second_center: Optional[object] = None,
    use_slopes: bool = False,
) -> ExpressionFormCertificate:
    specification = expression_form_spec_facts(claim)
    if specification is None:
        raise ValueError(f'unknown expression form claim: {claim}')

    dag = serialize_expression_dag(expression)
    _validate_dyadic_dag(dag)
    box_inputs = _box_endpoints(box)
    for endpoints in box_inputs:
        for endpoint in endpoints:
            _dyadic_endpoint(Fraction(str(endpoint)))
    rational_box = [
        (Fraction(lower), Fraction(upper)) for lower, upper in box_inputs
    ]

    if claim == EXPRESSION_BICENTRIC_FORM_CLAIM:
        library_lower_center, library_upper_center = baumann_centers(
            expression, box, use_slopes=use_slopes
        )
        centers = (library_lower_center, library_upper_center)
    else:
        selected_center = (
            _default_center(rational_box)
            if center is None
            else _center_from_input(center, rational_box)
        )
        centers = (selected_center,)

    proof_centers = tuple(
        tuple(_dyadic_endpoint(coordinate) for coordinate in point)
        for point in centers
    )
    inputs: Dict[str, Any] = {
        'form': specification['form'],
        'dag': dag,
        'box': box_inputs,
        'center': [str(coordinate) for coordinate in proof_centers[0]],
    }
    if claim == EXPRESSION_BICENTRIC_FORM_CLAIM:
        inputs['second_center'] = [str(coordinate) for coordinate in proof_centers[1]]
        inputs['use_slopes'] = bool(use_slopes)

    if claim == EXPRESSION_CENTERED_FORM_CLAIM:
        observed = centered_form(expression, box, center=centers[0])
    elif claim == EXPRESSION_SLOPE_FORM_CLAIM:
        observed = slope_form(expression, box, center=centers[0])
    else:
        observed = bicentric_form(expression, box, use_slopes=use_slopes)
    observed_endpoints = (float(observed.a), float(observed.b))
    inputs['observed_value'] = list(observed_endpoints)

    facts = expression_form_proof_facts(inputs, claim)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    exact = facts['exact']
    inputs['jacobian'] = [
        [str(lower), str(upper)] for lower, upper in facts['jacobian']
    ]
    inputs['exact_value'] = [str(exact[0]), str(exact[1])]
    facts = expression_form_proof_facts(inputs, claim)
    if not facts['conforms']:
        raise ValueError('the library form value does not enclose the exact recomputation')

    return ExpressionFormCertificate(
        claim=claim,
        proof={'inputs': inputs},
        inputs_hash=canonical_digest(inputs),
        exact_value=(str(exact[0]), str(exact[1])),
        jacobian_value=tuple(
            (str(lower), str(upper)) for lower, upper in facts['jacobian']
        ),
        observed_value=observed_endpoints,
        external_hypotheses=tuple(specification['external_hypotheses']),
        checked_facts=tuple(specification['checked_facts']),
        excluded_claims=tuple(specification['excluded_claims']),
        conclusion=specification['conclusion'],
    )


def centered_form_certificate(
    expression: IntervalExpression,
    box: Sequence[object],
    center: Optional[object] = None,
) -> ExpressionFormCertificate:
    """Build a proof-carrying centered form evaluation on one box."""
    return _build_form_certificate(
        expression, box, EXPRESSION_CENTERED_FORM_CLAIM, center=center
    )


def slope_form_certificate(
    expression: IntervalExpression,
    box: Sequence[object],
    center: Optional[object] = None,
) -> ExpressionFormCertificate:
    """Build a proof-carrying slope form evaluation on one box."""
    return _build_form_certificate(
        expression, box, EXPRESSION_SLOPE_FORM_CLAIM, center=center
    )


def bicentric_form_certificate(
    expression: IntervalExpression,
    box: Sequence[object],
    use_slopes: bool = False,
) -> ExpressionFormCertificate:
    """Build a proof-carrying bicentric form evaluation on one box."""
    return _build_form_certificate(
        expression,
        box,
        EXPRESSION_BICENTRIC_FORM_CLAIM,
        use_slopes=use_slopes,
    )
