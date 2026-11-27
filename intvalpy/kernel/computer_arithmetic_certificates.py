"""Certificates for computer implementations of interval arithmetic (§1.13).

A machine interval operation is sound only when the exact real result lies
inside the returned interval.  The certificates below check that property for
rational inputs with exact ``Fraction`` arithmetic, verify decoration min-rule
propagation, distinguish the empty interval from NaI, and check that rounding
contexts restore the caller's mode.
"""

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import operator
import platform
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import numpy as np

from .._version import __version__ as PACKAGE_VERSION
from .decorations import DecoratedInterval, decorate
from . import interval_arithmetics as interval_arithmetics_module
from .interval_arithmetics import (
    ROUND_DOWNWARD,
    ROUND_UPWARD,
    ClassicalArithmetic,
    Decoration,
    KaucherArithmetic,
    RoundingContext,
    current_rounding_mode,
)
from .real_intervals import Interval, is_empty, is_nai
from .utils import dist
from .proof_carrying import CERTIFICATE_CHECKER_VERSION
from .proof_carrying import Certificate, CertificateCheck
from .proof_carrying import KERNEL_ARITHMETIC_CLAIMS, KERNEL_ARITHMETIC_CLAIM
from .proof_carrying import KERNEL_INCLUSION_CLAIM, canonical_digest
from .proof_carrying import KERNEL_KAUCHER_LAW_CLAIM, KERNEL_ZERO_DIVISOR_CLAIM
from .proof_carrying import KERNEL_LATTICE_LAW_CLAIM
from .proof_carrying import check_kernel_arithmetic_proof
from .proof_carrying import check_kernel_kaucher_algebra_proof
from .proof_carrying import kaucher_identity_proof_facts
from .proof_carrying import kaucher_lattice_proof_facts
from .proof_carrying import kaucher_zero_divisor_proof_facts
from .proof_carrying import KERNEL_OUTWARD_FUNCTION_CLAIM
from .proof_carrying import outward_function_bounds, outward_function_proof_facts
from .proof_carrying import check_outward_function_proof
from .proof_carrying import KERNEL_OUTWARD_ARITHMETIC_CLAIM
from .proof_carrying import KERNEL_ROUNDING_CONTEXT_CLAIM
from .proof_carrying import directed_rounding_value
from .proof_carrying import outward_arithmetic_proof_facts
from .proof_carrying import check_outward_arithmetic_proof
from .proof_carrying import rounding_context_proof_facts
from .proof_carrying import check_rounding_context_proof
from .proof_carrying import KERNEL_BRIDGE_CLAIM, KERNEL_BRIDGE_PROTOCOL_VERSION
from .proof_carrying import kernel_bridge_case_facts, check_kernel_bridge_proof
from .proof_carrying import check_certificate_by_trusted_base


@dataclass(frozen=True)
class DirectedRoundingResult:
    """Exact-rational enclosure of one machine interval operation."""

    operation: str
    exact_value: Fraction
    enclosure: object
    lower_bound: float
    upper_bound: float
    is_enclosing: bool


@dataclass(frozen=True)
class DecorationMinRuleResult:
    """Propagation of IEEE 1788 decorations through one operation."""

    operation: str
    left_input: object
    right_input: object
    result: object
    weaker_input: Decoration
    result_decoration: Decoration
    min_rule_holds: bool


@dataclass(frozen=True)
class NonIntervalStateResult:
    """Distinction between the empty interval and NaI."""

    empty_is_empty: bool
    nai_is_nai: bool
    states_are_distinct: bool
    is_certified: bool


@dataclass(frozen=True)
class RoundingRestorationResult:
    """Rounding mode before, inside and after nested contexts."""

    initial_mode: int
    inner_mode: int
    final_mode: int
    is_restored: bool


def _fraction(value: float) -> Fraction:
    """Convert a float to the exact rational it represents."""
    return Fraction(float(value))


def _exact_operation(
    operation: str, lower: Fraction, upper: Fraction
) -> Fraction:
    """Compute the exact endpoint-to-endpoint rational result."""
    if operation == '+':
        return lower + upper
    if operation == '-':
        return lower - upper
    if operation == '*':
        return lower * upper
    if operation == '/':
        if upper == 0:
            raise ValueError('exact division by zero is undefined')
        return lower / upper
    raise ValueError(f'unsupported directed rounding operation: {operation}')


