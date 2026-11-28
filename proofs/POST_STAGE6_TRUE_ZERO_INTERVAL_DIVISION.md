# POST Stage 6: True zero-interval division core

This document records the scope of the WP-2 step 2 algebraic slice. The
envelope remains `stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.true_zero_interval_division.v1`
- Lean theorem: `true_zero_interval_division_laws`
- Proof file: `kernel/TrueZeroIntervalDivision.lean`
- Python checker: `ip.check_true_zero_interval_division_proof`

The theorem proves both orientations for any finite rational `Interval`:

1. `krDiv operand zeroInterval = zeroInterval`;
2. `krDiv zeroInterval operand = zeroInterval`.

`krDiv` is the unguarded algebraic operation `krMul left (reciprocal right)`.
In the finite rational endpoint model, `reciprocal [0,0] = [0,0]` because the
total field convention gives `1 / 0 = 0`. The checker independently recomputes
both orientations with the same endpoint formula and requires the declared
result to be exactly `[0,0]`.

## Boundaries

This theorem does not supersede any guarded or decorated boundary policy:

- the WP-1 `containsZero` guard still returns `Option.none` for zero-containing
  denominators and remains unchanged;
- the WP-2 division slice still returns NaI for exact `[0,0]` denominators and
  `none` for nondegenerate zero divisors, and remains unchanged;
- the WP-2 inverse slice still returns NaI for `[0,0]` and `none` for
  nondegenerate zero divisors, and remains unchanged;
- no IEEE 1788 flavor, IEEE-754 flag, NaN/infinity, binary64, libm, Cython or
  compiled-kernel conformance is claimed.

The result is a total algebraic endpoint identity, not a claim that `0/0` has a
classical field value and not a point-value enclosure. Full division support,
zero-divisor division policy and the full iff classification of Kaucher zero
divisors remain outside this claim.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are `propext`, `Classical.choice` and `Quot.sound`. `external_hypotheses` is
empty. The manifest keeps `stage6`/`declared`, the freeze tag, the toolchain pin
except for the single added allowed claim, and `ORACLE_NON_CLAIMS` unchanged.
