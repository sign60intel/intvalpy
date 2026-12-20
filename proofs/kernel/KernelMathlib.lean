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

-- Integer powers (positivity extension for `a ^ (n : ℤ)`).
import Mathlib.Algebra.Order.Field.Power

-- Finite sets: lattice extrema over finsets (`Finset.min'`/`max'`).
import Mathlib.Data.Finset.Max

-- Finite-dimensional linear algebra (injective ↔ surjective, Pi instances),
-- rank-nullity for the active-row extraction of theorem 5.2.5.
import Mathlib.LinearAlgebra.FiniteDimensional.Basic
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.LinearAlgebra.LinearIndependent.Lemmas

-- Matrix determinants, matrix rank (row rank = column rank) and block
-- matrices (sign-block determinant identity of theorem 12.2.2).
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Data.Matrix.Block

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

-- Transcendental bounds (Real.sin/cos/exp/log/sqrt/artanh series lemmas
-- used by the rational witness files and ElementaryTransfer).
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Series
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Exponential
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Analysis.SpecialFunctions.Artanh

-- Division-heavy big operators (`Finset.sum_div`) and field-order basics
-- (`div_lt_iff₀`, positivity extension for `a / b`).
import Mathlib.Algebra.BigOperators.Field
import Mathlib.Algebra.Order.Field.Basic

-- Log/artanh series remainder bounds (stated alongside the deriv API).
import Mathlib.Analysis.SpecialFunctions.Log.Deriv

-- Rational bounds on π (d20 estimates for C3-strict period reduction).
import Mathlib.Analysis.Real.Pi.Bounds

-- Lipschitz bounds |sin x - sin y| ≤ |x - y| for C3-strict symmetry error.
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds

-- Infinite sums (`∑'` notation + tsum API for the trig/exp series witnesses).
import Mathlib.Topology.Algebra.InfiniteSum.Defs
import Mathlib.Topology.Algebra.InfiniteSum.Basic

-- Sorted-list witnesses.
import Mathlib.Data.List.Sort