def _interval_operation(operation: str, left: object, right: object) -> object:
    """Apply the interval operation under test to two proper intervals."""
    if operation == '+':
        return left + right
    if operation == '-':
        return left - right
    if operation == '*':
        return left * right
    if operation == '/':
        return left / right
    raise ValueError(f'unsupported directed rounding operation: {operation}')


def directed_rounding_certificate(
    lower: float, upper: float, operation: str
) -> DirectedRoundingResult:
    """Check that an interval operation encloses the exact endpoint result."""
    exact = _exact_operation(operation, _fraction(lower), _fraction(upper))
    left = Interval(lower, lower)
    right = Interval(upper, upper)
    enclosure = _interval_operation(operation, left, right)
    lower_bound = float(enclosure.a)
    upper_bound = float(enclosure.b)
    return DirectedRoundingResult(
        operation=operation,
        exact_value=exact,
        enclosure=enclosure,
        lower_bound=lower_bound,
        upper_bound=upper_bound,
        is_enclosing=bool(
            _fraction(lower_bound) <= exact <= _fraction(upper_bound)
        ),
    )


def outward_rounding_certificate(
    pairs: Sequence[Tuple[float, float]], operation: str
) -> bool:
    """Check every supplied pair for exact enclosure by the interval operation."""
    if not pairs:
        raise ValueError('at least one rounding pair is required')
    return all(
        directed_rounding_certificate(lower, upper, operation).is_enclosing
        for lower, upper in pairs
    )


def decoration_min_rule_certificate(
    left: object, right: object, operation: str
) -> DecorationMinRuleResult:
    """Check the IEEE 1788 min-rule for a decorated binary operation."""
    left_value = left if isinstance(left, DecoratedInterval) else decorate(left)
    right_value = right if isinstance(right, DecoratedInterval) else decorate(right)
    if operation == '+':
        result = left_value + right_value
    elif operation == '-':
        result = left_value - right_value
    elif operation == '*':
        result = left_value * right_value
    elif operation == '/':
        result = left_value / right_value
    else:
        raise ValueError(f'unsupported decoration operation: {operation}')
    weaker = min(left_value.decoration, right_value.decoration)
    return DecorationMinRuleResult(
        operation=operation,
        left_input=left_value,
        right_input=right_value,
        result=result,
        weaker_input=weaker,
        result_decoration=result.decoration,
        min_rule_holds=bool(result.decoration <= weaker),
    )


def non_interval_state_certificate() -> NonIntervalStateResult:
    """Verify that NaI and the empty interval are distinct IEEE states."""
    empty = Interval(float('inf'), float('-inf'), sortQ=False)
    nai = Interval(float('nan'), float('nan'), sortQ=False)
    empty_is_empty = bool(is_empty(empty))
    nai_is_nai = bool(is_nai(nai))
    separation = float(dist(empty, nai))
    states_are_distinct = bool(
        not is_empty(nai)
        and not is_nai(empty)
        and (separation != 0.0 or np.isnan(separation))
    )
    return NonIntervalStateResult(
        empty_is_empty=empty_is_empty,
        nai_is_nai=nai_is_nai,
        states_are_distinct=states_are_distinct,
        is_certified=bool(empty_is_empty and nai_is_nai and states_are_distinct),
    )


def rounding_context_restoration_certificate() -> RoundingRestorationResult:
    """Check that nested rounding contexts restore the outer mode."""
    initial_mode = current_rounding_mode()
    with RoundingContext(ROUND_DOWNWARD):
        inner_mode = current_rounding_mode()
        with RoundingContext(ROUND_UPWARD):
            pass
    final_mode = current_rounding_mode()
    return RoundingRestorationResult(
        initial_mode=int(initial_mode),
        inner_mode=int(inner_mode),
        final_mode=int(final_mode),
        is_restored=bool(
            inner_mode == ROUND_DOWNWARD and final_mode == initial_mode
        ),
    )


