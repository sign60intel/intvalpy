# ADR: WP-4 slice 5 — Mathlib alternating-series rational witness for sin

Status: `ADR_ACCEPTED`. An independent fresh-context review accepted this ADR
(P0/P1: 0; P2: 3 non-blocking) before any repository proof code was written. It
follows the accepted hybrid D3 ADR
`LEVEL3_WP4_D3_TRANSCENDENTAL_APPROACH_ADR.md` (`acd989c`) and the scoped WP-4
protocol in `proofs/GATE3_REPORT.md`. It does not declare GATE-3 passed,
C3/C4 closed, GATE-4 passed or Level 3 achieved.

## 1. Decision

Add one narrow `sin` slice based on the pinned Mathlib revision
`6c9a0a07bbbce9b0205b16c83a17b8458f4bcdf9`. The slice is restricted to a
rational argument on the unit ball `|argument| ≤ 1`, with explicit sign
handling but no periodic reduction. Let

```text
m   = |argument|
S_n = Σ_{i<n} (-1)^i * m^(2*i+1) / (2*i+1)!
R_n = m^(2*n+1) / (2*n+1)!
```

On `0 ≤ m ≤ 1` the terms `f i = m^(2*i+1)/(2*i+1)!` are nonnegative,
antitone and summable. Pinned Mathlib supplies `Real.sin_eq_tsum`,
`Real.summable_pow_div_factorial`, `Summable.comp_injective` and
`alternating_series_error_bound`, giving `S_n ≤ sin m ≤ S_n + R_n`. The theorem
uses `Real.sin_neg` to flip the bracket for negative arguments:

```text
0 ≤ argument : [S_n - R_n, S_n + R_n]
argument < 0 : [-(S_n + R_n), -(S_n - R_n)]
```

The witness hypotheses in the Lean statement use `if 0 ≤ argument then ... else
...` so that the checker and the theorem consume the same oriented bracket.
No periodic reduction, `pi` reduction, dyadic exponent, parity-aware one-sided
bracket, inclusion tactic or `+native` is included. Inclusion tactics and
`+native` are not used; no new compiled or hardware trust enters the proof.
The D3 `Real.sin_bound` and periodic-reduction strategy is deferred to a later
full `sin` slice; this scoped slice only proves the rational unit-ball witness
with explicit sign handling.

This slice does **not** replace the parity-aware bracket in the older
`_alternating_enclosure` helper, and that helper is unchanged. It also does not
remove or narrow the external transcendental hypothesis.

## 2. Slice identifiers

| Artifact | Identifier |
|---|---|
| Bound claim | `kernel.sin_rational_witness_enclosure.v1` |
| Lean theorem | `sin_rational_witness_enclosure` |
| Proof file | `kernel/SinRationalWitness.lean` |
| Python checker | `ip.check_sin_rational_witness_enclosure_proof` |
| POST document | `proofs/POST_STAGE6_SIN_RATIONAL_WITNESS_ENCLOSURE.md` |

No identifier contains `verified`. Spec and registry entries have empty
`external_hypotheses`. Exactly one allowed bound claim is added (72→73).

## 3. Formal content

The Lean signature is:

```lean
theorem sin_rational_witness_enclosure
    (argument : ℚ) (order : ℕ) (order_pos : 0 < order)
    (abs_argument : |argument| ≤ 1)
    (lo hi : ℚ)
    (lower_witness :
      (lo : ℝ) ≤
        if 0 ≤ argument then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            - ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
        else
          -((((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            + ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)))
    (upper_witness :
      (if 0 ≤ argument then
          (((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            + ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ)
        else
          -((((∑ m ∈ Finset.range order,
              (-1 : ℚ) ^ m * |argument| ^ (2 * m + 1) /
                ((2 * m + 1).factorial : ℚ)) : ℚ) : ℝ)
            - ((|argument| ^ (2 * order + 1) /
                ((2 * order + 1).factorial : ℚ) : ℚ) : ℝ))) ≤ (hi : ℝ)) :
    (lo : ℝ) ≤ Real.sin (argument : ℝ) ∧
      Real.sin (argument : ℝ) ≤ (hi : ℝ)
```

The proof defines `m = |argument|`, proves the nonnegative-magnitude bracket
with the same alternating-series ingredients as the accepted `cos` slice, then
splits on `0 ≤ argument`. In the nonnegative case it rewrites `m = argument`;
in the negative case it rewrites `(argument : ℝ) = -m` and uses
`Real.sin_neg` to flip the two inequalities. Rational finite sums and remainders
are cast through `ℚ → ℝ` explicitly. `order_pos` is part of the scoped wire
contract even though the pinned Mathlib error bound also holds for `order = 0`;
the proof only binds a harmless alias for it so the linter stays quiet, and the
alias is not used in any mathematical step. The proof has no `sorry`, `admit`,
`unsafe` or `axiom` declaration; trusted axioms remain a subset of `propext`,
`Classical.choice` and `Quot.sound`.

