# ADR: WP-4 slice 4 — Mathlib alternating-series rational witness for cos

Status: `ADR_ACCEPTED` (2026-11-29, independent fresh-context review;
non-blocking P2 clarifications incorporated below). It follows the accepted
hybrid D3 ADR `LEVEL3_WP4_D3_TRANSCENDENTAL_APPROACH_ADR.md` (`acd989c`) and
the scoped WP-4 protocol in `proofs/GATE3_REPORT.md`. It does not declare
GATE-3 passed, C3/C4 closed, GATE-4 passed or Level 3 achieved.

## 1. Decision

Add one narrow `cos` slice based on the pinned Mathlib revision
`6c9a0a07bbbce9b0205b16c83a17b8458f4bcdf9`. The slice is restricted to a
rational argument in `[0, 1]`, so the alternating terms

```text
f n = argument^(2*n) / (2*n)!
```

are nonnegative, antitone and summable. Pinned Mathlib supplies:

- `Real.cos_eq_tsum : cos x = ∑' n, (-1)^n * x^(2*n) / (2*n)!`
- `Real.summable_pow_div_factorial x : Summable (fun n => x^n / n!)`
- `Summable.comp_injective` for the even-index subsequence
- `alternating_series_error_bound : Antitone f → Summable f →
  |tsum (-1)^n f n - sum_{i<n} (-1)^i f i| ≤ f n`

The theorem takes rational endpoints `lo`, `hi` and proves the enclosure when
the supplied bracket contains `S_n - R_n` and `S_n + R_n`, where

```text
S_n = Σ_{m<n} (-1)^m * argument^(2*m) / (2*m)!
R_n = argument^(2*n) / (2*n)!
```

No sign reduction, negative argument, periodic reduction, `pi` reduction,
dyadic exponent, parity-aware one-sided bracket, inclusion tactic or `+native`
is included in this slice. Inclusion tactics and `+native` are not used; no new
compiled or hardware trust enters the proof.

This slice does **not** replace the tighter parity-aware bracket used by the
older Oracle-style `_alternating_enclosure` helper, whose upper endpoint depends
on the parity of `order`. It uses the symmetric Mathlib
`alternating_series_error_bound` remainder so that the proof surface stays
minimal. The older helper and its claim are unchanged. A separate `sin` slice
will be handled by its own accepted ADR.

## 2. Slice identifiers

| Artifact | Identifier |
|---|---|
| Bound claim | `kernel.cos_rational_witness_enclosure.v1` |
| Lean theorem | `cos_rational_witness_enclosure` |
| Proof file | `kernel/CosRationalWitness.lean` |
| Python checker | `ip.check_cos_rational_witness_enclosure_proof` |
| POST document | `proofs/POST_STAGE6_COS_RATIONAL_WITNESS_ENCLOSURE.md` |

No identifier contains `verified`. Spec and registry entries have empty
`external_hypotheses`. Exactly one allowed bound claim is added (71→72).

## 3. Formal content

The Lean signature is:

```lean
theorem cos_rational_witness_enclosure
    (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (argument_nonneg : 0 ≤ argument) (argument_le_one : argument ≤ 1)
    (lo hi : ℚ)
    (lower_witness :
      (lo : ℝ) ≤
        (((∑ m ∈ Finset.range order,
            (-1 : ℚ) ^ m * argument ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
          - ((argument ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ))
    (upper_witness :
      (((∑ m ∈ Finset.range order,
          (-1 : ℚ) ^ m * argument ^ (2 * m) / ((2 * m).factorial : ℚ)) : ℚ) : ℝ)
        + ((argument ^ (2 * order) / ((2 * order).factorial : ℚ) : ℚ) : ℝ) ≤ (hi : ℝ)) :
    (lo : ℝ) ≤ Real.cos (argument : ℝ) ∧
      Real.cos (argument : ℝ) ≤ (hi : ℝ)
```

The proof casts the rational hypotheses to `x = (argument : ℝ)` with
`0 ≤ x ≤ 1`, defines `f n = x^(2*n)/(2*n)!`, proves `Antitone f` from
`pow_le_pow_of_le_one` and `Nat.factorial_le`, proves `Summable f` from
`Real.summable_pow_div_factorial x` composed with the injective map `n ↦ 2*n`,
rewrites the alternating tsum through `Real.cos_eq_tsum`, and applies
`alternating_series_error_bound`. `abs_sub_le_iff` then yields the two
inequalities combined with `lower_witness` and `upper_witness`.

`order_pos` is part of the scoped wire contract even though the pinned Mathlib
error bound also holds for `order = 0`; it prevents a degenerate certificate.
The Lean proof intentionally keeps the hypothesis unused, so the pinned linter
may emit an unused-variable warning for it; this is acceptable and mirrors the
log slice, where the scoped bracket hypotheses are likewise not all needed by
the analytic lemma. The proof has no `sorry`, `admit`, `unsafe` or `axiom`
declaration; trusted axioms remain a subset of `propext`, `Classical.choice`
and `Quot.sound`.

### Checker contract