@dataclass(frozen=True)
class ProofCarryingKernelArithmeticCertificate(Certificate):
    """Exact rational witness for one IR/KR operation or inclusion step."""

    claim: str = KERNEL_ARITHMETIC_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    arithmetic_kind: str = 'IR'
    operation: str = 'add'
    result_endpoints: Tuple[str, str] = ('0', '0')
    is_result_proper: bool = True
    left_inner_endpoints: Optional[Tuple[str, str]] = None
    left_outer_endpoints: Optional[Tuple[str, str]] = None
    right_inner_endpoints: Optional[Tuple[str, str]] = None
    right_outer_endpoints: Optional[Tuple[str, str]] = None
    result_inner_endpoints: Optional[Tuple[str, str]] = None
    result_outer_endpoints: Optional[Tuple[str, str]] = None

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts the claimed fact."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent kernel arithmetic checker."""
        return check_certificate_by_trusted_base(self)


def _kernel_fraction_text(value: object) -> str:
    if isinstance(value, bool):
        raise ValueError('boolean endpoints are not interval bounds')
    if isinstance(value, (str, Fraction, int)):
        return str(Fraction(value))
    return str(Fraction(float(value)))


def _kernel_pair_text(value: object) -> Tuple[str, str]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError('kernel interval endpoints must be pairs')
    return _kernel_fraction_text(value[0]), _kernel_fraction_text(value[1])


def _kernel_pair_document(value: object) -> List[str]:
    pair = _kernel_pair_text(value)
    return [pair[0], pair[1]]


def _validate_kernel_claim(claim: str) -> None:
    if claim not in KERNEL_ARITHMETIC_CLAIMS:
        raise ValueError(f'unknown kernel arithmetic claim: {claim}')


def _build_kernel_arithmetic_certificate(
    arithmetic_kind: str,
    operation: str,
    left: object,
    right: object,
    claim: str = KERNEL_ARITHMETIC_CLAIM,
    left_inner: object = None,
    left_outer: object = None,
    right_inner: object = None,
    right_outer: object = None,
) -> ProofCarryingKernelArithmeticCertificate:
    _validate_kernel_claim(claim)
    if arithmetic_kind not in ('IR', 'KR'):
        raise ValueError(f'unknown arithmetic kind: {arithmetic_kind}')
    if operation not in ('add', 'sub', 'mul', 'div'):
        raise ValueError(f'unknown binary operation: {operation}')

    left_document = _kernel_pair_document(left)
    right_document = _kernel_pair_document(right)
    inputs: dict = {
        'arithmetic_kind': arithmetic_kind,
        'operation': operation,
        'left_endpoints': left_document,
        'right_endpoints': right_document,
        'result_endpoints': ['0', '0'],
    }

    inclusion_fields = {}
    if claim == KERNEL_INCLUSION_CLAIM:
        inclusion_pairs = {
            'left_inner_endpoints': left_inner,
            'left_outer_endpoints': left_outer,
            'right_inner_endpoints': right_inner,
            'right_outer_endpoints': right_outer,
        }
        for name, value in inclusion_pairs.items():
            if value is None:
                raise ValueError(f'{name} is required for inclusion certificates')
            inputs[name] = _kernel_pair_document(value)
            inclusion_fields[name] = tuple(inputs[name])
        actual_left = left_outer
        actual_right = right_outer
    else:
        actual_left = left
        actual_right = right

    actual_pair = _kernel_pair_text(actual_left), _kernel_pair_text(actual_right)
    left_pair = (Fraction(actual_pair[0][0]), Fraction(actual_pair[0][1]))
    right_pair = (Fraction(actual_pair[1][0]), Fraction(actual_pair[1][1]))
    result_pair = _kernel_binary_result_for_api(
        arithmetic_kind, operation, left_pair, right_pair
    )

    certificate_fields = {}
    if claim == KERNEL_INCLUSION_CLAIM:
        inner_result = _kernel_binary_result_for_api(
            arithmetic_kind,
            operation,
            (
                Fraction(inclusion_fields['left_inner_endpoints'][0]),
                Fraction(inclusion_fields['left_inner_endpoints'][1]),
            ),
            (
                Fraction(inclusion_fields['right_inner_endpoints'][0]),
                Fraction(inclusion_fields['right_inner_endpoints'][1]),
            ),
        )
        outer_result = _kernel_binary_result_for_api(
            arithmetic_kind,
            operation,
            (
                Fraction(inclusion_fields['left_outer_endpoints'][0]),
                Fraction(inclusion_fields['left_outer_endpoints'][1]),
            ),
            (
                Fraction(inclusion_fields['right_outer_endpoints'][0]),
                Fraction(inclusion_fields['right_outer_endpoints'][1]),
            ),
        )
        inner_document = _kernel_pair_document(inner_result)
        outer_document = _kernel_pair_document(outer_result)
        inputs['result_inner_endpoints'] = inner_document
        inputs['result_outer_endpoints'] = outer_document
        certificate_fields = {
            'left_inner_endpoints': inclusion_fields['left_inner_endpoints'],
            'left_outer_endpoints': inclusion_fields['left_outer_endpoints'],
            'right_inner_endpoints': inclusion_fields['right_inner_endpoints'],
            'right_outer_endpoints': inclusion_fields['right_outer_endpoints'],
            'result_inner_endpoints': tuple(inner_document),
            'result_outer_endpoints': tuple(outer_document),
        }

    inputs['result_endpoints'] = _kernel_pair_document(result_pair)
    return ProofCarryingKernelArithmeticCertificate(
        claim=claim,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        arithmetic_kind=arithmetic_kind,
        operation=operation,
        result_endpoints=tuple(_kernel_pair_document(result_pair)),
        is_result_proper=result_pair[0] <= result_pair[1],
        **certificate_fields,
    )


