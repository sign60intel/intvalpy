# POST Stage 6: Kaucher zero-divisor iff core

This document records the scope of the WP-2 step 2 classification slice. The
envelope remains `stage6`/`declared`; this is not a Level 3 declaration.

## Claim and theorem

- Bound claim: `kernel.kaucher_zero_divisor_iff.v1`
- Lean theorem: `kaucher_zero_divisor_iff`
- Proof file: `kernel/KaucherZeroDivisorIff.lean`
- Python checker: `ip.check_kaucher_zero_divisor_iff_proof`

For every pair of finite rational endpoint intervals, the theorem states:

```text
krMul left right = [0,0]
iff
  max (posPart left.lower * posPart right.lower)
      (negPart left.upper * negPart right.upper)
  =
  max (posPart left.upper * negPart right.lower)
      (negPart left.lower * posPart right.upper)
and
  max (posPart left.upper * posPart right.upper)
      (negPart left.lower * negPart right.lower)
  =
  max (posPart left.lower * negPart right.upper)
      (negPart left.upper * posPart right.lower)
```

No `IsProper` hypothesis is used. Proper, improper, crossing, touching and
zero-interval operands are all covered. This completes the finite rational
endpoint characterization; it does not replace the previous witness theorems
with a semantic sign taxonomy.

## Nontrivial zero divisors

The nontrivial condition `left ≠ zeroInterval ∧ right ≠ zeroInterval` is the
same endpoint characterization with two additional facts. The certificate
checker recomputes `left_nonzero` and `right_nonzero` from the operands and
rejects a declared value that does not match. There is no second theorem in
this slice.

## Checker semantics

The checker recomputes both endpoint equations, the exact rational Kaucher
product, the iff value and the two nonzero facts. It accepts certificates when
the declared values match and the iff holds. This validates both directions of
the classification: a zero product with both endpoint equations true, and a
nonzero product with at least one endpoint equation false. Product substitution,
malformed or non-rational pairs, missing fields, stale hashes, other claims and
other checker versions are rejected.

## Boundaries

This slice does not claim:

- a semantic sign-pattern taxonomy or a new witness class;
- full division or inverse support;
- unbounded or infinite zero-divisor results;
- decorations, IEEE flavors, IEEE-754 flags, NaN/infinity, binary64, libm,
  Cython or compiled-kernel conformance;
- point-value, DAG, solution-set or optimal enclosures;
- any `verified` status or a Level 3 declaration.

The proof has no `sorry`, `admit`, `unsafe` or `axiom` declarations. Its axioms
are `propext`, `Classical.choice` and `Quot.sound`. `external_hypotheses` is
empty. The manifest keeps `stage6`/`declared`, the freeze tag, the toolchain pin
except for the single added allowed claim, and `ORACLE_NON_CLAIMS` unchanged.
