import kernel.KernelMathlib

/-!
Stage 6 algebraic core for subdivision hull inclusion.

The machine-checked statements are over finite families of rational boxes.
They prove that the union of a nonempty family is contained in its
componentwise hull, that splitting a box between its endpoints produces two
subboxes whose union is still contained in the parent, and that box inclusion
is transitive. The Python checker recomputes these rational bounds. No claim is
made about solution-set soundness of the cells, optimal PSS/PPS width,
convergence rates, floating point, or compiled Cython execution.
-/

namespace IntvalpyKernel

namespace SubdivisionHullCore

set_option maxHeartbeats 800000

abbrev Box (n : Nat) := Fin n → ℚ × ℚ

def boxOrdered {n : Nat} (box : Box n) : Prop :=
  ∀ i, (box i).1 ≤ (box i).2

def boxSubset {n : Nat} (inner outer : Box n) : Prop :=
  ∀ i, (outer i).1 ≤ (inner i).1 ∧ (inner i).2 ≤ (outer i).2

def pointInBox {n : Nat} (box : Box n) (x : Fin n → ℚ) : Prop :=
  ∀ i, (box i).1 ≤ x i ∧ x i ≤ (box i).2

def pointInBoxFamily {n m : Nat} (boxes : Fin m → Box n) (x : Fin n → ℚ) :
    Prop :=
  ∃ index, pointInBox (boxes index) x

