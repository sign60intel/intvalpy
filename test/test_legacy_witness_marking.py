"""Tripwire: witness-only vs proof-carrying marking of solver certificates.

Rule (WP-L4-2): a public is_certified boolean field must never silently
become the verdict of a trusted-base check, and no new certificate class
with such a field may appear without an explicit inventory decision (see
proofs/WP_L4_2_LEGACY_INVENTORY.md). Checker-backed is_certified
properties are pinned separately; converting one into a plain field
(or vice versa) fails loudly here.
"""

import inspect
import unittest

import intvalpy as ip

PINNED_CHECKER_BACKED = frozenset({
    'ExistenceCertificate',
    'ExpressionFormCertificate',
    'ExpressionInclusionCertificate',
    'JanssonGuaranteeCertificate',
    'OettliMembershipCertificate',
    'PreconditioningCertificate',
    'ProofCarryingFormalAECertificate',
    'ProofCarryingKaucherLatticeCertificate',
    'ProofCarryingKaucherLawCertificate',
    'ProofCarryingKaucherZeroDivisorCertificate',
    'ProofCarryingKernelArithmeticCertificate',
    'ProofCarryingKernelBridgeCertificate',
    'ProofCarryingOutwardArithmeticCertificate',
    'ProofCarryingOutwardFunctionCertificate',
    'ProofCarryingRoundingContextCertificate',
    'ProofCarryingSubdivisionGuarantee',
    'ProofPipelineCertificate',
    'RegressionBaselineCertificate',
    'RohnCellCertificate',
    'SolverTheoremContractCertificate',
})

PINNED_PREDICATE_ONLY = frozenset({
    'ComparisonMatrixPropertyResult',
    'HMatrixCertificateResult',
    'HausdorffEnclosureResult',
    'InducedNonsingularityCertificate',
    'IntervalContinuityResult',
    'IntervalMMatrixResult',
    'IntervalMetricPropertiesResult',
    'KaucherAbsoluteValueResult',
    'KaucherDistributivityResult',
    'MMatrixWitnessResult',
    'MatrixNormAxiomResult',
    'MultimetricLipschitzResult',
    'NestedIntervalResult',
    'SchultzIterationResult',
    'VectorNormAxiomResult',
})

PINNED_PLAIN_FLAG = frozenset({
    'AeOptimalBoundCertificate',
    'AffineLinkResult',
    'BaseEstimatorCertificate',
    'BeckBoxResult',
    'BeckNickelVertexResult',
    'BranchAndBoundPhiResult',
    'CoarseEmptinessResult',
    'ConnectedSolutionSamplesResult',
    'ConstraintPropagationResult',
    'ContinuousIntervalResult',
    'ControlledMidpointResult',
    'ControlledOrthantEmptinessResult',
    'CoordinateSectionResult',
    'DerivativeSignCertificate',
    'DerivativeWeightedSplitCertificate',
    'DiscardRecordCertificate',
    'ExtremalInequalityResult',
    'FormalEnclosureCertificate',
    'FormalHullCertificate',
    'FormalIntersectionResult',
    'FullRankBoundResult',
    'GaussSeidelBoundCertificate',
    'GeneralizedGaussSeidelCertificate',
    'GlobalZeroBranchResult',
    'GrayCodeEnumerationResult',
    'GridInflationResult',
    'HBRKravchikComparison',
    'HMatrixBoxResult',
    'HansenSenguptaCertificate',
    'InteriorPointResult',
    'InverseMatrixCertificate',
    'InverseMatrixEnclosureResult',
    'JanssonAlternativeResult',
    'JanssonGraphCertificate',
    'KahanDivisionResult',
    'KaucherLatticeLawResult',
    'KaucherMembershipCertificate',
    'KrawczykLinearResult',
    'KrawczykOperatorCertificate',
    'LakeevNoskovResult',
    'LinkedSymmetricSplitCertificate',
    'LinkedSystemSampleResult',
    'LocalEstimatorMonotonicityCertificate',
    'MatrixCorrectionResult',
    'MultiMethodResult',
    'MultivariateNewtonCertificate',
    'NestedSegmentResult',
    'NeumannBoxResult',
    'NonIntervalStateResult',
    'NonlinearExternalCertificate',
    'OmegaLowerBoundCertificate',
    'PContractionResult',
    'ParameterEndpointSplitCertificate',
    'ParametricKrawczykCertificate',
    'PassiveEnumerationCertificate',
    'PhiDerivativeSignResult',
    'PointSplittingResult',
    'PreconditioningExtensionCertificate',
    'PssBranchCertificate',
    'QuantifierMembershipResult',
    'RecognitionFunctionalResult',
    'RightHandSideCorrectionResult',
    'RohnControlCertificate',
    'RohnExtremalCertificate',
    'RohnToleranceResult',
    'ScalarInclusionResult',
    'SignDefiniteBoxCertificate',
    'SubdiffNewtonResult',
    'SymmetricEndpointResult',
    'Table6_7RefinementResult',
    'ToleranceBoundednessResult',
    'ToleranceBoxRadiusResult',
    'ToleranceFunctionalResult',
    'ToleranceMembershipResult',
    'ToleranceRowVertexResult',
    'TwinArithmeticResult',
    'TwinMembershipResult',
    'UnboundedDirectionResult',
    'UnivariateNewtonCertificate',
})

