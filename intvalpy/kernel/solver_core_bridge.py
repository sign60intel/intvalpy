"""Bridge checked AE and Oettli proofs to Stage 6 algebraic core certificates.

Every bridge derives a rational core payload only from the proof inputs of an
existing certificate. It recomputes the characteristic system, Kaucher products
and column conditions for formal AE proofs, or the midpoint/radius data and
residual for Oettli membership and cell-point proofs. Declared flags of the
source certificate, including ``is_certified``, ``is_member`` and
``is_feasible``, are never read. The resulting payload carries only the relevant
algebraic core claim; it does not inherit an analytic theorem contract.
"""

from fractions import Fraction
from typing import Any, Dict, List, Sequence, Tuple

from .proof_carrying import CERTIFICATE_CHECKER_VERSION
from .proof_carrying import FORMAL_AE_CLAIMS, FORMAL_AE_CORE_CLAIM
from .proof_carrying import OETTLI_CORE_CLAIM, OETTLI_MEMBERSHIP_CLAIM
from .proof_carrying import ORTHANT_CELL_CLAIM
from .proof_carrying import Certificate, CertificateCheck
from .proof_carrying import _fraction, canonical_digest, check_certificate
from .proof_carrying import check_certificate_by_trusted_base
from .proof_carrying import formal_ae_core_spec_facts, formal_ae_proof_facts
from .proof_carrying import oettli_core_spec_facts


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
