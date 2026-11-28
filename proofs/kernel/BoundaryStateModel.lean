import kernel.DecoratedAddBoundary

/-!
WP-1 boundary state model for the finite rational `IR`/`KR` kernel.

This file does not add a bound claim to the trusted base. It records the state
representation, the decoration/IR projection helpers and the zero-free guarded
division model adopted by `LEVEL3_BOUNDARY_MODEL_ADR.md`.

Coverage by theorem:

| theorem | covered states |
| --- | --- |
| `empty_not_nai` | `empty`, `nai` |
| `hasIll_iff_stateDecoration_ill` | all three states, all five decorations |
| `boundary_state_laws` | all three states, all five decorations |
| `decorationMin_laws` | all five decorations, no interval state |
| `containsZero_eq_false_iff_avoidsZero` | finite endpoint pairs |
| `dec_div_zero_free_law` | finite/finite, zero-free right, non-ILL decorations |
| `dec_div_zero_containing_law` | finite/finite, zero-containing right, non-ILL decorations |
| `dec_div_boundary_laws` | `nai`/`ILL`/`empty` propagation, other operand finite non-ILL |
| `pro_inv_eq_pro_reciprocal` | finite pairs avoiding zero, any properness |
| `one_div_upper_le_one_div_lower_of_proper` | finite proper pairs avoiding zero (helper) |
| `pro_inv_eq_reciprocal_of_proper` | finite proper pairs avoiding zero |

A zero-containing right operand yields `none` only when neither operand is
`nai`, `.finite _ ILL` or `.empty`; it never yields an endpoint result.

It deliberately does not model IEEE-754 flags, binary64, libm or
compiled-kernel conformance.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- Decoration carried by a boundary state. Empty is always `TRV` and `NaI` is
always `ILL`; finite states carry their stored decoration. -/
def stateDecoration : DecoratedInterval → Decoration
  | .finite _ decoration => decoration
  | .empty => Decoration.TRV
  | .nai => Decoration.ILL

/-- Classical IR projection of a boundary state. Finite states keep their
decoration; the two non-interval states are unchanged. -/
def irProject : DecoratedInterval → DecoratedInterval
  | .finite interval decoration => .finite (pro interval) decoration
  | .empty => .empty
  | .nai => .nai

/-- Boolean test: whether the proper projection of a finite pair contains zero. -/
def containsZero (interval : Interval) : Bool :=
  decide ((pro interval).lower ≤ 0 ∧ 0 ≤ (pro interval).upper)

/-- The boolean zero guard is false exactly for pairs avoiding zero. This ties
the `none` branch of guarded division to the absence of `avoidsZero`, so no
zero-containing pair can reach `krDiv`. -/
theorem containsZero_eq_false_iff_avoidsZero (interval : Interval) :
    containsZero interval = false ↔ avoidsZero interval := by
  by_cases lower_pos : 0 < interval.lower <;>
    by_cases upper_pos : 0 < interval.upper <;>
    by_cases lower_neg : interval.lower < 0 <;>
    by_cases upper_neg : interval.upper < 0 <;>
    simp [containsZero, avoidsZero, pro, lower_pos, upper_pos, lower_neg,
      upper_neg]

/-- Guarded decorated division. `none` means "not specified by this finite
rational model", never an interval result and never a claim about `0/0`. -/
def decDivOptional : DecoratedInterval → DecoratedInterval →
    Option DecoratedInterval
  | .nai, _ => some .nai
  | _, .nai => some .nai
  | .finite _ Decoration.ILL, _ => some .nai
  | _, .finite _ Decoration.ILL => some .nai
  | .empty, _ => some .empty
  | _, .empty => some .empty
  | .finite left left_decoration, .finite right right_decoration =>
      if containsZero right then none
      else some (.finite (krDiv left right)
        (decorationMin left_decoration right_decoration))

/-- Empty and NaI are distinct constructors. -/
theorem empty_not_nai :
    (DecoratedInterval.empty : DecoratedInterval) ≠ .nai := by
  decide

/-- The derived decoration functions agree with the existing `hasIll` test. -/
theorem hasIll_iff_stateDecoration_ill (state : DecoratedInterval) :
    hasIll state = true ↔ stateDecoration state = Decoration.ILL := by
  rcases state with ⟨_interval, decoration⟩ | ⟨⟩ | ⟨⟩
  · simp [hasIll, stateDecoration]
  · simp [hasIll, stateDecoration]
  · simp [hasIll, stateDecoration]

/-- Basic laws of the boundary state representation. -/
theorem boundary_state_laws :
    stateDecoration .empty = Decoration.TRV ∧
    stateDecoration .nai = Decoration.ILL ∧
    (∀ interval decoration,
      stateDecoration (.finite interval decoration) = decoration) ∧
    (∀ interval decoration,
      irProject (.finite interval decoration) =
        .finite (pro interval) decoration) ∧
    irProject .empty = .empty ∧ irProject .nai = .nai := by
  constructor
  · rfl
  constructor
  · rfl
  constructor
  · intro interval decoration
    rfl
  constructor
  · intro interval decoration
    rfl
  constructor
  · rfl
  · rfl