# Solver theorems and their base certificates must stay checker-backed.
# (Hansen–Sengupta is deliberately witness-only and lives in the plain set.)
SOLVER_PROOF_CARRYING = (
    ip.PreconditioningCertificate,
    ip.ExistenceCertificate,
    ip.OettliMembershipCertificate,
    ip.RohnCellCertificate,
    ip.JanssonGuaranteeCertificate,
    ip.ProofCarryingSubdivisionGuarantee,
    ip.ProofCarryingFormalAECertificate,
    ip.SolverTheoremContractCertificate,
    ip.ProofPipelineCertificate,
)


def _walk_certificate_classes():
    """Yield (name, class) over the public intvalpy namespace tree."""
    seen = set()
    found = {}

    def visit(obj, depth):
        if depth < 0 or id(obj) in seen:
            return
        seen.add(id(obj))
        try:
            names = list(vars(obj).keys())
        except TypeError:
            return
        for name in names:
            if name.startswith('_'):
                continue
            try:
                value = getattr(obj, name)
            except Exception:  # noqa: BLE001 - introspection must not fail
                continue
            if inspect.isclass(value) and value.__module__.startswith(
                'intvalpy.'
            ):
                found.setdefault(value.__name__, value)
            elif inspect.ismodule(value) and value.__name__.startswith(
                'intvalpy.'
            ):
                visit(value, depth - 1)

    visit(ip, 4)
    return found


def _backing_of(cls):
    """Classify is_certified as property, plain field, or absent."""
    for klass in cls.__mro__:
        defined = klass.__dict__.get('is_certified')
        if isinstance(defined, property):
            return 'property'
        if 'is_certified' in klass.__dict__.get('__annotations__', {}):
            return 'field'
    return 'absent'


class LegacyWitnessMarkingTripwire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.classes = _walk_certificate_classes()

    def test_plain_flag_set_is_frozen(self):
        flagged = frozenset(
            name
            for name, cls in self.classes.items()
            if _backing_of(cls) == 'field'
        )
        self.assertEqual(flagged, PINNED_PLAIN_FLAG)

    def test_property_set_is_frozen(self):
        propertied = frozenset(
            name
            for name, cls in self.classes.items()
            if _backing_of(cls) == 'property'
        )
        self.assertEqual(propertied, PINNED_CHECKER_BACKED | PINNED_PREDICATE_ONLY)

    def test_checker_backed_properties_call_the_trusted_base(self):
        for name in sorted(PINNED_CHECKER_BACKED):
            with self.subTest(certificate=name):
                cls = self.classes[name]
                prop = None
                for klass in cls.__mro__:
                    candidate = klass.__dict__.get('is_certified')
                    if isinstance(candidate, property):
                        prop = candidate
                        break
                self.assertIsNotNone(prop, name)
                code_names = getattr(prop.fget.__code__, 'co_names', ())
                self.assertTrue(
                    'check_certificate_by_trusted_base' in code_names
                    or 'check' in code_names,
                    name,
                )

    def test_solver_families_are_checker_backed(self):
        for cls in SOLVER_PROOF_CARRYING:
            with self.subTest(certificate=cls.__name__):
                self.assertIsInstance(
                    inspect.getattr_static(cls, 'is_certified'), property
                )

    def test_hansen_sengupta_stays_witness_only(self):
        self.assertIn('HansenSenguptaCertificate', PINNED_PLAIN_FLAG)
        self.assertNotIn('HansenSenguptaCertificate', PINNED_CHECKER_BACKED)
        self.assertNotIn('HansenSenguptaCertificate', PINNED_PREDICATE_ONLY)

    def test_plain_flag_classes_carry_no_claim(self):
        for name in sorted(PINNED_PLAIN_FLAG):
            with self.subTest(certificate=name):
                cls = self.classes[name]
                self.assertFalse(hasattr(cls, 'claim'), name)


if __name__ == '__main__':
    unittest.main()
