import kernel.KernelMathlib

/-!
Book §6.8: the modified exhaustive algorithm of table 6.5 is a Gray code.

`grayList n` is the reflected binary sequence of all `n`-bit Boolean
vertices: the first half extends `grayList n` by a leading `false`, the
second half extends its reverse by a leading `true`.  Proposition 6.8.1
states that the algorithm visits every vertex of the box exactly once and
that consecutive vertices are adjacent (they differ in exactly one
coordinate).  This file machine-checks both properties over finite Boolean
data, including the book's general form with an arbitrary starting vertex
(`gray_enumeration_from`): the sequence is the zero-start Gray sequence
relabelled bitwise by the start vertex, which preserves distinctness,
coverage and adjacency.  The numerical realization of the box, the
accumulation of floating-point errors and any compiled execution are not
claimed.
-/

namespace IntvalpyKernel

namespace GrayEnumeration

/-- Boolean vectors are adjacent when they differ in exactly one
coordinate. -/
def Adjacent {n : Nat} (left right : Fin n → Bool) : Prop :=
  ∃ position : Fin n, left position ≠ right position ∧
    ∀ other : Fin n, other ≠ position → left other = right other

lemma adjacent_symm {n : Nat} {left right : Fin n → Bool}
    (h : Adjacent left right) : Adjacent right left := by
  obtain ⟨position, hdifferent, hsame⟩ := h
  exact ⟨position, hdifferent.symm, fun other hne => (hsame other hne).symm⟩

/-- Consecutive-pair adjacency of a list. -/
def ChainAdjacent {n : Nat} : List (Fin n → Bool) → Prop
  | [] => True
  | [_] => True
  | left :: right :: rest => Adjacent left right ∧ ChainAdjacent (right :: rest)

lemma chainAdjacent_singleton {n : Nat} (vertex : Fin n → Bool) :
    ChainAdjacent [vertex] := trivial

/-- The reflected Gray sequence of `n`-bit vertices. -/
def grayList : (n : Nat) → List (Fin n → Bool)
  | 0 => [fun index => Fin.elim0 index]
  | n + 1 =>
      ((grayList n).map (fun vertex => Fin.cons false vertex)) ++
        ((grayList n).reverse.map (fun vertex => Fin.cons true vertex))

@[simp] lemma length_grayList (n : Nat) : (grayList n).length = 2 ^ n := by
  induction n with
  | zero => rfl
  | succ n ih =>
      rw [grayList, List.length_append, List.length_map, List.length_map,
        List.length_reverse, ih, pow_succ]
      ring

lemma adjacent_cons_same {n : Nat} (bit : Bool) {left right : Fin n → Bool}
    (h : Adjacent left right) :
    Adjacent (Fin.cons bit left) (Fin.cons bit right) := by
  obtain ⟨position, hdifferent, hsame⟩ := h
  refine ⟨position.succ, ?_, ?_⟩
  · rw [Fin.cons_succ, Fin.cons_succ]
    exact hdifferent
  · intro other hne
    induction other using Fin.cases with
    | zero => simp
    | succ index =>
        rw [Fin.cons_succ, Fin.cons_succ]
        apply hsame
        intro hequal
        exact hne (by rw [hequal])

lemma adjacent_cons_bits {n : Nat} {bit1 bit2 : Bool} (hdifferent : bit1 ≠ bit2)
    (vertex : Fin n → Bool) :
    Adjacent (Fin.cons bit1 vertex) (Fin.cons bit2 vertex) := by
  refine ⟨0, ?_, ?_⟩
  · rw [Fin.cons_zero, Fin.cons_zero]
    exact hdifferent
  · intro other hne
    induction other using Fin.cases with
    | zero => exact absurd rfl hne
    | succ index => simp

lemma chainAdjacent_append {n : Nat} {first second : List (Fin n → Bool)}
    (hfirst : ChainAdjacent first) (hsecond : ChainAdjacent second)
    (hboundary : ∀ a b, first.getLast? = some a → second.head? = some b →
      Adjacent a b) :
    ChainAdjacent (first ++ second) := by
  induction first with
  | nil => simpa using hsecond
  | cons head tail ih =>
      cases tail with
      | nil =>
          cases second with
          | nil => simp [ChainAdjacent]
          | cons next rest =>
              have hstep : Adjacent head next :=
                hboundary head next (by simp) rfl
              exact ⟨hstep, hsecond⟩
      | cons next rest =>
          have hfirst_tail : ChainAdjacent (next :: rest) := hfirst.2
          have hboundary_tail : ∀ a b, (next :: rest).getLast? = some a →
              second.head? = some b → Adjacent a b := by
            intro a b hlast hhead
            exact hboundary a b (by
              rwa [List.getLast?_cons_cons]) hhead
          have hrec := ih hfirst_tail hboundary_tail
          rw [List.cons_append]
          exact ⟨hfirst.1, hrec⟩

