import kernel.Basic

/-!
Stage 2 slice: a finite rational model of empty, NaI and IEEE 1788-style
decorations for the Kaucher product.

Empty and NaI are explicit states, distinct from every finite endpoint pair.
A finite state carries one of five decorations ordered from `ILL` to `COM`.
The boundary policy for multiplication is: an `ILL` decoration or NaI produces
NaI; otherwise an empty operand produces empty; otherwise the finite product and
the minimum of the two input decorations are used. This is a finite rational
boundary policy only. It does not cover other operations, exception flags,
floating-point execution or compiled-kernel conformance.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- The five IEEE 1788 decorations used by the finite rational model. -/
inductive Decoration where
  | ILL | TRV | DEF | DAC | COM
deriving DecidableEq

/-- Numeric rank used by the decoration minimum rule. -/
def decorationRank : Decoration → Nat
  | Decoration.ILL => 0
  | Decoration.TRV => 1
  | Decoration.DEF => 2
  | Decoration.DAC => 3
  | Decoration.COM => 4

/-- Weaker-or-equal decoration order. -/
def decorationLe (left right : Decoration) : Prop :=
  decorationRank left ≤ decorationRank right

instance decorationLe_decidable (left right : Decoration) :
    Decidable (decorationLe left right) :=
  inferInstanceAs (Decidable (decorationRank left ≤ decorationRank right))

/-- The weaker of two decorations. -/
def decorationMin (left right : Decoration) : Decoration :=
  if decorationLe left right then left else right

/-- A finite endpoint pair with a decoration, or one of the two explicit
non-interval states. -/
inductive DecoratedInterval where
  | finite : Interval → Decoration → DecoratedInterval
  | empty : DecoratedInterval
  | nai : DecoratedInterval
deriving DecidableEq

/-- Whether a decorated state carries the invalid decoration. -/
def hasIll : DecoratedInterval → Bool
  | .nai => true
  | .empty => false
  | .finite _ decoration => decoration == Decoration.ILL

/-- Boundary policy for the rational Kaucher product. -/
def decMul : DecoratedInterval → DecoratedInterval → DecoratedInterval
  | .finite left left_dec, .finite right right_dec =>
      if left_dec = Decoration.ILL ∨ right_dec = Decoration.ILL then
        .nai
      else
        .finite (krMul left right) (decorationMin left_dec right_dec)
  | .finite _ left_dec, .empty =>
      if left_dec = Decoration.ILL then .nai else .empty
  | .finite _ _, .nai => .nai
  | .empty, .finite _ right_dec =>
      if right_dec = Decoration.ILL then .nai else .empty
  | .empty, .empty => .empty
  | .empty, .nai => .nai
  | .nai, _ => .nai

/-- The exact empty/NaI/decoration boundary laws for multiplication. -/
theorem decorated_mul_boundary_policy (right : DecoratedInterval) :
    decMul .empty right = (if hasIll right then .nai else .empty) ∧
    decMul right .empty = (if hasIll right then .nai else .empty) ∧
    decMul .nai right = .nai ∧
    decMul right .nai = .nai ∧
    (∀ (left right : Interval) (left_dec right_dec : Decoration),
      left_dec ≠ Decoration.ILL → right_dec ≠ Decoration.ILL →
        decMul (.finite left left_dec) (.finite right right_dec) =
          .finite (krMul left right) (decorationMin left_dec right_dec)) ∧
    (∀ (interval : Interval) (decoration : Decoration),
      decoration ≠ Decoration.ILL →
        decMul (.finite interval decoration) .empty = .empty) ∧
    (∀ (interval : Interval) (decoration : Decoration),
      decoration ≠ Decoration.ILL →
        decMul .empty (.finite interval decoration) = .empty) := by
  constructor
  · rcases right with ⟨interval, decoration⟩ | ⟨⟩ | ⟨⟩ <;>
      simp [decMul, hasIll]
  constructor
  · rcases right with ⟨interval, decoration⟩ | ⟨⟩ | ⟨⟩ <;>
      simp [decMul, hasIll]
  constructor
  · rcases right with ⟨interval, decoration⟩ | ⟨⟩ | ⟨⟩ <;>
      simp [decMul]
  constructor
  · rcases right with ⟨interval, decoration⟩ | ⟨⟩ | ⟨⟩ <;>
      simp [decMul]
  constructor
  · intro left right left_dec right_dec hleft hright
    simp [decMul, hleft, hright]
  constructor
  · intro interval decoration hdec
    simp [decMul, hdec]
  · intro interval decoration hdec
    simp [decMul, hdec]

end Interval

end IntvalpyKernel
