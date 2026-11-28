# Post-Stage 6 promotion: inclusion transitivity helper

This document records one narrow promotion of an already machine-checked helper
lemma after the frozen Stage 6 rational boundary. It is not a new formal stage
and introduces no new Lean theorem: the manifest remains at `"stage": "stage6"`.
The freeze tag, toolchain pin, manifest status and Oracle non-claims are
unchanged.

## Claim and theorem

- Bound claim: `kernel.included_transitive.v1`
- Lean theorem: `included_transitive` (promoted, not new)
- Proof file: `kernel/MultiBoxHullEnclosure.lean`
- Python checker: `ip.check_included_transitive_proof`
- Public spec: `ip.included_transitive_spec_facts`

For rational intervals `inner`, `middle` and `outer`, `Included inner middle` and
`Included middle outer` imply `Included inner outer`. The Python checker
recomputes both inclusion hypotheses and the direct endpointwise conclusion from
rational endpoint data. Missing hypotheses, false flags, non-dictionary inputs,
stale hashes and foreign claims are rejected; improper and fractional intervals
are accepted.

## Boundary

The promotion proves nothing about:

- polynomial DAG evaluation or point-value enclosure;
- solution-set enclosure or global range optimality;
- optimal or sharp enclosures;
- solution-set widths;
- division, integer powers or transcendental functions;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

## Verification command set

The Python commands assume the package (including its Cython extension) has
already been built and installed into the active interpreter; the Lean build
builds only the proofs. From the repository root, run `python -m pip install .`
once before the documentation check.

```bash
cd proofs
lake build IntvalpyKernel
python manage_theorem_manifest.py --check
python ../doc/generate_proof_specs.py --check
```

The Python suite runs through `python -m unittest discover` from outside the
source tree, for example
`python -m unittest discover -s /abs/path/to/intvalpy/test -t /abs/path/to/intvalpy/test -p "*.py"`;
the new tests are in `test/test_included_transitive_core.py`.
