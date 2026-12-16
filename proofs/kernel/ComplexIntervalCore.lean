import kernel.RationalExpressionCore
import kernel.InclusionMonotonicity

/-!
Book theorem 1.8.1: the main theorem of complex interval arithmetic.

A rectangular complex interval is a pair of real intervals, `a + i b`.  This
file defines the rectangular operations of §1.8 (addition, subtraction,
multiplication by the book's formula `(a1 a2 - b1 b2) + i (a1 b2 + a2 b1)`,
negation) and proves that each operation contains the pointwise result:
if `z` is a point of `Z` and `w` is a point of `W`, then `z + w`, `z - w` and
`z * w` are points of the corresponding interval results.  It then lifts
these facts to a finite complex expression DAG: for every point of the input
box, the point value of the expression is a point of the evaluated interval
value, which is theorem 1.8.1 for the rectangular arithmetic `ICrect`.

Division and the circular arithmetic `ICcirc`, the algebraic laws collected
in §1.8 (subdistributivity, non-associativity of `ICrect` multiplication),
binary64 and compiled execution are not claimed.
-/

namespace IntvalpyKernel

namespace ComplexIntervalCore

open BigOperators
open _root_.IntvalpyKernel.Interval

set_option maxHeartbeats 2000000

/-- A rectangular complex interval `a + i b`. -/
structure Rect where
  re : Interval
  im : Interval

namespace Rect

/-- Both components are proper real intervals. -/
def proper (value : Rect) : Prop :=
  value.re.IsProper ∧ value.im.IsProper

def add (left right : Rect) : Rect :=
  ⟨Interval.add left.re right.re, Interval.add left.im right.im⟩

def neg (value : Rect) : Rect :=
  ⟨Interval.neg value.re, Interval.neg value.im⟩

def sub (left right : Rect) : Rect :=
  add left (neg right)

/-- The book's rectangular product formula, written with Kaucher products
(equal to the classical interval product on proper intervals). -/
def mul (left right : Rect) : Rect :=
  ⟨Interval.add (Interval.krMul left.re right.re)
      (Interval.neg (Interval.krMul left.im right.im)),
    Interval.add (Interval.krMul left.re right.im)
      (Interval.krMul left.im right.re)⟩

end Rect

/-- Point membership `z ∈ Z` in a rectangular complex interval. -/
def member (value : ℚ × ℚ) (interval : Rect) : Prop :=
  interval.re.lower ≤ value.1 ∧ value.1 ≤ interval.re.upper ∧
    interval.im.lower ≤ value.2 ∧ value.2 ≤ interval.im.upper

lemma krMul_point (value other : ℚ) :
    Interval.krMul ⟨value, value⟩ ⟨other, other⟩ =
      ⟨value * other, value * other⟩ := by
  have proper : (⟨value, value⟩ : Interval).IsProper := le_rfl
  have properOther : (⟨other, other⟩ : Interval).IsProper := le_rfl
  apply Interval.ext
  · rw [krMul_lower_eq_standardLower proper properOther]
    show min (min (value * other) (value * other))
      (min (value * other) (value * other)) = value * other
    rw [min_self, min_self]
  · rw [krMul_upper_eq_standardUpper proper properOther]
    show max (max (value * other) (value * other))
      (max (value * other) (value * other)) = value * other
    rw [max_self, max_self]

lemma point_included {value : ℚ} {interval : Interval}
    (bounds : interval.lower ≤ value ∧ value ≤ interval.upper) :
    Included ⟨value, value⟩ interval := bounds

lemma included_neg {inner outer : Interval} (inclusion : Included inner outer) :
    Included (Interval.neg inner) (Interval.neg outer) := by
  constructor
  · show -outer.upper ≤ -inner.upper
    linarith [inclusion.2]
  · show -inner.lower ≤ -outer.lower
    linarith [inclusion.1]