lemma chainAdjacent_append_singleton {n : Nat} {list : List (Fin n → Bool)}
    {vertex : Fin n → Bool} (hchain : ChainAdjacent list)
    (hlast : ∀ a, list.getLast? = some a → Adjacent a vertex) :
    ChainAdjacent (list ++ [vertex]) := by
  induction list with
  | nil => exact chainAdjacent_singleton vertex
  | cons head tail ih =>
      cases tail with
      | nil =>
          have hstep : Adjacent head vertex := hlast head (by simp)
          exact ⟨hstep, trivial⟩
      | cons next rest =>
          have htail : ChainAdjacent (next :: rest) := hchain.2
          have hlast_tail : ∀ a, (next :: rest).getLast? = some a →
              Adjacent a vertex := by
            intro a ha
            exact hlast a (by rwa [List.getLast?_cons_cons])
          have hrec := ih htail hlast_tail
          rw [List.cons_append]
          exact ⟨hchain.1, hrec⟩

lemma chainAdjacent_reverse {n : Nat} {list : List (Fin n → Bool)}
    (h : ChainAdjacent list) : ChainAdjacent list.reverse := by
  cases list with
  | nil => trivial
  | cons head tail =>
    cases tail with
    | nil => exact chainAdjacent_singleton head
    | cons next rest =>
      rw [List.reverse_cons]
      apply chainAdjacent_append_singleton
      · exact chainAdjacent_reverse h.2
      · intro a hlast
        rw [List.getLast?_reverse] at hlast
        have hhead : (next :: rest).head? = some next := rfl
        rw [hhead] at hlast
        injection hlast with hvalue
        rw [← hvalue]
        exact adjacent_symm h.1

lemma chainAdjacent_map {n m : Nat} (transform : (Fin n → Bool) → (Fin m → Bool))
    (hpreserve : ∀ u v, Adjacent u v → Adjacent (transform u) (transform v))
    {list : List (Fin n → Bool)} (h : ChainAdjacent list) :
    ChainAdjacent (list.map transform) := by
  induction list with
  | nil => trivial
  | cons head tail ih =>
      cases tail with
      | nil => exact chainAdjacent_singleton _
      | cons next rest =>
          rw [List.map_cons]
          exact ⟨hpreserve _ _ h.1, ih h.2⟩

lemma chainAdjacent_grayList (n : Nat) : ChainAdjacent (grayList n) := by
  induction n with
  | zero => exact chainAdjacent_singleton _
  | succ n ih =>
      rw [grayList]
      apply chainAdjacent_append
      · exact chainAdjacent_map _ (fun u v h => adjacent_cons_same false h) ih
      · rw [List.map_reverse]
        exact chainAdjacent_reverse
          (chainAdjacent_map _ (fun u v h => adjacent_cons_same true h) ih)
      · intro a b ha hb
        rw [List.getLast?_map] at ha
        rw [List.head?_map, List.head?_reverse] at hb
        rcases hlast : (grayList n).getLast? with _ | last
        · rw [hlast] at ha
          simp at ha
        · rw [hlast] at ha hb
          simp only [Option.map_some] at ha hb
          injection ha with ha'
          injection hb with hb'
          rw [← ha', ← hb']
          exact adjacent_cons_bits (by decide) last

lemma fin_cons_injective {n : Nat} (bit : Bool) :
    Function.Injective
      (fun vertex : Fin n → Bool => (Fin.cons bit vertex : Fin (n + 1) → Bool)) := by
  intro left right h
  funext index
  have := congrArg (fun vertex => vertex index.succ) h
  simpa using this

lemma nodup_grayList (n : Nat) : (grayList n).Nodup := by
  induction n with
  | zero => simp [grayList]
  | succ n ih =>
      rw [grayList, List.nodup_append]
      refine ⟨?_, ?_, ?_⟩
      · rw [List.nodup_map_iff (fin_cons_injective false)]
        exact ih
      · rw [List.nodup_map_iff (fin_cons_injective true), List.nodup_reverse]
        exact ih
      · intro a ha b hb hequal
        rw [List.mem_map] at ha hb
        obtain ⟨u, _, rfl⟩ := ha
        obtain ⟨v, _, rfl⟩ := hb
        have := congrArg (fun vertex => vertex 0) hequal
        simp at this

