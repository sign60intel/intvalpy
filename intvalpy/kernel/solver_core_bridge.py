"""Bridge checked formal AE proofs to Stage 6 algebraic core certificates.

The bridge derives a rational core payload only from the proof inputs of an
existing formal AE certificate. It recomputes the characteristic system, the
Kaucher products, the residual and the column conditions through the public
formal AE facts function. Declared flags of the source certificate, including
``is_certified``, are never read. The resulting payload carries only the
algebraic core claim; it does not inherit the analytic theorem contract.
"""

from typing import Any, Dict, List, Sequence, Tuple

from .proof_carrying import CERTIFICATE_CHECKER_VERSION
from .proof_carrying import FORMAL_AE_CLAIMS, FORMAL_AE_CORE_CLAIM
from .proof_carrying import Certificate, CertificateCheck
from .proof_carrying import canonical_digest, check_certificate
from .proof_carrying import check_certificate_by_trusted_base
from .proof_carrying import formal_ae_core_spec_facts, formal_ae_proof_facts


__all__ = [
    'formal_ae_core_inputs_from_formal_ae',
    'proof_carrying_formal_ae_core_certificate',
    'check_formal_ae_core_bridge',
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
