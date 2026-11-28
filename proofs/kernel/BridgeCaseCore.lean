import Mathlib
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

end BridgeCaseCore

end IntvalpyKernel