lemma mem_grayList {n : Nat} (vertex : Fin n → Bool) : vertex ∈ grayList n := by
  classical
  have hnodup := nodup_grayList n
  have hcard : (grayList n).toFinset.card = Fintype.card (Fin n → Bool) := by
    rw [List.toFinset_card_of_nodup hnodup, length_grayList, Fintype.card_fun,
      Fintype.card_fin, Fintype.card_bool]
  have huniv : (grayList n).toFinset = Finset.univ :=
    Finset.eq_univ_of_card _ hcard
  rw [← List.mem_toFinset, huniv]
  exact Finset.mem_univ _

/-- Proposition 6.8.1: the Gray enumeration visits every vertex exactly once
and consecutive vertices are adjacent. -/
theorem gray_enumeration (n : Nat) :
    (grayList n).Nodup ∧ (∀ vertex : Fin n → Bool, vertex ∈ grayList n) ∧
      ChainAdjacent (grayList n) :=
  ⟨nodup_grayList n, mem_grayList, chainAdjacent_grayList n⟩

/-- Bitwise relabelling of a vertex by the start vertex. -/
def flipVertex {n : Nat} (start vertex : Fin n → Bool) : Fin n → Bool :=
  fun index => start index != vertex index

lemma flipVertex_involutive {n : Nat} (start : Fin n → Bool) :
    Function.Involutive (flipVertex start) := by
  intro vertex
  funext index
  simp only [flipVertex]
  cases start index <;> cases vertex index <;> rfl

lemma flipVertex_injective {n : Nat} (start : Fin n → Bool) :
    Function.Injective (flipVertex start) :=
  (flipVertex_involutive start).injective

lemma flipVertex_adjacent {n : Nat} (start : Fin n → Bool)
    {u v : Fin n → Bool} (h : Adjacent u v) :
    Adjacent (flipVertex start u) (flipVertex start v) := by
  obtain ⟨position, hdifferent, hsame⟩ := h
  refine ⟨position, ?_, ?_⟩
  · simp only [flipVertex]
    intro hequal
    apply hdifferent
    cases hs : start position <;> cases hu : u position <;>
      cases hv : v position <;> simp_all
  · intro other hne
    simp only [flipVertex]
    rw [hsame other hne]

/-- The reflected Gray sequence started at an arbitrary vertex. -/
def grayListFrom {n : Nat} (start : Fin n → Bool) : List (Fin n → Bool) :=
  (grayList n).map (flipVertex start)

lemma head_grayList {n : Nat} :
    (grayList n).head? = some (fun _ => false) := by
  induction n with
  | zero =>
      simp only [grayList, List.head?_singleton, Option.some.injEq]
      funext index
      exact Fin.elim0 index
  | succ n ih =>
      rw [grayList, List.head?_append, List.head?_map, ih]
      simp only [Option.map_some, Option.some_or, Option.some.injEq]
      funext index
      induction index using Fin.cases with
      | zero => rfl
      | succ index => rfl

lemma head_grayListFrom {n : Nat} (start : Fin n → Bool) :
    (grayListFrom start).head? = some start := by
  rw [grayListFrom, List.head?_map, head_grayList]
  simp only [Option.map_some, Option.some.injEq]
  funext index
  simp only [flipVertex]
  cases start index <;> rfl

/-- Proposition 6.8.1 for an arbitrary starting vertex: the enumeration
visits every vertex exactly once, consecutive vertices are adjacent, and it
starts at the requested vertex. -/
theorem gray_enumeration_from {n : Nat} (start : Fin n → Bool) :
    (grayListFrom start).Nodup ∧
      (∀ vertex : Fin n → Bool, vertex ∈ grayListFrom start) ∧
      ChainAdjacent (grayListFrom start) ∧
      (grayListFrom start).head? = some start := by
  refine ⟨?_, ?_, ?_, head_grayListFrom start⟩
  · rw [grayListFrom, List.nodup_map_iff (flipVertex_injective start)]
    exact nodup_grayList n
  · intro vertex
    rw [grayListFrom, List.mem_map]
    exact ⟨flipVertex start vertex, mem_grayList _, flipVertex_involutive start vertex⟩
  · exact chainAdjacent_map _ (fun u v h => flipVertex_adjacent start h)
      (chainAdjacent_grayList n)

end GrayEnumeration

end IntvalpyKernel
