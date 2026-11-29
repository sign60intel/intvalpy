# ADR: WP-4 D3 — hybrid approach to transcendental enclosures and remainder bounds

Status: `ADR_ACCEPTED` by independent fresh-context review before any WP-4 proof
code was written. The first review returned `ADR_NEEDS_REVISION` (P1 on the
excluded-claim block and checker wire contract, P2 on Mathlib lemma names and
verification commands); the revised ADR returned `ADR_ACCEPTED` with no findings.
D3 was chosen by explicit user decision on 2026-11-29 and recorded in
`CURRENT_DESC.md`. This ADR elaborates
`GAP_LEVEL3_PLAN.md §§6–7` and starts WP-4 only under the scoped WP-3 protocol
recorded in `proofs/GATE3_REPORT.md`. It does not declare GATE-3 passed, C3/C4
closed, GATE-4 passed or Level 3 achieved.

## 1. Decision

Use a **hybrid** transcendental strategy on the pinned Mathlib revision
`6c9a0a07bbbce9b0205b16c83a17b8458f4bcdf9`:

1. `sqrt`, `exp` and `log` use ready Mathlib results and inclusion operators:
   - `sqrt`: `Real.le_sqrt_of_sq_le`, `Real.sqrt_le_left`, and the dyadic
     `lowerSqrt`/`upperSqrt` operators with spec lemmas `lowerSqrt_le` and
     `le_upperSqrt` in
     `Mathlib/Tactic/Inclusion/Extension/IntervalDyadicReal/Sqrt.lean`;
   - `exp`: `Real.exp_bound` and `expPoint_mem`/
     `expRatTaylor_mem`;
   - `log`: `Real.log_eq_two_mul_artanh`,
     `Real.sum_range_le_artanh`, `Real.artanh_le_sum_range_add` and
     `logPoint_mem`.
2. `sin` and `cos` need explicit machine-checked remainder bounds built on
   Mathlib's `Real.sin_eq_tsum`/`Real.cos_eq_tsum`,
   `alternating_series_error_bound`, the fixed low-order `Real.sin_bound`/
   `Real.cos_bound`, and periodic reduction. There is no general-ready
   inclusion operator for these two functions on the pinned revision.
3. Inclusion tactics are allowed only with `+kernel`. The `+native` mode is
   forbidden because it would add the compiler to the trusted base.
4. Each elementary function remains a separate narrow slice. The first slice is
   a `sqrt` rational-witness enclosure; no series remainder is proved in it.

## 2. First slice identifiers

| Artifact | Identifier |
|---|---|
| Bound claim | `kernel.sqrt_rational_witness_enclosure.v1` |
| Lean theorem | `sqrt_rational_witness_enclosure` |
| Proof file | `kernel/SqrtRationalWitness.lean` |
| Python checker | `ip.check_sqrt_rational_witness_enclosure_proof` |
| POST document | `proofs/POST_STAGE6_SQRT_RATIONAL_WITNESS_ENCLOSURE.md` |

No identifier contains `verified`. The spec and registry entries have empty
`external_hypotheses`. Exactly one allowed bound claim is added (68→69).

## 3. Formal content of the first slice

For rational `argument`, `lo`, `hi`:

```lean
theorem sqrt_rational_witness_enclosure
    (argument : ℚ) (nonnegative : 0 ≤ argument)
    (lo hi : ℚ) (lo_nonnegative : 0 ≤ lo) (hi_nonnegative : 0 ≤ hi)
    (lower_square : lo ^ 2 ≤ argument)
    (upper_square : argument ≤ hi ^ 2) :
    (lo : ℝ) ≤ Real.sqrt (argument : ℝ) ∧
      Real.sqrt (argument : ℝ) ≤ (hi : ℝ)
```

The proof uses only `Real.le_sqrt_of_sq_le` for the lower endpoint and
`Real.sqrt_le_left` with `exact_mod_cast` for the upper endpoint. It has no
`sorry`, `admit`, `unsafe` or `axiom` declaration; trusted axioms remain a subset
of `propext`, `Classical.choice` and `Quot.sound`.

### Checker contract