def _kernel_binary_result_for_api(arithmetic_kind, operation, left, right):
    """Mirror the checker's exact operation on rational endpoint pairs."""
    from .proof_carrying import _kernel_binary_result

    result = _kernel_binary_result(arithmetic_kind, operation, left, right)
    if result is None:
        raise ValueError('operation is undefined for the supplied operands')
    return result


def proof_carrying_kernel_operation_certificate(
    arithmetic_kind: str,
    operation: str,
    left: object,
    right: object,
) -> ProofCarryingKernelArithmeticCertificate:
    """Certify one finite IR/KR operation with exact endpoint semantics."""
    return _build_kernel_arithmetic_certificate(
        arithmetic_kind, operation, left, right
    )


def proof_carrying_kernel_inclusion_certificate(
    arithmetic_kind: str,
    operation: str,
    left_inner: object,
    left_outer: object,
    right_inner: object,
    right_outer: object,
) -> ProofCarryingKernelArithmeticCertificate:
    """Certify inclusion isotonicity for one finite IR/KR operation."""
    return _build_kernel_arithmetic_certificate(
        arithmetic_kind,
        operation,
        left_outer,
        right_outer,
        claim=KERNEL_INCLUSION_CLAIM,
        left_inner=left_inner,
        left_outer=left_outer,
        right_inner=right_inner,
        right_outer=right_outer,
    )


@dataclass(frozen=True)
class ProofCarryingKaucherLawCertificate(Certificate):
    """Exact witness for one Kaucher identity on rational endpoint pairs."""

    claim: str = KERNEL_KAUCHER_LAW_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    law: str = ''
    operands_endpoints: Tuple[Tuple[str, str], ...] = ()
    expected_endpoints: Tuple[str, str] = ('0', '0')
    recomputed_left: Tuple[str, str] = ('0', '0')
    recomputed_right: Tuple[str, str] = ('0', '0')
    identity_holds: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts the identity."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent Kaucher algebra checker."""
        return check_certificate_by_trusted_base(self)


@dataclass(frozen=True)
class ProofCarryingKaucherZeroDivisorCertificate(Certificate):
    """Exact witness for a nonzero Kaucher product equal to zero."""

    claim: str = KERNEL_ZERO_DIVISOR_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    left_endpoints: Tuple[str, str] = ('0', '0')
    right_endpoints: Tuple[str, str] = ('0', '0')
    product_endpoints: Tuple[str, str] = ('0', '0')
    recomputed_product: Tuple[str, str] = ('0', '0')
    is_zero_divisor: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts the witness."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent Kaucher algebra checker."""
        return check_certificate_by_trusted_base(self)


