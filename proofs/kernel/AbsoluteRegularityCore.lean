import kernel.Basic

/-!
Chapter 12 in-boundary core of theorem 12.2.2: absolute regularity of a point
matrix.

For a rational point matrix `Q` the file proves that the three conditions of
the book are equivalent: Kaucher multiplication by `Q` is injective on
interval vectors, the sign-block map `(alpha, beta) -> (Q+ alpha + Q- beta,
Q- alpha + Q+ beta)` is injective, and both `Q` and `|Q|` are injective on
rational vectors. This is the algebraic content of the equivalence
(a) <=> (b) <=> (c) in theorem 12.2.2; the standard embedding is the
bijection `(lower, upper) -> (-lower, upper)`.
-/

namespace IntvalpyKernel

namespace AbsoluteRegularityCore

open BigOperators
open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 800000

abbrev Matrix (n : Nat) := _root_.Matrix (Fin n) (Fin n) ℚ
abbrev Vector (n : Nat) := Fin n → ℚ

lemma krMul_left_point_lower (value : ℚ) (right : Interval) :
    (krMul ⟨value, value⟩ right).lower =
      Interval.posPart value * right.lower -
        Interval.negPart value * right.upper := by
  rcases right with ⟨rl, ru⟩
  simp only [krMul, Interval.posPart, Interval.negPart, max_def]
  split_ifs <;> nlinarith

lemma krMul_left_point_upper (value : ℚ) (right : Interval) :
    (krMul ⟨value, value⟩ right).upper =
      Interval.posPart value * right.upper -
        Interval.negPart value * right.lower := by
  rcases right with ⟨rl, ru⟩
  simp only [krMul, Interval.posPart, Interval.negPart, max_def]
  split_ifs <;> nlinarith

lemma posPart_sub_negPart (value : ℚ) :
    Interval.posPart value - Interval.negPart value = value := by
  unfold Interval.posPart Interval.negPart
  rcases le_total 0 value with h | h
  · rw [max_eq_left h]
    ring
  · rw [max_eq_right h]
    ring

lemma posPart_add_negPart (value : ℚ) :
    Interval.posPart value + Interval.negPart value = |value| := by
  unfold Interval.posPart Interval.negPart
  rcases le_total 0 value with h | h
  · rw [max_eq_left h, abs_of_nonneg h]
    ring
  · rw [max_eq_right h, abs_of_nonpos h]
    ring

/-- Point matrix times a point vector. -/
def mulVec {n : Nat} (Q : Matrix n) (x : Vector n) : Vector n :=
  fun i => ∑ j, Q i j * x j

/-- Entrywise absolute value of a point matrix. -/
def absMatrix {n : Nat} (Q : Matrix n) : Matrix n :=
  fun i j => |Q i j|

/-- The sign-block action `(alpha, beta) -> (Q+ alpha + Q- beta,
Q- alpha + Q+ beta)`. -/
def signBlockMap {n : Nat} (Q : Matrix n) (alpha beta : Vector n) :
    Fin n → ℚ × ℚ :=
  fun i =>
    (∑ j, (Interval.posPart (Q i j) * alpha j +
        Interval.negPart (Q i j) * beta j),
     ∑ j, (Interval.negPart (Q i j) * alpha j +
        Interval.posPart (Q i j) * beta j))

/-- The endpoint action of Kaucher multiplication by the point matrix `Q` on
an interval vector with endpoints `(lower, upper)`. -/
def endpointMap {n : Nat} (Q : Matrix n) (lower upper : Vector n) :
    Fin n → ℚ × ℚ :=
  fun i =>
    (∑ j, (Interval.posPart (Q i j) * lower j -
        Interval.negPart (Q i j) * upper j),
     ∑ j, (-(Interval.negPart (Q i j)) * lower j +
        Interval.posPart (Q i j) * upper j))

/-- A square point matrix is injective on rational vectors. -/
def InjectiveMatrix {n : Nat} (Q : Matrix n) : Prop :=
  ∀ x : Vector n, mulVec Q x = 0 → x = 0

/-- A pair map is injective at zero. -/
def InjectiveAtZero {n : Nat} (f : Vector n × Vector n → Fin n → ℚ × ℚ) :
    Prop :=
  ∀ value : Vector n × Vector n, (∀ i, f value i = (0, 0)) → value = (0, 0)

