"""End-to-end proof pipeline from an interval expression to a theorem contract.

The pipeline ties together four already checked certificates: an expression DAG
inclusion witness, a centered form witness, a Krawczyk existence proof and the
theorem contract for that proof. The independent checker recomputes every stage
and requires the DAG, the box and the Jacobian to be identical across the
stages; a swapped or stale stage is rejected even if its own checker accepts it.
"""

from dataclasses import dataclass
from typing import Any, Dict, Tuple

from ..kernel.expression_dag_certificates import expression_inclusion_certificate
from ..kernel.expression_form_certificates import centered_form_certificate
from ..kernel.preprocessing import asinterval
from ..kernel.proof_carrying import CERTIFICATE_CHECKER_VERSION
from ..kernel.proof_carrying import END_TO_END_PIPELINE_CLAIM
from ..kernel.proof_carrying import Certificate, CertificateCheck, canonical_digest
from ..kernel.proof_carrying import _rational_bounds, check_end_to_end_pipeline_proof
from ..kernel.proof_carrying import check_certificate_by_trusted_base
from ..kernel.proof_carrying import end_to_end_pipeline_spec_facts
from ..kernel.solver_theorem_certificates import (
    build_theorem_contract,
)
from .existence_certificates import (
    expression_jacobian,
    expression_residual,
    krawczyk_certificate,
)


__all__ = [
    'ProofPipelineCertificate',
    'end_to_end_pipeline_certificate',
]


def _interval_pairs(value: Any) -> list:
    parsed = _rational_bounds(value)
    if parsed is None:
        raise ValueError('pipeline inputs contain an invalid interval vector')
    return [[str(lower), str(upper)] for lower, upper in parsed]


def _center_floats(value: Any) -> list:
    """Return the recorded form center as exact floats for digesting."""
    from fractions import Fraction

    if not isinstance(value, (list, tuple)) or not value:
        raise ValueError('pipeline inputs contain an invalid center')
    try:
        return [float(Fraction(str(item))) for item in value]
    except (ValueError, ZeroDivisionError, OverflowError) as error:
        raise ValueError('pipeline inputs contain an invalid center') from error


@dataclass(frozen=True)
class ProofPipelineCertificate(Certificate):
    """A chain of accepted certificates linked by exact recomputed digests."""

    claim: str = END_TO_END_PIPELINE_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    stage_certificates: Tuple[object, ...] = ()
    stage_inputs_hashes: Tuple[str, ...] = ()
    stage_proof_digests: Tuple[str, ...] = ()
    expression_dag_digest: str = ''
    box_digest: str = ''
    center_digest: str = ''
    jacobian_digest: str = ''
    external_hypotheses: Tuple[str, ...] = ()
    checked_facts: Tuple[str, ...] = ()
    excluded_claims: Tuple[str, ...] = ()
    conclusion: str = ''

    @property
    def is_certified(self) -> bool:
        """True only when every stage and every link is accepted."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent pipeline checker."""
        return check_certificate_by_trusted_base(self)


def end_to_end_pipeline_certificate(expression: object, box: tuple) -> ProofPipelineCertificate:
    """Build a checked chain for ``expression`` on ``box``.

    The solver stage uses the Krawczyk test with the residual and the Jacobian
    derived from the same expression DAG. The theorem contract closes the chain
    but does not turn its external hypotheses into machine-checked theorems.
    """
    normalized_box = tuple(asinterval(bound) for bound in box)
    inclusion = expression_inclusion_certificate(
        expression, normalized_box, normalized_box
    )
    form = centered_form_certificate(expression, normalized_box)
    solver = krawczyk_certificate(
        expression_residual(expression),
        expression_jacobian(expression),
        normalized_box,
    )
    solver_report = solver.check()
    if not solver_report.is_valid or not solver_report.claim_holds:
        raise ValueError('the Krawczyk stage did not produce an accepted proof')
    contract = build_theorem_contract(solver)

    stages = (inclusion, form, solver, contract)
    stage_inputs_hashes = tuple(stage.inputs_hash for stage in stages)
    stage_proof_digests = tuple(canonical_digest(stage.proof) for stage in stages)
    dag_digest = canonical_digest(inclusion.proof['inputs']['dag'])
    box_pairs = _interval_pairs(inclusion.proof['inputs']['inner_box'])
    box_digest = canonical_digest(box_pairs)
    center_digest = canonical_digest(
        [repr(value) for value in _center_floats(form.proof['inputs']['center'])]
    )
    jacobian_pairs = _interval_pairs(form.proof['inputs']['jacobian'])
    jacobian_digest = canonical_digest(jacobian_pairs)

    specification = end_to_end_pipeline_spec_facts()
    inputs: Dict[str, Any] = {
        'stage_claims': list(specification['stage_claims']),
        'stage_inputs_hashes': list(stage_inputs_hashes),
        'stage_proof_digests': list(stage_proof_digests),
        'expression_dag_digest': dag_digest,
        'box_digest': box_digest,
        'center_digest': center_digest,
        'jacobian_digest': jacobian_digest,
        'external_hypotheses': list(specification['external_hypotheses']),
        'checked_facts': list(specification['checked_facts']),
        'excluded_claims': list(specification['excluded_claims']),
        'conclusion': specification['conclusion'],
    }
    certificate = ProofPipelineCertificate(
        claim=END_TO_END_PIPELINE_CLAIM,
        proof={'inputs': inputs},
        inputs_hash=canonical_digest(inputs),
        stage_certificates=stages,
        stage_inputs_hashes=stage_inputs_hashes,
        stage_proof_digests=stage_proof_digests,
        expression_dag_digest=dag_digest,
        box_digest=box_digest,
        center_digest=center_digest,
        jacobian_digest=jacobian_digest,
        external_hypotheses=tuple(specification['external_hypotheses']),
        checked_facts=tuple(specification['checked_facts']),
        excluded_claims=tuple(specification['excluded_claims']),
        conclusion=specification['conclusion'],
    )
    report = certificate.check()
    if not report.is_valid or not report.claim_holds:
        raise ValueError('the end-to-end pipeline was rejected: ' + '; '.join(report.errors))
    return certificate
