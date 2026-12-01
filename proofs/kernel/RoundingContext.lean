import kernel.KernelMathlib

/-!
Bounded explicit-rounding-context model (ADR Stage 3).

Global floating-point status flags and the C `fenv` are not modelled. Here a
rounding mode is part of an explicit state value, so nested contexts can be
shown to restore the caller's mode without relying on an unverified external
side effect.
-/

namespace IntvalpyKernel

namespace RoundingContext

/-- The two directed rounding modes used by interval endpoints. -/
inductive Mode where
  | downward
  | upward
  deriving DecidableEq

/-- Explicit rounding state, not a claim about the process-wide `fenv`. -/
structure State where
  mode : Mode

/-- Enter a context: retain the caller state and expose the requested mode. -/
def enter (state : State) (requested : Mode) : State × State :=
  (state, { mode := requested })

/-- Leave a context: restore the retained caller state. -/
def leave (saved _active : State) : State :=
  saved

/-- The active mode inside a nested context is the requested mode. -/
theorem enter_sets_requested_mode (state : State) (requested : Mode) :
    (enter state requested).2.mode = requested := by
  rfl

/-- Leaving a context restores exactly the caller state. -/
theorem leave_restores_caller_state (state : State) (requested : Mode) :
    leave (enter state requested).1 (enter state requested).2 = state := by
  rfl

end RoundingContext
end IntvalpyKernel