def familyHull {n m : Nat} [Nonempty (Fin m)]
    (boxes : Fin m → Box n) : Box n :=
  fun i =>
    let lowerValues :=
      Finset.univ.image (fun index : Fin m => (boxes index i).1)
    let upperValues :=
      Finset.univ.image (fun index : Fin m => (boxes index i).2)
    (lowerValues.min' (Finset.image_nonempty.mpr Finset.univ_nonempty),
      upperValues.max' (Finset.image_nonempty.mpr Finset.univ_nonempty))

/-- The componentwise hull contains every member of a nonempty finite family. -/
theorem family_hull_contains_member {n m : Nat} [Nonempty (Fin m)]
    (boxes : Fin m → Box n) (index : Fin m) :
    boxSubset (boxes index) (familyHull boxes) := by
  intro coordinate
  constructor
  · unfold familyHull
    apply Finset.min'_le
    exact Finset.mem_image.mpr ⟨index, Finset.mem_univ index, rfl⟩
  · unfold familyHull
    apply Finset.le_max'
    exact Finset.mem_image.mpr ⟨index, Finset.mem_univ index, rfl⟩

/-- Every point in the union of the cell boxes belongs to the common hull. -/
theorem family_hull_contains_union {n m : Nat} [Nonempty (Fin m)]
    (boxes : Fin m → Box n) :
    ∀ x : Fin n → ℚ, pointInBoxFamily boxes x → pointInBox (familyHull boxes) x := by
  intro x ⟨index, hx⟩ coordinate
  have hsubset := family_hull_contains_member boxes index coordinate
  exact ⟨le_trans hsubset.1 (hx coordinate).1,
    le_trans (hx coordinate).2 hsubset.2⟩

/-- Inclusion of rational boxes is transitive. -/
theorem box_subset_transitive {n : Nat} {inner middle outer : Box n}
    (hinnerMiddle : boxSubset inner middle)
    (hmiddleOuter : boxSubset middle outer) :
    boxSubset inner outer := by
  intro i
  exact ⟨le_trans (hmiddleOuter i).1 (hinnerMiddle i).1,
    le_trans (hinnerMiddle i).2 (hmiddleOuter i).2⟩

def splitBox {n : Nat} (box : Box n) (coordinate : Fin n) (cut : ℚ) :
    Box n × Box n :=
  let lowerHalf := fun i =>
    if i = coordinate then ((box i).1, cut) else box i
  let upperHalf := fun i =>
    if i = coordinate then (cut, (box i).2) else box i
  (lowerHalf, upperHalf)

/-- A split at an interior point produces two subboxes of the parent box. -/
theorem split_boxes_subset_parent {n : Nat} (box : Box n)
    (coordinate : Fin n) (cut : ℚ)
    (hcutLower : (box coordinate).1 ≤ cut)
    (hcutUpper : cut ≤ (box coordinate).2) :
    boxSubset (splitBox box coordinate cut).1 box ∧
      boxSubset (splitBox box coordinate cut).2 box := by
  constructor
  · intro i
    by_cases hi : i = coordinate
    · subst hi
      simp [splitBox, hcutUpper]
    · simp [splitBox, hi]
  · intro i
    by_cases hi : i = coordinate
    · subst hi
      simp [splitBox, hcutLower]
    · simp [splitBox, hi]

/-- Every point in either half of an interior split belongs to the parent box. -/
theorem split_boxes_union_subset_parent {n : Nat} (box : Box n)
    (coordinate : Fin n) (cut : ℚ)
    (hcutLower : (box coordinate).1 ≤ cut)
    (hcutUpper : cut ≤ (box coordinate).2) :
    ∀ x : Fin n → ℚ,
      pointInBox (splitBox box coordinate cut).1 x ∨
        pointInBox (splitBox box coordinate cut).2 x →
      pointInBox box x := by
  intro x hx i
  rcases hx with hx | hx
  · have hsubset := (split_boxes_subset_parent box coordinate cut
      hcutLower hcutUpper).1 i
    exact ⟨le_trans hsubset.1 (hx i).1, le_trans (hx i).2 hsubset.2⟩
  · have hsubset := (split_boxes_subset_parent box coordinate cut
      hcutLower hcutUpper).2 i
    exact ⟨le_trans hsubset.1 (hx i).1, le_trans (hx i).2 hsubset.2⟩

/-- Both halves of a split ordered box remain ordered. -/
theorem split_boxes_ordered {n : Nat} (box : Box n)
    (coordinate : Fin n) (cut : ℚ)
    (hbox : boxOrdered box)
    (hcutLower : (box coordinate).1 ≤ cut)
    (hcutUpper : cut ≤ (box coordinate).2) :
    boxOrdered (splitBox box coordinate cut).1 ∧
      boxOrdered (splitBox box coordinate cut).2 := by
  constructor
  · intro i
    by_cases hi : i = coordinate
    · subst hi
      simpa [splitBox] using hcutLower
    · simpa [splitBox, hi] using hbox i
  · intro i
    by_cases hi : i = coordinate
    · subst hi
      simpa [splitBox] using hcutUpper
    · simpa [splitBox, hi] using hbox i

/-- The combined rational core recomputed by the Python checker: the union of
the cell boxes lies in the componentwise hull, and an interior split refines
the selected cell without leaving it. -/
theorem subdivision_hull_inclusion_core {n m : Nat} [Nonempty (Fin m)]
    (boxes : Fin m → Box n) (index : Fin m) (coordinate : Fin n) (cut : ℚ)
    (hcutLower : (boxes index coordinate).1 ≤ cut)
    (hcutUpper : cut ≤ (boxes index coordinate).2) :
    (∀ x : Fin n → ℚ, pointInBoxFamily boxes x →
      pointInBox (familyHull boxes) x) ∧
      (∀ x : Fin n → ℚ,
        pointInBox (splitBox (boxes index) coordinate cut).1 x ∨
          pointInBox (splitBox (boxes index) coordinate cut).2 x →
        pointInBox (boxes index) x) ∧
      boxSubset (boxes index) (familyHull boxes) ∧
      boxSubset (splitBox (boxes index) coordinate cut).1 (boxes index) ∧
      boxSubset (splitBox (boxes index) coordinate cut).2 (boxes index) := by
  exact ⟨family_hull_contains_union boxes,
    split_boxes_union_subset_parent (boxes index) coordinate cut
      hcutLower hcutUpper,
    family_hull_contains_member boxes index,
    split_boxes_subset_parent (boxes index) coordinate cut hcutLower hcutUpper⟩

end SubdivisionHullCore
end IntvalpyKernel