@dataclass(frozen=True)
class ProofCarryingKaucherLatticeCertificate(Certificate):
    """Exact witness for Kaucher meet/join and lattice-law facts."""

    claim: str = KERNEL_LATTICE_LAW_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    left_endpoints: Tuple[str, str] = ('0', '0')
    right_endpoints: Tuple[str, str] = ('0', '0')
    meet_endpoints: Tuple[str, str] = ('0', '0')
    join_endpoints: Tuple[str, str] = ('0', '0')
    recomputed_meet: Tuple[str, str] = ('0', '0')
    recomputed_join: Tuple[str, str] = ('0', '0')
    all_laws_hold: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts the lattice laws."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent Kaucher algebra checker."""
        return check_certificate_by_trusted_base(self)


def proof_carrying_kaucher_law_certificate(
    law: str,
    *operands: object,
) -> ProofCarryingKaucherLawCertificate:
    """Certify one exact Kaucher identity law on the supplied operands."""
    inputs = {
        'law': law,
        'operands': [_kernel_pair_document(operand) for operand in operands],
        'expected_endpoints': ['0', '0'],
    }
    facts = kaucher_identity_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    inputs['expected_endpoints'] = _kernel_pair_document(facts['expected'])
    facts = kaucher_identity_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    return ProofCarryingKaucherLawCertificate(
        claim=KERNEL_KAUCHER_LAW_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        law=law,
        operands_endpoints=tuple(
            tuple(pair) for pair in inputs['operands']
        ),
        expected_endpoints=tuple(inputs['expected_endpoints']),
        recomputed_left=tuple(_kernel_pair_document(facts['left'])),
        recomputed_right=tuple(_kernel_pair_document(facts['right'])),
        identity_holds=facts['identity_holds'],
    )


def proof_carrying_kaucher_zero_divisor_certificate(
    left: object,
    right: object,
) -> ProofCarryingKaucherZeroDivisorCertificate:
    """Certify whether two nonzero Kaucher pairs multiply to exactly zero."""
    inputs = {
        'left_endpoints': _kernel_pair_document(left),
        'right_endpoints': _kernel_pair_document(right),
        'product_endpoints': ['0', '0'],
    }
    facts = kaucher_zero_divisor_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    inputs['product_endpoints'] = _kernel_pair_document(facts['recomputed_product'])
    facts = kaucher_zero_divisor_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    return ProofCarryingKaucherZeroDivisorCertificate(
        claim=KERNEL_ZERO_DIVISOR_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        left_endpoints=tuple(inputs['left_endpoints']),
        right_endpoints=tuple(inputs['right_endpoints']),
        product_endpoints=tuple(inputs['product_endpoints']),
        recomputed_product=tuple(_kernel_pair_document(facts['recomputed_product'])),
        is_zero_divisor=facts['is_zero_divisor'],
    )


def proof_carrying_kaucher_lattice_certificate(
    left: object,
    right: object,
) -> ProofCarryingKaucherLatticeCertificate:
    """Certify exact meet/join endpoints and lattice laws for two pairs."""
    inputs = {
        'left_endpoints': _kernel_pair_document(left),
        'right_endpoints': _kernel_pair_document(right),
        'meet_endpoints': ['0', '0'],
        'join_endpoints': ['0', '0'],
    }
    facts = kaucher_lattice_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    inputs['meet_endpoints'] = _kernel_pair_document(facts['meet'])
    inputs['join_endpoints'] = _kernel_pair_document(facts['join'])
    facts = kaucher_lattice_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    return ProofCarryingKaucherLatticeCertificate(
        claim=KERNEL_LATTICE_LAW_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        left_endpoints=tuple(inputs['left_endpoints']),
        right_endpoints=tuple(inputs['right_endpoints']),
        meet_endpoints=tuple(inputs['meet_endpoints']),
        join_endpoints=tuple(inputs['join_endpoints']),
        recomputed_meet=tuple(_kernel_pair_document(facts['meet'])),
        recomputed_join=tuple(_kernel_pair_document(facts['join'])),
        all_laws_hold=facts['all_laws_hold'],
    )


@dataclass(frozen=True)
class ProofCarryingOutwardFunctionCertificate(Certificate):
    """Exact rational outward-rounding witness for one elementary function."""

    claim: str = KERNEL_OUTWARD_FUNCTION_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    function: str = ''
    argument: str = '0'
    lower: str = '0'
    upper: str = '0'
    order: int = 1
    dyadic_exponent: int = 0
    recomputed_lower: str = '0'
    recomputed_upper: str = '0'
    is_enclosed: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts the enclosure."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent outward-rounding checker."""
        return check_certificate_by_trusted_base(self)