/-- Kaucher multiplication by a point matrix, on interval vectors. -/
def pointProduct {n : Nat} (Q : Matrix n) (x : Fin n → Interval) :
    Fin n → Interval :=
  fun i =>
    { lower := ∑ j, (krMul ⟨Q i j, Q i j⟩ (x j)).lower,
      upper := ∑ j, (krMul ⟨Q i j, Q i j⟩ (x j)).upper }

/-- The zero interval vector. -/
def zeroIntervals {n : Nat} : Fin n → Interval := fun _ => zeroInterval

lemma pointProduct_eq_zero_iff {n : Nat} (Q : Matrix n)
    (x : Fin n → Interval) :
    pointProduct Q x = zeroIntervals ↔
      ∀ i, endpointMap Q (fun j => (x j).lower) (fun j => (x j).upper) i =
        (0, 0) := by
  have hlow : ∀ i, (∑ j, (krMul ⟨Q i j, Q i j⟩ (x j)).lower) = 0 ↔
      (endpointMap Q (fun j => (x j).lower) (fun j => (x j).upper) i).1 = 0 := by
    intro i
    constructor
    · intro h
      rw [show (endpointMap Q (fun j => (x j).lower)
          (fun j => (x j).upper) i).1 =
          ∑ j, (Interval.posPart (Q i j) * (x j).lower -
            Interval.negPart (Q i j) * (x j).upper) from rfl, ← h]
      apply Finset.sum_congr rfl
      intro j _
      rw [krMul_left_point_lower]
    · intro h
      rw [show (endpointMap Q (fun j => (x j).lower)
          (fun j => (x j).upper) i).1 =
          ∑ j, (Interval.posPart (Q i j) * (x j).lower -
            Interval.negPart (Q i j) * (x j).upper) from rfl] at h
      rw [← h]
      apply Finset.sum_congr rfl
      intro j _
      rw [krMul_left_point_lower]
  have hup : ∀ i, (∑ j, (krMul ⟨Q i j, Q i j⟩ (x j)).upper) = 0 ↔
      (endpointMap Q (fun j => (x j).lower) (fun j => (x j).upper) i).2 = 0 := by
    intro i
    constructor
    · intro h
      rw [show (endpointMap Q (fun j => (x j).lower)
          (fun j => (x j).upper) i).2 =
          ∑ j, (-(Interval.negPart (Q i j)) * (x j).lower +
            Interval.posPart (Q i j) * (x j).upper) from rfl, ← h]
      apply Finset.sum_congr rfl
      intro j _
      rw [krMul_left_point_upper]
      ring
    · intro h
      rw [show (endpointMap Q (fun j => (x j).lower)
          (fun j => (x j).upper) i).2 =
          ∑ j, (-(Interval.negPart (Q i j)) * (x j).lower +
            Interval.posPart (Q i j) * (x j).upper) from rfl] at h
      rw [← h]
      apply Finset.sum_congr rfl
      intro j _
      rw [krMul_left_point_upper]
      ring
  constructor
  · intro h i
    have hpoint := congrFun h i
    have hlower : (∑ j, (krMul ⟨Q i j, Q i j⟩ (x j)).lower) = 0 := by
      have := congrArg Interval.lower hpoint
      simpa [pointProduct, zeroIntervals, zeroInterval] using this
    have hupper : (∑ j, (krMul ⟨Q i j, Q i j⟩ (x j)).upper) = 0 := by
      have := congrArg Interval.upper hpoint
      simpa [pointProduct, zeroIntervals, zeroInterval] using this
    exact Prod.ext ((hlow i).mp hlower) ((hup i).mp hupper)
  · intro h
    funext i
    apply Interval.ext
    · show (∑ j, (krMul ⟨Q i j, Q i j⟩ (x j)).lower) = zeroInterval.lower
      rw [show zeroInterval.lower = 0 from rfl]
      exact (hlow i).mpr (Prod.ext_iff.mp (h i)).1
    · show (∑ j, (krMul ⟨Q i j, Q i j⟩ (x j)).upper) = zeroInterval.upper
      rw [show zeroInterval.upper = 0 from rfl]
      exact (hup i).mpr (Prod.ext_iff.mp (h i)).2

