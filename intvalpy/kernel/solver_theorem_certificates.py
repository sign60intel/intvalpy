"""Proof-carrying theorem contracts for verified solver steps.

A theorem contract does not prove analytic mathematics inside the checker. It
binds one already checked solver proof to an explicit statement: the facts that
the checker recomputes, the hypotheses that remain external, and the claims that
are deliberately excluded. The independent checker accepts the contract only
when its base proof is accepted by the corresponding proof checker.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Optional, Tuple

from .proof_carrying import CERTIFICATE_CHECKER_VERSION
from .proof_carrying import PRECONDITIONING_CLAIM
from .proof_carrying import EXISTENCE_UNIQUENESS_CLAIM
from .proof_carrying import OETTLI_MEMBERSHIP_CLAIM
from .proof_carrying import ORTHANT_CELL_CLAIM
from .proof_carrying import CELL_ENUMERATION_CLAIM
from .proof_carrying import SUBDIVISION_BOUNDS_CLAIM
from .proof_carrying import FORMAL_AE_INNER_CLAIM
from .proof_carrying import FORMAL_AE_MAXIMALITY_CLAIM
from .proof_carrying import PRECONDITIONING_THEOREM_CLAIM
from .proof_carrying import EXISTENCE_THEOREM_CLAIM
from .proof_carrying import OETTLI_THEOREM_CLAIM
from .proof_carrying import ROHN_THEOREM_CLAIM
from .proof_carrying import JANSSON_THEOREM_CLAIM
from .proof_carrying import SUBDIVISION_THEOREM_CLAIM
from .proof_carrying import FORMAL_AE_INNER_THEOREM_CLAIM
from .proof_carrying import FORMAL_AE_MAXIMALITY_THEOREM_CLAIM
from .proof_carrying import Certificate, CertificateCheck, canonical_digest
from .proof_carrying import check_solver_theorem_contract_proof
from .proof_carrying import check_certificate_by_trusted_base
from .proof_carrying import solver_theorem_contract_facts


__all__ = [
    'SolverTheoremContractCertificate',
    'build_theorem_contract',
    'theorem_contract_for',
    'preconditioning_theorem_certificate',
    'krawczyk_uniqueness_theorem_certificate',
    'oettli_membership_theorem_certificate',
    'rohn_cell_feasibility_theorem_certificate',
    'jansson_guarantee_theorem_certificate',
    'subdivision_guarantee_theorem_certificate',
    'formal_ae_inner_theorem_certificate',
    'formal_ae_maximality_theorem_certificate',
]


@dataclass(frozen=True)
class SolverTheoremContractCertificate(Certificate):
    """A checked solver proof joined to an explicit theorem statement."""

    claim: str = ''
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''
    theorem_name: str = ''
    base_claim: str = ''
    base_inputs_hash: str = ''
    base_checker_version: str = ''
    base_proof_digest: str = ''
    external_hypotheses: Tuple[str, ...] = ()
    checked_facts: Tuple[str, ...] = ()
    excluded_claims: Tuple[str, ...] = ()
    conclusion: str = ''
    base_certificate: object = None

    @property
    def is_certified(self) -> bool:
        """True only when the base proof and the theorem statement are accepted."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent theorem contract checker."""
        return check_certificate_by_trusted_base(self)