/-- The decoration minimum is one of its inputs and never ranks above either. -/
theorem decorationMin_laws (left right : Decoration) :
    (decorationMin left right = left ∨ decorationMin left right = right) ∧
    decorationRank (decorationMin left right) ≤ decorationRank left ∧
    decorationRank (decorationMin left right) ≤ decorationRank right := by
  by_cases hypothesis : decorationRank left ≤ decorationRank right
  · simp [decorationMin, decorationLe, hypothesis]
  · have reversed : decorationRank right ≤ decorationRank left :=
      le_of_not_ge hypothesis
    simp [decorationMin, decorationLe, hypothesis, reversed]

/-- Zero-free finite division is recomputed exactly with the minimum
decoration, provided both input decorations are non-ILL. -/
theorem dec_div_zero_free_law (left right : Interval)
    (left_decoration right_decoration : Decoration)
    (left_not_ill : left_decoration ≠ Decoration.ILL)
    (right_not_ill : right_decoration ≠ Decoration.ILL)
    (right_not_zero : containsZero right = false) :
    decDivOptional (.finite left left_decoration)
        (.finite right right_decoration) =
      some (.finite (krDiv left right)
        (decorationMin left_decoration right_decoration)) := by
  simp [decDivOptional, right_not_zero]

/-- A zero-containing denominator is rejected before `krDiv` is evaluated. -/
theorem dec_div_zero_containing_law (left right : Interval)
    (left_decoration right_decoration : Decoration)
    (left_not_ill : left_decoration ≠ Decoration.ILL)
    (right_not_ill : right_decoration ≠ Decoration.ILL)
    (right_zero : containsZero right = true) :
    decDivOptional (.finite left left_decoration)
        (.finite right right_decoration) = none := by
  simp [decDivOptional, right_zero]

/-- NaI, ILL and empty propagation for guarded division. -/
theorem dec_div_boundary_laws (interval : Interval) (decoration : Decoration)
    (decoration_not_ill : decoration ≠ Decoration.ILL) :
    decDivOptional .nai (.finite interval decoration) = some .nai ∧
    decDivOptional (.finite interval decoration) .nai = some .nai ∧
    decDivOptional .empty (.finite interval decoration) = some .empty ∧
    decDivOptional (.finite interval decoration) .empty = some .empty ∧
    decDivOptional (.finite interval Decoration.ILL)
        (.finite interval decoration) = some .nai ∧
    decDivOptional (.finite interval decoration)
        (.finite interval Decoration.ILL) = some .nai := by
  by_cases decoration_ill : decoration = Decoration.ILL
  · exfalso
    exact decoration_not_ill decoration_ill
  · simp [decDivOptional, decoration_ill]

/-- KR inverse and its dual reciprocal have the same IR projection. -/
theorem pro_inv_eq_pro_reciprocal (interval : Interval) (h : avoidsZero interval) :
    pro (inv interval h) = pro (reciprocal interval) := by
  simp [pro, inv, reciprocal, min_comm, max_comm]

/-- Reciprocals reverse endpoint order for a proper zero-free pair. -/
private theorem one_div_upper_le_one_div_lower_of_proper (interval : Interval)
    (proper : IsProper interval) (h : avoidsZero interval) :
    1 / interval.upper ≤ 1 / interval.lower := by
  change interval.lower ≤ interval.upper at proper
  rcases h with ⟨lower_pos, upper_pos⟩ | ⟨lower_neg, upper_neg⟩
  · exact one_div_le_one_div_of_le lower_pos proper
  · have neg_upper_pos : 0 < -interval.upper := by linarith
    have neg_upper_le_neg_lower : -interval.upper ≤ -interval.lower := by linarith
    have reciprocal_le : 1 / (-interval.lower) ≤ 1 / (-interval.upper) :=
      one_div_le_one_div_of_le neg_upper_pos neg_upper_le_neg_lower
    rw [one_div, one_div]
    rw [one_div, one_div, inv_neg, inv_neg] at reciprocal_le
    linarith

/-- For a proper zero-free pair the KR inverse itself is the dual reciprocal
after proper projection. The proper hypothesis is essential: it fails for
improper pairs such as `[2,1]`. -/
theorem pro_inv_eq_reciprocal_of_proper (interval : Interval)
    (proper : IsProper interval) (h : avoidsZero interval) :
    pro (inv interval h) = reciprocal interval := by
  ext <;> simpa [pro, inv, reciprocal, one_div] using
    (one_div_upper_le_one_div_lower_of_proper interval proper h)

end Interval

end IntvalpyKernel