lemma member_add {z w : ℚ × ℚ} {Z W : Rect}
    (hz : member z Z) (hw : member w W) :
    member (z.1 + w.1, z.2 + w.2) (Rect.add Z W) := by
  obtain ⟨hzLower, hzUpper, hzImLower, hzImUpper⟩ := hz
  obtain ⟨hwLower, hwUpper, hwImLower, hwImUpper⟩ := hw
  have hre := included_add (point_included ⟨hzLower, hzUpper⟩)
    (point_included ⟨hwLower, hwUpper⟩)
  have him := included_add (point_included ⟨hzImLower, hzImUpper⟩)
    (point_included ⟨hwImLower, hwImUpper⟩)
  exact ⟨hre.1, hre.2, him.1, him.2⟩

lemma member_neg {z : ℚ × ℚ} {Z : Rect} (hz : member z Z) :
    member (-z.1, -z.2) (Rect.neg Z) := by
  obtain ⟨hzLower, hzUpper, hzImLower, hzImUpper⟩ := hz
  constructor
  · show -Z.re.upper ≤ -z.1
    linarith
  constructor
  · show -z.1 ≤ -Z.re.lower
    linarith
  constructor
  · show -Z.im.upper ≤ -z.2
    linarith
  · show -z.2 ≤ -Z.im.lower
    linarith

lemma member_sub {z w : ℚ × ℚ} {Z W : Rect}
    (hz : member z Z) (hw : member w W) :
    member (z.1 - w.1, z.2 - w.2) (Rect.sub Z W) := by
  have := member_add hz (member_neg hw)
  simpa [Rect.sub, sub_eq_add_neg] using this

lemma member_mul {z w : ℚ × ℚ} {Z W : Rect}
    (hZ : Z.proper) (hW : W.proper)
    (hz : member z Z) (hw : member w W) :
    member (z.1 * w.1 - z.2 * w.2, z.1 * w.2 + w.1 * z.2) (Rect.mul Z W) := by
  obtain ⟨hZre, hZim⟩ := hZ
  obtain ⟨hWre, hWim⟩ := hW
  obtain ⟨hzLower, hzUpper, hzImLower, hzImUpper⟩ := hz
  obtain ⟨hwLower, hwUpper, hwImLower, hwImUpper⟩ := hw
  have hzRe : Included ⟨z.1, z.1⟩ Z.re := point_included ⟨hzLower, hzUpper⟩
  have hzIm : Included ⟨z.2, z.2⟩ Z.im := point_included ⟨hzImLower, hzImUpper⟩
  have hwRe : Included ⟨w.1, w.1⟩ W.re := point_included ⟨hwLower, hwUpper⟩
  have hwIm : Included ⟨w.2, w.2⟩ W.im := point_included ⟨hwImLower, hwImUpper⟩
  have h11 : Included ⟨z.1 * w.1, z.1 * w.1⟩ (Interval.krMul Z.re W.re) := by
    have := included_krMul (show (⟨z.1, z.1⟩ : Interval).IsProper from le_rfl)
      (show (⟨w.1, w.1⟩ : Interval).IsProper from le_rfl) hZre hWre hzRe hwRe
    rwa [krMul_point] at this
  have h12 : Included ⟨z.2 * w.2, z.2 * w.2⟩ (Interval.krMul Z.im W.im) := by
    have := included_krMul (show (⟨z.2, z.2⟩ : Interval).IsProper from le_rfl)
      (show (⟨w.2, w.2⟩ : Interval).IsProper from le_rfl) hZim hWim hzIm hwIm
    rwa [krMul_point] at this
  have h13 : Included ⟨-(z.2 * w.2), -(z.2 * w.2)⟩
      (Interval.neg (Interval.krMul Z.im W.im)) := by
    have := included_neg h12
    rwa [show Interval.neg ⟨z.2 * w.2, z.2 * w.2⟩ =
      ⟨-(z.2 * w.2), -(z.2 * w.2)⟩ from rfl] at this
  have hre := included_add h11 h13
  have h21 : Included ⟨z.1 * w.2, z.1 * w.2⟩ (Interval.krMul Z.re W.im) := by
    have := included_krMul (show (⟨z.1, z.1⟩ : Interval).IsProper from le_rfl)
      (show (⟨w.2, w.2⟩ : Interval).IsProper from le_rfl) hZre hWim hzRe hwIm
    rwa [krMul_point] at this
  have h22 : Included ⟨z.2 * w.1, z.2 * w.1⟩ (Interval.krMul Z.im W.re) := by
    have := included_krMul (show (⟨z.2, z.2⟩ : Interval).IsProper from le_rfl)
      (show (⟨w.1, w.1⟩ : Interval).IsProper from le_rfl) hZim hWre hzIm hwRe
    rwa [krMul_point] at this
  have him := included_add h21 h22
  refine ⟨?_, ?_, ?_, ?_⟩
  · have := hre.1
    show (Rect.mul Z W).re.lower ≤ z.1 * w.1 - z.2 * w.2
    simpa [Rect.mul, sub_eq_add_neg, Interval.add] using this
  · have := hre.2
    show z.1 * w.1 - z.2 * w.2 ≤ (Rect.mul Z W).re.upper
    simpa [Rect.mul, sub_eq_add_neg, Interval.add] using this
  · have := him.1
    show (Rect.mul Z W).im.lower ≤ z.1 * w.2 + w.1 * z.2
    rw [mul_comm w.1 z.2]
    simpa [Rect.mul, Interval.add] using this
  · have := him.2
    show z.1 * w.2 + w.1 * z.2 ≤ (Rect.mul Z W).im.upper
    rw [mul_comm w.1 z.2]
    simpa [Rect.mul, Interval.add] using this

