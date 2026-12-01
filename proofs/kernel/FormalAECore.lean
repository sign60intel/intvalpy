import kernel.KernelMathlib
import kernel.Basic

/-!
Stage 6 algebraic core for the formal AE residual and maximality columns.

The machine-checked statements work with an already-derived characteristic
matrix and right-hand side over finite rational Kaucher intervals. They prove
that a componentwise zero residual is equivalent to the exact formal equation,
and that the deterministic four-tag column classification of §11.4.2 only
returns a tag whose algebraic condition actually holds. No claim is made about
AE solution-set inclusion, maximal inner estimates of solution sets, quantifier
semantics, compiled arithmetic or floating-point conformance.
-/

namespace IntvalpyKernel

namespace FormalAECore

open _root_.IntvalpyKernel.Interval
open BigOperators

set_option maxHeartbeats 800000

abbrev Matrix (m n : Nat) := Fin m → Fin n → Interval
abbrev Vector (n : Nat) := Fin n → Interval

/-- Endpointwise rational Kaucher matrix-vector product. -/
def productAt {m n : Nat} (A : Matrix m n) (x : Vector n) (i : Fin m) :
    Interval :=
  { lower := ∑ j, (krMul (A i j) (x j)).lower,
    upper := ∑ j, (krMul (A i j) (x j)).upper }

/-- The two exact absolute endpoint residuals of one formal equation. -/
def residualAt {m n : Nat} (A : Matrix m n) (x : Vector n) (b : Vector m)
    (i : Fin m) : ℚ × ℚ :=
  (abs ((productAt A x i).lower - (b i).lower),
    abs ((productAt A x i).upper - (b i).upper))

/-- Exact equality of one formal equation endpoint pair. -/
def rowFormal {m n : Nat} (A : Matrix m n) (x : Vector n) (b : Vector m)
    (i : Fin m) : Prop :=
  (productAt A x i).lower = (b i).lower ∧
    (productAt A x i).upper = (b i).upper

/-- A componentwise zero residual is equivalent to the exact formal equation. -/
theorem residual_zero_iff_row_formal {m n : Nat} (A : Matrix m n)
    (x : Vector n) (b : Vector m) (i : Fin m) :
    residualAt A x b i = (0, 0) ↔ rowFormal A x b i := by
  constructor
  · intro h
    constructor
    · have hlower : abs ((productAt A x i).lower - (b i).lower) = 0 := by
        have hfirst := congrArg Prod.fst h
        simpa [residualAt] using hfirst
      exact sub_eq_zero.mp (abs_eq_zero.mp hlower)
    · have hupper : abs ((productAt A x i).upper - (b i).upper) = 0 := by
        have hsecond := congrArg Prod.snd h
        simpa [residualAt] using hsecond
      exact sub_eq_zero.mp (abs_eq_zero.mp hupper)
  · intro h
    rcases h with ⟨hlower, hupper⟩
    simp [residualAt, hlower, hupper]

/-- Every component of the formal solution is a proper interval. -/
def solutionProper {n : Nat} (x : Vector n) : Prop :=
  ∀ k, IsProper (x k)

/-- Kaucher projection of an interval contains zero. -/
def containsZero (value : Interval) : Prop :=
  min value.lower value.upper ≤ 0 ∧ 0 ≤ max value.lower value.upper

/-- `[0,0] ⊂ value` in the Kaucher inclusion order. -/
def zeroProperSubset (value : Interval) : Prop :=
  value.lower ≤ 0 ∧ 0 ≤ value.upper ∧
    (value.lower < 0 ∨ 0 < value.upper)

/-- `value ⊂ [0,0]` in the Kaucher inclusion order. -/
def properSubsetOfZero (value : Interval) : Prop :=
  0 ≤ value.lower ∧ value.upper ≤ 0 ∧
    (0 < value.lower ∨ value.upper < 0)

/-- Raczek relative narrowness for a nonzero proper-interval value. -/
def relativeNarrowness (value : Interval) : ℚ :=
  if abs value.lower ≤ abs value.upper then
    value.lower / value.upper
  else
    value.upper / value.lower

