import kernel.KernelMathlib
import kernel.Basic

/-!
Stage 5/6 boundary algebraic core for recorded kernel bridge cases.

The statements below work with finite rational endpoint pairs. They prove that
replacing an exact endpoint pair by an equal declared pair preserves the
rational enclosure test, and that a recorded boolean enclosure flag agreeing
with the declared pair is equivalent to the recomputed rational enclosure.
No claim is made that the observed endpoints were produced by a compiled
binary, that IEEE-754 or Cython semantics were modelled, or that libm, fenv,
compiler flags and extracted C were verified.
-/

namespace IntvalpyKernel

namespace BridgeCaseCore

abbrev EndpointPair := ℚ × ℚ

/-- Endpointwise rational enclosure of an exact pair by an observed pair. -/
abbrev Encloses (observed exact : EndpointPair) : Prop :=
  observed.1 ≤ exact.1 ∧ exact.2 ≤ observed.2

/-- A recorded observation is an ordered endpoint pair. -/
def EndpointPairOrdered (value : EndpointPair) : Prop :=
  value.1 ≤ value.2

/-- The finite case tags accepted by the rational bridge checker. -/
def CaseTagValid (caseKind arithmeticKind operationTag : String) : Prop :=
  (caseKind = "binary" ∧
      (arithmeticKind = "IR" ∨ arithmeticKind = "KR") ∧
      (operationTag = "add" ∨ operationTag = "sub" ∨
        operationTag = "mul" ∨ operationTag = "div")) ∨
    (caseKind = "elementary_function" ∧ arithmeticKind = "" ∧
      (operationTag = "sqrt" ∨ operationTag = "exp" ∨
        operationTag = "log" ∨ operationTag = "sin" ∨
        operationTag = "cos"))

/-- Equality of the declared and recomputed exact endpoints preserves enclosure. -/
theorem bridge_case_exact_match_preserves_enclosure
    (observed exact declaredExact : EndpointPair)
    (exactMatches : declaredExact = exact) :
    Encloses observed declaredExact ↔ Encloses observed exact := by
  rw [exactMatches]

/-- A binary case tag can only declare IR or KR arithmetic. -/
theorem bridge_case_binary_arithmetic_tag_is_ir_or_kr
    (arithmeticKind operationTag : String)
    (tag : CaseTagValid "binary" arithmeticKind operationTag) :
    arithmeticKind = "IR" ∨ arithmeticKind = "KR" := by
  rcases tag with hbinary | hfunction
  · exact hbinary.2.1
  · simp at hfunction

/-- An elementary-function case tag can only declare a known function. -/
theorem bridge_case_function_tag_is_known
    (operationTag : String)
    (tag : CaseTagValid "elementary_function" "" operationTag) :
    operationTag = "sqrt" ∨ operationTag = "exp" ∨ operationTag = "log" ∨
      operationTag = "sin" ∨ operationTag = "cos" := by
  rcases tag with hbinary | hfunction
  · simp at hbinary
  · exact hfunction.2.2

/-- A matching recorded flag is equivalent to the recomputed rational enclosure. -/
theorem bridge_case_rational_enclosure_core
    (observed exact declaredExact : EndpointPair)
    (exactMatches : declaredExact = exact)
    (_observedOrdered : EndpointPairOrdered observed)
    (enclosureFlag : Bool)
    (flagMatches : enclosureFlag = decide (Encloses observed declaredExact)) :
    enclosureFlag = true ↔ Encloses observed exact := by
  rw [flagMatches, exactMatches]
  simp [Encloses]

/-- One recorded batch entry with its exact and declared rational endpoints. -/
structure CaseRecord where
  observed : EndpointPair
  exact : EndpointPair
  declaredExact : EndpointPair
  enclosureFlag : Bool

/-- A batch entry is internally consistent when its declared data match. -/
def CaseRecordValid (record : CaseRecord) : Prop :=
  record.declaredExact = record.exact ∧
    record.enclosureFlag = decide (Encloses record.observed record.declaredExact)

/-- All recorded batch flags are true iff all recomputed enclosures hold. -/
theorem bridge_case_rational_enclosure_batch_core
    (records : List CaseRecord)
    (valid : ∀ record ∈ records, CaseRecordValid record) :
    (∀ record ∈ records, record.enclosureFlag = true) ↔
      (∀ record ∈ records, Encloses record.observed record.exact) := by
  constructor
  · intro flags record membership
    have recordValid := valid record membership
    have flagTrue := flags record membership
    have decided : decide (Encloses record.observed record.declaredExact) = true := by
      rw [← recordValid.2, flagTrue]
    have enclosedDeclared : Encloses record.observed record.declaredExact := by
      by_contra notEnclosed
      have decidedFalse : decide (Encloses record.observed record.declaredExact) = false := by
        simp [notEnclosed]
      simp [decidedFalse] at decided
    simpa [recordValid.1] using enclosedDeclared
  · intro enclosed entry membership
    have recordValid := valid entry membership
    have enclosedExact := enclosed entry membership
    have enclosedDeclared : Encloses entry.observed entry.declaredExact := by
      simpa [recordValid.1] using enclosedExact
    have decided : decide (Encloses entry.observed entry.declaredExact) = true := by
      simp [enclosedDeclared]
    simpa [recordValid.2] using decided

end BridgeCaseCore

end IntvalpyKernel
