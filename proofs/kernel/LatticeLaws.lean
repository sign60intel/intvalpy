import kernel.Basic

/-!
Stage 2 theorem: the rational Kaucher lattice laws checked by the Python
lattice claim. The statements are endpoint identities and order facts for all
endpoint pairs, proper or improper; no rounding or compiled code is involved.
-/

namespace IntvalpyKernel

namespace Interval

theorem meet_commutative (left right : Interval) :
    meet left right = meet right left := by
  ext <;> simp [meet, max_comm, min_comm]

theorem join_commutative (left right : Interval) :
    join left right = join right left := by
  ext <;> simp [join, min_comm, max_comm]

theorem meet_idempotent (interval : Interval) :
    meet interval interval = interval := by
  ext <;> simp [meet]

theorem join_idempotent (interval : Interval) :
    join interval interval = interval := by
  ext <;> simp [join]

theorem meet_absorption (left right : Interval) :
    meet left (join left right) = left := by
  ext <;> simp [meet, join]

theorem join_absorption (left right : Interval) :
    join left (meet left right) = left := by
  ext <;> simp [join, meet]

theorem meet_below_left (left right : Interval) :
    Included (meet left right) left := by
  constructor <;> simp [meet]

theorem meet_below_right (left right : Interval) :
    Included (meet left right) right := by
  constructor <;> simp [meet]

theorem left_below_join (left right : Interval) :
    Included left (join left right) := by
  constructor <;> simp [join]

theorem right_below_join (left right : Interval) :
    Included right (join left right) := by
  constructor <;> simp [join]

end Interval

end IntvalpyKernel
