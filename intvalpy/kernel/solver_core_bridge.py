"""Bridge checked proofs to rational algebraic core certificates.

Every bridge derives a rational core payload only from the proof inputs of an
existing certificate. It recomputes the characteristic system, Kaucher products
and column conditions for formal AE proofs, the midpoint/radius data and
residual for Oettli membership and cell-point proofs, or the rational endpoints
of one recorded kernel bridge case. Declared flags of the source certificate,
including ``is_certified``, ``is_member``, ``is_feasible``,
``all_cases_conform`` and ``conforming_case_count``, are never read. The
resulting payload carries only the relevant algebraic core claim; it does not
inherit an analytic theorem contract, compiled-kernel observation claim or
binary64 conformance claim.
"""

from fractions import Fraction
from typing import Any, Dict, List, Sequence, Tuple

from .proof_carrying import CERTIFICATE_CHECKER_VERSION
from .proof_carrying import (
    BRIDGE_CASE_CORE_CLAIM,
    BRIDGE_CASE_CORE_PROTOCOL,
    EXPRESSION_FORM_CLAIMS,
    EXPRESSION_INCLUSION_CLAIM,
    EXPRESSION_POLYNOMIAL_CORE_CLAIM,
    KERNEL_BRIDGE_CLAIM,
    KERNEL_BRIDGE_PROTOCOL_VERSION,
)
from .proof_carrying import expression_polynomial_core_facts
from .proof_carrying import expression_polynomial_core_spec_facts
from .proof_carrying import FORMAL_AE_CLAIMS, FORMAL_AE_CORE_CLAIM
from .proof_carrying import OETTLI_CORE_CLAIM, OETTLI_MEMBERSHIP_CLAIM
from .proof_carrying import ORTHANT_CELL_CLAIM
from .proof_carrying import Certificate, CertificateCheck
from .proof_carrying import (
    _fraction,
    _outward_integer,
    canonical_digest,
    check_certificate,
    kernel_bridge_case_facts,
)
from .proof_carrying import check_certificate_by_trusted_base
from .proof_carrying import formal_ae_core_spec_facts, formal_ae_proof_facts
from .proof_carrying import bridge_case_core_spec_facts, oettli_core_spec_facts


__all__ = [
    'formal_ae_core_inputs_from_formal_ae',
    'proof_carrying_formal_ae_core_certificate',
    'check_formal_ae_core_bridge',
    'oettli_core_inputs_from_membership',
    'proof_carrying_oettli_core_from_membership',
    'check_oettli_core_from_membership',
    'oettli_core_inputs_from_cell_point',
    'proof_carrying_oettli_core_from_cell_point',
    'check_oettli_core_from_cell_point',
    'bridge_case_core_inputs_from_kernel_bridge',
    'proof_carrying_bridge_case_core_from_kernel_bridge',
    'check_bridge_case_core_from_kernel_bridge',
    'bridge_case_core_inputs_from_kernel_bridge_batch',
    'proof_carrying_bridge_case_core_batch_from_kernel_bridge',
    'check_bridge_case_core_batch_from_kernel_bridge',
    'expression_polynomial_core_inputs_from_form',
    'proof_carrying_expression_polynomial_core_from_form',
    'check_expression_polynomial_core_from_form',
    'expression_polynomial_core_inputs_from_inclusion',
    'proof_carrying_expression_polynomial_core_from_inclusion',
    'check_expression_polynomial_core_from_inclusion',
]


def _pair_text(pair: Tuple[Any, Any]) -> List[str]:
    """Return one exact endpoint pair as canonical rational strings."""
    return [str(pair[0]), str(pair[1])]


def _vector_text(
    pairs: Sequence[Tuple[Any, Any]],
) -> List[List[str]]:
    """Return a vector of exact endpoint pairs."""
    return [_pair_text(pair) for pair in pairs]


def _matrix_text(
    rows: Sequence[Sequence[Tuple[Any, Any]]],
) -> List[List[List[str]]]:
    """Return a matrix of exact endpoint pairs."""
    return [_vector_text(row) for row in rows]


