import kernel.DecoratedMulBoundary

/-!
Stage 2 slice: the empty/NaI/decoration boundary policy for the exact rational
Kaucher sum. The state model and decoration minimum rule are shared with the
multiplication boundary slice. An `ILL` decoration or NaI produces NaI;
otherwise an empty operand produces empty; otherwise the result is the exact
rational `add` with the minimum input decoration. This is addition only: no
other decorated operations, exception flags, floating-point execution or
compiled conformance are claimed.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- Boundary policy for the rational Kaucher sum. -/
def decAdd : DecoratedInterval → DecoratedInterval → DecoratedInterval
  | .finite left left_dec, .finite right right_dec =>
      if left_dec = Decoration.ILL ∨ right_dec = Decoration.ILL then
        .nai
      else
        .finite (add left right) (decorationMin left_dec right_dec)
  | .finite _ left_dec, .empty =>
      if left_dec = Decoration.ILL then .nai else .empty
  | .finite _ _, .nai => .nai
  | .empty, .finite _ right_dec =>
      if right_dec = Decoration.ILL then .nai else .empty
  | .empty, .empty => .empty
  | .empty, .nai => .nai
  | .nai, _ => .nai

/-- The exact empty/NaI/decoration boundary laws for addition. -/
theorem decorated_add_boundary_policy (right : DecoratedInterval) :
    decAdd .empty right = (if hasIll right then .nai else .empty) ∧
    decAdd right .empty = (if hasIll right then .nai else .empty) ∧
    decAdd .nai right = .nai ∧
    decAdd right .nai = .nai ∧
    (∀ (left right : Interval) (left_dec right_dec : Decoration),
      left_dec ≠ Decoration.ILL → right_dec ≠ Decoration.ILL →
        decAdd (.finite left left_dec) (.finite right right_dec) =
          .finite (add left right) (decorationMin left_dec right_dec)) ∧
    (∀ (interval : Interval) (decoration : Decoration),
      decoration ≠ Decoration.ILL →
        decAdd (.finite interval decoration) .empty = .empty) ∧
    (∀ (interval : Interval) (decoration : Decoration),
      decoration ≠ Decoration.ILL →
        decAdd .empty (.finite interval decoration) = .empty) := by
  constructor
  · rcases right with ⟨interval, decoration⟩ | ⟨⟩ | ⟨⟩ <;>
      simp [decAdd, hasIll]
  constructor
  · rcases right with ⟨interval, decoration⟩ | ⟨⟩ | ⟨⟩ <;>
      simp [decAdd, hasIll]
  constructor
  · rcases right with ⟨interval, decoration⟩ | ⟨⟩ | ⟨⟩ <;>
      simp [decAdd]
  constructor
  · rcases right with ⟨interval, decoration⟩ | ⟨⟩ | ⟨⟩ <;>
      simp [decAdd]
  constructor
  · intro left right left_dec right_dec hleft hright
    simp [decAdd, hleft, hright]
  constructor
  · intro interval decoration hdec
    simp [decAdd, hdec]
  · intro interval decoration hdec
    simp [decAdd, hdec]

end Interval

end IntvalpyKernel