### Checker contract

The certificate must be a built-in `Certificate` instance. The envelope and
all proof-input values pass through the exact-built-in normalizer introduced by
GATE-3: `claim`, `checker_version` and `inputs_hash` are built-in `str`;
`proof` is a built-in `dict`; subclasses of `dict`, `list`, `tuple`, `str`,
`int`, `bool` and `float` are rejected before digest comparison and fact
recomputation. Envelope fields are checked strictly; unknown plain fields
inside `proof.inputs` are ignored.

`argument`, `lo` and `hi` use the strict rational wire
`{'numerator': <int>, 'denominator': <int>}` with exact built-in integers and
positive denominators. `order` is an exact built-in positive `int`, not a
`bool`, float, string, `Fraction` or numeric subclass. The checker recomputes

```text
m   = |argument|
S_n = Σ_{i<order} (-1)^i * m^(2*i+1) / (2*i+1)!
R_n = m^(2*order+1) / (2*order+1)!
```

with exact `Fraction` arithmetic only. The remainder is Mathlib's
`f order` from `alternating_series_error_bound`; it has no parity-dependent
endpoint. The checker derives the oriented bracket from the parsed sign and
requires exactly `lo ≤ lower_bracket(argument)` and
`upper_bracket(argument) ≤ hi`, using the two cases in §1.

Guard order is part of the contract: the checker first parses the strict wire
values (where non-positive/non-integer orders are already rejected), then
re-checks `order_positive` as defense-in-depth and checks
`argument_in_unit_ball`, then computes the sign branch, magnitude, finite sum
and remainder. Invalid wire values or an argument outside the unit ball return
`CertificateCheck(False, ...)` with downstream facts false; no factorial or
fraction computation is attempted on an invalid wire. For accepted arguments
`|argument| ≤ 1`, so `m ∈ [0, 1]` and all computed values are finite exact
rationals with `R_n ≥ 0`.

The spec declares exactly these nine `checked_facts`, each required to be
exactly `True` and to match the checker recomputation:

```text
rational_wire_parsed
order_positive
argument_in_unit_ball
sign_branch_recomputed
series_terms_recomputed
lower_witness_recomputed
upper_witness_recomputed
sin_witness_recomputed
sin_rational_witness_enclosure_holds
```

`sign_branch_recomputed` is `True` iff the checker determined the nonnegative
or negative branch from the parsed rational argument and used the matching
bracket orientation. `series_terms_recomputed` is `True` iff the checker
successfully computed `m`, `S_n` and `R_n` as exact `Fraction` values; those
values are internal and are not trusted wire fields. The witness inequalities
are recomputed from the supplied wire values. `sin_witness_recomputed` is
`True` iff the seven preceding recomputed validity facts are `True`, and
`sin_rational_witness_enclosure_holds` mirrors that conjunction. The checker
never reads `is_certified` or declared conformance flags.

Focused negative tests must reject false or missing facts, subclassed wire
values, booleans/floats/strings/`Fraction` objects in rational or order fields,
non-positive denominators, non-positive orders, arguments outside the unit
ball, stale hashes, foreign claims and checker versions, and stateful envelope
objects. They must also verify direct-checker/trusted-base parity, that
`is_certified` cannot change acceptance, and that unknown plain fields are
ignored. Additionally they must verify both sign branches, the flipped bracket
for a negative argument, and rejection of a bracket oriented with the wrong
sign.

## 4. Boundaries and non-goals

- This is a **scoped WP-4 slice**. It does not close C3, GATE-4 or Level 3 and
  does not pass strict GATE-3.
- The inherited `kernel.outward_rounding_elementary.v1` sin bound and
  `kernel/ElementaryTransfer.lean` are unchanged. This slice adds a conditional
  Mathlib-backed witness; it does not replace or weaken them.
- The external hypothesis
  `rational_enclosures_for_exp_log_sin_and_cos_are_sound` remains in force.
  This slice adds a separate machine-checked unit-ball theorem; it does not
  remove or narrow that hypothesis.
- No periodic or `pi` reduction, dyadic precision generator, compiled sin,
  libm, LLVM/Cython, hardware sine, IEEE-754 rounding, `fenv`,
  overflow/underflow, NaN/Infinity, real `double` or general arbitrary-precision
  sin operator is claimed.
- No theorem about `cos` is added. The parity-aware helper
  `_alternating_enclosure` is not changed by this slice.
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