lemma kaucher_injective_iff_endpoint {n : Nat} (Q : Matrix n) :
    (∀ x : Fin n → Interval, pointProduct Q x = zeroIntervals →
      x = zeroIntervals) ↔
      ∀ lower upper : Vector n, (∀ i, endpointMap Q lower upper i = (0, 0)) →
        lower = 0 ∧ upper = 0 := by
  constructor
  · intro hinj lower upper hzero
    have hx : pointProduct Q (fun j => ⟨lower j, upper j⟩) = zeroIntervals :=
      (pointProduct_eq_zero_iff Q _).mpr hzero
    have hres := hinj _ hx
    have hpair : ∀ j, lower j = 0 ∧ upper j = 0 := by
      intro j
      have := congrFun hres j
      simpa [zeroIntervals, zeroInterval] using this
    constructor
    · funext j
      exact (hpair j).1
    · funext j
      exact (hpair j).2
  · intro hinj x hx
    have hzero := (pointProduct_eq_zero_iff Q x).mp hx
    obtain ⟨hlow, hup⟩ := hinj _ _ hzero
    funext j
    apply Interval.ext
    · show (x j).lower = zeroInterval.lower
      rw [show zeroInterval.lower = 0 from rfl]
      exact congrFun hlow j
    · show (x j).upper = zeroInterval.upper
      rw [show zeroInterval.upper = 0 from rfl]
      exact congrFun hup j

lemma mulVec_add_eq_endpointMap_sum {n : Nat} (Q : Matrix n)
    (lower upper : Vector n) (i : Fin n) :
    mulVec Q (fun j => lower j + upper j) i =
      (endpointMap Q lower upper i).1 + (endpointMap Q lower upper i).2 := by
  rw [show (endpointMap Q lower upper i).1 =
      ∑ j, (Interval.posPart (Q i j) * lower j -
        Interval.negPart (Q i j) * upper j) from rfl]
  rw [show (endpointMap Q lower upper i).2 =
      ∑ j, (-(Interval.negPart (Q i j)) * lower j +
        Interval.posPart (Q i j) * upper j) from rfl]
  show (∑ j, Q i j * (lower j + upper j)) = _
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro j _
  conv_lhs => rw [← posPart_sub_negPart (Q i j)]
  ring

