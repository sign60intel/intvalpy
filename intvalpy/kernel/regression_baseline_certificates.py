"""Machine-checkable audit of recorded Stage 5 regression observations.

This certificate does not prove the compiled kernel. It audits supplied
report-shaped observations and lets the independent trusted base recompute their
rational reference endpoints, check enclosure and verify that the oracle
non-claims were preserved. The origin of the observations is an external
hypothesis, not a fact enforced by the builder. A conformance conclusion is
deliberately outside the claim.
"""

from dataclasses import dataclass
from typing import Any, Dict, Iterable, Tuple

from .proof_carrying import CERTIFICATE_CHECKER_VERSION
from .proof_carrying import REGRESSION_BASELINE_CLAIM
from .proof_carrying import Certificate, CertificateCheck, canonical_digest
from .proof_carrying import check_certificate_by_trusted_base
from .proof_carrying import regression_baseline_spec_facts
from .stage5_regression_oracle import ORACLE_NON_CLAIMS, Stage5RegressionReport


__all__ = [
    'RegressionBaselineCertificate',
    'regression_baseline_certificate',
]


@dataclass(frozen=True)
class RegressionBaselineCertificate(Certificate):
    """A trusted-base decision over a recorded regression-observation batch."""

    claim: str = REGRESSION_BASELINE_CLAIM
    proof: object = None
    checker_version: str = CERTIFICATE_CHECKER_VERSION
    inputs_hash: str = ''

    @property
    def is_certified(self) -> bool:
        """True only when the independent checker accepts every observation."""
        report = self.check()
        return report.is_valid and report.claim_holds

    def check(self) -> CertificateCheck:
        """Return the report of the independent trusted-base checker."""
        return check_certificate_by_trusted_base(self)


def _serialize_observation(
    report: Stage5RegressionReport,
) -> Dict[str, Any]:
    """Convert one oracle report into canonical, checker-friendly inputs."""
    case = report.case
    exact_value = case.exact_value
    return {
        'operation': report.operation,
        'unit_den': case.reference_format.unit_den,
        'steps': case.reference_format.steps,
        'numerator': exact_value.numerator,
        'denominator': exact_value.denominator,
        'reference_down': str(report.reference_down),
        'reference_up': str(report.reference_up),
        'kernel_down': repr(report.kernel_down),
        'kernel_up': repr(report.kernel_up),
        'is_on_quantum_grid': report.is_on_quantum_grid,
        'matches': report.matches,
        'is_enclosed': report.is_enclosed,
    }


def regression_baseline_certificate(
    reports: Iterable[Stage5RegressionReport],
) -> RegressionBaselineCertificate:
    """Validate supplied report-shaped observations through the trusted base.

    Only field shapes and values are checked here; provenance remains an
    external hypothesis and is not attested by this builder.
    """
    recorded_reports = tuple(reports)
    serialized = tuple(
        _serialize_observation(report)
        for report in recorded_reports
        if isinstance(report, Stage5RegressionReport)
    )
    if not serialized or len(serialized) != len(recorded_reports):
        raise ValueError('every baseline input must be a Stage5RegressionReport')
    specification = regression_baseline_spec_facts()
    inputs: Dict[str, Any] = {
        'observations': list(serialized),
        'oracle_non_claims': list(ORACLE_NON_CLAIMS),
    }
    certificate = RegressionBaselineCertificate(
        proof={'inputs': inputs},
        inputs_hash=canonical_digest(inputs),
    )
    report = certificate.check()
    if not report.is_valid or not report.claim_holds:
        raise ValueError(
            'regression baseline was rejected: ' + '; '.join(report.errors)
        )
    return certificate
