# Stage 7 rational polynomial DAG core

This document records one narrow algebraic slice added after the frozen Stage 6
rational boundary. It does not change the `stage6-rational-boundary-freeze` tag,
the manifest status, the toolchain pin or the oracle non-claims.

## Claim and theorem

- Bound claim: `expression.rational_polynomial_dag_inclusion.v1`
- Lean theorem: `rational_polynomial_dag_inclusion_core`
- Proof file: `kernel/RationalExpressionCore.lean`
- Python checker: `ip.check_expression_polynomial_core_proof`
- Public spec: `ip.expression_polynomial_core_spec_facts`

The theorem is machine-checked over finite rational endpoint pairs. It proves
that a polynomial expression DAG built from constants, variables, addition,
subtraction, multiplication and negation preserves interval inclusion when it is
evaluated on an inner box contained in an outer box. Properness of every box
coordinate and every constant node is part of the hypothesis.

## Boundary

The core proves no theorem about:

- division or integer powers;
- transcendental functions;
- centered-form, slope-form or bicentric mean-value identities;
- solution-set inclusion or maximality;
- compiled arithmetic, IEEE-754, Cython, libm, fenv or binary64 conformance.

The Python checker recomputes both DAG evaluations and the enclosure relation
from the proof inputs. It does not trust flags from an expression form
certificate.

## Bridge from expression forms

`ip.expression_polynomial_core_inputs_from_form` derives a core payload from one
existing centered, slope or bicentric form proof:

- the inner box is the recorded center collapsed to point intervals;
- the outer box is the recorded box;
- the DAG is copied from the proof inputs;
- only the source certificate envelope and proof inputs are read.

The bridge rejects division, power and transcendental nodes. It ignores the
source form's declared facts, observed value, `is_certified` and analytic
conclusion. The resulting certificate carries only the algebraic core claim.

## Verification command set

```bash
cd proofs
lake build IntvalpyKernel
python manage_theorem_manifest.py --check
python doc/generate_proof_specs.py --check
```

The Python suite runs through `unittest discover`; the new tests are in
`test/test_expression_polynomial_core.py`.
