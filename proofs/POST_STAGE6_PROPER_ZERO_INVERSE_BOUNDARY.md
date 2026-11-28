# POST Stage 6: Proper zero-inverse boundary core

This document records the scope of the WP-2 unary-inverse narrow slice. The
envelope remains `stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.proper_zero_inverse_boundary.v1`
- Lean theorem: `proper_zero_inverse_boundary_laws`
- Proof file: `kernel/ProperZeroInverseBoundary.lean`
- Python checker: `ip.check_proper_zero_inverse_boundary_proof`

The theorem has exactly three laws for a proper finite rational operand with a
non-`ILL` decoration:

1. `isPointZero operand = true` gives `some .nai`;
2. `containsZero operand = true` with `isPointZero operand = false` gives
   `none`;
3. `containsZero operand = false` gives `some (.finite (inv operand h) decoration)`,
   where `h : avoidsZero operand` follows from the WP-1 theorem
   `containsZero_eq_false_iff_avoidsZero`.

`isPointZero` is the existing Bool predicate from
`kernel/ProperZeroDivisorBoundary.lean`. The zero-free branch recomputes
`(1/lower, 1/upper)`, not the reversed reciprocal endpoints `(1/upper, 1/lower)`
used by `krDiv`. The WP-1 inverse laws and the WP-2 division slice are not
modified.

## Meaning of `none` and NaI

`none` is an `Option.none`, not an interval value: it is neither `empty` nor an
endpoint pair, and it asserts no algebraic result for `1/0`. The point-zero law
uses the finite rational Kaucher convention `NaI`; it is not a claim about any
IEEE 1788 flavor. The set-based flavor instead gives `empty` for `1/[0,0]`, and
the compiled kernel raises `ValueError` when zero belongs to the projection.

The definition also specifies propagation rules for `nai`, `empty` and `ILL`
operands. Those rules are **not** part of this bound claim and are **not**
claimed by the Python checker: both checker and certificate inputs reject such
operands as outside the scope of the three laws above.

## Boundaries

This slice does not claim:

- full inverse or division support;
- unbounded or infinite inverse results, improper zero divisors or NaN cases;
- algebraic division by `[0,0]`, zero-divisor division or a full iff
  classification of Kaucher zero divisors;
- IEEE-1788 flavor conformance, IEEE-754 rounding, exception flags, `fenv`,
  binary64, libm, Cython or compiled-kernel conformance;
- powers, transcendental operations, DAG/solution-set enclosure or optimal
  enclosures;
- any `verified` status or a Level 3 declaration.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are `propext`, `Classical.choice` and `Quot.sound`. `external_hypotheses` is
empty. The manifest keeps `stage6`/`declared`, the freeze tag, the toolchain pin
except for the single added allowed claim, and `ORACLE_NON_CLAIMS` unchanged.