def _build_solver_theorem_contract_certificate(
    base_certificate: object,
    claim: str,
    extra_inputs: Optional[dict] = None,
) -> SolverTheoremContractCertificate:
    specification = solver_theorem_contract_facts(claim)
    if specification is None:
        raise ValueError(f'unknown solver theorem claim: {claim}')
    if getattr(base_certificate, 'claim', None) != specification['base_claim']:
        raise ValueError('base certificate claim does not match the theorem')
    base_inputs_hash = getattr(base_certificate, 'inputs_hash', None)
    if not isinstance(base_inputs_hash, str) or not base_inputs_hash:
        raise ValueError('base certificate has no valid inputs hash')
    base_checker_version = getattr(base_certificate, 'checker_version', None)
    if not isinstance(base_checker_version, str) or not base_checker_version:
        raise ValueError('base certificate has no valid checker version')
    try:
        base_proof_digest = canonical_digest(
            getattr(base_certificate, 'proof', None)
        )
    except (TypeError, ValueError) as exc:
        raise ValueError('base certificate proof cannot be canonicalized') from exc

    inputs = {
        'theorem_name': specification['theorem_name'],
        'base_claim': specification['base_claim'],
        'base_inputs_hash': base_inputs_hash,
        'base_checker_version': base_checker_version,
        'base_proof_digest': base_proof_digest,
        'external_hypotheses': list(specification['external_hypotheses']),
        'checked_facts': list(specification['checked_facts']),
        'excluded_claims': list(specification['excluded_claims']),
        'conclusion': specification['conclusion'],
    }
    if extra_inputs is not None:
        if not isinstance(extra_inputs, dict):
            raise ValueError('extra theorem contract inputs must be a dictionary')
        inputs.update(extra_inputs)
    return SolverTheoremContractCertificate(
        claim=claim,
        proof={'inputs': inputs},
        checker_version=CERTIFICATE_CHECKER_VERSION,
        inputs_hash=canonical_digest(inputs),
        theorem_name=specification['theorem_name'],
        base_claim=specification['base_claim'],
        base_inputs_hash=base_inputs_hash,
        base_checker_version=base_checker_version,
        base_proof_digest=base_proof_digest,
        external_hypotheses=tuple(specification['external_hypotheses']),
        checked_facts=tuple(specification['checked_facts']),
        excluded_claims=tuple(specification['excluded_claims']),
        conclusion=specification['conclusion'],
        base_certificate=base_certificate,
    )


def build_theorem_contract(
    base_certificate: object,
) -> SolverTheoremContractCertificate:
    """Build the theorem contract for a solver base certificate.

    Dispatches on the base certificate's claim to the matching theorem
    contract builder (one-to-one by ``_BASE_CLAIM_THEOREM_BUILDERS``).
    Unknown base claims raise :class:`ValueError` instead of reaching the
    checker; a missing or hash-less base is rejected the same way.
    """
    claim = getattr(base_certificate, 'claim', None)
    try:
        builder = _BASE_CLAIM_THEOREM_BUILDERS[claim]
    except (KeyError, TypeError):
        raise ValueError(
            'unknown base claim for a theorem contract: %r' % (claim,)
        ) from None
    return builder(base_certificate)


def theorem_contract_for(result: object) -> SolverTheoremContractCertificate:
    """Build the theorem contract for a live solver result or base proof.

    Accepts either a base certificate itself (its ``claim`` selects the
    theorem contract) or a result envelope carrying one: ``.certificate``
    (for example :class:`PreconditioningResult`) or ``.guarantee`` (for a
    checked-cell enumeration). Anything else raises :class:`ValueError`;
    theorem contracts themselves are rejected because they are not base
    proofs. Verification always happens later in the checker; this function
    only routes.
    """
    if isinstance(result, SolverTheoremContractCertificate):
        raise ValueError(
            'theorem contracts are not base proofs and cannot be wrapped again'
        )
    try:
        candidate = getattr(result, 'claim', None)
        if candidate in _BASE_CLAIM_THEOREM_BUILDERS:
            return build_theorem_contract(result)
        for envelope in ('certificate', 'guarantee'):
            base_certificate = getattr(result, envelope, None)
            if getattr(base_certificate, 'claim', None) in (
                _BASE_CLAIM_THEOREM_BUILDERS
            ):
                return build_theorem_contract(base_certificate)
    except TypeError:
        pass
    raise ValueError(
        'no theorem contract matches this solver result: %r'
        % (type(result).__name__,)
    )


def preconditioning_theorem_certificate(
    base_certificate: object,
    k_step_bounded_vector: Optional[object] = None,
    k_step_count: int = 1,
) -> SolverTheoremContractCertificate:
    """Wrap a preconditioning proof in its §7.5 theorem contract.

    The contract carries a k-step contraction linkage verified from the same
    base exact data (see the ``k_step_contraction_linkage_recomputed`` fact).
    With no explicit vector the canonical instance (x = positive witness,
    k = 1) is used; it replays the Collatz bound through the iterate core
    without claiming any spectral-radius theorem.
    """
    if getattr(base_certificate, 'claim', None) != PRECONDITIONING_CLAIM:
        raise ValueError('base certificate claim does not match the theorem')
    if type(k_step_count) is not int or k_step_count < 0:
        raise ValueError('k-step count must be a nonnegative int')
    if k_step_bounded_vector is None:
        base_proof = getattr(base_certificate, 'proof', None)
        witness = (
            base_proof.get('positive_witness_vector')
            if isinstance(base_proof, dict)
            else None
        )
        if not isinstance(witness, (list, tuple)) or not witness:
            raise ValueError('base certificate has no positive witness vector')
        k_step_bounded_vector = list(witness)
    if not isinstance(k_step_bounded_vector, (list, tuple)):
        raise ValueError('k-step bounded vector must be a list')
    return _build_solver_theorem_contract_certificate(
        base_certificate,
        PRECONDITIONING_THEOREM_CLAIM,
        extra_inputs={
            'k_step_bounded_vector': list(k_step_bounded_vector),
            'k_step_count': k_step_count,
            'k_step_linkage': True,
        },
    )