inductive ColumnTag where
  | zeroFree
  | oppositeSigns
  | singletonZero
  | narrowness
  deriving DecidableEq

/-- Condition (i) of theorem 11.4.2. -/
def hasZeroFreeColumn {m n : Nat} (A : Matrix m n) (k : Fin n) : Prop :=
  ∃ l, ¬ containsZero (A l k)

/-- Condition (ii) of theorem 11.4.2. -/
def hasOppositeColumn {m n : Nat} (A : Matrix m n) (x : Vector n)
    (k : Fin n) : Prop :=
  IsProper (x k) ∧ ¬ containsZero (x k) ∧
    (∃ l, zeroProperSubset (A l k)) ∧
    (∃ r, properSubsetOfZero (A r k))

/-- Condition (iii) of theorem 11.4.2. -/
def hasSingletonColumn {m n : Nat} (A : Matrix m n) (x : Vector n)
    (k : Fin n) : Prop :=
  IsProper (x k) ∧ x k = zeroInterval ∧
    ∃ l, zeroProperSubset (A l k)

/-- Condition (iv) of theorem 11.4.2. -/
def hasNarrownessColumn {m n : Nat} (A : Matrix m n) (x : Vector n)
    (k : Fin n) : Prop :=
  IsProper (x k) ∧ zeroProperSubset (x k) ∧
    ∃ l, zeroProperSubset (A l k) ∧
      relativeNarrowness (A l k) ≥ relativeNarrowness (x k)

/-- At least one maximality condition is satisfied by one column. -/
def columnMaximalityHolds {m n : Nat} (A : Matrix m n) (x : Vector n)
    (k : Fin n) : Prop :=
  hasZeroFreeColumn A k ∨ hasOppositeColumn A x k ∨
    hasSingletonColumn A x k ∨ hasNarrownessColumn A x k

/-- The algebraic proposition carried by a column tag. -/
def tagHolds {m n : Nat} (A : Matrix m n) (x : Vector n) (k : Fin n)
    (tag : ColumnTag) : Prop :=
  match tag with
  | ColumnTag.zeroFree => hasZeroFreeColumn A k
  | ColumnTag.oppositeSigns => hasOppositeColumn A x k
  | ColumnTag.singletonZero => hasSingletonColumn A x k
  | ColumnTag.narrowness => hasNarrownessColumn A x k

/-- The deterministic priority classification recomputed by the Python checker. -/
noncomputable def classifyColumn {m n : Nat} (A : Matrix m n) (x : Vector n)
    (k : Fin n) : Option ColumnTag := by
  classical
  exact
    if hasZeroFreeColumn A k then
      some ColumnTag.zeroFree
    else if hasOppositeColumn A x k then
      some ColumnTag.oppositeSigns
    else if hasSingletonColumn A x k then
      some ColumnTag.singletonZero
    else if hasNarrownessColumn A x k then
      some ColumnTag.narrowness
    else
      none

theorem classifyColumn_zeroFree_iff {m n : Nat} (A : Matrix m n)
    (x : Vector n) (k : Fin n) :
    classifyColumn A x k = some ColumnTag.zeroFree ↔ hasZeroFreeColumn A k := by
  unfold classifyColumn
  by_cases hzero : hasZeroFreeColumn A k
  · simp [hzero]
  · by_cases hopposite : hasOppositeColumn A x k
    · simp [hzero, hopposite]
    · by_cases hsingle : hasSingletonColumn A x k
      · simp [hzero, hopposite, hsingle]
      · by_cases hnarrow : hasNarrownessColumn A x k <;>
          simp [hzero, hopposite, hsingle, hnarrow]

theorem classifyColumn_oppositeSigns_iff {m n : Nat} (A : Matrix m n)
    (x : Vector n) (k : Fin n) :
    classifyColumn A x k = some ColumnTag.oppositeSigns ↔
      ¬ hasZeroFreeColumn A k ∧ hasOppositeColumn A x k := by
  unfold classifyColumn
  by_cases hzero : hasZeroFreeColumn A k
  · simp [hzero]
  · by_cases hopposite : hasOppositeColumn A x k
    · simp [hzero, hopposite]
    · by_cases hsingle : hasSingletonColumn A x k
      · simp [hzero, hopposite, hsingle]
      · by_cases hnarrow : hasNarrownessColumn A x k <;>
          simp [hzero, hopposite, hsingle, hnarrow]