/-- A finite expression DAG over rectangular complex intervals. -/
inductive ComplexDag (n : Nat) where
  | const (value : ℚ × ℚ)
  | var (index : Fin n)
  | plus (left right : ComplexDag n)
  | minus (left right : ComplexDag n)
  | times (left right : ComplexDag n)
  | opposite (operand : ComplexDag n)

namespace ComplexDag

def evaluate {n : Nat} : ComplexDag n → (Fin n → Rect) → Rect
  | const value, _ => ⟨⟨value.1, value.1⟩, ⟨value.2, value.2⟩⟩
  | var index, box => box index
  | plus left right, box =>
      Rect.add (evaluate left box) (evaluate right box)
  | minus left right, box =>
      Rect.sub (evaluate left box) (evaluate right box)
  | times left right, box =>
      Rect.mul (evaluate left box) (evaluate right box)
  | opposite operand, box =>
      Rect.neg (evaluate operand box)

def pointValue {n : Nat} : ComplexDag n → (Fin n → ℚ × ℚ) → ℚ × ℚ
  | const value, _ => value
  | var index, point => point index
  | plus left right, point =>
      ((pointValue left point).1 + (pointValue right point).1,
       (pointValue left point).2 + (pointValue right point).2)
  | minus left right, point =>
      ((pointValue left point).1 - (pointValue right point).1,
       (pointValue left point).2 - (pointValue right point).2)
  | times left right, point =>
      ((pointValue left point).1 * (pointValue right point).1 -
        (pointValue left point).2 * (pointValue right point).2,
       (pointValue left point).1 * (pointValue right point).2 +
        (pointValue right point).1 * (pointValue left point).2)
  | opposite operand, point =>
      (-(pointValue operand point).1, -(pointValue operand point).2)

def constantsProper {n : Nat} : ComplexDag n → Prop
  | const _ => True
  | var _ => True
  | plus left right => constantsProper left ∧ constantsProper right
  | minus left right => constantsProper left ∧ constantsProper right
  | times left right => constantsProper left ∧ constantsProper right
  | opposite operand => constantsProper operand

end ComplexDag

def boxProper {n : Nat} (box : Fin n → Rect) : Prop :=
  ∀ index, (box index).proper

lemma standardLower_le_standardUpper (left right : Interval) :
    standardLower left right ≤ standardUpper left right := by
  unfold standardLower standardUpper
  exact
    le_trans
      (le_trans (min_le_left _ _) (min_le_left _ _))
      (le_trans (le_max_left _ _) (le_max_left _ _))

lemma add_proper {left right : Interval} (hleft : left.IsProper)
    (hright : right.IsProper) : (add left right).IsProper := by
  have hleft' : left.lower ≤ left.upper := hleft
  have hright' : right.lower ≤ right.upper := hright
  show left.lower + right.lower ≤ left.upper + right.upper
  linarith

lemma neg_proper {value : Interval} (hvalue : value.IsProper) :
    (neg value).IsProper := by
  have hvalue' : value.lower ≤ value.upper := hvalue
  show -value.upper ≤ -value.lower
  linarith