def _canonical_affine_translation(base_proof: object) -> Tuple[str, ...]:
    """Derive the canonical linkage translation from a Krawczyk base proof.

    Returns ``center + midpoint(residual)`` as exact decimal-free strings
    computed with :class:`Fraction` arithmetic. Raises :class:`ValueError`
    when the base proof lacks finite data.
    """
    base_inputs = (
        base_proof.get('inputs') if isinstance(base_proof, dict) else None
    )
    if not isinstance(base_inputs, dict):
        raise ValueError('base certificate has no proof inputs')
    center_raw = base_inputs.get('center')
    residual_raw = base_inputs.get('residual_center')
    box_raw = base_inputs.get('box')
    if not isinstance(center_raw, (list, tuple)) \
            or not isinstance(residual_raw, (list, tuple)) \
            or not isinstance(box_raw, (list, tuple)):
        raise ValueError('base certificate has no Krawczyk box data')
    dimension = len(box_raw)
    if dimension == 0 or len(center_raw) != dimension \
            or len(residual_raw) != dimension:
        raise ValueError('base certificate box dimensions are inconsistent')
    translation = []
    for index in range(dimension):
        middle_raw = center_raw[index]
        bounds = residual_raw[index]
        if isinstance(middle_raw, bool) \
                or not isinstance(bounds, (list, tuple)) \
                or len(bounds) != 2 \
                or any(isinstance(end, bool) for end in bounds):
            raise ValueError(
                'base certificate residual data is not finite'
            )
        try:
            middle = Fraction(middle_raw)
            lower = Fraction(bounds[0])
            upper = Fraction(bounds[1])
        except (TypeError, ValueError, ZeroDivisionError, ArithmeticError):
            raise ValueError(
                'base certificate residual data is not finite'
            ) from None
        translation.append(str(middle + (lower + upper) / 2))
    return tuple(translation)


def krawczyk_uniqueness_theorem_certificate(
    base_certificate: object,
) -> SolverTheoremContractCertificate:
    """Wrap a Krawczyk proof in its existence and uniqueness theorem contract.

    The contract carries a canonical affine nesting linkage (zero matrix,
    ``center + midpoint(residual)`` translation, base box, one step) verified
    from the same base exact data; see the
    ``affine_nesting_linkage_recomputed`` fact. No fixed-point theorem is
    claimed by the linkage itself.
    """
    translation = _canonical_affine_translation(
        getattr(base_certificate, 'proof', None)
    )
    return _build_solver_theorem_contract_certificate(
        base_certificate,
        EXISTENCE_THEOREM_CLAIM,
        extra_inputs={
            'affine_translation': list(translation),
            'affine_step_count': 1,
            'affine_linkage': True,
        },
    )


def oettli_membership_theorem_certificate(
    base_certificate: object,
) -> SolverTheoremContractCertificate:
    """Wrap an Oettli proof in its characterization theorem contract.

    The contract carries a singleton batch linkage verified from the same
    base exact data (see the ``batch_residual_linkage_recomputed`` fact):
    the membership witness is rechecked through the registered batch core.
    No Oettli converse is claimed by the linkage itself.
    """
    return _build_solver_theorem_contract_certificate(
        base_certificate,
        OETTLI_THEOREM_CLAIM,
        extra_inputs={
            'oettli_batch_linkage': True,
        },
    )