theorem classifyColumn_singletonZero_iff {m n : Nat} (A : Matrix m n)
    (x : Vector n) (k : Fin n) :
    classifyColumn A x k = some ColumnTag.singletonZero ↔
      ¬ hasZeroFreeColumn A k ∧ ¬ hasOppositeColumn A x k ∧
        hasSingletonColumn A x k := by
  unfold classifyColumn
  by_cases hzero : hasZeroFreeColumn A k
  · simp [hzero]
  · by_cases hopposite : hasOppositeColumn A x k
    · simp [hzero, hopposite]
    · by_cases hsingle : hasSingletonColumn A x k <;> simp [hzero, hopposite, hsingle]

theorem classifyColumn_narrowness_iff {m n : Nat} (A : Matrix m n)
    (x : Vector n) (k : Fin n) :
    classifyColumn A x k = some ColumnTag.narrowness ↔
      ¬ hasZeroFreeColumn A k ∧ ¬ hasOppositeColumn A x k ∧
        ¬ hasSingletonColumn A x k ∧ hasNarrownessColumn A x k := by
  unfold classifyColumn
  by_cases hzero : hasZeroFreeColumn A k
  · simp [hzero]
  · by_cases hopposite : hasOppositeColumn A x k
    · simp [hzero, hopposite]
    · by_cases hsingle : hasSingletonColumn A x k
      · simp [hzero, hopposite, hsingle]
      · by_cases hnarrow : hasNarrownessColumn A x k <;>
          simp [hzero, hopposite, hsingle, hnarrow]

/-- Every tag returned by the classifier carries its algebraic condition. -/
theorem classifyColumn_tag_sound {m n : Nat} (A : Matrix m n) (x : Vector n)
    (k : Fin n) {tag : ColumnTag}
    (h : classifyColumn A x k = some tag) :
    tagHolds A x k tag := by
  cases tag
  · exact (classifyColumn_zeroFree_iff A x k).mp h
  · exact (classifyColumn_oppositeSigns_iff A x k).mp h |>.2
  · exact (classifyColumn_singletonZero_iff A x k).mp h |>.2 |>.2
  · exact (classifyColumn_narrowness_iff A x k).mp h |>.2 |>.2 |>.2

/-- A carried tag implies at least one §11.4.2 maximality condition. -/
theorem tagHolds_column_maximality {m n : Nat} (A : Matrix m n) (x : Vector n)
    (k : Fin n) {tag : ColumnTag} (h : tagHolds A x k tag) :
    columnMaximalityHolds A x k := by
  cases tag
  · exact Or.inl h
  · exact Or.inr (Or.inl h)
  · exact Or.inr (Or.inr (Or.inl h))
  · exact Or.inr (Or.inr (Or.inr h))

/-- Combined algebraic core: zero residual, proper solution and column tags.
    This does not prove that the box is an inner estimate or maximal estimate
    of an AE solution set. -/
theorem formal_ae_inner_maximality_core {m n : Nat}
    [Nonempty (Fin m)] [Nonempty (Fin n)]
    (A : Matrix m n) (x : Vector n) (b : Vector m)
    (hresidual : ∀ i, residualAt A x b i = (0, 0))
    (hproper : solutionProper x)
    (htags : ∀ k, ∃ tag, classifyColumn A x k = some tag) :
    (∀ i, rowFormal A x b i) ∧ solutionProper x ∧
      ∀ k, columnMaximalityHolds A x k := by
  refine ⟨?_, hproper, ?_⟩
  · intro i
    exact (residual_zero_iff_row_formal A x b i).mp (hresidual i)
  · intro k
    rcases htags k with ⟨tag, htag⟩
    exact tagHolds_column_maximality A x k
      (classifyColumn_tag_sound A x k htag)

end FormalAECore
end IntvalpyKernel