lemma mulVec_sub_eq_endpointMap_diff {n : Nat} (Q : Matrix n)
    (lower upper : Vector n) (i : Fin n) :
    mulVec (absMatrix Q) (fun j => lower j - upper j) i =
      (endpointMap Q lower upper i).1 - (endpointMap Q lower upper i).2 := by
  rw [show (endpointMap Q lower upper i).1 =
      ∑ j, (Interval.posPart (Q i j) * lower j -
        Interval.negPart (Q i j) * upper j) from rfl]
  rw [show (endpointMap Q lower upper i).2 =
      ∑ j, (-(Interval.negPart (Q i j)) * lower j +
        Interval.posPart (Q i j) * upper j) from rfl]
  show (∑ j, |Q i j| * (lower j - upper j)) = _
  rw [← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro j _
  conv_lhs => rw [← posPart_add_negPart (Q i j)]
  ring

lemma endpointMap_fst_at_self {n : Nat} (Q : Matrix n) (z : Vector n)
    (i : Fin n) : (endpointMap Q z z i).1 = mulVec Q z i := by
  rw [show (endpointMap Q z z i).1 =
      ∑ j, (Interval.posPart (Q i j) * z j -
        Interval.negPart (Q i j) * z j) from rfl]
  show _ = ∑ j, Q i j * z j
  apply Finset.sum_congr rfl
  intro j _
  conv_rhs => rw [← posPart_sub_negPart (Q i j)]
  ring

lemma endpointMap_fst_at_opposite {n : Nat} (Q : Matrix n) (z : Vector n)
    (i : Fin n) :
    (endpointMap Q z (fun j => -z j) i).1 = mulVec (absMatrix Q) z i := by
  rw [show (endpointMap Q z (fun j => -z j) i).1 =
      ∑ j, (Interval.posPart (Q i j) * z j -
        Interval.negPart (Q i j) * -z j) from rfl]
  show _ = ∑ j, |Q i j| * z j
  apply Finset.sum_congr rfl
  intro j _
  conv_rhs => rw [← posPart_add_negPart (Q i j)]
  ring

theorem endpointMap_injective_iff {n : Nat} (Q : Matrix n) :
    (∀ lower upper : Vector n, (∀ i, endpointMap Q lower upper i = (0, 0)) →
      lower = 0 ∧ upper = 0) ↔
      InjectiveMatrix Q ∧ InjectiveMatrix (absMatrix Q) := by
  constructor
  · intro hinj
    constructor
    · intro z hz
      have hzero : ∀ i, endpointMap Q z z i = (0, 0) := by
        intro i
        apply Prod.ext
        · rw [endpointMap_fst_at_self]
          exact congrFun hz i
        · rw [show (endpointMap Q z z i).2 =
              ∑ j, (-(Interval.negPart (Q i j)) * z j +
                Interval.posPart (Q i j) * z j) from rfl]
          have : (∑ j, (-(Interval.negPart (Q i j)) * z j +
              Interval.posPart (Q i j) * z j)) = mulVec Q z i := by
            simp only [mulVec]
            apply Finset.sum_congr rfl
            intro j _
            conv_rhs => rw [← posPart_sub_negPart (Q i j)]
            ring
          rw [this, congrFun hz i]
          simp
      exact (hinj z z hzero).1
    · intro z hz
      have hzero : ∀ i, endpointMap Q z (fun j => -z j) i = (0, 0) := by
        intro i
        apply Prod.ext
        · rw [endpointMap_fst_at_opposite]
          exact congrFun hz i
        · rw [show (endpointMap Q z (fun j => -z j) i).2 =
              ∑ j, (-(Interval.negPart (Q i j)) * z j +
                Interval.posPart (Q i j) * -z j) from rfl]
          have : (∑ j, (-(Interval.negPart (Q i j)) * z j +
              Interval.posPart (Q i j) * -z j)) = -(mulVec (absMatrix Q) z i) := by
            simp only [mulVec, absMatrix]
            rw [← Finset.sum_neg_distrib]
            apply Finset.sum_congr rfl
            intro j _
            conv_rhs => rw [← posPart_add_negPart (Q i j)]
            ring
          rw [this, congrFun hz i]
          simp
      have hneg : (fun j => -z j) = 0 := (hinj z (fun j => -z j) hzero).2
      funext j
      have := congrFun hneg j
      simpa using this
  · intro hmat lower upper hzero
    have hsum : mulVec Q (fun j => lower j + upper j) = 0 := by
      funext i
      rw [mulVec_add_eq_endpointMap_sum]
      have hpair := hzero i
      rw [show endpointMap Q lower upper i = (0, 0) from hpair]
      simp
    have hdiff : mulVec (absMatrix Q) (fun j => lower j - upper j) = 0 := by
      funext i
      rw [mulVec_sub_eq_endpointMap_diff]
      have hpair := hzero i
      rw [show endpointMap Q lower upper i = (0, 0) from hpair]
      simp
    have hsum0 : (fun j => lower j + upper j) = 0 := hmat.1 _ hsum
    have hdiff0 : (fun j => lower j - upper j) = 0 := hmat.2 _ hdiff
    constructor
    · funext j
      have h1 : lower j + upper j = 0 := by
        simpa using congrFun hsum0 j
      have h2 : lower j - upper j = 0 := by
        simpa using congrFun hdiff0 j
      show lower j = 0
      linarith
    · funext j
      have h1 : lower j + upper j = 0 := by
        simpa using congrFun hsum0 j
      have h2 : lower j - upper j = 0 := by
        simpa using congrFun hdiff0 j
      show upper j = 0
      linarith

lemma signBlock_fst_add_snd {n : Nat} (Q : Matrix n)
    (alpha beta : Vector n) (i : Fin n) :
    (signBlockMap Q alpha beta i).1 + (signBlockMap Q alpha beta i).2 =
      mulVec (absMatrix Q) (fun j => alpha j + beta j) i := by
  show (∑ j, (Interval.posPart (Q i j) * alpha j +
      Interval.negPart (Q i j) * beta j)) +
    (∑ j, (Interval.negPart (Q i j) * alpha j +
      Interval.posPart (Q i j) * beta j)) =
    ∑ j, |Q i j| * (alpha j + beta j)
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro j _
  conv_rhs => rw [← posPart_add_negPart (Q i j)]
  ring

lemma signBlock_fst_sub_snd {n : Nat} (Q : Matrix n)
    (alpha beta : Vector n) (i : Fin n) :
    (signBlockMap Q alpha beta i).1 - (signBlockMap Q alpha beta i).2 =
      mulVec Q (fun j => alpha j - beta j) i := by
  show (∑ j, (Interval.posPart (Q i j) * alpha j +
      Interval.negPart (Q i j) * beta j)) -
    (∑ j, (Interval.negPart (Q i j) * alpha j +
      Interval.posPart (Q i j) * beta j)) =
    ∑ j, Q i j * (alpha j - beta j)
  rw [← Finset.sum_sub_distrib]
  apply Finset.sum_congr rfl
  intro j _
  conv_rhs => rw [← posPart_sub_negPart (Q i j)]
  ring

theorem signBlockMap_injective_iff {n : Nat} (Q : Matrix n) :
    InjectiveAtZero (fun value => signBlockMap Q value.1 value.2) ↔
      InjectiveMatrix Q ∧ InjectiveMatrix (absMatrix Q) := by
  constructor
  · intro hinj
    constructor
    · intro z hz
      have hzero : ∀ i, signBlockMap Q z (fun j => -z j) i = (0, 0) := by
        intro i
        apply Prod.ext
        · rw [show (signBlockMap Q z (fun j => -z j) i).1 =
              ∑ j, (Interval.posPart (Q i j) * z j +
                Interval.negPart (Q i j) * -z j) from rfl]
          have : (∑ j, (Interval.posPart (Q i j) * z j +
              Interval.negPart (Q i j) * -z j)) = mulVec Q z i := by
            simp only [mulVec]
            apply Finset.sum_congr rfl
            intro j _
            conv_rhs => rw [← posPart_sub_negPart (Q i j)]
            ring
          rw [this, hz]
          rfl
        · rw [show (signBlockMap Q z (fun j => -z j) i).2 =
              ∑ j, (Interval.negPart (Q i j) * z j +
                Interval.posPart (Q i j) * -z j) from rfl]
          have : (∑ j, (Interval.negPart (Q i j) * z j +
              Interval.posPart (Q i j) * -z j)) = -mulVec Q z i := by
            simp only [mulVec]
            rw [← Finset.sum_neg_distrib]
            apply Finset.sum_congr rfl
            intro j _
            conv_rhs => rw [← posPart_sub_negPart (Q i j)]
            ring
          rw [this, congrFun hz i]
          simp
      exact congrArg Prod.fst (hinj (z, fun j => -z j) hzero)
    · intro z hz
      have hzero : ∀ i, signBlockMap Q z z i = (0, 0) := by
        intro i
        apply Prod.ext
        · rw [show (signBlockMap Q z z i).1 =
              ∑ j, (Interval.posPart (Q i j) * z j +
                Interval.negPart (Q i j) * z j) from rfl]
          have : (∑ j, (Interval.posPart (Q i j) * z j +
              Interval.negPart (Q i j) * z j)) = mulVec (absMatrix Q) z i := by
            simp only [mulVec, absMatrix]
            apply Finset.sum_congr rfl
            intro j _
            conv_rhs => rw [← posPart_add_negPart (Q i j)]
            ring
          rw [this, congrFun hz i]
          simp
        · rw [show (signBlockMap Q z z i).2 =
              ∑ j, (Interval.negPart (Q i j) * z j +
                Interval.posPart (Q i j) * z j) from rfl]
          have : (∑ j, (Interval.negPart (Q i j) * z j +
              Interval.posPart (Q i j) * z j)) = mulVec (absMatrix Q) z i := by
            simp only [mulVec, absMatrix]
            apply Finset.sum_congr rfl
            intro j _
            conv_rhs => rw [← posPart_add_negPart (Q i j)]
            ring
          rw [this, congrFun hz i]
          simp
      exact congrArg Prod.fst (hinj (z, z) hzero)
  · intro hmat value hzero
    have hsum : mulVec (absMatrix Q) (fun j => value.1 j + value.2 j) = 0 := by
      funext i
      rw [← signBlock_fst_add_snd]
      have hpair := hzero i
      rw [show signBlockMap Q value.1 value.2 i = (0, 0) from hpair]
      simp
    have hdiff : mulVec Q (fun j => value.1 j - value.2 j) = 0 := by
      funext i
      rw [← signBlock_fst_sub_snd]
      have hpair := hzero i
      rw [show signBlockMap Q value.1 value.2 i = (0, 0) from hpair]
      simp
    have hsum0 := hmat.2 _ hsum
    have hdiff0 := hmat.1 _ hdiff
    apply Prod.ext
    · funext j
      have h1 : value.1 j + value.2 j = 0 := by
        simpa using congrFun hsum0 j
      have h2 : value.1 j - value.2 j = 0 := by
        simpa using congrFun hdiff0 j
      show value.1 j = 0
      linarith
    · funext j
      have h1 : value.1 j + value.2 j = 0 := by
        simpa using congrFun hsum0 j
      have h2 : value.1 j - value.2 j = 0 := by
        simpa using congrFun hdiff0 j
      show value.2 j = 0
      linarith

/-- Theorem 12.2.2: absolute regularity in the three equivalent forms. -/
theorem absolute_regularity_equiv {n : Nat} (Q : Matrix n) :
    ((∀ x : Fin n → Interval, pointProduct Q x = zeroIntervals →
        x = zeroIntervals) ↔
      InjectiveMatrix Q ∧ InjectiveMatrix (absMatrix Q)) ∧
    (InjectiveAtZero (fun value => signBlockMap Q value.1 value.2) ↔
      InjectiveMatrix Q ∧ InjectiveMatrix (absMatrix Q)) := by
  constructor
  · exact (kaucher_injective_iff_endpoint Q).trans
      (endpointMap_injective_iff Q)
  · exact signBlockMap_injective_iff Q

open _root_.Matrix

/-- Entrywise positive part of a point matrix. -/
def positiveMatrix {n : Nat} (Q : Matrix n) : Matrix n :=
  fun i j => Interval.posPart (Q i j)

/-- Entrywise negative part of a point matrix. -/
def negativeMatrix {n : Nat} (Q : Matrix n) : Matrix n :=
  fun i j => Interval.negPart (Q i j)

/-- Sign-block matrix `Qe` of definition 12.2.6. -/
def signBlock {n : Nat} (Q : Matrix n) :
    _root_.Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℚ :=
  fromBlocks (positiveMatrix Q) (negativeMatrix Q)
    (negativeMatrix Q) (positiveMatrix Q)

lemma positive_add_negative {n : Nat} (Q : Matrix n) :
    positiveMatrix Q + negativeMatrix Q = absMatrix Q := by
  ext i j
  exact posPart_add_negPart (Q i j)

lemma negative_add_positive {n : Nat} (Q : Matrix n) :
    negativeMatrix Q + positiveMatrix Q = absMatrix Q := by
  rw [add_comm, positive_add_negative]

lemma positive_sub_negative {n : Nat} (Q : Matrix n) :
    positiveMatrix Q - negativeMatrix Q = Q := by
  ext i j
  exact posPart_sub_negPart (Q i j)

/-- Theorem 12.2.2, determinant identity: the sign-block determinant is the
product of the determinants of `Q` and `|Q|` (the book's transformed matrix
(12.22)). -/
theorem signBlock_det {n : Nat} (Q : Matrix n) :
    det (signBlock Q) = det Q * det (absMatrix Q) := by
  let R : _root_.Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℚ :=
    fromBlocks (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (0 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
  let C : _root_.Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℚ :=
    fromBlocks (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (0 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (-1 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
  have hdetR : det R = 1 := by
    show det (fromBlocks (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (0 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (1 : _root_.Matrix (Fin n) (Fin n) ℚ)) = 1
    rw [det_fromBlocks_zero₁₂]
    simp
  have hdetC : det C = 1 := by
    show det (fromBlocks (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (0 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (-1 : _root_.Matrix (Fin n) (Fin n) ℚ)
      (1 : _root_.Matrix (Fin n) (Fin n) ℚ)) = 1
    rw [det_fromBlocks_zero₁₂]
    simp
  have hstep : (R * signBlock Q :
      _root_.Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℚ) = fromBlocks
      (positiveMatrix Q) (negativeMatrix Q) (absMatrix Q) (absMatrix Q) := by
    show (fromBlocks (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
        (0 : _root_.Matrix (Fin n) (Fin n) ℚ)
        (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
        (1 : _root_.Matrix (Fin n) (Fin n) ℚ) *
      fromBlocks (positiveMatrix Q) (negativeMatrix Q)
        (negativeMatrix Q) (positiveMatrix Q) :
      _root_.Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℚ) = _
    rw [fromBlocks_multiply]
    simp only [one_mul, zero_mul, add_zero]
    rw [positive_add_negative, negative_add_positive]
  have hproduct : (R * signBlock Q * C :
      _root_.Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℚ) =
      fromBlocks Q (negativeMatrix Q)
        (0 : _root_.Matrix (Fin n) (Fin n) ℚ) (absMatrix Q) := by
    rw [hstep]
    show (fromBlocks (positiveMatrix Q) (negativeMatrix Q)
        (absMatrix Q) (absMatrix Q) *
      fromBlocks (1 : _root_.Matrix (Fin n) (Fin n) ℚ)
        (0 : _root_.Matrix (Fin n) (Fin n) ℚ)
        (-1 : _root_.Matrix (Fin n) (Fin n) ℚ)
        (1 : _root_.Matrix (Fin n) (Fin n) ℚ) :
      _root_.Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℚ) = _
    rw [fromBlocks_multiply]
    simp only [mul_one, mul_zero, zero_add]
    have hleft : positiveMatrix Q + negativeMatrix Q * (-1 : Matrix n) = Q := by
      rw [mul_neg, mul_one, ← sub_eq_add_neg, positive_sub_negative]
    have hzero : absMatrix Q + absMatrix Q * (-1 : Matrix n) = 0 := by
      rw [mul_neg, mul_one, add_neg_cancel]
    rw [hleft, hzero]
  have hdet : det (R * signBlock Q * C) = det Q * det (absMatrix Q) := by
    rw [hproduct]
    show det (fromBlocks Q (negativeMatrix Q)
      (0 : _root_.Matrix (Fin n) (Fin n) ℚ) (absMatrix Q)) = _
    rw [det_fromBlocks_zero₂₁]
  rw [det_mul, det_mul, hdetR, hdetC] at hdet
  simpa using hdet

/-- Standard embedding `sti (lower, upper) = (-lower, upper)` of `KR^n` into
the endpoint space. -/
def embedding {n : Nat} (value : Vector n × Vector n) : Vector n × Vector n :=
  (fun i => -value.1 i, value.2)

lemma embedding_involutive {n : Nat} : Function.Involutive (@embedding n) := by
  intro value
  apply Prod.ext <;> funext i <;> simp [embedding]

lemma embedding_bijective {n : Nat} : Function.Bijective (@embedding n) :=
  embedding_involutive.bijective

/-- Equations (12.19)-(12.20): the embedding conjugates the endpoint action of
Kaucher multiplication by `Q` into the sign-block map. -/
theorem endpointMap_eq_signBlock_embedding {n : Nat} (Q : Matrix n)
    (lower upper : Vector n) :
    (fun i => (-(endpointMap Q lower upper i).1,
      (endpointMap Q lower upper i).2)) =
      signBlockMap Q (fun j => -lower j) upper := by
  funext i
  apply Prod.ext
  · show -(∑ j, (Interval.posPart (Q i j) * lower j -
        Interval.negPart (Q i j) * upper j)) =
      ∑ j, (Interval.posPart (Q i j) * -lower j +
        Interval.negPart (Q i j) * upper j)
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro j _
    ring
  · show ∑ j, (-(Interval.negPart (Q i j)) * lower j +
        Interval.posPart (Q i j) * upper j) =
      ∑ j, (Interval.negPart (Q i j) * -lower j +
        Interval.posPart (Q i j) * upper j)
    apply Finset.sum_congr rfl
    intro j _
    ring


end AbsoluteRegularityCore

end IntvalpyKernel