def proof_carrying_outward_function_certificate(
    function: str,
    argument: object,
    lower: object = None,
    upper: object = None,
    order: int = 16,
    dyadic_exponent: int = 0,
) -> ProofCarryingOutwardFunctionCertificate:
    """Certify rational outward bounds for sqrt, exp, log, sin or cos."""
    argument_text = _kernel_fraction_text(argument)
    if lower is None or upper is None:
        canonical_bounds = outward_function_bounds(
            function, argument_text, order, dyadic_exponent
        )
        if canonical_bounds is None:
            raise ValueError(
                'function is undefined for the supplied proof parameters'
            )
        lower_text = (
            _kernel_fraction_text(lower) if lower is not None
            else str(canonical_bounds[0])
        )
        upper_text = (
            _kernel_fraction_text(upper) if upper is not None
            else str(canonical_bounds[1])
        )
    else:
        lower_text = _kernel_fraction_text(lower)
        upper_text = _kernel_fraction_text(upper)

    inputs = {
        'function': function,
        'argument': argument_text,
        'lower': lower_text,
        'upper': upper_text,
        'order': order,
        'dyadic_exponent': dyadic_exponent,
    }
    facts = outward_function_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    return ProofCarryingOutwardFunctionCertificate(
        claim=KERNEL_OUTWARD_FUNCTION_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        function=function,
        argument=argument_text,
        lower=lower_text,
        upper=upper_text,
        order=order,
        dyadic_exponent=dyadic_exponent,
        recomputed_lower=str(facts['recomputed_lower']),
        recomputed_upper=str(facts['recomputed_upper']),
        is_enclosed=facts['is_enclosed'],
    )


@dataclass(frozen=True)
class ProofCarryingOutwardArithmeticCertificate(Certificate):
    """Exact rational witness for bounded directed rounding of one value."""

    claim: str = KERNEL_OUTWARD_ARITHMETIC_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    unit: str = '1'
    steps: int = 1
    value: str = '0'
    lower: str = '0'
    upper: str = '0'
    recomputed_lower: str = '0'
    recomputed_upper: str = '0'
    is_enclosed: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the independent directed-rounding checker accepts."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the bounded directed-rounding checker."""
        return check_certificate_by_trusted_base(self)


def proof_carrying_outward_arithmetic_certificate(
    unit: object,
    steps: int,
    value: object,
    lower: object = None,
    upper: object = None,
) -> ProofCarryingOutwardArithmeticCertificate:
    """Certify canonical outward endpoints on a bounded rational grid."""
    unit_text = _kernel_fraction_text(unit)
    value_text = _kernel_fraction_text(value)
    steps_int = int(steps)
    canonical_lower = directed_rounding_value(
        unit_text, steps_int, value_text, 'down'
    )
    canonical_upper = directed_rounding_value(
        unit_text, steps_int, value_text, 'up'
    )
    if canonical_lower is None or canonical_upper is None:
        raise ValueError('bounded directed rounding is undefined for these inputs')
    lower_text = (
        _kernel_fraction_text(lower) if lower is not None
        else str(canonical_lower)
    )
    upper_text = (
        _kernel_fraction_text(upper) if upper is not None
        else str(canonical_upper)
    )
    inputs = {
        'unit': unit_text,
        'steps': steps_int,
        'value': value_text,
        'lower': lower_text,
        'upper': upper_text,
    }
    facts = outward_arithmetic_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    return ProofCarryingOutwardArithmeticCertificate(
        claim=KERNEL_OUTWARD_ARITHMETIC_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        unit=unit_text,
        steps=steps_int,
        value=value_text,
        lower=lower_text,
        upper=upper_text,
        recomputed_lower=str(facts['recomputed_lower']),
        recomputed_upper=str(facts['recomputed_upper']),
        is_enclosed=facts['is_enclosed'],
    )


@dataclass(frozen=True)
class ProofCarryingRoundingContextCertificate(Certificate):
    """Explicit witness that a rounding context restores its caller mode."""

    claim: str = KERNEL_ROUNDING_CONTEXT_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    outer_mode: str = 'downward'
    requested_mode: str = 'upward'
    active_mode: str = 'upward'
    restored_mode: str = 'downward'
    is_restored: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when the independent context checker accepts."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the explicit rounding-context checker."""
        return check_certificate_by_trusted_base(self)


