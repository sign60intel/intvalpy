# Formal kernel proof slice

This directory hosts the Level 3 formalization for `intvalpy`.

A compact inventory of the registered core claims and their common rational
boundary is in `STAGE6_RATIONAL_BOUNDARY.md`.

Current stage: **Stage 6 solver-core slice, declared**. The machine-checked
finite rational slice covers Stage 2 exact operations, the Stage 3 bounded
directed rounding model and explicit rounding context, plus square-root bounds
proved from Mathlib and a transfer theorem that encloses any explicitly bounded
real value through `roundDown`/`roundUp`. Sine/cosine sign-reduction identities
are proved from Mathlib; series remainders and dyadic `log` reduction equality
remain theorem preconditions rather than trusted external axioms. Stage 5 adds
a core-only integer mirror (`kernel/Stage5Mirror.lean`) with proved refinement
to `roundDown`/`roundUp` in `kernel/Stage5Reference.lean`, two exported `Int64`
entry points, and an optional Python reference binding. Stage 6 adds algebraic
solver cores: `kernel/SolverContractCore.lean` proves a nonnegative-matrix
weighted contraction core and an inclusion-isotone box iteration core, while
`kernel/OettliCore.lean` proves that any in-radius perturbed system forces the
united Oettli residual inequality. `kernel/OrthantEliminationCore.lean` proves
that one sign-correct Fourier--Motzkin step ending in a zero-row contradiction
excludes a common point of two rational linear inequalities, and
`kernel/EliminationTraceCore.lean` composes that step over arbitrary finite
traces, `kernel/SubdivisionHullCore.lean` proves that the union of a finite
family of rational cell boxes lies in their componentwise hull and that an
interior split preserves containment in the parent, and
`kernel/FormalAECore.lean` proves exact zero-residual/formal-equation equivalence
and tag soundness for the four algebraic column conditions of Shary §11.4.2.
`kernel/BridgeCaseCore.lean` proves that equality of declared and recomputed
rational endpoints preserves the enclosure relation, finite case tags restrict
the allowed operations, and an agreeing recorded boolean flag is equivalent to
the recomputed rational enclosure. Its batch theorem composes the same finite
rational enclosure check over every internally consistent recorded case. All
are proved over finite rational data and rechecked by dedicated Python
checkers. The Python contract exposes both theorem names through
`theorem_name` and `batch_theorem_name` under the same bound claim. On the
Python side,
`ip.formal_ae_core_inputs_from_formal_ae` can derive the formal AE core payload
from an existing proof-carrying certificate by recomputation only; the bridge
does not inherit the analytic theorem claim. Likewise,
`ip.oettli_core_inputs_from_membership` and
`ip.oettli_core_inputs_from_cell_point` derive the Oettli core payload from
membership or cell-point proof inputs without inheriting full Oettli
equivalence or cell feasibility guarantees.
`ip.bridge_case_core_inputs_from_kernel_bridge` derives a rational enclosure
payload from one recorded kernel bridge case, and
`ip.bridge_case_core_inputs_from_kernel_bridge_batch` derives the finite batch
payload from all recorded cases. Both work by recomputation only, without
reading declared conformance flags or invoking compiled arithmetic.
A post-Stage 6 algebraic slice adds `kernel/RationalExpressionCore.lean`, which
proves that a finite polynomial DAG over proper rational intervals preserves
inclusion when evaluated on a point box inside an enclosing box. Its bound claim
is `expression.rational_polynomial_dag_inclusion.v1`, and
`ip.expression_polynomial_core_inputs_from_form` derives the core payload from
the recorded center and box of an existing expression form proof. That bridge
reads only the source envelope and proof inputs; it rejects division, powers and
transcendental nodes and does not inherit the mean-value identity, observed form
value or any compiled-kernel claim.
A second post-Stage 6 slice adds `kernel/IntervalSubdistributivity.lean`, whose
bound claim is `kernel.interval_subdistributivity_proper.v1`. Its theorem proves
that multiplying a proper rational interval by an endpointwise sum is included
in the endpointwise sum of the two products. The Python checker recomputes the
sum, products, product sum and enclosure; it claims inclusion only, not equality
distributivity or compiled execution.
A third post-Stage 6 slice adds `kernel/PolynomialDagWidthMonotonicity.lean`, with
bound claim `expression.polynomial_dag_width_monotonicity.v1`. It proves that
narrowing the input boxes of a rational polynomial DAG cannot increase the
endpoint width of the evaluated interval. The Python checker recomputes both
evaluations and their widths; no solution-set enclosure, optimal width or
compiled conformance is claimed.
A fourth post-Stage 6 slice adds `kernel/SplitRefinementEnclosure.lean`, with
bound claim `expression.polynomial_dag_split_refinement_enclosure.v1`. It proves
that a rational point in a parent box has its polynomial DAG value included in
the interval hull of the two evaluations on the boxes obtained by splitting one
coordinate. The Python checker recomputes the split, all evaluations and the
hull; no solution-set enclosure or optimality is claimed.
A fifth post-Stage 6 slice adds `kernel/MultiBoxHullEnclosure.lean`, with bound
claim `expression.polynomial_dag_family_hull_enclosure.v1`. It proves that a
rational point in one member of a nonempty finite family of proper boxes has its
DAG evaluation included in the DAG evaluation on the componentwise family hull.
The Python checker recomputes the hull, all three evaluations and the enclosure;
no solution-set enclosure or optimality is claimed.
A sixth post-Stage 6 slice adds `kernel/IntervalWidthAdditivity.lean`, with bound
claim `kernel.interval_width_additivity.v1`. It proves that the endpoint width of
the endpointwise sum of two proper rational intervals equals the sum of their
widths, and that the sum remains proper. The Python checker recomputes the
intervals, the sum, all three widths and the equality; no solution-set width,
optimality or compiled conformance is claimed.
A seventh post-Stage 6 slice adds `kernel/FamilyHullMonotonicity.lean`, with bound
claim `kernel.family_hull_monotonicity.v1`. It proves that growing every member of
a nonempty finite family of rational boxes cannot shrink the componentwise hull.
The Python checker recomputes both hulls from the member boxes and verifies the
endpoint inclusion; no solution-set enclosure or optimality is claimed.
An eighth post-Stage 6 slice adds `kernel/BoxLatticeLaws.lean`, with bound claim
`kernel.box_lattice_laws.v1`. It proves that endpointwise meet is the greatest
lower bound and endpointwise join is the least upper bound of two rational boxes
under Kaucher inclusion. The Python checker recomputes the endpointwise bounds
and all six inclusion relations; no solution-set or optimality claim is made.
A ninth post-Stage 6 slice adds `kernel/PolynomialDagPointEvaluation.lean`, with
bound claim `expression.polynomial_dag_point_evaluation_exact.v1`. It proves that
a polynomial DAG with degenerate rational constants evaluates on a rational
point box to the degenerate interval equal to its ordinary scalar evaluation.
The Python checker recomputes both evaluations; no non-degenerate constant,
solution-set, optimality, division or compiled conformance claim is made.
A tenth post-Stage 6 slice adds `kernel/SplitHullEquality.lean`, with bound claim
`solver.core.split_hull_equality.v1`. It proves that splitting a proper rational
box at a coordinate between its endpoints yields two subboxes whose
componentwise hull is exactly the parent box. The Python checker recomputes the
split boxes and their hull; no point-value enclosure, DAG enclosure,
solution-set or optimality claim is made.
An eleventh post-Stage 6 slice adds `kernel/SplitWidthAdditivity.lean`, with
bound claim `solver.core.split_width_additivity.v1`. It proves that at the split
coordinate the endpoint widths of the two subboxes add to the parent endpoint
width. The Python checker recomputes both split boxes, all three widths and
their equality; no solution-set width, optimal width, convergence or compiled
conformance claim is made.
A twelfth post-Stage 6 slice adds `kernel/FamilyHullJoinOfTwo.lean`, with bound
claim `kernel.family_hull_join_of_two.v1`. It proves that the componentwise hull
of a two-member family of rational boxes equals their endpointwise join. The
Python checker recomputes both the two-member hull and the join; no solution-set,
point-value, DAG, optimality or compiled conformance claim is made.
A thirteenth post-Stage 6 slice adds `kernel/SplitTreeHullEquality.lean`, with
bound claim `solver.core.split_tree_hull_equality.v1`. It proves that a finite
binary split tree valid at every node has leaf hull equal to its root box, using
the one-step split hull equality inductively. The Python checker recursively
validates the tree and recomputes the leaf hull; no solution-set enclosure,
optimality, convergence or compiled conformance claim is made.
A fourteenth post-Stage 6 slice adds `kernel/InclusionOrderLaws.lean`, with bound
claim `kernel.interval_inclusion_order_laws.v1`. It proves reflexivity,
transitivity and antisymmetry of Kaucher inclusion and order reversal under
duality and opposite. The Python checker recomputes all inclusion relations;
no solution-set, optimality or compiled conformance claim is made.
A fifteenth post-Stage 6 slice adds `kernel/LatticeAssociativity.lean`, with bound
claim `kernel.interval_lattice_associativity.v1`. It proves associativity of
Kaucher meet and join for all rational endpoint pairs. The Python checker
recomputes both parenthesisations; no solution-set, optimality or compiled
conformance claim is made.
A sixteenth post-Stage 6 slice adds `kernel/LatticeDistributivity.lean`, with
bound claim `kernel.interval_lattice_distributivity.v1`. It proves mutual
distributivity of Kaucher meet and join for all rational endpoint pairs. The
Python checker recomputes both distributivity identities; no solution-set,
optimality or compiled conformance claim is made.
A seventeenth post-Stage 6 slice adds `kernel/LatticeDuality.lean`, with bound
claim `kernel.interval_lattice_duality.v1`. It proves De Morgan laws of Kaucher
dual and opposite over meet/join and both involutions. The Python checker
recomputes all six identities; no solution-set, optimality or compiled
conformance claim is made.
An eighteenth post-Stage 6 slice adds `kernel/IntervalSubdistributivityRight.lean`,
with bound claim `kernel.interval_subdistributivity_right.v1`. It proves that the
classical interval product of a sum is included in the sum of the products. The
Python checker recomputes all endpoints; no equality, solution-set, optimality
or compiled conformance claim is made.
A nineteenth post-Stage 6 slice adds
`kernel/IntervalWidthNegationSubtraction.lean`, with bound claim
`kernel.interval_width_negation_subtraction.v1`. It proves that Kaucher negation
preserves endpoint width and Kaucher subtraction adds endpoint widths. The Python
checker recomputes both operations and all four widths; no solution-set,
optimal-enclosure or compiled conformance claim is made.
A twentieth post-Stage 6 slice adds `kernel/RationalMidpointBisection.lean`, with
bound claim `kernel.rational_midpoint_bisection_identity.v1`. It proves the exact
scalar-ℚ midpoint bisection identities for ordered rational endpoints. The Python
checker recomputes the midpoint and both distances; no binary64 `.mid`, solution
set, optimality or compiled conformance claim is made.
A twenty-first post-Stage 6 promotion binds `kernel.interval_width_mono.v1` to
the existing `interval_width_mono` helper in
`kernel/PolynomialDagWidthMonotonicity.lean`. No new Lean theorem is introduced.
The Python checker recomputes inclusion and both widths.
A twenty-second post-Stage 6 promotion binds `kernel.add_proper.v1` to the
existing `add_proper` helper in `kernel/IntervalWidthAdditivity.lean`. No new Lean
theorem is introduced. The Python checker recomputes the endpointwise sum and
checks properness.
A twenty-third post-Stage 6 promotion binds `kernel.family_hull_contains_member.v1`
to the existing `family_hull_contains_member` helper in
`kernel/MultiBoxHullEnclosure.lean`. No new Lean theorem is introduced. The Python
checker recomputes the componentwise hull of a nonempty finite family and checks
that the selected member is included.
A twenty-fourth post-Stage 6 promotion binds `kernel.split_boxes_subset_parent.v1`
to the existing `split_boxes_subset_parent` helper in
`kernel/SubdivisionHullCore.lean`. No new Lean theorem is introduced. The Python
checker recomputes both split halves and checks endpointwise inclusion in the
parent.
A twenty-fifth post-Stage 6 promotion binds `kernel.included_transitive.v1` to
the existing `included_transitive` helper in `kernel/MultiBoxHullEnclosure.lean`.
No new Lean theorem is introduced. The Python checker recomputes both inclusion
hypotheses and the direct endpointwise conclusion.
A twenty-sixth post-Stage 6 algebraic core binds
`kernel.rational_division_zero_free.v1` to the new Lean theorem
`included_krDiv_zero_free` in `kernel/RationalDivisionZeroFree.lean`. The Python
checker recomputes both denominator reciprocals, both exact rational divisions
and their endpointwise inclusion. Proper zero-free denominators only.
A twenty-seventh post-Stage 6 algebraic core binds
`kernel.improper_crossing_zero_divisor.v1` to the new Lean theorem
`improper_crossing_zero_divisor` in `kernel/ImproperZeroDivisors.lean`. The Python
checker recomputes the exact Kaucher product and the crossing orientation. It
proves one witness class, not a full classification of improper zero divisors.
A twenty-eighth post-Stage 6 algebraic core binds
`kernel.zero_free_product_nonzero.v1` to the new Lean theorem
`zero_free_product_nonzero` in `kernel/ZeroFreeProductNonzero.lean`. The Python
checker recomputes both zero-free predicates and the exact rational Kaucher
product. It covers proper and improper zero-free endpoint orders without
claiming a full zero-divisor classification.
A twenty-ninth post-Stage 6 algebraic core binds
`kernel.improper_touching_zero_zero_divisor.v1` to the new Lean theorem
`improper_touching_zero_zero_divisor` in
`kernel/ImproperTouchingZeroDivisors.lean`. The Python checker recomputes the
touching orientation, both nonzero factors and the exact Kaucher product. It
proves one improper touching-zero witness class, not a full classification.
A thirtieth post-Stage 6 algebraic core binds
`kernel.nonnegative_proper_natural_power.v1` to the new Lean theorem
`krNatPow_nonnegative_proper` in
`kernel/NonnegativeProperNaturalPower.lean`. The Python checker recomputes the
bounded exponent, nonnegative proper base, exact rational Kaucher power and both
endpoint powers. It proves natural powers of nonnegative proper bases only, not
full integer power support.
A thirty-first post-Stage 6 algebraic core binds
`kernel.decorated_mul_boundary_policy.v1` to the new Lean theorem
`decorated_mul_boundary_policy` in `kernel/DecoratedMulBoundary.lean`. The Python
checker decodes finite, empty and NaI states and recomputes the empty, NaI and
decoration-minimum rules for the rational Kaucher product. It proves multiplication
only, not a full decorated kernel.
A thirty-second post-Stage 6 algebraic core binds
`kernel.improper_crossing_touching_zero_divisor.v1` to the new Lean theorem
`improper_crossing_touching_zero_divisor` in
`kernel/ImproperCrossingTouchingDivisors.lean`. The Python checker recomputes the
crossing improper and proper touching-zero orientations, both nonzero factors and
the exact Kaucher product. It proves one witness class, not a zero-divisor
classification.
A thirty-third post-Stage 6 algebraic core binds
`kernel.decorated_add_boundary_policy.v1` to the new Lean theorem
`decorated_add_boundary_policy` in `kernel/DecoratedAddBoundary.lean`. The Python
checker decodes finite, empty and NaI states and recomputes the empty, NaI and
decoration-minimum rules for the rational Kaucher sum. It proves addition only,
not a full decorated kernel.
A thirty-fourth post-Stage 6 algebraic core binds
`kernel.positive_proper_negative_power.v1` to the new Lean theorem
`positive_proper_negative_power` in
`kernel/PositiveProperNegativePower.lean`. The Python checker bounds exponent
magnitude to 1..32 and recomputes the reciprocal and exact rational power. It
proves bounded negative powers of strictly positive proper bases only, not full
integer-power or division support.
A thirty-fifth post-Stage 6 algebraic core binds
`kernel.negative_proper_natural_power.v1` to the new Lean theorem
`negative_proper_natural_power` in `kernel/NegativeProperNaturalPower.lean`. The
Python checker bounds the exponent to 0..32 and recomputes the parity-dependent
endpoints of the exact rational power. It proves natural powers of strictly
negative proper bases only, not full integer-power or division support.
A thirty-sixth post-Stage 6 algebraic core binds
`kernel.zero_free_improper_division.v1` to the new Lean theorem
`included_krDiv_zero_free_improper` in `kernel/ZeroFreeImproperDivision.lean`.
The Python checker recomputes reciprocal endpoints, exact rational Kaucher
products and the division inclusion. It proves inclusion-isotone division for
zero-free positive improper denominators only, not full division support.
A thirty-seventh post-Stage 6 algebraic core binds
`kernel.negative_proper_negative_power.v1` to the new Lean theorem
`negative_proper_negative_power` in `kernel/NegativeProperNegativePower.lean`.
The Python checker bounds exponent magnitude to 1..32 and recomputes the
reciprocal, parity-dependent endpoints and exact rational power. It proves
bounded negative powers of strictly negative proper bases only, not full
integer-power or division support.
The Collatz--Wielandt theorem, Krawczyk fixed-point
existence/uniqueness, full Oettli equivalence, perturbed-system witness
construction, complete orthant enumeration, full subdivision guarantees about
solution sets and widths, formal AE solution-set inclusion, maximal inner
estimates, LP correctness, true Jacobian enclosures and compiled execution
remain outside these claims. The rational bridge-case core additionally does
not claim IEEE-754 semantics, Cython or compiled-kernel conformance, libm or
fenv verification, compiler flags, extracted C conformance, or that recorded
observations were produced by the declared binary. The formal link
to the Python checker is the manifest `bound_claim` mapping, tested against
`ip.trusted_base_checkers()`. The manifest status remains `declared`; it does
not claim machine-checked series remainders, verified libm, full binary64
conformance, compiled fenv behavior, compiled IEEE-754 evaluation, Cython
conformance, extracted C binary conformance or verified kernel implementation.