The certificate must be a built-in `Certificate` instance. The envelope and
all proof-input values pass through the exact-built-in normalizer introduced by
GATE-3: `claim`, `checker_version` and `inputs_hash` are built-in `str`;
`proof` is a built-in `dict`; subclasses of `dict`, `list`, `tuple`, `str`,
`int`, `bool` and `float` are rejected before digest comparison and fact
recomputation. Envelope fields are checked strictly; unknown plain fields inside
`proof.inputs` are ignored.

`argument`, `lo` and `hi` use the strict rational wire
`{'numerator': <int>, 'denominator': <int>}` with exact built-in integers and
positive denominators. `order` is an exact built-in positive `int`, not a
`bool`, float, string, `Fraction` or numeric subclass. The checker recomputes

```text
S_n = Σ_{m<order} (-1)^m * argument^(2*m) / (2*m)!
R_n = argument^(2*order) / (2*order)!
```

with exact `Fraction` arithmetic only. The remainder is Mathlib's
`f order` from `alternating_series_error_bound`; it is symmetric and has **no**
parity-dependent endpoint. The checker requires exactly
`lo ≤ S_n - R_n` and `S_n + R_n ≤ hi`.

Guard order is part of the contract: the checker first parses the strict wire
values, then checks `order_positive` and `argument_in_unit_interval`, and only
afterwards computes `S_n` and `R_n`. Invalid wire values or an argument outside
`[0, 1]` return `CertificateCheck(False, ...)` with downstream facts false; no
factorial or fraction computation is attempted on an invalid wire. Since
`0 ≤ argument ≤ 1` and `order > 0`, both `S_n` and `R_n` are finite exact
rationals and `R_n ≥ 0`.

The spec declares exactly these nine `checked_facts`, each required to be
exactly `True` and to match the checker recomputation:

```text
rational_wire_parsed
order_positive
argument_in_unit_interval
partial_sum_recomputed
remainder_recomputed
lower_witness_recomputed
upper_witness_recomputed
cos_witness_recomputed
cos_rational_witness_enclosure_holds
```

`partial_sum_recomputed` and `remainder_recomputed` are `True` iff the checker
successfully computed the corresponding exact `Fraction` values from the
parsed wire; those values are internal and are not trusted wire fields. The
witness inequalities are recomputed from the exact `argument`/`order` wire
values. `cos_witness_recomputed` is `True` iff the seven preceding recomputed
validity facts are `True`; `cos_rational_witness_enclosure_holds` mirrors that
conjunction. The checker never reads `is_certified` or declared conformance
flags.

Focused negative tests must reject false or missing facts, subclassed wire
values, booleans/floats/strings/`Fraction` objects in rational or order fields,
non-positive denominators, non-positive orders, arguments outside `[0, 1]`,
stale hashes, foreign claims and checker versions, and stateful envelope
objects. They must also verify direct-checker/trusted-base parity, that
`is_certified` cannot change acceptance, and that unknown plain fields are
ignored.

## 4. Boundaries and non-goals

- This is a **scoped WP-4 slice**. It does not close C3, GATE-4 or Level 3 and
  does not pass strict GATE-3.
- The inherited `kernel.outward_rounding_elementary.v1` cos bound and
  `kernel/ElementaryTransfer.lean` are unchanged. This slice adds a conditional
  Mathlib-backed witness; it does not replace or weaken them.
- The external hypothesis
  `rational_enclosures_for_exp_log_sin_and_cos_are_sound` remains in force.
  This slice narrows nothing by removing that hypothesis; it adds a separate
  machine-checked theorem for `argument ∈ [0, 1]`.
- No theorem about `sin` is added. The parity-aware helper
  `_alternating_enclosure` is not changed by this slice.
- No negative-argument reduction, sign reduction, `Real.cos_abs`, periodic
  reduction, dyadic precision generator, compiled cos, libm, LLVM/Cython,
  hardware cosine, IEEE-754 rounding, `fenv`, overflow/underflow, NaN/Infinity,
  real `double` or general arbitrary-precision cos operator is claimed.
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
- Integration points are exactly: a new root in `proofs/lakefile.toml`; a new
  section in `doc/generate_proof_specs.py` with regenerated
  `doc/src/proof_specs.rst`; new exports in `intvalpy/kernel/__init__.py`; the
  claim constant, spec, facts and checker in
  `intvalpy/kernel/proof_carrying.py`; an entry in `_TRUSTED_BASE_CHECKERS`
  mirrored by `test/test_trusted_base.py`; a theorem entry in
  `proofs/theorem_registry.json`; one allowed claim in `proofs/toolchain.json`;
  and regenerated `proofs/theorem_manifest.json`.
- Verification before commit uses the exact commands in
  `GAP_LEVEL3_PLAN.md §5`: pinned `lake build IntvalpyKernel`;
  `manage_theorem_manifest.py --generate` followed by `--check`;
  `generate_proof_specs.py --check`; focused `unittest discover` for the new
  contract, trusted-base registry tests and generated-spec tests; full
  `unittest discover` from `/tmp/opencode` against the freshly installed wheel;
  `git diff --check`; removal of `build/` and
  `intvalpy/kernel/interval_arithmetics.cpp`; no push.
- Audit artifacts and `CURRENT_DESC.md` remain untracked.