lemma krMul_proper {left right : Interval} (hleft : left.IsProper)
    (hright : right.IsProper) : (krMul left right).IsProper := by
  show (krMul left right).lower ≤ (krMul left right).upper
  rw [krMul_lower_eq_standardLower hleft hright,
    krMul_upper_eq_standardUpper hleft hright]
  exact standardLower_le_standardUpper left right

theorem evaluate_proper {n : Nat} (dag : ComplexDag n) :
    dag.constantsProper → ∀ {box : Fin n → Rect}, boxProper box →
      (dag.evaluate box).proper := by
  induction dag with
  | const value =>
      intro constants_proper box box_proper
      exact ⟨le_rfl, le_rfl⟩
  | var position =>
      intro constants_proper box box_proper
      exact box_proper position
  | plus left right ih_left ih_right =>
      intro constants_proper box box_proper
      rcases constants_proper with ⟨left_constants, right_constants⟩
      obtain ⟨left_re, left_im⟩ := ih_left left_constants box_proper
      obtain ⟨right_re, right_im⟩ := ih_right right_constants box_proper
      exact ⟨add_proper left_re right_re, add_proper left_im right_im⟩
  | minus left right ih_left ih_right =>
      intro constants_proper box box_proper
      rcases constants_proper with ⟨left_constants, right_constants⟩
      obtain ⟨left_re, left_im⟩ := ih_left left_constants box_proper
      obtain ⟨right_re, right_im⟩ := ih_right right_constants box_proper
      exact ⟨add_proper left_re (neg_proper right_re),
        add_proper left_im (neg_proper right_im)⟩
  | times left right ih_left ih_right =>
      intro constants_proper box box_proper
      rcases constants_proper with ⟨left_constants, right_constants⟩
      obtain ⟨left_re, left_im⟩ := ih_left left_constants box_proper
      obtain ⟨right_re, right_im⟩ := ih_right right_constants box_proper
      exact ⟨
        add_proper (krMul_proper left_re right_re)
          (neg_proper (krMul_proper left_im right_im)),
        add_proper (krMul_proper left_re right_im)
          (krMul_proper left_im right_re)⟩
  | opposite operand ih_operand =>
      intro constants_proper box box_proper
      obtain ⟨operand_re, operand_im⟩ := ih_operand constants_proper box_proper
      exact ⟨neg_proper operand_re, neg_proper operand_im⟩

/-- Theorem 1.8.1 for the rectangular complex arithmetic: the evaluated
complex interval contains every value of the expression on the box. -/
theorem complex_interval_main_theorem {n : Nat} (dag : ComplexDag n) :
    dag.constantsProper →
    ∀ {box : Fin n → Rect} {point : Fin n → ℚ × ℚ},
      boxProper box →
      (∀ index, member (point index) (box index)) →
      member (dag.pointValue point) (dag.evaluate box) := by
  induction dag with
  | const value =>
      intro constants_proper box point box_proper point_member
      exact ⟨le_rfl, le_rfl, le_rfl, le_rfl⟩
  | var position =>
      intro constants_proper box point box_proper point_member
      exact point_member position
  | plus left right ih_left ih_right =>
      intro constants_proper box point box_proper point_member
      rcases constants_proper with ⟨left_constants, right_constants⟩
      exact member_add
        (ih_left left_constants box_proper point_member)
        (ih_right right_constants box_proper point_member)
  | minus left right ih_left ih_right =>
      intro constants_proper box point box_proper point_member
      rcases constants_proper with ⟨left_constants, right_constants⟩
      exact member_sub
        (ih_left left_constants box_proper point_member)
        (ih_right right_constants box_proper point_member)
  | times left right ih_left ih_right =>
      intro constants_proper box point box_proper point_member
      rcases constants_proper with ⟨left_constants, right_constants⟩
      exact member_mul
        (evaluate_proper left left_constants box_proper)
        (evaluate_proper right right_constants box_proper)
        (ih_left left_constants box_proper point_member)
        (ih_right right_constants box_proper point_member)
  | opposite operand ih_operand =>
      intro constants_proper box point box_proper point_member
      exact member_neg (ih_operand constants_proper box_proper point_member)

end ComplexIntervalCore

end IntvalpyKernel