Pinned toolchain:

```text
Lean 4.36.0, release commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9
mathlib revision 6c9a0a07bbbce9b0205b16c83a17b8458f4bcdf9
```

Commands:

```bash
python -m pip install .            # from the repository root, once, before docs check
cd proofs
lake build IntvalpyKernel
python manage_theorem_manifest.py --generate
python manage_theorem_manifest.py --check
python ../doc/generate_proof_specs.py --check
./build_stage5_reference.sh        # optional extracted reference library
```

Run `generate_proof_specs.py --check` after installing the wheel and from a
directory other than the repository root (for example `proofs/` or an isolated
temp directory). Running it from the checkout root shadows the installed
`intvalpy` package with the unbuilt source tree. The proof CI job performs the
check from `$RUNNER_TEMP` for the same reason.

`theorem_registry.json` declares the Stage 1, Stage 2, Stage 3, Stage 4 and
Stage 5 theorems. The Stage 5 shared library is built from the core-only mirror
module, so its generated C depends only on the standard Lean runtime and loads
with ordinary `dlopen` semantics.
`theorem_manifest.json` is generated from the registry plus toolchain and
proof-file digests. Do not edit the manifest manually.

The proof CI job checks this manifest, installs the pinned Lean toolchain and
compiles `IntvalpyKernel` before running the Python proof suite. It also runs
the manifest contract tests alongside the trusted-base tests, so tampering with
a proof file or a toolchain pin is caught on the runners.

`kernel/Stage1Scope.lean` is a digest-tracked scope note: it is not in the
`IntvalpyKernel` lake roots, `lake build` does not compile it, and its skeleton
theorem is not a declared theorem in the manifest.