def rohn_cell_feasibility_theorem_certificate(
    base_certificate: object,
) -> SolverTheoremContractCertificate:
    """Wrap a Rohn cell proof in its feasibility theorem contract.

    The contract carries a first-step FM soundness linkage verified from the
    same base exact data through the registered step-soundness checker (see
    the ``fm_step_soundness_linkage_recomputed`` fact). Point witnesses and
    combination-free traces skip the linkage. Multi-step soundness remains
    external.
    """
    return _build_solver_theorem_contract_certificate(
        base_certificate,
        ROHN_THEOREM_CLAIM,
        extra_inputs={
            'fm_step_linkage': True,
            'orthant_oettli_linkage': True,
        },
    )


def jansson_guarantee_theorem_certificate(
    base_certificate: object,
) -> SolverTheoremContractCertificate:
    """Wrap a Jansson proof in its stop-guarantee theorem contract.

    The contract carries a batch linkage over the feasible cell witness
    points verified from the same base exact data through the registered
    Oettli batch core (see the ``cell_points_batch_linkage_recomputed``
    fact). The linkage also recomputes that the processed sign patterns are
    distinct orthant cells and that an exhaustive prefix covers the whole
    orthant enumeration (see ``sign_patterns_distinct_and_in_range`` and
    ``enumeration_completion_recomputed``). Prefixes without feasible
    points skip only the point batch. No characterization claim is made by
    the linkage itself.
    """
    return _build_solver_theorem_contract_certificate(
        base_certificate,
        JANSSON_THEOREM_CLAIM,
        extra_inputs={
            'cell_points_batch_linkage': True,
        },
    )


def subdivision_guarantee_theorem_certificate(
    base_certificate: object,
) -> SolverTheoremContractCertificate:
    """Wrap a PSS/PPS proof in its subdivision guarantee theorem contract.

    The contract carries a history-nesting linkage verified from the same
    base exact data through the registered refinement core wherever the
    stored history is exactly nested (see the
    ``history_nesting_linkage_recomputed`` fact). Histories relying on the
    tolerance slack skip the linkage; the base tolerance check governs
    those. No sequential guarantee beyond recomputation is claimed.
    """
    return _build_solver_theorem_contract_certificate(
        base_certificate,
        SUBDIVISION_THEOREM_CLAIM,
        extra_inputs={
            'history_nesting_linkage': True,
        },
    )


def formal_ae_inner_theorem_certificate(
    base_certificate: object,
) -> SolverTheoremContractCertificate:
    """Wrap a formal AE proof in its inner-estimate theorem contract.

    The contract carries a formal AE core linkage verified from the same
    base exact data through the registered core checker (see the
    ``formal_ae_core_linkage_recomputed`` fact). No characterization,
    quantifier-soundness or maximality claim is made by the linkage itself.
    """
    return _build_solver_theorem_contract_certificate(
        base_certificate,
        FORMAL_AE_INNER_THEOREM_CLAIM,
        extra_inputs={
            'formal_ae_core_linkage': True,
        },
    )


def formal_ae_maximality_theorem_certificate(
    base_certificate: object,
) -> SolverTheoremContractCertificate:
    """Wrap a formal AE proof in its inner-maximality theorem contract.

    The contract carries a formal AE core linkage verified from the same
    base exact data through the registered core checker (see the
    ``formal_ae_core_linkage_recomputed`` fact). No characterization,
    quantifier-soundness or maximality claim is made by the linkage itself.
    """
    return _build_solver_theorem_contract_certificate(
        base_certificate,
        FORMAL_AE_MAXIMALITY_THEOREM_CLAIM,
        extra_inputs={
            'formal_ae_core_linkage': True,
        },
    )


_BASE_CLAIM_THEOREM_BUILDERS = {
    PRECONDITIONING_CLAIM: preconditioning_theorem_certificate,
    EXISTENCE_UNIQUENESS_CLAIM: krawczyk_uniqueness_theorem_certificate,
    OETTLI_MEMBERSHIP_CLAIM: oettli_membership_theorem_certificate,
    ORTHANT_CELL_CLAIM: rohn_cell_feasibility_theorem_certificate,
    CELL_ENUMERATION_CLAIM: jansson_guarantee_theorem_certificate,
    SUBDIVISION_BOUNDS_CLAIM: subdivision_guarantee_theorem_certificate,
    FORMAL_AE_INNER_CLAIM: formal_ae_inner_theorem_certificate,
    FORMAL_AE_MAXIMALITY_CLAIM: formal_ae_maximality_theorem_certificate,
}
