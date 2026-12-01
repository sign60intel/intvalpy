/-
Narrowed Mathlib working set for the Intvalpy kernel.

Every kernel module imports this file instead of the whole of `Mathlib`.
Rationale (WP-L4-5 slice 32): `import Mathlib` forces the Lake build to
require the complete Mathlib olean closure (~10 700 targets), including
tactic/linter corners whose prebuilt oleans are absent from the Windows
Mathlib cache (`lake exe cache get` gap, CI run 1). The kernel proofs use
only elementary tactics and data lemmas, so this file curates exactly that
working set (1 382 modules in the transitive closure, disjoint from every
module observed missing on Windows).

Rule: kernel files must not `import Mathlib`. If a proof needs a new
Mathlib lemma or tactic, extend the list below (checking the module path
exists at the pinned Mathlib rev) rather than reintroducing the umbrella.
-/

-- Tactics used across the kernel (simp/omega/decide/ext/congr are Lean core).
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.GCongr

-- Finite sums and sets (Finset.range/univ/image/sum_*).
import Mathlib.Data.Finset.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Defs
import Mathlib.Algebra.BigOperators.Group.Finset.Lemmas

-- Integer/rounding lemmas (Int.floor/ceil, Rat.floor).
import Mathlib.Algebra.Order.Floor.Defs
import Mathlib.Algebra.Order.Floor.Ring
import Mathlib.Algebra.Order.Floor.Semiring
import Mathlib.Data.Rat.Defs
import Mathlib.Data.Rat.Lemmas
import Mathlib.Data.Rat.Floor

-- Sorted-list witnesses.
import Mathlib.Data.List.Sort
