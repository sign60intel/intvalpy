import kernel.KernelMathlib
import kernel.OrthantEliminationCore

/-!
Stage 6 algebraic core for multi-step Fourier--Motzkin traces used by the
orthant-cell checker.

The machine-checked statements prove that every valid carry or combine step
preserves all points satisfying the current constraints, that this property
composes over a whole trace, and that a final zero-row contradiction excludes
any point satisfying the initial constraints. They do not prove complete
orthant enumeration, subdivision hull guarantees, LP correctness, or anything
about floating-point and compiled Cython execution.
-/

namespace IntvalpyKernel

namespace EliminationTraceCore

open OrthantEliminationCore

set_option maxHeartbeats 800000

abbrev LinearConstraint (n : Nat) := (Fin n → ℚ) × ℚ

def satisfies {n : Nat} (constraint : LinearConstraint n)
    (x : Fin n → ℚ) : Prop :=
  OrthantEliminationCore.dotProduct constraint.1 x ≤ constraint.2

def combineConstraint {n : Nat}
    (upper lower : LinearConstraint n) (pivot : Fin n) : LinearConstraint n :=
  (eliminatedCoefficients upper.1 lower.1 pivot,
    eliminatedBound upper.1 lower.1 upper.2 lower.2 pivot)

inductive EliminationOperation (m : Nat) where
  | carry (source : Fin m) : EliminationOperation m
  | combine (upperSource lowerSource : Fin m) : EliminationOperation m

structure EliminationStep (n m : Nat) where
  pivot : Fin n
  operations : List (EliminationOperation m)

def operationValid {n m : Nat} (constraints : Fin m → LinearConstraint n)
    (pivot : Fin n) (operation : EliminationOperation m) : Prop :=
  match operation with
  | EliminationOperation.carry source =>
      (constraints source).1 pivot = 0
  | EliminationOperation.combine upperSource lowerSource =>
      0 < (constraints upperSource).1 pivot ∧
        (constraints lowerSource).1 pivot < 0

def stepOutput {n m : Nat} (constraints : Fin m → LinearConstraint n)
    (step : EliminationStep n m)
    (index : Fin step.operations.length) : LinearConstraint n :=
  match step.operations.get index with
  | EliminationOperation.carry source => constraints source
  | EliminationOperation.combine upperSource lowerSource =>
      combineConstraint (constraints upperSource) (constraints lowerSource)
        step.pivot

/-- Every operation in a well-formed step preserves satisfaction. -/
theorem elimination_step_preserves_satisfaction {n m : Nat}
    (constraints : Fin m → LinearConstraint n) (step : EliminationStep n m)
    (hvalid : ∀ index : Fin step.operations.length,
      operationValid constraints step.pivot (step.operations.get index))
    {x : Fin n → ℚ}
    (hs : ∀ index : Fin m, satisfies (constraints index) x) :
    ∀ index : Fin step.operations.length,
      satisfies (stepOutput constraints step index) x := by
  intro index
  unfold stepOutput
  cases hoperation : step.operations.get index with
  | carry source =>
      have hop := hvalid index
      rw [hoperation] at hop
      have hzero : (constraints source).1 step.pivot = 0 := by
        simpa [operationValid] using hop
      exact hs source
  | combine upperSource lowerSource =>
      have hop := hvalid index
      rw [hoperation] at hop
      have hsigns :
          0 < (constraints upperSource).1 step.pivot ∧
            (constraints lowerSource).1 step.pivot < 0 := by
        simpa [operationValid] using hop
      have hupperSatisfied :
          linearInequality (constraints upperSource).1
            (constraints upperSource).2 x := by
        simpa [satisfies, linearInequality] using hs upperSource
      have hlowerSatisfied :
          linearInequality (constraints lowerSource).1
            (constraints lowerSource).2 x := by
        simpa [satisfies, linearInequality] using hs lowerSource
      have hstep := fourier_motzkin_elimination_step_sound
        (constraints upperSource).1 (constraints lowerSource).1
        (constraints upperSource).2 (constraints lowerSource).2
        step.pivot hsigns.1 hsigns.2 hupperSatisfied hlowerSatisfied
      simpa [combineConstraint, satisfies, linearInequality] using hstep

inductive EliminationTrace (n : Nat) : Nat → Nat → Type where
  | nil {m : Nat} : EliminationTrace n m m
  | cons {m k : Nat} (previous : EliminationTrace n m k)
      (step : EliminationStep n k) :
      EliminationTrace n m step.operations.length

def traceConstraints {n m k : Nat}
    (initial : Fin m → LinearConstraint n)
    (trace : EliminationTrace n m k) : Fin k → LinearConstraint n :=
  match trace with
  | EliminationTrace.nil => initial
  | EliminationTrace.cons previous step =>
      stepOutput (traceConstraints initial previous) step

def traceValid {n m k : Nat} (initial : Fin m → LinearConstraint n)
    (trace : EliminationTrace n m k) : Prop :=
  match trace with
  | EliminationTrace.nil => True
  | EliminationTrace.cons previous step =>
      traceValid initial previous ∧
        ∀ index : Fin step.operations.length,
          operationValid (traceConstraints initial previous) step.pivot
            (step.operations.get index)

/-- A well-formed trace preserves satisfaction from its initial constraints. -/
theorem elimination_trace_preserves_satisfaction {n m k : Nat}
    (initial : Fin m → LinearConstraint n) (trace : EliminationTrace n m k)
    (hvalid : traceValid initial trace)
    {x : Fin n → ℚ}
    (hs : ∀ index : Fin m, satisfies (initial index) x) :
    ∀ index : Fin k, satisfies (traceConstraints initial trace index) x := by
  induction trace with
  | nil =>
      simpa [traceConstraints] using hs
  | cons previous step ih =>
      have hprevious : traceValid initial previous := hvalid.1
      have hstep : ∀ index : Fin step.operations.length,
          operationValid (traceConstraints initial previous) step.pivot
            (step.operations.get index) := hvalid.2
      simpa [traceConstraints] using
        (elimination_step_preserves_satisfaction
          (traceConstraints initial previous) step hstep
          (ih hprevious))

/-- A final explicit contradiction rules out every point satisfying the
initial constraints, regardless of the number of valid elimination steps. -/
theorem elimination_trace_contradiction_excludes_point {n m k : Nat}
    (initial : Fin m → LinearConstraint n) (trace : EliminationTrace n m k)
    (contradictionIndex : Fin k) (hvalid : traceValid initial trace)
    (hzero : ∀ j : Fin n,
      (traceConstraints initial trace contradictionIndex).1 j = 0)
    (hbound : (traceConstraints initial trace contradictionIndex).2 < 0)
    (x : Fin n → ℚ) :
    ¬ ∀ index : Fin m, satisfies (initial index) x := by
  intro hs
  have hfinalSatisfied :=
    elimination_trace_preserves_satisfaction initial trace hvalid hs
      contradictionIndex
  have hfinal :
      linearInequality
        (traceConstraints initial trace contradictionIndex).1
        (traceConstraints initial trace contradictionIndex).2 x := by
    simpa [satisfies, linearInequality] using hfinalSatisfied
  exact zero_row_negative_bound_is_unsatisfiable
    (traceConstraints initial trace contradictionIndex).1
    (traceConstraints initial trace contradictionIndex).2 x hzero hbound hfinal

end EliminationTraceCore
end IntvalpyKernel
