import kernel.KernelMathlib
import kernel.Basic

/-!
Post-Stage 6 algebraic core: right subdistributivity of rational interval
multiplication over endpointwise addition.

The endpoint proof uses only the defining minima and maxima of the four corner
products. It is machine-checked for proper rational endpoint pairs and makes no
claim about improper Kaucher intervals, equality distributivity, division,
powers, transcendental functions, solution sets, optimality, compiled
arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.
-/

namespace IntvalpyKernel

namespace IntervalSubdistributivityRight

open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

theorem irMul_add_subdistributive_right
    (left_left left_right right : Interval)
    (left_left_proper : IsProper left_left)
    (left_right_proper : IsProper left_right)
    (right_proper : IsProper right) :
    Included
      (irMul (add left_left left_right) right)
      (add (irMul left_left right) (irMul left_right right)) := by
  rcases left_left with ⟨a, b⟩
  rcases left_right with ⟨c, d⟩
  rcases right with ⟨e, f⟩
  simp only [IsProper] at left_left_proper left_right_proper right_proper
  simp only [irMul, add, Included]

  let MB := standardLower ({ lower := a, upper := b } : Interval)
    ({ lower := e, upper := f } : Interval)
  let MC := standardLower ({ lower := c, upper := d } : Interval)
    ({ lower := e, upper := f } : Interval)
  let MLS := standardLower ({ lower := a + c, upper := b + d } : Interval)
    ({ lower := e, upper := f } : Interval)
  let UB := standardUpper ({ lower := a, upper := b } : Interval)
    ({ lower := e, upper := f } : Interval)
  let UC := standardUpper ({ lower := c, upper := d } : Interval)
    ({ lower := e, upper := f } : Interval)
  let ULS := standardUpper ({ lower := a + c, upper := b + d } : Interval)
    ({ lower := e, upper := f } : Interval)
  change MB + MC ≤ MLS ∧ ULS ≤ UB + UC

  have MB_le_ae : MB ≤ a * e := by
    dsimp [MB, standardLower]
    exact le_trans (min_le_left _ _) (min_le_left _ _)
  have MB_le_af : MB ≤ a * f := by
    dsimp [MB, standardLower]
    exact le_trans (min_le_left _ _) (min_le_right _ _)
  have MB_le_be : MB ≤ b * e := by
    dsimp [MB, standardLower]
    exact le_trans (min_le_right _ _) (min_le_left _ _)
  have MB_le_bf : MB ≤ b * f := by
    dsimp [MB, standardLower]
    exact le_trans (min_le_right _ _) (min_le_right _ _)
  have MC_le_ce : MC ≤ c * e := by
    dsimp [MC, standardLower]
    exact le_trans (min_le_left _ _) (min_le_left _ _)
  have MC_le_cf : MC ≤ c * f := by
    dsimp [MC, standardLower]
    exact le_trans (min_le_left _ _) (min_le_right _ _)
  have MC_le_de : MC ≤ d * e := by
    dsimp [MC, standardLower]
    exact le_trans (min_le_right _ _) (min_le_left _ _)
  have MC_le_df : MC ≤ d * f := by
    dsimp [MC, standardLower]
    exact le_trans (min_le_right _ _) (min_le_right _ _)

  have lower_ace : MB + MC ≤ (a + c) * e := by
    calc
      MB + MC ≤ a * e + c * e := add_le_add MB_le_ae MC_le_ce
      _ = (a + c) * e := by ring
  have lower_acf : MB + MC ≤ (a + c) * f := by
    calc
      MB + MC ≤ a * f + c * f := add_le_add MB_le_af MC_le_cf
      _ = (a + c) * f := by ring
  have lower_bde : MB + MC ≤ (b + d) * e := by
    calc
      MB + MC ≤ b * e + d * e := add_le_add MB_le_be MC_le_de
      _ = (b + d) * e := by ring
  have lower_bdf : MB + MC ≤ (b + d) * f := by
    calc
      MB + MC ≤ b * f + d * f := add_le_add MB_le_bf MC_le_df
      _ = (b + d) * f := by ring

  have ae_le_UB : a * e ≤ UB := by
    dsimp [UB, standardUpper]
    exact le_trans (le_max_left _ _) (le_max_left _ _)
  have af_le_UB : a * f ≤ UB := by
    dsimp [UB, standardUpper]
    exact le_trans (le_max_right _ _) (le_max_left _ _)
  have be_le_UB : b * e ≤ UB := by
    dsimp [UB, standardUpper]
    exact le_trans (le_max_left _ _) (le_max_right _ _)
  have bf_le_UB : b * f ≤ UB := by
    dsimp [UB, standardUpper]
    exact le_trans (le_max_right _ _) (le_max_right _ _)
  have ce_le_UC : c * e ≤ UC := by
    dsimp [UC, standardUpper]
    exact le_trans (le_max_left _ _) (le_max_left _ _)
  have cf_le_UC : c * f ≤ UC := by
    dsimp [UC, standardUpper]
    exact le_trans (le_max_right _ _) (le_max_left _ _)
  have de_le_UC : d * e ≤ UC := by
    dsimp [UC, standardUpper]
    exact le_trans (le_max_left _ _) (le_max_right _ _)
  have df_le_UC : d * f ≤ UC := by
    dsimp [UC, standardUpper]
    exact le_trans (le_max_right _ _) (le_max_right _ _)

  have upper_ace : (a + c) * e ≤ UB + UC := by
    calc
      (a + c) * e = a * e + c * e := by ring
      _ ≤ UB + UC := add_le_add ae_le_UB ce_le_UC
  have upper_acf : (a + c) * f ≤ UB + UC := by
    calc
      (a + c) * f = a * f + c * f := by ring
      _ ≤ UB + UC := add_le_add af_le_UB cf_le_UC
  have upper_bde : (b + d) * e ≤ UB + UC := by
    calc
      (b + d) * e = b * e + d * e := by ring
      _ ≤ UB + UC := add_le_add be_le_UB de_le_UC
  have upper_bdf : (b + d) * f ≤ UB + UC := by
    calc
      (b + d) * f = b * f + d * f := by ring
      _ ≤ UB + UC := add_le_add bf_le_UB df_le_UC

  constructor
  · dsimp [MLS, standardLower]
    exact le_min (le_min lower_ace lower_acf) (le_min lower_bde lower_bdf)
  · dsimp [ULS, standardUpper]
    exact max_le (max_le upper_ace upper_acf) (max_le upper_bde upper_bdf)

end IntervalSubdistributivityRight

end IntvalpyKernel