def proof_carrying_rounding_context_certificate(
    outer_mode: str,
    requested_mode: str,
) -> ProofCarryingRoundingContextCertificate:
    """Certify explicit entry and restoration of a directed rounding mode."""
    inputs = {
        'outer_mode': outer_mode,
        'requested_mode': requested_mode,
        'active_mode': requested_mode,
        'restored_mode': outer_mode,
    }
    facts = rounding_context_proof_facts(inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    return ProofCarryingRoundingContextCertificate(
        claim=KERNEL_ROUNDING_CONTEXT_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        outer_mode=outer_mode,
        requested_mode=requested_mode,
        active_mode=requested_mode,
        restored_mode=outer_mode,
        is_restored=facts['is_restored'],
    )


_KERNEL_BRIDGE_BINARY_OPERATIONS = {
    'add': operator.add,
    'sub': operator.sub,
    'mul': operator.mul,
    'div': operator.truediv,
}
_KERNEL_BRIDGE_FUNCTION_NAMES = ('sqrt', 'exp', 'log', 'sin', 'cos')


@dataclass(frozen=True)
class ProofCarryingKernelBridgeCertificate(Certificate):
    """Conformance witness between exact rules and the compiled Cython kernel."""

    claim: str = KERNEL_BRIDGE_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    bridge_protocol_version: str = ''
    package_version: str = ''
    python_version: str = ''
    python_implementation: str = ''
    platform: str = ''
    cython_source_sha256: str = ''
    extension_sha256: str = ''
    build_fingerprint: str = ''
    cases_digest: str = ''
    case_count: int = 0
    conforming_case_count: int = 0
    all_cases_conform: bool = False

    @property
    def is_certified(self) -> bool:
        """True only when every observed kernel case matches the exact rules."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent kernel bridge checker."""
        return check_certificate_by_trusted_base(self)


def _kernel_bridge_sha256(path: Path) -> str:
    try:
        return sha256(path.read_bytes()).hexdigest()
    except OSError:
        return 'unavailable'


def _kernel_bridge_build_metadata() -> dict:
    module_file = Path(interval_arithmetics_module.__file__).resolve()
    source_file = module_file.with_name('interval_arithmetics.pyx')
    return {
        'protocol_version': KERNEL_BRIDGE_PROTOCOL_VERSION,
        'package_version': PACKAGE_VERSION,
        'python_version': platform.python_version(),
        'python_implementation': platform.python_implementation(),
        'platform': platform.platform(),
        'cython_source_sha256': _kernel_bridge_sha256(source_file),
        'extension_sha256': _kernel_bridge_sha256(module_file),
    }


def _kernel_bridge_exact_float(value: object) -> float:
    rational = Fraction(value)
    try:
        converted = float(rational)
    except (OverflowError, ValueError) as exc:
        raise ValueError(f'endpoint {rational} cannot be represented as a float') from exc
    if Fraction(converted) != rational:
        raise ValueError(f'endpoint {rational} is not exactly representable as a float')
    return converted


def _kernel_bridge_binary_case(
    arithmetic_kind: str,
    operation: str,
    left: object,
    right: object,
) -> dict:
    if arithmetic_kind not in ('IR', 'KR'):
        raise ValueError(f'unknown arithmetic kind: {arithmetic_kind}')
    if operation not in _KERNEL_BRIDGE_BINARY_OPERATIONS:
        raise ValueError(f'unknown bridge operation: {operation}')

    left_endpoints = _kernel_pair_document(left)
    right_endpoints = _kernel_pair_document(right)
    left_float = tuple(_kernel_bridge_exact_float(item) for item in left_endpoints)
    right_float = tuple(_kernel_bridge_exact_float(item) for item in right_endpoints)
    specification = proof_carrying_kernel_operation_certificate(
        arithmetic_kind, operation, left_endpoints, right_endpoints
    )
    interval_type = ClassicalArithmetic if arithmetic_kind == 'IR' else KaucherArithmetic
    left_operand = interval_type(left_float[0], left_float[1])
    right_operand = interval_type(right_float[0], right_float[1])
    kernel_result = _KERNEL_BRIDGE_BINARY_OPERATIONS[operation](
        left_operand, right_operand
    )
    return {
        'case_kind': 'binary',
        'arithmetic_kind': arithmetic_kind,
        'operation': operation,
        'left_endpoints': left_endpoints,
        'right_endpoints': right_endpoints,
        'observed_endpoints': _kernel_pair_document(
            (kernel_result.a, kernel_result.b)
        ),
        'exact_endpoints': list(specification.result_endpoints),
    }


def _kernel_bridge_function_case(
    function: str,
    argument: object,
    order: int = 16,
    dyadic_exponent: int = 0,
) -> dict:
    if function not in _KERNEL_BRIDGE_FUNCTION_NAMES:
        raise ValueError(f'unknown bridge function: {function}')
    argument_text = _kernel_fraction_text(argument)
    argument_float = _kernel_bridge_exact_float(argument_text)
    if outward_function_bounds(
        function, argument_text, order, dyadic_exponent
    ) is None:
        raise ValueError(
            'function is undefined for the supplied bridge proof parameters'
        )

    operand = ClassicalArithmetic(argument_float, argument_float)
    kernel_result = getattr(operand, function)()
    observed_endpoints = _kernel_pair_document(
        (kernel_result.a, kernel_result.b)
    )
    facts = outward_function_proof_facts(
        {
            'function': function,
            'argument': argument_text,
            'lower': observed_endpoints[0],
            'upper': observed_endpoints[1],
            'order': order,
            'dyadic_exponent': dyadic_exponent,
        }
    )
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    return {
        'case_kind': 'elementary_function',
        'function': function,
        'argument': argument_text,
        'observed_endpoints': observed_endpoints,
        'exact_endpoints': [
            str(facts['recomputed_lower']),
            str(facts['recomputed_upper']),
        ],
        'order': order,
        'dyadic_exponent': dyadic_exponent,
    }


def proof_carrying_kernel_bridge_certificate(
    *case_documents: object,
) -> ProofCarryingKernelBridgeCertificate:
    """Build a conformance certificate for prepared kernel witness cases."""
    if not case_documents:
        raise ValueError('at least one kernel bridge case is required')
    cases = []
    for case in case_documents:
        if not isinstance(case, dict):
            raise ValueError('kernel bridge cases must be dictionaries')
        cases.append(dict(case))

    build = _kernel_bridge_build_metadata()
    inputs = {'build': build, 'cases': cases}
    conforming_count = 0
    for index, case in enumerate(cases):
        facts = kernel_bridge_case_facts(case)
        if facts['errors']:
            raise ValueError(
                f'case {index}: ' + '; '.join(str(item) for item in facts['errors'])
            )
        if facts['conforms']:
            conforming_count += 1

    return ProofCarryingKernelBridgeCertificate(
        claim=KERNEL_BRIDGE_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        bridge_protocol_version=build['protocol_version'],
        package_version=build['package_version'],
        python_version=build['python_version'],
        python_implementation=build['python_implementation'],
        platform=build['platform'],
        cython_source_sha256=build['cython_source_sha256'],
        extension_sha256=build['extension_sha256'],
        build_fingerprint=canonical_digest(build),
        cases_digest=canonical_digest(cases),
        case_count=len(cases),
        conforming_case_count=conforming_count,
        all_cases_conform=conforming_count == len(cases),
    )


def proof_carrying_kernel_binary_bridge_certificate(
    arithmetic_kind: str,
    operation: str,
    left: object,
    right: object,
) -> ProofCarryingKernelBridgeCertificate:
    """Run one compiled IR/KR operation and certify it against exact rules."""
    return proof_carrying_kernel_bridge_certificate(
        _kernel_bridge_binary_case(arithmetic_kind, operation, left, right)
    )


def proof_carrying_kernel_function_bridge_certificate(
    function: str,
    argument: object,
    order: int = 16,
    dyadic_exponent: int = 0,
) -> ProofCarryingKernelBridgeCertificate:
    """Run one compiled elementary function and certify its outward enclosure."""
    return proof_carrying_kernel_bridge_certificate(
        _kernel_bridge_function_case(function, argument, order, dyadic_exponent)
    )
