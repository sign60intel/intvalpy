import kernel.AeCharacterization

/-!
Chapter 8 in-boundary core: uniqueness of a zero of a Krawczyk slope system
from a strict Collatz radius inequality.

The book's propositions 8.3.2 and 8.3.3 prove existence and uniqueness with
Brouwer's and Schroeder's fixed-point theorems and with the spectral radius
`rho(|I − Λ S|) < 1`. Those analytic facts are outside the claim boundary.
This file machine-checks the part that is pure rational algebra: if the
Krawczyk box `K` strictly refines `X` in radius, the magnitude matrix
`|I − Λ S|` contracts the radius vector, and `X` is a slope box for `F`,
then a zero of `F` in `X` is unique. Strong nonsingularity and existence are
not claimed.
-/

namespace IntvalpyKernel

namespace KrawczykUniquenessCore

open BigOperators
open _root_.IntvalpyKernel.Interval
open _root_.IntvalpyKernel.IntervalNormCore (mag)
open _root_.IntvalpyKernel.ToleranceFunctional (rad)
open _root_.IntvalpyKernel.AeCharacterization (VectorMember)

set_option maxHeartbeats 800000

/-- A strict Collatz vector bound forces the only vector with `|z| ≤ M |z|`
to be zero. This is the algebraic core of the Krawczyk uniqueness argument;
it does not use the spectral radius. -/
theorem weighted_strict_collatz_zero {n : Nat} (M : Fin n → Fin n → ℚ)
    (v z : Fin n → ℚ) (hM : ∀ i j, 0 ≤ M i j) (hv : ∀ i, 0 < v i)
    (hbound : ∀ i, (∑ j, M i j * v j) < v i)
    (hz : ∀ i, |z i| ≤ ∑ j, M i j * |z j|) : z = 0 := by
  rcases n with _ | m
  · funext i
    exact Fin.elim0 i
  by_contra hne
  have hexists : ∃ i, z i ≠ 0 := by
    by_contra hall
    apply hne
    funext i
    by_contra hi
    exact hall ⟨i, hi⟩
  obtain ⟨i0, hi0⟩ := hexists
  have hpos : 0 < |z i0| := abs_pos.mpr hi0
  obtain ⟨imax, _, hmax⟩ := Finset.exists_max_image
    (Finset.univ : Finset (Fin (m + 1))) (fun i => |z i| / v i)
    Finset.univ_nonempty
  have hmaxall : ∀ j, |z j| / v j ≤ |z imax| / v imax :=
    fun j => hmax j (Finset.mem_univ j)
  have htpos : 0 < |z imax| / v imax :=
    lt_of_lt_of_le (div_pos hpos (hv i0)) (hmaxall i0)
  have hle : ∀ j, |z j| ≤ (|z imax| / v imax) * v j := by
    intro j
    have h := hmaxall j
    rw [div_le_iff₀ (hv j)] at h
    linarith
  have hsum : |z imax| ≤ (|z imax| / v imax) * (∑ j, M imax j * v j) := by
    calc |z imax| ≤ ∑ j, M imax j * |z j| := hz imax
      _ ≤ ∑ j, M imax j * ((|z imax| / v imax) * v j) := by
          apply Finset.sum_le_sum
          intro j _
          exact mul_le_mul_of_nonneg_left (hle j) (hM imax j)
      _ = (|z imax| / v imax) * (∑ j, M imax j * v j) := by
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro j _
          ring
  have hstrict : (|z imax| / v imax) * (∑ j, M imax j * v j) <
      (|z imax| / v imax) * v imax :=
    mul_lt_mul_of_pos_left (hbound imax) htpos
  have hattain : (|z imax| / v imax) * v imax = |z imax| :=
    div_mul_cancel₀ _ (ne_of_gt (hv imax))
  linarith

/-- Krawczyk uniqueness core of book proposition 8.3.3: if the Krawczyk box
strictly refines `X` in radius, the magnitude matrix `|I − ΛS|` contracts the
radius vector, and `X` is a slope box for `F`, then a zero of `F` in `X` is
unique. Strong nonsingularity and existence are not claimed. -/
theorem krawczyk_zero_unique {n : Nat}
    (C : Fin n → Fin n → Interval) (X K : Fin n → Interval)
    (hCproper : ∀ i j, (C i j).IsProper)
    (hKproper : ∀ i, (K i).IsProper)
    (hKrad : ∀ i, rad (K i) < rad (X i))
    (hKbound : ∀ i, (∑ j, mag (C i j) * rad (X j)) ≤ rad (K i))
    (hslope : ∀ x y, VectorMember X x → VectorMember X y →
      ∃ Cx : Fin n → Fin n → ℚ,
        (∀ i j, (C i j).lower ≤ Cx i j ∧ Cx i j ≤ (C i j).upper) ∧
        ∀ i, x i - y i = ∑ j, Cx i j * (x j - y j))
    {x y : Fin n → ℚ} (hx : VectorMember X x) (hy : VectorMember X y) :
    x = y := by
  obtain ⟨Cx, hCx, hz⟩ := hslope x y hx hy
  have hzabs : ∀ i, |x i - y i| ≤
      ∑ j, mag (C i j) * |x j - y j| := by
    intro i
    have hstep : |x i - y i| ≤ ∑ j, |Cx i j| * |x j - y j| := by
      rw [hz i]
      have habs := Finset.abs_sum_le_sum_abs
        (fun j => Cx i j * (x j - y j)) Finset.univ
      simpa only [abs_mul] using habs
    refine le_trans hstep ?_
    apply Finset.sum_le_sum
    intro j _
    exact mul_le_mul_of_nonneg_right
      (BranchAndBoundBounds.abs_le_mag (hCproper i j) (hCx i j).1 (hCx i j).2)
      (abs_nonneg _)
  have hM : ∀ i j, 0 ≤ mag (C i j) :=
    fun i j => le_trans (abs_nonneg _) (le_max_left _ _)
  have hv : ∀ i, 0 < rad (X i) := by
    intro i
    have hproper : (K i).lower ≤ (K i).upper := hKproper i
    have hnonneg : 0 ≤ rad (K i) := by
      show 0 ≤ ((K i).upper - (K i).lower) / 2
      linarith
    have := hKrad i
    linarith
  have hbound : ∀ i, (∑ j, mag (C i j) * rad (X j)) < rad (X i) := by
    intro i
    have hle := hKbound i
    have hlt := hKrad i
    linarith
  have hzero : (fun i => x i - y i) = 0 :=
    weighted_strict_collatz_zero (fun i j => mag (C i j))
      (fun i => rad (X i)) (fun i => x i - y i) hM hv hbound hzabs
  funext i
  have hpoint : x i - y i = 0 := congrFun hzero i
  linarith

end KrawczykUniquenessCore

end IntvalpyKernel
