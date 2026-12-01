import kernel.KernelMathlib
import kernel.Binary64InfinityNanExclusion

/-!
WP-3 slice 3e: machine-checked independence of the declared binary64 checker
from an abstract compiled context. `RoundingMode`, `CheckerVerdict` and
`CheckerContext` are finite tags only. They do not model a process `fenv`,
exception flags, IEEE rounding modes, LLVM/Cython values, real `double` or any
compiled conformance. The interface is a non-claim description to be
strengthened only in WP-5.
-/

namespace IntvalpyKernel

namespace Binary64

/-- Syntactic rounding-mode tag. This is not a process `fenv` and not an IEEE
rounding-mode implementation. -/
inductive RoundingMode where
  | nearest
  | down
  | up
  | toward_zero
  deriving DecidableEq

/-- Finite checker verdict. This is not a rational, floating or IEEE value. -/
inductive CheckerVerdict where
  | accept
  | reject
  deriving DecidableEq

/-- Abstract compiled-interface description whose fields are side-channel data
that the declared checker does not read. -/
structure CheckerContext where
  roundingMode : RoundingMode
  exceptionFlags : Nat
  interfaceTag : Nat

/-- Pure reserved-pattern classifier over the Nat/Bit fields of slice 3a. -/
def reservedPatternVerdict (bits : Bits) : CheckerVerdict :=
  if bits.sign = false ∧ bits.exponent = 2047 ∧ bits.mantissa < 2 ^ 52 then
    CheckerVerdict.accept
  else
    CheckerVerdict.reject

/-- The declared checker interface ignores the entire compiled context. -/
def checkerInterface (_ctx : CheckerContext) (bits : Bits) : CheckerVerdict :=
  reservedPatternVerdict bits

/-- Context independence and exact agreement with the accepted 3d3 predicate.
The universal claim is over all abstract contexts; nothing is asserted about a
compiled implementation, observed process state or real `double`. -/
theorem binary64_checker_fenv_independence (bits : Bits)
    (c1 c2 : CheckerContext) :
    checkerInterface c1 bits = checkerInterface c2 bits ∧
    (checkerInterface c1 bits = CheckerVerdict.accept ↔
      reservedPositivePattern bits) := by
  constructor
  · rfl
  · simp [checkerInterface, reservedPatternVerdict, reservedPositivePattern]

end Binary64

end IntvalpyKernel
