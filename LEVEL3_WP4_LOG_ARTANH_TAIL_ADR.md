# ADR: WP-4 slice 3 — Mathlib artanh-tail rational witness for log

Status: `ADR_ACCEPTED` (2026-11-29, independent fresh-context review;
non-blocking P2 clarifications incorporated below). It follows the accepted
hybrid D3 ADR `LEVEL3_WP4_D3_TRANSCENDENTAL_APPROACH_ADR.md` (`acd989c`) and
the scoped WP-4 protocol in `proofs/GATE3_REPORT.md`. It does not declare
GATE-3 passed, C3/C4 closed, GATE-4 passed or Level 3 achieved.

## 1. Decision

Add one narrow `log` slice based on the pinned Mathlib revision
`6c9a0a07bbbce9b0205b16c83a17b8458f4bcdf9`. The slice is restricted to a
rational argument in `[1, 2]`, so the artanh argument

```text
z = (argument - 1) / (argument + 1)
```

lies in `[0, 1/3]` and satisfies the hypotheses of Mathlib's ready-made tail
lemmas. Pinned Mathlib supplies:

- `Real.log_eq_two_mul_artanh : 0 ≤ x → log x = 2 * artanh ((x-1)/(x+1))`
- `Real.sum_range_le_artanh : 0 ≤ z → z < 1 → Σ_{i<n} z^(2i+1)/(2i+1) ≤ artanh z`
- `Real.artanh_le_sum_range_add : 0 ≤ z → z < 1 → artanh z ≤ Σ_{i<n} z^(2i+1)/(2i+1) + z^(2n+1)/(1-z^2)`

The theorem takes rational endpoints `lo`, `hi` and proves the enclosure when
the supplied bracket contains `2*S_n(z)` and `2*S_n(z) + 2*z^(2n+1)/(1-z^2)`.
No dyadic exponent, no `log 2` reuse and no global argument reduction are
included in this slice. Inclusion tactics and `+native` are not used; no new
compiled or hardware trust enters the proof.

This slice does **not** reproduce the tighter tail used by the older
Oracle-style `_log_enclosure` helper, whose upper remainder divides by the
extra `(2*n+1)` factor. It uses the wider remainder that Mathlib proves ready
for machine checking on the pin. The older helper and its claim are unchanged.

## 2. Slice identifiers

| Artifact | Identifier |
|---|---|
| Bound claim | `kernel.log_artanh_tail_rational_witness_enclosure.v1` |
| Lean theorem | `log_artanh_tail_rational_witness_enclosure` |
| Proof file | `kernel/LogArtanhTailWitness.lean` |
| Python checker | `ip.check_log_artanh_tail_rational_witness_enclosure_proof` |
| POST document | `proofs/POST_STAGE6_LOG_ARTANH_TAIL_WITNESS_ENCLOSURE.md` |

No identifier contains `verified`. Spec and registry entries have empty
`external_hypotheses`. Exactly one allowed bound claim is added (70→71).

## 3. Formal content

The Lean signature is:

```lean
theorem log_artanh_tail_rational_witness_enclosure
    (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (argument_ge_one : 1 ≤ argument) (argument_le_two : argument ≤ 2)
    (lo hi : ℚ)
    (lower_witness :
      (lo : ℝ) ≤
        2 * ∑ i ∈ Finset.range order,
          ((((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ))
    (upper_witness :
      2 * (∑ i ∈ Finset.range order,
          ((((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ (2 * i + 1)) /
            (2 * i + 1 : ℝ)) +
        2 * ((((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ (2 * order + 1)) /
          (1 - (((argument - 1) / (argument + 1) : ℚ) : ℝ) ^ 2) ≤ (hi : ℝ)) :
    (lo : ℝ) ≤ Real.log (argument : ℝ) ∧
      Real.log (argument : ℝ) ≤ (hi : ℝ)
```