def formal_ae_core_inputs_from_formal_ae(base_certificate: Any) -> Dict[str, Any]:
    """Recompute Stage 6 core inputs from a formal AE proof's inputs only.

    A malformed envelope or malformed proof inputs raise ``ValueError``. The
    returned payload may fail the core claim, for example when the source proof
    has a nonzero residual or an untagged column; the bridge never promotes
    such a payload to a theorem or solution-set guarantee.
    """
    claim = getattr(base_certificate, 'claim', None)
    if claim not in FORMAL_AE_CLAIMS:
        raise ValueError('base certificate is not a formal AE proof')
    envelope = check_certificate(base_certificate, claim)
    if not envelope.is_valid:
        raise ValueError('; '.join(envelope.errors) or 'invalid formal AE proof envelope')

    proof = getattr(base_certificate, 'proof', None)
    if not isinstance(proof, dict) or 'inputs' not in proof:
        raise ValueError('base certificate has no proof inputs')
    facts = formal_ae_proof_facts(proof['inputs'])
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))

    products = facts['products']
    rhs = facts['characteristic_rhs']
    residuals = [
        (
            abs(product[0] - rhs_row[0]),
            abs(product[1] - rhs_row[1]),
        )
        for product, rhs_row in zip(products, rhs)
    ]
    row_formal_holds = all(
        product[0] == rhs_row[0] and product[1] == rhs_row[1]
        for product, rhs_row in zip(products, rhs)
    )
    column_tags = tuple(facts['column_conditions'])
    column_flags = [tag is not None for tag in column_tags]

    inputs: Dict[str, Any] = {
        'characteristic_matrix_endpoints': _matrix_text(
            facts['characteristic_matrix']
        ),
        'formal_solution_endpoints': _vector_text(facts['solution']),
        'rhs_endpoints': _vector_text(rhs),
        'product_endpoints': _vector_text(products),
        'residual_endpoints': _vector_text(residuals),
        'tolerance': '0',
        'formal_solution_is_proper': bool(facts['is_proper']),
        'column_tags': list(column_tags),
        'column_maximality_holds': column_flags,
        'zero_residual_holds': facts['max_abs_residual'] == 0,
        'row_formal_holds': row_formal_holds,
        'column_tag_soundness_holds': all(column_flags),
    }
    specification = formal_ae_core_spec_facts()
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return inputs


def proof_carrying_formal_ae_core_certificate(
    base_certificate: Any,
) -> Certificate:
    """Wrap a formal AE proof's inputs as an algebraic core certificate."""
    inputs = formal_ae_core_inputs_from_formal_ae(base_certificate)
    return Certificate(
        claim=FORMAL_AE_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
    )


def check_formal_ae_core_bridge(base_certificate: Any) -> CertificateCheck:
    """Decide the bridged core certificate through the registered trusted base."""
    return check_certificate_by_trusted_base(
        proof_carrying_formal_ae_core_certificate(base_certificate)
    )


def _checked_bridge_inputs(
    base_certificate: Any,
    expected_claim: str,
    source_name: str,
    source_article: str = 'a',
) -> Dict[str, Any]:
    """Return source proof inputs after validating only the certificate envelope."""
    claim = getattr(base_certificate, 'claim', None)
    if claim != expected_claim:
        raise ValueError(
            f'base certificate is not {source_article} {source_name} proof'
        )
    envelope = check_certificate(base_certificate, claim)
    if not envelope.is_valid:
        raise ValueError(
            '; '.join(envelope.errors) or f'invalid {source_name} proof envelope'
        )
    proof = getattr(base_certificate, 'proof', None)
    if not isinstance(proof, dict) or 'inputs' not in proof:
        raise ValueError(f'{source_name} proof has no inputs')
    inputs = proof['inputs']
    if not isinstance(inputs, dict):
        raise ValueError(f'{source_name} proof inputs are malformed')
    return inputs


def _core_rational_text(value: Any) -> str:
    """Serialize one source value as a canonical rational string."""
    parsed = _fraction(value)
    if parsed is None:
        raise ValueError('bridge input is not a finite rational')
    return str(parsed)


def _core_rational_matrix(value: Any, name: str) -> List[List[str]]:
    """Serialize a rectangular source matrix as canonical rational strings."""
    if not isinstance(value, (list, tuple)) or not value:
        raise ValueError(f'{name} must be a nonempty matrix')
    width = None
    matrix: List[List[str]] = []
    for row in value:
        if not isinstance(row, (list, tuple)) or not row:
            raise ValueError(f'{name} has a malformed row')
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError(f'{name} is not rectangular')
        matrix.append([_core_rational_text(item) for item in row])
    return matrix


