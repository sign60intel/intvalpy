# ADR: WP-4 slice 2 — Mathlib `Real.exp_bound` rational witness enclosure

Status: `ADR_ACCEPTED` (2026-11-29, independent fresh-context review;
non-blocking P2 clarifications incorporated below). It follows the accepted
hybrid D3 ADR `LEVEL3_WP4_D3_TRANSCENDENTAL_APPROACH_ADR.md` (`acd989c`) and
the scoped WP-4 protocol in `proofs/GATE3_REPORT.md`. It does not declare
GATE-3 passed, C3/C4 closed, GATE-4 passed or Level 3 achieved.

## 1. Decision

Add one narrow `exp` slice based on the pinned Mathlib revision
`6c9a0a07bbbce9b0205b16c83a17b8458f4bcdf9`. On the unit ball `|argument| ≤ 1`
and for a positive series order `n`, Mathlib's `Real.exp_bound` gives

```text
|exp x - Σ_{m<n} x^m/m!| ≤ |x|^n * (n+1)/(n!*n)
```

with all terms interpreted in `ℝ`. The Lean theorem takes rational endpoints
`lo`, `hi`, a rational `argument` and a positive natural `order` as witnesses,
and proves the enclosure when the rational partial sum minus/plus the rational
remainder bracket lies inside `[lo, hi]`. No inclusion tactic is needed in this
slice, so `+native` never enters the trusted base.

This slice does **not** implement global argument reduction, dyadic `exp`
rounding, compiled libm, LLVM/Cython, a hardware exponential, IEEE-754
rounding, `fenv`, or a general arbitrary-precision `exp` operator. It proves a
conditional enclosure for the declared rational witness on `|argument| ≤ 1`.

## 2. Slice identifiers

| Artifact | Identifier |
|---|---|
| Bound claim | `kernel.exp_rational_witness_enclosure.v1` |
| Lean theorem | `exp_rational_witness_enclosure` |
| Proof file | `kernel/ExpRationalWitness.lean` |
| Python checker | `ip.check_exp_rational_witness_enclosure_proof` |
| POST document | `proofs/POST_STAGE6_EXP_RATIONAL_WITNESS_ENCLOSURE.md` |

No identifier contains `verified`. Spec and registry entries have empty
`external_hypotheses`. Exactly one allowed bound claim is added (69→70).

## 3. Formal content

For rational `argument`, `lo`, `hi`, positive natural `order`, with
`|argument| ≤ 1`, `lo`, `hi` rational witnesses and

```text
lo ≤ S_n(argument) - R_n(argument)
S_n(argument) + R_n(argument) ≤ hi

where
S_n(x) = Σ_{m<n} x^m / m.factorial
R_n(x) = |x|^n * (n+1) / (n.factorial * n)
```

The Lean signature is:

```lean
theorem exp_rational_witness_enclosure
    (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (abs_argument : |argument| ≤ 1)
    (lo hi : ℚ)
    (lower_witness :
      (lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            argument ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          - |(argument : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ))
    (upper_witness :
      (((∑ m ∈ Finset.range order,
          argument ^ m / (m.factorial : ℚ)) : ℚ) : ℝ)
          + |(argument : ℝ)| ^ order *
              (order.succ / (order.factorial * order) : ℝ) ≤ (hi : ℝ)) :
    (lo : ℝ) ≤ Real.exp (argument : ℝ) ∧
      Real.exp (argument : ℝ) ≤ (hi : ℝ)
```

The unit-ball hypothesis is expressed on `ℚ` and cast to `ℝ` in the proof.
The theorem proves `(lo : ℝ) ≤ Real.exp (argument : ℝ) ≤ (hi : ℝ)`. The proof
uses `Real.exp_bound` and `abs_sub_le_iff`, with exact casts from rational
finite sums. It has no `sorry`, `admit`, `unsafe` or `axiom` declaration;
trusted axioms remain a subset of `propext`, `Classical.choice` and
`Quot.sound`.

### Checker contract

The certificate must be a built-in `Certificate` instance. The envelope and
all proof-input values pass through the exact-built-in normalizer introduced
by GATE-3: `claim`, `checker_version` and `inputs_hash` are built-in `str`;
`proof` is a built-in `dict`; subclasses of `dict`, `list`, `tuple`, `str`,
`int`, `bool` and `float` are rejected before digest comparison and fact
recomputation. Unknown plain top-level fields are ignored.

`argument`, `lo` and `hi` use the strict rational wire
`{'numerator': <int>, 'denominator': <int>}` with exact built-in integers and
positive denominators. `order` is an exact built-in positive `int`, not a
`bool`, float, string, `Fraction` or numeric subclass. The checker recomputes
the partial sum and remainder with exact `Fraction` arithmetic only.

The spec declares exactly these nine `checked_facts`, each required to be
exactly `True` and to match the checker recomputation:

```text
rational_wire_parsed
order_positive
argument_in_unit_ball
partial_sum_recomputed
remainder_recomputed
lower_witness_recomputed
upper_witness_recomputed
exp_witness_recomputed
exp_rational_witness_enclosure_holds
```

`exp_witness_recomputed` is `True` iff all seven preceding recomputed validity
facts (`rational_wire_parsed`, `order_positive`, `argument_in_unit_ball`,
`partial_sum_recomputed`, `remainder_recomputed`, `lower_witness_recomputed`,
`upper_witness_recomputed`) are `True`. `partial_sum_recomputed` and
`remainder_recomputed` are `True` iff the checker successfully recomputed the
corresponding exact `Fraction` value from the parsed `argument`/`order` wire
values using exact arithmetic; those values are internal and are not trusted
from proof inputs. The witness inequalities and the unit-ball condition are
derived from supplied wire values; the Lean theorem's assumptions are the same
inequalities, not trust in declared flags. The checker never reads
`is_certified` or declared conformance flags.

Focused negative tests must reject false or missing facts, subclassed wire
values, booleans/floats/strings/`Fraction` objects in rational or order fields,
non-positive denominators, non-positive orders, arguments outside the unit
ball, stale hashes, foreign claims and checker versions, and stateful envelope
objects. They must also verify direct-checker/trusted-base parity, that
`is_certified` cannot change acceptance, and that unknown plain fields are
ignored.

## 4. Boundaries and non-goals

- This is a **scoped WP-4 slice**. It does not close C3, GATE-4 or Level 3 and
  does not pass strict GATE-3.
- The inherited `kernel.outward_rounding_elementary.v1` exp bound and
  `kernel/ElementaryTransfer.lean` are unchanged. This slice adds a conditional
  Mathlib-backed witness; it does not replace or weaken them.
- The external hypothesis
  `rational_enclosures_for_exp_log_sin_and_cos_are_sound` remains in force.
  This slice narrows nothing by removing that hypothesis; it adds a separate
  machine-checked theorem for `|argument| ≤ 1`.
- No theorem about `log`, `sin` or `cos` is added. `log`/`sin`/`cos` remain
  outside this slice.
- No compiled `exp`, libm conformance, argument reduction beyond the unit-ball
  hypothesis, dyadic precision generator, IEEE-754 rounding, `fenv`,
  overflow/underflow, NaN/Infinity, real `double`, LLVM or Cython claim is made.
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
