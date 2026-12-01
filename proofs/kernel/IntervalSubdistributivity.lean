import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: subdistributivity of rational interval
multiplication over endpointwise addition.

The endpoint proof uses only the defining minima and maxima of the four corner
products. It is machine-checked for finite rational endpoint pairs and makes no
claim about improper Kaucher intervals, equality distributivity, division,
powers, transcendental functions, solution sets, optimality, compiled
arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace Interval

set_option maxHeartbeats 800000

/-- For proper rational intervals, `left * (right_left + right_right)` is
included in `left * right_left + left * right_right`. This is subdistributivity,
not an equality claim. The properness hypotheses keep the Lean statement aligned
with the Python checker's rational-interval contract; the endpoint inequality is
in fact proved below for arbitrary endpoints, so those hypotheses are retained
but deliberately not consumed. -/
theorem irMul_add_subdistributive
    (left right_left right_right : Interval)
    (left_proper : IsProper left)
    (right_left_proper : IsProper right_left)
    (right_right_proper : IsProper right_right) :
    Included
      (irMul left (add right_left right_right))
      (add (irMul left right_left) (irMul left right_right)) := by
  rcases left with ⟨a, b⟩
  rcases right_left with ⟨c, d⟩
  rcases right_right with ⟨e, f⟩
  simp only [IsProper] at left_proper right_left_proper right_right_proper
  simp only [irMul, add, Included]

  let MB := standardLower ({ lower := a, upper := b } : Interval)
    ({ lower := c, upper := d } : Interval)
  let MC := standardLower ({ lower := a, upper := b } : Interval)
    ({ lower := e, upper := f } : Interval)
  let MLS := standardLower ({ lower := a, upper := b } : Interval)
    ({ lower := c + e, upper := d + f } : Interval)
  let UB := standardUpper ({ lower := a, upper := b } : Interval)
    ({ lower := c, upper := d } : Interval)
  let UC := standardUpper ({ lower := a, upper := b } : Interval)
    ({ lower := e, upper := f } : Interval)
  let ULS := standardUpper ({ lower := a, upper := b } : Interval)
    ({ lower := c + e, upper := d + f } : Interval)
  change MB + MC ≤ MLS ∧ ULS ≤ UB + UC

  have MB_le_ac : MB ≤ a * c := by
    dsimp [MB, standardLower]
    exact le_trans (min_le_left _ _) (min_le_left _ _)
  have MB_le_ad : MB ≤ a * d := by
    dsimp [MB, standardLower]
    exact le_trans (min_le_left _ _) (min_le_right _ _)
  have MB_le_bc : MB ≤ b * c := by
    dsimp [MB, standardLower]
    exact le_trans (min_le_right _ _) (min_le_left _ _)
  have MB_le_bd : MB ≤ b * d := by
    dsimp [MB, standardLower]
    exact le_trans (min_le_right _ _) (min_le_right _ _)
  have MC_le_ae : MC ≤ a * e := by
    dsimp [MC, standardLower]
    exact le_trans (min_le_left _ _) (min_le_left _ _)
  have MC_le_af : MC ≤ a * f := by
    dsimp [MC, standardLower]
    exact le_trans (min_le_left _ _) (min_le_right _ _)
  have MC_le_be : MC ≤ b * e := by
    dsimp [MC, standardLower]
    exact le_trans (min_le_right _ _) (min_le_left _ _)
  have MC_le_bf : MC ≤ b * f := by
    dsimp [MC, standardLower]
    exact le_trans (min_le_right _ _) (min_le_right _ _)

  have lower_ac : MB + MC ≤ a * (c + e) := by
    calc
      MB + MC ≤ a * c + a * e := add_le_add MB_le_ac MC_le_ae
      _ = a * (c + e) := by ring
  have lower_ad : MB + MC ≤ a * (d + f) := by
    calc
      MB + MC ≤ a * d + a * f := add_le_add MB_le_ad MC_le_af
      _ = a * (d + f) := by ring
  have lower_bc : MB + MC ≤ b * (c + e) := by
    calc
      MB + MC ≤ b * c + b * e := add_le_add MB_le_bc MC_le_be
      _ = b * (c + e) := by ring
  have lower_bd : MB + MC ≤ b * (d + f) := by
    calc
      MB + MC ≤ b * d + b * f := add_le_add MB_le_bd MC_le_bf
      _ = b * (d + f) := by ring

  have ac_le_UB : a * c ≤ UB := by
    dsimp [UB, standardUpper]
    exact le_trans (le_max_left _ _) (le_max_left _ _)
  have ad_le_UB : a * d ≤ UB := by
    dsimp [UB, standardUpper]
    exact le_trans (le_max_right _ _) (le_max_left _ _)
  have bc_le_UB : b * c ≤ UB := by
    dsimp [UB, standardUpper]
    exact le_trans (le_max_left _ _) (le_max_right _ _)
  have bd_le_UB : b * d ≤ UB := by
    dsimp [UB, standardUpper]
    exact le_trans (le_max_right _ _) (le_max_right _ _)
  have ae_le_UC : a * e ≤ UC := by
    dsimp [UC, standardUpper]
    exact le_trans (le_max_left _ _) (le_max_left _ _)
  have af_le_UC : a * f ≤ UC := by
    dsimp [UC, standardUpper]
    exact le_trans (le_max_right _ _) (le_max_left _ _)
  have be_le_UC : b * e ≤ UC := by
    dsimp [UC, standardUpper]
    exact le_trans (le_max_left _ _) (le_max_right _ _)
  have bf_le_UC : b * f ≤ UC := by
    dsimp [UC, standardUpper]
    exact le_trans (le_max_right _ _) (le_max_right _ _)

  have upper_ac : a * (c + e) ≤ UB + UC := by
    calc
      a * (c + e) = a * c + a * e := by ring
      _ ≤ UB + UC := add_le_add ac_le_UB ae_le_UC
  have upper_ad : a * (d + f) ≤ UB + UC := by
    calc
      a * (d + f) = a * d + a * f := by ring
      _ ≤ UB + UC := add_le_add ad_le_UB af_le_UC
  have upper_bc : b * (c + e) ≤ UB + UC := by
    calc
      b * (c + e) = b * c + b * e := by ring
      _ ≤ UB + UC := add_le_add bc_le_UB be_le_UC
  have upper_bd : b * (d + f) ≤ UB + UC := by
    calc
      b * (d + f) = b * d + b * f := by ring
      _ ≤ UB + UC := add_le_add bd_le_UB bf_le_UC

  constructor
  · dsimp [MLS, standardLower]
    exact le_min (le_min lower_ac lower_ad) (le_min lower_bc lower_bd)
  · dsimp [ULS, standardUpper]
    exact max_le (max_le upper_ac upper_ad) (max_le upper_bc upper_bd)

end Interval

end IntvalpyKernel