def _core_rational_vector(value: Any, name: str) -> List[str]:
    """Serialize a nonempty source vector as canonical rational strings."""
    if not isinstance(value, (list, tuple)) or not value:
        raise ValueError(f'{name} must be a nonempty vector')
    return [_core_rational_text(item) for item in value]


def _checked_oettli_dimensions(
    center: List[List[str]],
    radius: List[List[str]],
    rhs_center: List[str],
    rhs_radius: List[str],
    point: List[str],
) -> int:
    """Return the common dimension of a well-shaped Oettli core payload."""
    size = len(center)
    if (
        size == 0
        or len(radius) != size
        or len(rhs_center) != size
        or len(rhs_radius) != size
        or len(point) != size
        or any(len(row) != size for row in center + radius)
    ):
        raise ValueError('Oettli bridge inputs have inconsistent dimensions')
    return size


def _oettli_residual_bound_holds(
    center: List[List[str]],
    radius: List[List[str]],
    rhs_center: List[str],
    rhs_radius: List[str],
    point: List[str],
    size: int,
) -> bool:
    """Recompute the united Oettli residual inequality from rational strings."""
    for row in range(size):
        residual = abs(
            sum(
                Fraction(center[row][column]) * Fraction(point[column])
                for column in range(size)
            )
            - Fraction(rhs_center[row])
        )
        weighted_radius = sum(
            Fraction(radius[row][column]) * abs(Fraction(point[column]))
            for column in range(size)
        )
        if residual > weighted_radius + Fraction(rhs_radius[row]):
            return False
    return True


def _attach_oettli_core_contract_fields(inputs: Dict[str, Any]) -> None:
    """Attach the declared fields required by the Oettli core checker."""
    specification = oettli_core_spec_facts()
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )


def _oettli_core_inputs_from_system(
    inputs: Dict[str, Any], point: List[str]
) -> Dict[str, Any]:
    """Build the Oettli core payload from exact system data and a point."""
    center = _core_rational_matrix(inputs.get('center_matrix'), 'center_matrix')
    radius = _core_rational_matrix(inputs.get('radius_matrix'), 'radius_matrix')
    rhs_center = _core_rational_vector(inputs.get('rhs_center'), 'rhs_center')
    rhs_radius = _core_rational_vector(inputs.get('rhs_radius'), 'rhs_radius')
    size = _checked_oettli_dimensions(
        center, radius, rhs_center, rhs_radius, point
    )
    core_inputs: Dict[str, Any] = {
        'center_matrix': center,
        'radius_matrix': radius,
        'rhs_center': rhs_center,
        'rhs_radius': rhs_radius,
        'point': point,
        'solution_set_kind': 'united',
        'tolerance': '0',
        'residual_bound_holds': _oettli_residual_bound_holds(
            center, radius, rhs_center, rhs_radius, point, size
        ),
    }
    _attach_oettli_core_contract_fields(core_inputs)
    return core_inputs


def oettli_core_inputs_from_membership(base_certificate: Any) -> Dict[str, Any]:
    """Recompute Oettli core inputs from a united membership proof's inputs only.

    Non-united or nonzero-tolerance sources are rejected because the algebraic
    core covers only the exact united residual inequality. The source proof's
    declared ``is_member`` flag and numeric side values are never read.
    """
    inputs = _checked_bridge_inputs(
        base_certificate, OETTLI_MEMBERSHIP_CLAIM, 'united Oettli membership'
    )
    if inputs.get('solution_set_kind') != 'united':
        raise ValueError('Oettli membership bridge requires the united solution set')
    tolerance = _fraction(inputs.get('tolerance'))
    if tolerance is None or tolerance != 0:
        raise ValueError('Oettli membership bridge requires zero tolerance')
    point = _core_rational_vector(inputs.get('point'), 'point')
    return _oettli_core_inputs_from_system(inputs, point)


def proof_carrying_oettli_core_from_membership(
    base_certificate: Any,
) -> Certificate:
    """Wrap a united Oettli membership proof as an algebraic core certificate."""
    inputs = oettli_core_inputs_from_membership(base_certificate)
    return Certificate(
        claim=OETTLI_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
    )