The proof derives nonnegativity and `< 1` for `z` from `1 ≤ argument`, rewrites
`Real.log` through `Real.log_eq_two_mul_artanh`, applies the two Mathlib tail
lemmas, scales them by `2`, and combines them with the witness hypotheses.
`argument_le_two` and `order_pos` are part of the scoped wire contract; they
keep the certificate narrow even though the pinned tail lemmas also hold for
`n = 0` and for larger arguments that still give `z < 1`. The proof has no
`sorry`, `admit`, `unsafe` or `axiom` declaration; trusted axioms remain a
subset of `propext`, `Classical.choice` and `Quot.sound`.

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

```text
z   = (argument - 1) / (argument + 1)
S_n = Σ_{i<n} z^(2*i+1) / (2*i+1)
R_n = z^(2*n+1) / (1 - z^2)
```

with exact `Fraction` arithmetic only. The remainder is Mathlib's
`artanh_le_sum_range_add` remainder; it has **no** extra `(2*n+1)` divisor.
The checker requires exactly `lo ≤ 2*S_n` and `2*S_n + 2*R_n ≤ hi` and derives
the real witness inequalities from exact rational comparisons.

Guard order is part of the contract: the checker first parses the strict wire
values, then checks `argument_in_bracket`, then `z_nonneg` and `z_lt_one`, and
only afterwards constructs `z`, `S_n` and `R_n`. An out-of-range argument or a
failed parse returns `CertificateCheck(False, ...)` with the downstream facts
false; no division is attempted on `argument + 1 = 0` or `1 - z^2 = 0`. For an
accepted argument, `argument + 1 ≥ 2` and `1 - z^2 ≥ 8/9 > 0`.

The spec declares exactly these nine `checked_facts`, each required to be
exactly `True` and to match the checker recomputation:

```text
rational_wire_parsed
order_positive
argument_in_bracket
z_nonneg
z_lt_one
lower_witness_recomputed
upper_witness_recomputed
log_witness_recomputed
log_artanh_tail_rational_witness_enclosure_holds
```

`log_witness_recomputed` is `True` iff all seven preceding recomputed validity
facts are `True`. `z_nonneg` and `z_lt_one` are `True` iff the checker
successfully recomputed those inequalities from the parsed rational argument.
`lower_witness_recomputed` and `upper_witness_recomputed` are `True` iff the
exact rational inequalities `lo ≤ 2*S_n` and `2*S_n + 2*R_n ≤ hi` hold. The
finite sum and tail are internal recomputations, not trusted wire fields. The
checker never reads `is_certified` or declared conformance flags.

Focused negative tests must reject false or missing facts, subclassed wire
values, booleans/floats/strings/`Fraction` objects in rational or order fields,
non-positive denominators, non-positive orders, arguments outside `[1, 2]`,
stale hashes, foreign claims and checker versions, and stateful envelope
objects. They must also verify direct-checker/trusted-base parity, that
`is_certified` cannot change acceptance, and that unknown plain fields are
ignored.

## 4. Boundaries and non-goals

- This is a **scoped WP-4 slice**. It does not close C3, GATE-4 or Level 3 and
  does not pass strict GATE-3.
- The inherited `kernel.outward_rounding_elementary.v1` log transfer and
  `kernel/ElementaryTransfer.lean` are unchanged. This slice adds a conditional
  Mathlib-backed witness; it does not replace or weaken them.
- The external hypothesis
  `rational_enclosures_for_exp_log_sin_and_cos_are_sound` remains in force.
  This slice does not remove or narrow it.
- No dyadic exponent, `log 2` recombination, global argument reduction,
  arbitrary-precision log operator, compiled log, libm, LLVM/Cython, hardware
  logarithm, IEEE-754 rounding, `fenv`, overflow/underflow, NaN/Infinity or
  real `double` claim is made.
- No theorem about `sin` or `cos` is added. `sin`/`cos` remain outside this
  slice.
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