The certificate envelope and every proof-input value pass through the
exact-built-in normalizer introduced by the GATE-3 remediation: `claim`,
`checker_version` and `inputs_hash` must be built-in `str`; `proof` must be a
built-in `dict`; subclasses of `dict`, `list`, `tuple`, `str`, `int`, `bool` and
`float` are rejected before digest comparison or fact recomputation. Unknown
plain-built-in fields are ignored by the fact function.

`argument`, `lo` and `hi` use the strict rational wire shape
`{'numerator': <int>, 'denominator': <int>}` with exact built-in integers and a
positive denominator. Decimal floats, strings, `Fraction` objects, booleans and
numeric subclasses are not accepted as wire values. The checker converts them
to `Fraction` only after normalization.

The spec declares exactly these eight `checked_facts`, each required to be
exactly `True` and to match the checker recomputation:

```text
rational_wire_parsed
argument_nonnegative
endpoints_nonnegative
endpoint_order
lower_square_bound
upper_square_bound
sqrt_witness_recomputed
sqrt_rational_witness_enclosure_holds
```

`rational_wire_parsed` and `sqrt_witness_recomputed` record local rechecks,
not analytic hypotheses. `endpoint_order`, the endpoint nonnegativities and both
square inequalities are derived from the supplied rational wire values; the
Lean theorem's assumptions are the same inequalities, not a trust in declared
flags. The checker never reads `is_certified` or declared conformance flags.

Focused negative tests must reject false or missing facts, subclassed wire
values, booleans or floats in integer fields, non-positive denominators, stale
hashes, foreign claims and checker versions, and stateful envelope objects.
They must also verify direct-checker/trusted-base parity, that `is_certified`
cannot change acceptance, and that unknown plain fields are ignored.

## 4. Boundaries and non-goals

- This is a **scoped WP-4 slice**. It does not close C3, GATE-4 or Level 3 and
  does not pass strict GATE-3.
- The weak canonical `sqrt` bound in `kernel/SqrtOutward.lean` and the directed
  rounding transfer in `kernel/ElementaryTransfer.lean` are unchanged. This
  slice adds a tighter rational witness; it does not replace or weaken them.
- No dyadic precision generator is proved in the first slice; widths of
  generated dyadic enclosures are deferred to a later `sqrt` slice.
- No theorem about `exp`, `log`, `sin` or `cos` is added in this slice.
  `machine_checked_transcendental_theorems` and
  `machine_checked_series_remainders` remain excluded.
- External hypothesis `rational_enclosures_for_exp_log_sin_and_cos_are_sound`
  is **not** removed or broadened by this slice. Its existing narrowing that
  excludes `sqrt` is preserved.
- No real `double`, IEEE-754 rounding, `fenv`, overflow/underflow/subnormal
  policy, NaN/Infinity, hardware `SQRTSD`, libm, Cython, LLVM, compiled
  conformance or global argument reduction is claimed.
- Binary64 artifacts stay isolated. The checker is pure over `Fraction` and
  built-in wire types; no compiled extension is imported by the checker.

## 5. Governance invariants

- Manifest stays `"stage": "stage6"`, `"status": "declared"`; freeze tag,
  toolchain pin, five `ORACLE_NON_CLAIMS` and existing excluded-claim lists are
  unchanged.
- The excluded-claim list for this slice is exactly the seven inherited tokens
  below. No token is added or removed. It is byte-identical in the Python spec,
  registry entry, generated manifest and generated docs, and the same block is
  reproduced in the POST document:

```text
verified_compiled_kernel
IEEE_754_rounding
Cython_extension_conformance
transcendental_operations
machine_checked_series_remainders
verified_libm_conformance
global_argument_reduction
```

- One theorem, one claim, one checker, one POST document, focused tests and one
  fresh-context audit constitute the slice. This ADR is committed separately
  before the slice commit.
- Verification before commit uses the exact commands in
  `GAP_LEVEL3_PLAN.md §5`: pinned `lake build IntvalpyKernel`;
  `manage_theorem_manifest.py --generate` followed by `--check`;
  `generate_proof_specs.py --check`; focused `unittest discover` for the new
  contract, trusted-base registry tests (including negative tests) and
  generated-spec tests; full `unittest discover` from `/tmp/opencode` against
  the freshly installed wheel; `git diff --check`; removal of `build/` and
  `intvalpy/kernel/interval_arithmetics.cpp`; no push.
- Audit artifacts and `CURRENT_DESC.md` remain untracked.