def check_oettli_core_from_membership(
    base_certificate: Any,
) -> CertificateCheck:
    """Decide the membership-bridged core through the registered trusted base."""
    return check_certificate_by_trusted_base(
        proof_carrying_oettli_core_from_membership(base_certificate)
    )


def oettli_core_inputs_from_cell_point(base_certificate: Any) -> Dict[str, Any]:
    """Recompute Oettli core inputs from an orthant cell's rational point witness.

    Only proof inputs and the proof's point witness are read. The cell's declared
    feasibility/decision flags, enclosure and infeasibility traces are ignored;
    a cell without a rational point witness is rejected.
    """
    inputs = _checked_bridge_inputs(
        base_certificate, ORTHANT_CELL_CLAIM, 'orthant cell', source_article='an'
    )
    if inputs.get('solution_set_kind') != 'united':
        raise ValueError('cell point bridge requires the united solution set')
    witness = base_certificate.proof.get('witness')
    if not isinstance(witness, dict) or witness.get('kind') != 'point':
        raise ValueError('orthant cell witness is not a rational point')
    point = _core_rational_vector(witness.get('point'), 'cell witness point')
    return _oettli_core_inputs_from_system(inputs, point)


def proof_carrying_oettli_core_from_cell_point(
    base_certificate: Any,
) -> Certificate:
    """Wrap a rational cell point witness as an algebraic core certificate."""
    inputs = oettli_core_inputs_from_cell_point(base_certificate)
    return Certificate(
        claim=OETTLI_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
    )


def check_oettli_core_from_cell_point(
    base_certificate: Any,
) -> CertificateCheck:
    """Decide the cell-point-bridged core through the registered trusted base."""
    return check_certificate_by_trusted_base(
        proof_carrying_oettli_core_from_cell_point(base_certificate)
    )


def _core_rational_pair(value: Any, name: str) -> List[str]:
    """Serialize one source endpoint pair as canonical rational strings."""
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f'{name} must be an endpoint pair')
    return [_core_rational_text(value[0]), _core_rational_text(value[1])]


def _attach_bridge_case_core_contract_fields(inputs: Dict[str, Any]) -> None:
    """Attach the declared fields required by the bridge-case core checker."""
    specification = bridge_case_core_spec_facts()
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'batch_theorem_name': specification['batch_theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )


def _checked_kernel_bridge_source_cases(base_certificate: Any) -> List[Any]:
    """Return recorded source cases after validating only source proof inputs."""
    claim = getattr(base_certificate, 'claim', None)
    if claim != KERNEL_BRIDGE_CLAIM:
        raise ValueError('base certificate is not a kernel bridge proof')
    envelope = check_certificate(base_certificate, claim)
    if not envelope.is_valid:
        raise ValueError('; '.join(envelope.errors) or 'invalid kernel bridge envelope')

    proof = getattr(base_certificate, 'proof', None)
    if not isinstance(proof, dict) or 'inputs' not in proof:
        raise ValueError('kernel bridge proof has no inputs')
    source_inputs = proof['inputs']
    if not isinstance(source_inputs, dict):
        raise ValueError('kernel bridge proof inputs are malformed')
    build = source_inputs.get('build')
    if not isinstance(build, dict):
        raise ValueError('kernel bridge build metadata must be a dictionary')
    if build.get('protocol_version') != KERNEL_BRIDGE_PROTOCOL_VERSION:
        raise ValueError('source kernel bridge protocol version is incompatible')
    cases = source_inputs.get('cases')
    if not isinstance(cases, list) or not cases:
        raise ValueError('kernel bridge proof has no cases')
    if any(not isinstance(case, dict) for case in cases):
        raise ValueError('bridge cases must be dictionaries')
    return cases


def _bridge_case_core_payload_from_source_case(case: Dict[str, Any]) -> Dict[str, Any]:
    """Recompute one rational case payload from a recorded source case."""
    facts = kernel_bridge_case_facts(case)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    observed_text = _core_rational_pair(
        case.get('observed_endpoints'), 'observed endpoints'
    )
    exact_text = _core_rational_pair(case.get('exact_endpoints'), 'exact endpoints')
    observed = tuple(Fraction(item) for item in observed_text)
    declared_exact = tuple(Fraction(item) for item in exact_text)

    enclosure = observed[0] <= facts['exact'][0] and facts['exact'][1] <= observed[1]
    core_inputs: Dict[str, Any] = {
        'protocol': BRIDGE_CASE_CORE_PROTOCOL,
        'case_kind': case.get('case_kind'),
        'observed_endpoints': observed_text,
        'exact_endpoints': exact_text,
        'tolerance': '0',
        'observed_endpoints_ordered': observed[0] <= observed[1],
        'exact_endpoints_match_rule': declared_exact == facts['exact'],
        'enclosure_holds': bool(enclosure),
    }
    if case.get('case_kind') == 'binary':
        core_inputs['arithmetic_kind'] = case.get('arithmetic_kind')
        core_inputs['operation_tag'] = case.get('operation')
        core_inputs['left_endpoints'] = _core_rational_pair(
            case.get('left_endpoints'), 'left endpoints'
        )
        core_inputs['right_endpoints'] = _core_rational_pair(
            case.get('right_endpoints'), 'right endpoints'
        )
    elif case.get('case_kind') == 'elementary_function':
        core_inputs['arithmetic_kind'] = ''
        core_inputs['operation_tag'] = case.get('function')
        core_inputs['argument'] = _core_rational_text(case.get('argument'))
        order = _outward_integer(case.get('order'))
        dyadic_exponent = _outward_integer(case.get('dyadic_exponent'))
        if order is None or dyadic_exponent is None:
            raise ValueError('bridge case order and dyadic exponent must be integers')
        core_inputs['order'] = order
        core_inputs['dyadic_exponent'] = dyadic_exponent
    else:
        raise ValueError('unknown bridge case kind')
    return core_inputs


def bridge_case_core_inputs_from_kernel_bridge(
    base_certificate: Any, case_index: int = 0
) -> Dict[str, Any]:
    """Derive one rational enclosure case from a recorded kernel bridge proof.

    Only the source envelope, the protocol tag in its proof inputs and the
    chosen case's rational endpoint data are read. The source certificate's
    declared ``all_cases_conform``, ``conforming_case_count``, build hashes and
    ``is_certified`` flag are ignored. No compiled arithmetic is invoked. The
    returned payload may fail the core checker; that failure is not replaced by
    the source certificate's conformance decision.
    """
    if isinstance(case_index, bool) or not isinstance(case_index, int):
        raise ValueError('bridge case index must be an integer')
    if case_index < 0:
        raise ValueError('bridge case index cannot be negative')
    cases = _checked_kernel_bridge_source_cases(base_certificate)
    if case_index >= len(cases):
        raise ValueError('bridge case index is out of range')
    core_inputs = _bridge_case_core_payload_from_source_case(cases[case_index])
    _attach_bridge_case_core_contract_fields(core_inputs)
    return core_inputs


def proof_carrying_bridge_case_core_from_kernel_bridge(
    base_certificate: Any, case_index: int = 0
) -> Certificate:
    """Wrap one recorded case as a rational bridge-case core certificate."""
    inputs = bridge_case_core_inputs_from_kernel_bridge(
        base_certificate, case_index
    )
    return Certificate(
        claim=BRIDGE_CASE_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
    )


def check_bridge_case_core_from_kernel_bridge(
    base_certificate: Any, case_index: int = 0
) -> CertificateCheck:
    """Decide the bridged rational enclosure through the registered trusted base."""
    return check_certificate_by_trusted_base(
        proof_carrying_bridge_case_core_from_kernel_bridge(
            base_certificate, case_index
        )
    )


def bridge_case_core_inputs_from_kernel_bridge_batch(
    base_certificate: Any,
) -> Dict[str, Any]:
    """Derive one rational batch payload from every recorded bridge case.

    Only the source envelope, the protocol tag and each case's rational fields
    are read. The source conformance flags and build hashes are ignored. A
    source case whose observation lies outside the recomputed exact endpoints
    contributes a non-holding case to the batch; it is never promoted by the
    source certificate's conformance decision.
    """
    cases = _checked_kernel_bridge_source_cases(base_certificate)
    case_payloads = [
        _bridge_case_core_payload_from_source_case(case) for case in cases
    ]
    all_cases_hold = all(
        payload['observed_endpoints_ordered']
        and payload['exact_endpoints_match_rule']
        and payload['enclosure_holds']
        for payload in case_payloads
    )
    core_inputs: Dict[str, Any] = {
        'protocol': BRIDGE_CASE_CORE_PROTOCOL,
        'cases': case_payloads,
        'case_count': len(case_payloads),
        'all_cases_hold': all_cases_hold,
        'tolerance': '0',
    }
    _attach_bridge_case_core_contract_fields(core_inputs)
    return core_inputs


def proof_carrying_bridge_case_core_batch_from_kernel_bridge(
    base_certificate: Any,
) -> Certificate:
    """Wrap all recorded bridge cases as one rational batch core certificate."""
    inputs = bridge_case_core_inputs_from_kernel_bridge_batch(base_certificate)
    return Certificate(
        claim=BRIDGE_CASE_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
    )


def check_bridge_case_core_batch_from_kernel_bridge(
    base_certificate: Any,
) -> CertificateCheck:
    """Decide the bridged rational batch through the registered trusted base."""
    return check_certificate_by_trusted_base(
        proof_carrying_bridge_case_core_batch_from_kernel_bridge(base_certificate)
    )


def _checked_expression_form_source_inputs(base_certificate: Any) -> Dict[str, Any]:
    """Return form proof inputs after validating only the source envelope."""
    claim = getattr(base_certificate, 'claim', None)
    if claim not in EXPRESSION_FORM_CLAIMS:
        raise ValueError('base certificate is not an expression form proof')
    envelope = check_certificate(base_certificate, claim)
    if not envelope.is_valid:
        raise ValueError('; '.join(envelope.errors) or 'invalid form proof envelope')
    proof = getattr(base_certificate, 'proof', None)
    if not isinstance(proof, dict) or 'inputs' not in proof:
        raise ValueError('form proof has no inputs')
    inputs = proof['inputs']
    if not isinstance(inputs, dict):
        raise ValueError('form proof inputs are malformed')
    return inputs


def expression_polynomial_core_inputs_from_form(
    base_certificate: Any,
) -> Dict[str, Any]:
    """Recompute a polynomial core payload from one expression form proof.

    The inner box is the recorded center collapsed to point intervals; the outer
    box is the recorded box. For bicentric forms only the first center's
    point inclusion is bridged; the two-center intersection stays a per-instance
    fact of the form checker. Only the source envelope and proof inputs are read.
    The source form's declared facts, observed value and theorem contract are
    never promoted into the algebraic core claim. Division, integer powers and
    transcendental nodes are rejected rather than approximated.
    """
    inputs = _checked_expression_form_source_inputs(base_certificate)
    dag = inputs.get('dag')
    if not isinstance(dag, dict):
        raise ValueError('form proof has no serialized expression DAG')
    center = _core_rational_vector(inputs.get('center'), 'form center')
    if not center:
        raise ValueError('form center is empty')
    source_box = inputs.get('box')
    if not isinstance(source_box, (list, tuple)) or not source_box:
        raise ValueError('form box is empty')
    outer_box = [
        _core_rational_pair(endpoints, f'form box coordinate {index}')
        for index, endpoints in enumerate(source_box)
    ]
    if len(outer_box) != len(center):
        raise ValueError('form center and box dimensions differ')
    inner_box = [[value, value] for value in center]
    core_inputs: Dict[str, Any] = {
        'dag': dag,
        'inner_box': inner_box,
        'outer_box': outer_box,
        'inner_box_proper': True,
        'outer_box_proper': True,
        'inner_box_included_in_outer_box': True,
        'constant_intervals_proper': True,
        'dag_uses_only_polynomial_operations': True,
        'inner_value_recomputed': True,
        'outer_value_recomputed': True,
        'value_inclusion_recomputed': True,
    }
    facts = expression_polynomial_core_facts(core_inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    core_inputs['inner_value'] = _pair_text(facts['inner_value'])
    core_inputs['outer_value'] = _pair_text(facts['outer_value'])
    core_inputs['inclusion_preserved'] = bool(facts['inclusion_preserved'])
    specification = expression_polynomial_core_spec_facts()
    core_inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return core_inputs


def proof_carrying_expression_polynomial_core_from_form(
    base_certificate: Any,
) -> Certificate:
    """Wrap one expression form proof as a rational polynomial core certificate."""
    inputs = expression_polynomial_core_inputs_from_form(base_certificate)
    return Certificate(
        claim=EXPRESSION_POLYNOMIAL_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
    )


def check_expression_polynomial_core_from_form(
    base_certificate: Any,
) -> CertificateCheck:
    """Decide the bridged polynomial core through the registered trusted base."""
    return check_certificate_by_trusted_base(
        proof_carrying_expression_polynomial_core_from_form(base_certificate)
    )


def _checked_expression_inclusion_source_inputs(
    base_certificate: Any,
) -> Dict[str, Any]:
    """Return inclusion proof inputs after validating only the source envelope."""
    claim = getattr(base_certificate, 'claim', None)
    if claim != EXPRESSION_INCLUSION_CLAIM:
        raise ValueError('base certificate is not an expression inclusion proof')
    envelope = check_certificate(base_certificate, claim)
    if not envelope.is_valid:
        raise ValueError('; '.join(envelope.errors) or 'invalid inclusion proof envelope')
    proof = getattr(base_certificate, 'proof', None)
    if not isinstance(proof, dict) or 'inputs' not in proof:
        raise ValueError('inclusion proof has no inputs')
    inputs = proof['inputs']
    if not isinstance(inputs, dict):
        raise ValueError('inclusion proof inputs are malformed')
    return inputs


def expression_polynomial_core_inputs_from_inclusion(
    base_certificate: Any,
) -> Dict[str, Any]:
    """Recompute a polynomial core payload from one inclusion witness.

    The DAG and both boxes come from the inclusion proof inputs. Only the
    source envelope and proof inputs are read; the source ``inclusion_preserved``
    and ``is_certified`` flags are never promoted. Division, integer powers and
    non-polynomial nodes are rejected rather than approximated.
    """
    inputs = _checked_expression_inclusion_source_inputs(base_certificate)
    dag = inputs.get('dag')
    if not isinstance(dag, dict):
        raise ValueError('inclusion proof has no serialized expression DAG')
    source_inner = inputs.get('inner_box')
    source_outer = inputs.get('outer_box')
    if not isinstance(source_inner, (list, tuple)) or not source_inner:
        raise ValueError('inclusion inner box is empty')
    if not isinstance(source_outer, (list, tuple)) or not source_outer:
        raise ValueError('inclusion outer box is empty')
    inner_box = [
        _core_rational_pair(endpoints, f'inclusion inner box coordinate {index}')
        for index, endpoints in enumerate(source_inner)
    ]
    outer_box = [
        _core_rational_pair(endpoints, f'inclusion outer box coordinate {index}')
        for index, endpoints in enumerate(source_outer)
    ]
    if len(inner_box) != len(outer_box):
        raise ValueError('inclusion boxes have inconsistent dimensions')
    core_inputs: Dict[str, Any] = {
        'dag': dag,
        'inner_box': inner_box,
        'outer_box': outer_box,
        'inner_box_proper': True,
        'outer_box_proper': True,
        'inner_box_included_in_outer_box': True,
        'constant_intervals_proper': True,
        'dag_uses_only_polynomial_operations': True,
        'inner_value_recomputed': True,
        'outer_value_recomputed': True,
        'value_inclusion_recomputed': True,
    }
    facts = expression_polynomial_core_facts(core_inputs)
    if facts['errors']:
        raise ValueError('; '.join(str(item) for item in facts['errors']))
    core_inputs['inner_value'] = _pair_text(facts['inner_value'])
    core_inputs['outer_value'] = _pair_text(facts['outer_value'])
    core_inputs['inclusion_preserved'] = bool(facts['inclusion_preserved'])
    specification = expression_polynomial_core_spec_facts()
    core_inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return core_inputs


def proof_carrying_expression_polynomial_core_from_inclusion(
    base_certificate: Any,
) -> Certificate:
    """Wrap one inclusion witness as a rational polynomial core certificate."""
    inputs = expression_polynomial_core_inputs_from_inclusion(base_certificate)
    return Certificate(
        claim=EXPRESSION_POLYNOMIAL_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
    )


def check_expression_polynomial_core_from_inclusion(
    base_certificate: Any,
) -> CertificateCheck:
    """Decide the bridged polynomial core through the registered trusted base."""
    return check_certificate_by_trusted_base(
        proof_carrying_expression_polynomial_core_from_inclusion(base_certificate)
    )
