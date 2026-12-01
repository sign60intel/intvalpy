General purpose functions
=========================

In this section, we present an overview of functions for working with interval quantities as well as some functions
for creating interval objects.

Run the following commands to connect the necessary modules

    >>> import intvalpy as ip
    >>> import numpy as np

Plotting helpers are imported separately and require the ``viz`` extra:

    >>> import intvalpy.viz as viz

.. Contents::


Converting data to interval type
--------------------------------

**def asinterval(a)**

To convert the input data to the interval type, use the `asinterval` function:

**Parameters**:

* a : int, float, array_like
        Input data in any form that can be converted to an interval data type.
        These include int, float, list and ndarrays.

**Returns**:

* out : Interval
    The conversion is not performed if the input is already of type Interval.
    Otherwise an object of interval type is returned.


**Examples**:

>>> ip.asinterval(3)
'[3, 3]'
>>> ip.asinterval([1/2, ip.Interval(-2, 5), 2])
Interval(['[0.5, 0.5]', '[-2, 5]', '[2, 2]'])


Interval kinds
--------------

An interval is proper when its left bound does not exceed its right bound.
A Kaucher interval with reversed bounds is improper. NaI and the empty
interval are distinct states and are neither proper nor improper.

    >>> ip.is_proper(ip.Interval(1, 2))
    True
    >>> ip.is_improper(ip.Interval(2, 1, sortQ=False))
    True
    >>> ip.is_nai(ip.log(ip.Interval(-1, 0)))
    True
    >>> ip.is_empty(ip.Interval(float('inf'), float('-inf'), sortQ=False))
    True

The predicates are also available as properties on interval objects; for an
interval array they reduce all components with ``all``.

Inclusion monotonicity contract
-------------------------------

Every interval extension ``F`` should preserve inclusion:
``X ⊆ Y`` implies ``F(X) ⊆ F(Y)``. The public checker verifies this on
supplied nested pairs:

    >>> pairs = [(ip.Interval(1, 2), ip.Interval(0, 3)),
    ...          (ip.Interval(2, 4), ip.Interval(1, 5))]
    >>> ip.check_inclusion_monotonicity(ip.exp, pairs)
    True

A violation raises ``InclusionMonotonicityError``.

Phase 2 begins with a proof-carrying bridge for finite scalar IR/KR operations.
It does not call the kernel verified: the Cython implementation is still covered
by ITF1788 and regression testing. Instead, each certificate records exact
rational endpoint inputs, and ``check_kernel_arithmetic_proof`` independently
recomputes the operation from its own IR/KR endpoint rules::

    >>> operation = ip.proof_carrying_kernel_operation_certificate(
    ...     'IR', 'mul', ['-2', '3'], ['4', '5'])
    >>> operation.result_endpoints, operation.is_certified
    (('-10', '15'), True)

Inclusion isotonicity is handled as a separate claim. The checker verifies both
operand inclusions and recomputes the operation on the inner and outer operands
without trusting floating-point results::

    >>> inclusion = ip.proof_carrying_kernel_inclusion_certificate(
    ...     'IR', 'mul', ['1', '2'], ['0', '3'], ['4', '5'], ['3', '6'])
    >>> inclusion.result_inner_endpoints, inclusion.result_outer_endpoints
    (('4', '10'), ('0', '18'))
    >>> inclusion.is_certified
    True

Improper IR operands and zero-spanning divisors are rejected rather than
silently assigned a result. The checker remains standard-library only.

Kaucher algebra laws have a separate proof-carrying form. The identities are
recomputed from exact rational endpoints, including ``dual``, ``opp``, ``pro``,
``inv`` and the binary identities used by the formal solver::

    >>> identity = ip.proof_carrying_kaucher_law_certificate(
    ...     'dual_mul', ['2', '3'], ['4', '5'])
    >>> identity.expected_endpoints, identity.is_certified
    (('15', '8'), True)

``inv`` is accepted only when zero is outside the proper projection. A
zero-divisor witness must recompute to the exact zero pair from nonzero
operands; a nonzero product is a valid envelope whose claim does not hold::

    >>> zero_divisor = ip.proof_carrying_kaucher_zero_divisor_certificate(
    ...     ['0', '1'], ['1', '0'])
    >>> zero_divisor.recomputed_product, zero_divisor.is_certified
    (('0', '0'), True)

Meet, join and lattice laws are checked componentwise for proper and improper
operands::

    >>> lattice = ip.proof_carrying_kaucher_lattice_certificate(
    ...     ['1', '2'], ['3', '0'])
    >>> lattice.meet_endpoints, lattice.join_endpoints
    (('3', '0'), ('1', '2'))
    >>> lattice.all_laws_hold, lattice.is_certified
    (True, True)

These are machine-checked rational witnesses, not a machine-checked proof of
the Cython kernel itself.

Elementary outward rounding is covered by a separate proof-carrying form.
For ``sqrt``, ``exp``, ``log``, ``sin`` and ``cos`` the certificate stores exact
rational endpoint strings and an independent stdlib-only checker recomputes the
series or square bounds::

    >>> outward = ip.proof_carrying_outward_function_certificate(
    ...     'exp', '1/2', order=16)
    >>> outward.is_enclosed, outward.is_certified
    (True, True)

The returned enclosure may be wider than the canonical rational bound; it is
accepted only if it still encloses that bound. A claimed enclosure that fails
is recorded as a valid envelope with ``claim_holds=False`` rather than silently
accepted. This is a rational specification, not a machine-checked proof of the
floating-point kernel implementation.

The final Phase 2 bridge records observed results of the compiled Cython kernel
and checks them against the exact specification. A bridge certificate stores the
build fingerprint (package version, Python runtime, Cython source digest and
compiled extension digest) together with conformance cases. The independent
checker recomputes each exact IR/KR result or elementary rational bound and
requires the observed kernel endpoints to enclose it::

    >>> bridge = ip.proof_carrying_kernel_binary_bridge_certificate(
    ...     'IR', 'mul', ['-2', '3'], ['4', '5'])
    >>> bridge.all_cases_conform, bridge.is_certified
    (True, True)

This is a conformance witness for a concrete build, not a machine-checked proof
of the Cython source or compiler. It does not change the ITF1788 regression
status of the kernel.

Phase 3 adds theorem contracts over the already checked solver proofs. A
contract states which facts the checker recomputes, which analytic hypotheses
remain external, and which stronger conclusions are excluded. The wrapper is
certified only when its base proof is accepted by the corresponding base
checker; a valid proof with a failed numerical condition keeps
``claim_holds=False``::

    >>> matrix = ip.asinterval([
    ...     [ip.Interval(2, 4), ip.Interval(-2, 1)],
    ...     [ip.Interval(-1, 2), ip.Interval(2, 4)]])
    >>> rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
    >>> base = ip.precondition_system(matrix, rhs).certificate
    >>> theorem = ip.preconditioning_theorem_certificate(base)
    >>> theorem.is_certified, theorem.conclusion
    (True, 'preconditioner_applicable_by_section_7_5_condition')
    >>> 'positive_vector_bound_implies_condition_7_38' in theorem.external_hypotheses
    True

The same form is available for Krawczyk existence and uniqueness proofs via
``krawczyk_uniqueness_theorem_certificate``. Neither contract proves the
§7.5 spectral-bound theorem or the Krawczyk fixed-point theorem inside the
package; the analytic theorem remains an explicit external hypothesis. Global uniqueness
outside the supplied box, verification of the user-supplied residual and
Jacobian, and verification of the compiled kernel are excluded claims.

The same contract shape covers Oettli membership, one-cell feasibility by the
§9.1 orthant characterization, and a prefix of checked cells::

    >>> matrix = ip.asinterval([[ip.Interval(2, 3)]])
    >>> rhs = ip.asinterval([ip.Interval(1, 2)])
    >>> cell = ip.rohn_cell_certificate(matrix, rhs, (1,))
    >>> theorem = ip.rohn_cell_feasibility_theorem_certificate(cell)
    >>> theorem.is_certified, theorem.conclusion
    (True, 'orthant_cell_feasibility_decided_by_the_witness')
    >>> 'global_solution_set_hull_from_one_cell' in theorem.excluded_claims
    True

For these contracts the orthant characterization, Fourier--Motzkin soundness
and the soundness of already checked cell witnesses remain external
hypotheses. Neither the chapter 9.3 extremal-hull theorem nor a canonical
enumeration order is claimed. Completeness of the enumeration, correctness of
the LP/FE solver and verification of the compiled kernel are excluded; an
interrupted prefix yields a sequential guarantee, not a final one.

The subdivision contract applies the same separation to PSS/PPS bounds::

    >>> system = ip.Shary_system(2)
    >>> enclosure = ip.proof_carrying_pss(system[0], system[1], maxiter=2)
    >>> theorem = ip.subdivision_guarantee_theorem_certificate(enclosure)
    >>> theorem.is_certified, theorem.conclusion
    (True, 'bounds_guarantee_from_checked_history_and_cells')
    >>> 'correctness_of_the_legacy_pss_pps_implementation' in theorem.excluded_claims
    True

The checker recomputes the recorded history bounds, sequential flag and final
flag, and rechecks the certified solution hull. The analytic guarantee of the
PSS/PPS methods and completeness of the exhaustive cell enumeration are
external hypotheses. An exact optimal hull from tolerance comparison,
optimality outside the certified hull, monotonicity as the definition of
sequential guarantee, correctness of the legacy implementation and
verification of the compiled kernel are excluded; a truncated PSS/PPS run
keeps only the sequential guarantee.

Formal AE inner estimates have two related contracts: one for the residual-free
inner box and one for its maximality under theorem 11.4.2::

    >>> matrix = ip.asinterval([[ip.Interval(2, 3)]])
    >>> rhs = ip.asinterval([ip.Interval(1, 2)])
    >>> formal = ip.proof_carrying_formal_ae_inner_certificate(
    ...     matrix, rhs, [['1/3', '1']])
    >>> theorem = ip.formal_ae_inner_theorem_certificate(formal)
    >>> theorem.is_certified, theorem.conclusion
    (True, 'inner_box_from_exact_residual_free_system')
    >>> 'maximality_of_the_inner_box' in theorem.excluded_claims
    True

Both contracts recompute the characteristic system and the exact residual, and
force zero tolerance. The inner contract recomputes the inner-estimate flag;
the maximality contract additionally replays the column conditions of
theorem 11.4.2. The AE characterization and soundness of Kaucher arithmetic or
the column-condition theorem remain external hypotheses. Maximality of an
undeclared quantifier distribution, correctness of the LP/FE solver and
verification of the compiled kernel are excluded.

Every family above is instantiated through the same entry point, which
dispatches on the base certificate's claim and builds the matching theorem
contract; envelopes are unwrapped automatically (``PreconditioningResult``
carries ``.certificate``, a checked-cell enumeration carries ``.guarantee``)::

    >>> result = ip.precondition_system(matrix, right_hand_side)
    >>> theorem = ip.theorem_contract_for(result)
    >>> theorem.claim, theorem.is_certified
    ('solver.theorem.preconditioning_section_7_5.v1', True)

Unknown bases and plain solver outputs without a proof term are rejected
with ``ValueError`` instead of reaching the checker; the independent
``check_certificate_by_trusted_base`` remains the only acceptance point.

The regression suite generates seeded nested scalar and vector boxes,
including degenerate and touching endpoints, and checks elementary operations,
affine maps, binary arithmetic and expression forms on those samples. The CI
workflow runs both the core suite and the ITF1788 conformance suite on every
push and pull request; a contract test guards that configuration.

Interval expressions and evaluation forms
-----------------------------------------

A user function can be kept as an expression tree, so that the same formula is
evaluated with several interval extensions. Variables are named explicitly and
bounds are supplied only when a form is evaluated:

    >>> x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
    >>> expression = x_coordinate * y_coordinate - x_coordinate + 3
    >>> box = (ip.Interval(1, 2), ip.Interval(1, 2))
    >>> ip.natural_form(expression, box)
    [2, 6]

The natural extension treats repeated occurrences of a variable independently.
A centered form evaluates the function at the box midpoint and adds the product
of the Jacobian enclosure with the deviation from that midpoint:

    >>> ip.centered_form(expression, box)
    [2.25, 5.25]

The slope form uses endpoint differences at box vertices together with the
Jacobian enclosure; its proof-carrying variant is named as a widened centered
form, not as the book slope form of definition 3.3.4. It is inclusive-isotonic
for this example and can be checked with ``check_inclusion_monotonicity``. The
derivative enclosures themselves are available through ``jacobian_enclosure``:

    >>> ip.slope_form(expression, box)
    [2.25, 5.25]
    >>> ip.jacobian_enclosure(expression, box)
    Interval(['[-0, 1]', '[1, 2]'])

The AD layer supports constant exponents and the functions ``exp``, ``log``,
``sin`` and ``cos``. Variable exponents are rejected explicitly, and the slope
form requires finite bounds.

A named pair of nested boxes can be turned into a proof-carrying inclusion
witness. The serialized DAG uses only the rational fragment; an independent
checker re-evaluates it with ``Fraction`` arithmetic on both boxes::

    >>> inner = (ip.Interval(1.25, 1.5), ip.Interval(1.25, 1.5))
    >>> outer = (ip.Interval(1, 2), ip.Interval(1, 2))
    >>> witness = ip.expression_inclusion_certificate(expression, inner, outer)
    >>> witness.is_certified, witness.inclusion_preserved
    (True, True)
    >>> witness.inner_value, witness.outer_value
    (('49/16', '4'), ('2', '6'))

This certifies inclusion for this one DAG and this one nested box pair. It is
not a machine-checked proof of inclusion isotony for every interval extension;
transcendental nodes are excluded from the rational fragment rather than
approximated. The outer box must contain the inner box and division by an
interval containing zero is rejected.

The centered, slope and bicentric forms also have proof-carrying variants. The
constructor records the serialized DAG, the box and the observed floating-point
result; the independent checker recomputes the corresponding form from dyadic
endpoints with exact ``Fraction`` arithmetic::

    >>> centered = ip.centered_form_certificate(expression, box)
    >>> centered.is_certified, centered.exact_value
    (True, ('9/4', '21/4'))
    >>> sloped = ip.slope_form_certificate(expression, box)
    >>> sloped.is_certified
    True
    >>> bicentric = ip.bicentric_form_certificate(expression, box)
    >>> bicentric.is_certified
    True

Each certificate declares ``external_hypotheses``, ``checked_facts`` and
``excluded_claims``. The mean-value identity behind centered forms, the hull of
vertex divided differences used by the widened centered form, and the
optimality of the Baumann centers used by the bicentric form remain external
hypotheses; the checker recomputes only the form evaluation on the supplied box.
The book slope form of definition 3.3.4 is explicitly excluded. Transcendental
nodes, non-dyadic endpoints and division by an interval containing zero are
rejected rather than approximated.

End-to-end proof pipeline
^^^^^^^^^^^^^^^^^^^^^^^^^

The expression witness, a centered form witness, a Krawczyk proof and its
theorem contract can be joined into one checked chain::

    >>> x_coordinate, = ip.interval_variables('x_coordinate')
    >>> residual_expression = x_coordinate ** 2 - 2
    >>> residual_box = (ip.Interval(1, 2),)
    >>> pipeline = ip.end_to_end_pipeline_certificate(residual_expression, residual_box)
    >>> pipeline.is_certified
    True
    >>> [stage.claim for stage in pipeline.stage_certificates]
    ['expression.dag_inclusion_pair.v1', 'expression.centered_form_evaluation.v1', 'existence.krawczyk_uniqueness.v1', 'solver.theorem.krawczyk_uniqueness.v1']

``check_end_to_end_pipeline_proof`` runs the checker of every stage and then
verifies the links: the serialized DAG, the box and the Jacobian must be the
same objects across the relevant stages, and the theorem contract must point to
the exact solver proof it wraps. A swapped or stale stage is rejected even when
its own checker accepts it. This is a proof pipeline for one box; the Krawczyk
theorem and the mean-value identity remain declared external hypotheses.

Rounding contexts
-----------------

Directed interval operations use a `RoundingContext`. The context restores the
previous rounding mode on exit, supports nesting and serializes mode changes
between threads:

    >>> with ip.RoundingContext(ip.ROUND_DOWNWARD):
    ...     ip.current_rounding_mode() == ip.ROUND_DOWNWARD
    True
    >>> with ip.RoundingContext(ip.ROUND_UPWARD):
    ...     ip.current_rounding_mode() == ip.ROUND_UPWARD
    True

The named constants are ``ROUND_DOWNWARD``, ``ROUND_UPWARD``,
``ROUND_TO_NEAREST`` and ``ROUND_TOWARD_ZERO``. The active mode can be queried
with ``current_rounding_mode()``.

Verified existence certificates
-------------------------------

An interval operator whose enclosure lies strictly inside its initial box
certifies a unique zero of the residual function. The public tests return an
``ExistenceCertificate``:

    >>> residual = lambda bounds: bounds[0] ** 2 - 2
    >>> jacobian = lambda bounds: 2 * bounds[0]
    >>> certificate = ip.krawczyk_certificate(residual, jacobian,
    ...                                      (ip.Interval(1, 2),))
    >>> certificate.has_solution, certificate.is_unique
    (True, True)
    >>> certificate.enclosure
    Interval(['[1.25, 1.58333]'])

``newton_certificate`` uses the Jacobian at the box center as preconditioner,
while ``krawczyk_certificate`` uses the Jacobian midpoint over the whole box.
For expressions built with ``interval_variables``, ``expression_residual`` and
``expression_jacobian`` construct the two callables automatically.

Both ``krawczyk_certificate`` and ``newton_certificate`` are proof-carrying.
Their ``ExistenceCertificate`` is a ``Certificate`` with ``claim``, ``proof``,
``checker_version`` and ``inputs_hash``. The independent
``check_existence_proof`` checker uses exact rational interval arithmetic to
recompute the Krawczyk image, proves nonsingularity of the preconditioner over
the rationals, and verifies strict inclusion in the original box. It reports
proof validity and claim satisfaction separately::

    >>> report = certificate.check()
    >>> report.is_valid, report.claim_holds
    (True, True)
    >>> certificate.is_certified
    True

``hansen_sengupta_certificate`` remains witness-only: it still reports
``has_solution`` from strict inclusion, but carries no proof term and is not
proof-carrying yet.

Chapter 8 operator certificates
-------------------------------

Shary §§8.1–8.7 are exposed through finite, inspectable certificates. Each
result records explicit witnesses (operator pieces, sampled roots, radius
bounds, branch coverage, component narrowing) and a conservative ``is_certified``
flag. The flag reports only the checks that were actually performed; it does
not assert global convergence or a theorem-level uniqueness claim unless the
corresponding inclusion and regularity conditions were checked.

The one-dimensional Newton step accepts either a scalar residual or a
one-component vector residual. A derivative enclosure that excludes zero
gives an exclusion witness on an empty intersection, and ``N(X, x̃) ⊆ X`` is
reported as ``unique_existence``:

    >>> import math
    >>> certificate = ip.newton_univariate_certificate(
    ...     lambda point: point[0] ** 2 - 2,
    ...     lambda box: 2 * box,
    ...     ip.Interval(1, 2),
    ...     sample_roots=[math.sqrt(2.0)],
    ... )
    >>> certificate.status, certificate.is_certified
    ('unique_existence', True)
    >>> certificate.samples_contained, certificate.sample_residuals_containing_zero
    (1, 1)

A derivative containing zero is processed with Kahan arithmetic and may split
into several pieces, but finite samples never upgrade it to a certificate.
The slope variant ``slope_univariate_newton_certificate`` builds the slope
hull from the Jacobian enclosure and the exact endpoint divided difference.

The multidimensional operators report the outer estimate, the intersection
with the original box and sampled-root witnesses:

    >>> krawczyk = ip.krawczyk_operator_certificate(
    ...     lambda point: point[0] - 1,
    ...     lambda box: ip.Interval(1, 1),
    ...     ip.Interval(0, 2),
    ... )
    >>> krawczyk.status, krawczyk.spectral_radius_bound
    ('unique_existence', 0.0)

``newton_multivariate_certificate`` uses interval Gauss-Seidel as ``Encl`` and
accepts a custom ``enclosure`` callable. ``hansen_sengupta_operator_certificate``
adds componentwise narrowing counts, and ``parametric_krawczyk_certificate``
encloses parameter-dependent roots while checking explicit ``(a, x)`` witnesses.

For the global search of §8.6, a box status callable returns ``'empty'``,
``'sure'`` or ``'unknown'``. ``natural_range_zero_status`` and
``verified_zero_status`` build such callables; the branch-and-prune result
reports coverage of all sampled roots and of every split:

    >>> zero_status = ip.verified_zero_status(
    ...     lambda point: point[0] - 1,
    ...     lambda box: ip.Interval(1, 1),
    ... )
    >>> branches = ip.global_zero_branch_certificate(
    ...     ip.Interval(0, 2), zero_status, 0.5, known_solutions=[(1.0,)]
    ... )
    >>> branches.coverage_verified, branches.is_certified
    (True, True)

``constraint_propagation_certificate`` applies componentwise Newton corrections
to a system of interval expressions. It certifies a proven inconsistency or a
monotone fixed box, and reports budget exhaustion explicitly:

    >>> x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
    >>> propagated = ip.constraint_propagation_certificate(
    ...     [x_coordinate + y_coordinate - 3, x_coordinate - y_coordinate - 1],
    ...     ip.Interval([[0, 4], [0, 4]]),
    ... )
    >>> propagated.converged, propagated.inconsistent
    (True, False)

Chapter 9 optimal external estimation certificates
---------------------------------------------------

The chapter-9 contracts expose the finite checks behind optimal outer
estimation without claiming that a sample proves a general theorem. Each result
carries an explicit ``is_certified`` flag, and the stronger
``is_finally_guaranteed`` flag is set only after exhaustive enumeration.

``passive_enumeration_certificate`` collects Oettli/Rohn orthant cells, their
hull and vertex/sampled witnesses. ``jansson_graph_certificate`` builds the
orthant adjacency graph and reports its components, while
``rohn_extremal_solution_certificate`` checks the solutions of every Rohn sign
pair against the Oettli inequality:

    >>> interval_matrix = ip.asinterval([
    ...     [ip.Interval(2, 3), ip.Interval(-2, -1)],
    ...     [ip.Interval(1, 2), ip.Interval(3, 4)],
    ... ])
    >>> interval_rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(3, 4)])
    >>> passive = ip.passive_enumeration_certificate(interval_matrix, interval_rhs)
    >>> passive.is_exhaustive, passive.witness_failures == 0
    (True, True)
    >>> graph = ip.jansson_graph_certificate(interval_matrix, interval_rhs)
    >>> graph.components, graph.is_finally_guaranteed
    (1, True)
    >>> rohn = ip.rohn_extremal_solution_certificate(interval_matrix, interval_rhs)
    >>> rohn.is_finally_guaranteed
    True

``pss_branch_certificate`` verifies the PSS binary split of a parameter box and
its width contraction. ``omega_lower_bound_certificate`` computes the interval
Omega minorant on a box and tests point witnesses; ``sign_definite_box_certificate``
solves the two orthant LP problems for a sign-definite box; and
``local_estimator_monotonicity_certificate`` checks condition (9.30) on a nested
pair of boxes. ``base_estimator_certificate`` samples conditions (9.38) and
(9.40), while ``parameter_endpoint_split_certificate`` records an endpoint
split in the style of table 9.5.

For the PPS modifications, ``derivative_sign_certificate`` freezes parameters
with definite interval derivative signs and checks that sampled solutions stay
above the frozen-system bound. ``derivative_weighted_split_certificate``
compares ``|derivative| · width`` products, ``rohn_control_certificate`` checks
a ``W = s tᵀ`` control record, and ``discard_record_certificate`` verifies that
discarded records lie above a reference lower bound. Finally,
``symmetric_link_split_certificate`` splits a linked symmetric parameter pair
and checks witness coverage.

    >>> parameter_box = ip.asinterval([ip.Interval(0, 4), ip.Interval(-2, 2)])
    >>> split = ip.pss_branch_certificate(parameter_box)
    >>> split.split_component, split.children_inside_parent
    (0, True)
    >>> control = ip.rohn_control_certificate(
    ...     interval_matrix, interval_rhs, (1, 1), (1, -1)
    ... )
    >>> control.is_certified
    True

Chapter 10 external AE estimation certificates
-----------------------------------------------

The chapter-10 contracts describe the constructive part of Shary's formal
approach to outer estimation of AE solution sets. They expose the Kaucher
membership test, the contractive formal enclosure, the formal hull optimality
conditions, the generalized Gauss-Seidel refinement, characteristic-pair
preconditioning, nonlinear formal equations and orthant LPs. Every result has
an explicit ``is_certified`` flag; finality is reported only by the exhaustive
finite procedures.

    >>> scalar_matrix = ip.asinterval([[ip.Interval(0.5, 0.6)]])
    >>> scalar_rhs = ip.asinterval([ip.Interval(1, 2)])
    >>> membership = ip.kaucher_membership_certificate(
    ...     scalar_matrix, scalar_rhs, [1.8]
    ... )
    >>> membership.is_kaucher_included, membership.is_certified
    (True, True)
    >>> enclosure = ip.formal_ae_enclosure_certificate(scalar_matrix, scalar_rhs)
    >>> enclosure.is_contraction_certified, enclosure.is_certified
    (True, True)
    >>> hull = ip.formal_hull_optimality_certificate(scalar_matrix, scalar_rhs)
    >>> hull.is_finally_guaranteed
    True
    >>> refinement = ip.generalized_gauss_seidel_certificate(
    ...     scalar_matrix, scalar_rhs
    ... )
    >>> refinement.is_certified, refinement.witness_failures == 0
    (True, True)

``preconditioning_extension_certificate`` transforms the characteristic pair,
not the original system. ``nonlinear_external_certificate`` checks the
single-occurrence parameter condition and finitely sampled witnesses for the
formal nonlinear equation. It reports ``is_sample_consistent`` and never sets
``is_certified``: finite samples are not a proof of theorems 10.6.1--10.6.2.
The orthant LP contract is exhaustive in small dimensions and keeps a separate
finality flag:

    >>> preconditioned = ip.preconditioning_extension_certificate(
    ...     scalar_matrix, scalar_rhs, np.array([[2.0]])
    ... )
    >>> preconditioned.is_inclusion_certified
    True
    >>> bound = ip.ae_optimal_bound_certificate(scalar_matrix, scalar_rhs, 0)
    >>> bound.orthants_enumerated, bound.is_finally_guaranteed
    (2, True)

Certified global optimization
-----------------------------

``globopt`` now returns an ``OptimizationResult`` instead of a bare pair. It
maintains a priority queue of ``WorkingBox`` entries, evaluates an upper bound
at each box center, and prunes boxes whose lower bound exceeds the incumbent.
The stopping condition is certified when the best lower bound reaches the
incumbent up to the requested tolerance:

    >>> objective = lambda bounds: (bounds[0] - 1) ** 2
    >>> result = ip.globopt(objective, ip.Interval(-2, 3))
    >>> result.has_certified_optimum, abs(result.incumbent) < 1e-9
    (True, True)
    >>> abs(result.box[0].mid - 1) < 1e-9
    True

A lower bound derived from an interval expression can be supplied explicitly
with ``centered_lower_bound(expression)``; it is usually tighter than the
default natural extension for dependent variables.

Gradient tests and randomized variants
--------------------------------------

Passing the same ``expression`` to ``globopt`` activates Shary's §3.6
modifications automatically: the centered lower bound is used, boxes that are
monotone in the interior of the domain are discarded, monotone coordinates of
boundary boxes are collapsed to their minimizing endpoint, and bisection
prefers the coordinate maximizing ``|f'_i(X)|·wid X_i``. Each modification can
be switched off independently:

    >>> x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
    >>> domain = (ip.Interval(0, 2), ip.Interval(1, 3))
    >>> expression = x_coordinate + 2 * y_coordinate
    >>> certificate = ip.monotonicity_test(expression, domain, 0)
    >>> certificate.direction, certificate.minimizing_endpoint
    ('increasing', 'a')
    >>> reduction = ip.reduce_monotone_box(expression, domain, domain)
    >>> (float(reduction.box[0].a), float(reduction.box[1].a))
    (0.0, 1.0)

``randomized_globopt`` implements random interval bisection (Shary table 3.6)
and ``interval_annealing_globopt`` its annealing counterpart (table 3.7). Both
keep a partition that covers the initial box, so the minimum of the box lower
bounds and the best sampled midpoint value remain rigorous two-sided bounds:

    >>> objective = lambda bounds: (bounds[0] - 1) ** 2
    >>> sampled = ip.randomized_globopt(objective, ip.Interval(-2, 3), trials=20, seed=7)
    >>> sampled.lower_bound <= 0.0 <= sampled.incumbent
    True
    >>> annealed = ip.interval_annealing_globopt(
    ...     objective, ip.Interval(-2, 3), trials_per_temperature=5, seed=3
    ... )
    >>> annealed.lower_bound <= 0.0 <= annealed.incumbent
    True

Graph subdivision of level sets
-------------------------------

Shary §3.7 replaces domain bisection by subdivision of *level bundles*. A
bundle is the box ``(Z_1, ..., Z_{μ-1}, Z_{μ+1}, ..., Z_n, L)``: all domain
coordinates except one mute coordinate, together with a range band ``L``.
The bundle is discarded only when the interval equation
``f(Z_1, ..., t, ..., Z_n) - L = 0`` is proved inconsistent in the mute
coordinate; merely undecidable bands are always retained. Consistent bands
provide a certified attainable level and hence a rigorous upper bound:

    >>> x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
    >>> quadratic = x_coordinate * x_coordinate - 2 * x_coordinate + 1
    >>> status = ip.level_equation_status(
    ...     quadratic, ip.Interval(-2, 3), ip.Interval(0, 2), 0
    ... )
    >>> status.is_consistent, status.witness <= 2.0
    (True, True)
    >>> rejected = ip.level_equation_status(
    ...     quadratic, ip.Interval(-2, 3), ip.Interval(-11, -4), 0
    ... )
    >>> rejected.reason
    'range exclusion'

``graph_subdivision`` always bisects the widest component of the leading band
(the band with the smallest level left endpoint). A coarse certified
``globopt`` run supplies the lower floor for the initial level band, so bands
known to lie below the minimum are never explored:

    >>> result = ip.graph_subdivision(quadratic, ip.Interval(-2, 3), eps=1e-2)
    >>> result.lower_bound <= 0.0 <= result.upper_bound
    True
    >>> result.upper_bound - result.lower_bound <= 1e-2
    True

For several variables the mute coordinate is chosen as the widest domain
coordinate unless ``mute_index`` is given; the returned ``mute_index`` and
``retained_bands`` describe the final covering of the graph.

Several mute directions
-----------------------

Passing ``mute_indices=(...)`` switches to Shary's table 3.4: the algorithm
subdivides bundles of planes parallel to all mute directions. The level
equation is then checked on a small adaptive partition of the mute bundle, and
a level is certified by the intermediate value theorem at attainable corner
points:

    >>> x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
    >>> plane_domain = (ip.Interval(-2, 3), ip.Interval(-2, 3))
    >>> plane_result = ip.graph_subdivision(
    ...     x_coordinate + y_coordinate, plane_domain, eps=0.5, mute_indices=(0, 1)
    ... )
    >>> plane_result.mute_indices, plane_result.has_certified_optimum
    ((0, 1), True)

Mute bundles always reach the domain boundary, so a sign-definite derivative
does not prune them: it only fixes the corresponding direction at its
minimizing endpoint (§3.7в):

    >>> reduction = ip.reduce_mute_directions(
    ...     2 * x_coordinate + 3 * y_coordinate, plane_domain, (0, 1)
    ... )
    >>> reduction.fixed_directions, float(reduction.box[0].a), float(reduction.box[1].a)
    ((0, 1), -2.0, -2.0)

``use_mute_gradient=False`` disables this face reduction while keeping the
ordinary gradient certificates of the level equation.

Continuous continuations and genetic search
--------------------------------------------

Section §3.8 also suggests trading the enclosure guarantee for cheaper,
consistent estimators. ``continuous_interval_continuation`` scales the radius of
an interval extension: ``scale=1`` keeps the enclosure, while ``scale=0``
returns only the midpoint value. ``continuous_interval_globopt`` guides a
covering partition with such an estimator but still reports a rigorous
``lower_bound`` from the genuine extension:

    >>> objective = lambda bounds: (bounds[0] - 1) ** 2
    >>> continuation = ip.continuous_interval_continuation(objective, 0.5)
    >>> scaled = continuation(ip.Interval(-2, 3))
    >>> round(float(scaled.rad), 6)
    2.25
    >>> result = ip.continuous_interval_globopt(
    ...     objective, ip.Interval(-2, 3), trials=8, seed=3
    ... )
    >>> result.lower_bound <= 0.0 <= result.incumbent
    True
    >>> result.estimate_is_rigorous
    False

``interval_genetic_globopt`` evolves a partition of the domain with tournament
selection, crossover and mutation. Offspring replace their parents, so the
population keeps covering the domain and both bounds stay certified:

    >>> genetic = ip.interval_genetic_globopt(
    ...     objective, ip.Interval(-2, 3), generations=2, seed=5
    ... )
    >>> genetic.lower_bound <= 0.0 <= genetic.incumbent
    True
    >>> genetic.population_size > 1
    True

Regularity and inner estimates
------------------------------

Strong regularity is certified through the preconditioned residual radius
``ρ(|I - C·mid(A)| + |C|·rad(A)) < 1``. The upper bound is computed with the
Collatz--Wielandt inequality at high precision:

    >>> matrix = ip.asinterval([[ip.Interval(2, 3)]])
    >>> certificate = ip.regularity_certificate(matrix)
    >>> certificate.is_regular, certificate.residual_radius_bound < 0.3
    (True, True)

For a regular interval system, ``inner_estimation`` solves the formal Kaucher
equation ``dual(A) x = b`` and returns a box proved to lie inside the solution
set:

    >>> right_hand_side = ip.asinterval([ip.Interval(1, 2)])
    >>> inner_result = ip.inner_estimation(matrix, right_hand_side)
    >>> inner_result.is_proven_inner, inner_result.inner_box[0].a >= 1 / 3
    (True, True)

When the regularity condition fails, ``is_proven_inner`` is ``False`` even if
the formal iteration still produces a finite interval vector.

Maximality and correction of inner estimates
--------------------------------------------

``inner_maximality_certificate`` checks the column-wise criterion of theorem
11.4.2 for a *formal* solution of the characteristic equation ``Aᶜx = bᶜ``.
The characteristic system is built from the AE quantifier distribution; a
zero-free column satisfies condition (i) immediately, while columns crossing
zero are handled by conditions (ii)--(iv):

    >>> matrix = ip.asinterval([[ip.Interval(2, 3)]])
    >>> rhs = ip.asinterval([ip.Interval(1, 2)])
    >>> tolerance_ae = ip.ae_distribution_from_kind(
    ...     ip.TOLERANCE_SOLUTION_SET, 1, 1)
    >>> formal = ip.asinterval([ip.Interval(0.5, 2 / 3)])
    >>> maximality = ip.inner_maximality_certificate(
    ...     matrix, rhs, formal, tolerance_ae)
    >>> maximality.is_formal_solution, maximality.is_maximal
    (True, True)
    >>> maximality.columns[0].satisfied_condition
    '(i)'
    >>> maximality.is_maximal_for_all_distributions
    True

``inner_estimation`` now accepts the same ``distribution`` argument and attaches
the resulting certificate as ``result.maximality``. It only claims maximality
when the returned box really is a proper formal solution.

The same theorems also have a proof-carrying form. Endpoints are serialized as
exact rationals, and ``check_formal_ae_proof`` rebuilds the characteristic system
and the Kaucher product with ``Fraction`` arithmetic. The residual tolerance must
be zero; otherwise no inner-estimate theorem is claimed::

    >>> proof_solution = [['1/3', '1']]
    >>> inner_proof = ip.proof_carrying_formal_ae_inner_certificate(
    ...     matrix, rhs, proof_solution)
    >>> inner_proof.is_formal_solution, inner_proof.is_inner_estimate
    (True, True)
    >>> inner_proof.is_certified
    True
    >>> maximal_proof = ip.proof_carrying_formal_ae_maximality_certificate(
    ...     matrix, rhs, proof_solution)
    >>> maximal_proof.column_conditions, maximal_proof.is_certified
    (('(i)',), True)

The checker recomputes all four maximality alternatives exactly, so a formal
solution can be certified as an inner estimate while still failing the
maximality claim.

Theorem 11.5.2 is exposed by ``parameter_correction_certificate``. Universal
parameters may be shrunk and existential parameters expanded; in the
characteristic system this becomes ``Ãᶜ ⊆ Aᶜ`` and ``bᶜ ⊆ b̃ᶜ`` in Kaucher
order. Assuming the original box is already a proven inner estimate, the
certificate transfers that proof to the corrected system:

    >>> original = ip.asinterval([[ip.Interval(-1, 1)]])
    >>> original_rhs = ip.asinterval([ip.Interval(-1, 2)])
    >>> corrected_rhs = ip.asinterval([ip.Interval(-1, 1)])
    >>> controlled = ip.ae_distribution_from_kind(
    ...     ip.CONTROLLED_SOLUTION_SET, 1, 1)
    >>> correction = ip.parameter_correction_certificate(
    ...     original, original_rhs, original, corrected_rhs,
    ...     controlled, original_inner_is_proven=True)
    >>> correction.parameters_correction_certified, correction.is_correction_certified
    (True, True)

Nonlinear formal estimates
--------------------------

``formal_inner_certificate`` implements §11.3.  It works with expression trees
from ``intvalpy.kernel.interval_expressions`` and checks that every interval
parameter occurs at most once and only to the first power.  A proper formal
solution of ``F(dual a, x) = b`` certifies an inner estimate of the united
solution set:

    >>> from intvalpy.kernel.interval_expressions import interval_variables
    >>> a, x1, x2 = interval_variables('a', 'x1', 'x2')
    >>> expression = a * x1**2 + x2**2
    >>> nonlinear_box = ip.asinterval([ip.Interval(0, 1), ip.Interval(2, 3)])
    >>> nonlinear = ip.formal_inner_certificate(
    ...     [expression], ip.Interval(1, 2), nonlinear_box,
    ...     ip.asinterval([ip.Interval(4, 10)]), tolerance=1e-9)
    >>> nonlinear.is_formal_solution, nonlinear.is_inner_certified
    (True, True)
    >>> nonlinear.parameter_occurrences
    (1,)

Passing ``ip.CONTROLLED_SOLUTION_SET`` dualizes the right-hand side as well,
while ``ip.TOLERANCE_SOLUTION_SET`` uses ``F(a, x) = b`` and does not require
the single-occurrence condition.

Nonnegative systems and the NonNeg algorithm
--------------------------------------------

For a nonnegative interval matrix the boundary functions of §11.6a are
monotonically nonincreasing, so two solution points ``y <= z`` imply that the
whole box ``[y, z]`` is an inner estimate.  ``nonneg_inner_estimate`` implements
table 11.1 and checks both the Oettli residual and the recognizing functional
``Uni`` at the initial point and at both endpoints:

    >>> hansen_matrix = ip.asinterval([
    ...     [ip.Interval(2, 3), ip.Interval(0, 1)],
    ...     [ip.Interval(1, 2), ip.Interval(2, 3)],
    ... ])
    >>> hansen_rhs = ip.asinterval([
    ...     ip.Interval(0, 120), ip.Interval(60, 240)])
    >>> start = np.linalg.solve(
    ...     np.asarray(hansen_matrix.mid, dtype=float),
    ...     np.asarray(hansen_rhs.mid, dtype=float))
    >>> nonneg = ip.nonneg_inner_estimate(
    ...     hansen_matrix, hansen_rhs, start, 1.0, 1.0)
    >>> round(float(nonneg.lower[0]), 3), round(float(nonneg.upper[1]), 3)
    (-25.909, 90.0)
    >>> nonneg.is_inner_certified
    True

``coordinate_section`` exposes the exact one-dimensional section (11.28), and
``monotone_configuration_certificate`` records the nonnegative-matrix premise
of proposition 11.6.1.

Centered estimates
------------------

``centered_inner_estimate`` implements theorem 11.7.1.  It starts from a known
point of the united solution set and evaluates the fractional objective (11.44)
at the center of the coefficient box, at a point minimizing its denominator,
and at a point maximizing its numerator.  The largest of these feasible values
is a certified lower bound for the maximum in (11.39):

    >>> centered_matrix = ip.asinterval([
    ...     [ip.Interval(1, 1), ip.Interval(1, 1)],
    ...     [ip.Interval(1, 1), ip.Interval(-1, -1)],
    ... ])
    >>> centered_rhs = ip.asinterval([
    ...     ip.Interval(-1, 1), ip.Interval(-1, 1)])
    >>> centered = ip.centered_inner_estimate(
    ...     centered_matrix, centered_rhs, np.zeros(2))
    >>> centered.radius
    0.5
    >>> centered.is_inner_certified
    True

A positive ``weights`` vector rescales the variables by ``diag(w)`` as in
proposition 11.7.1; the resulting box has widths proportional to ``w``.

Certified stationary splittings
-------------------------------

``diagonal_splitting`` and ``triangular_splitting`` return a ``SplittingResult``
with the iteration matrix bound, a convergence flag, the iteration count and a
residual bound. The convergence flag is based on the spectral-radius bound from
the previous section:

    >>> matrix = ip.asinterval([
    ...     [ip.Interval(4, 4), ip.Interval(1, 1)],
    ...     [ip.Interval(1, 1), ip.Interval(3, 3)],
    ... ])
    >>> right_hand_side = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
    >>> result = ip.triangular_splitting(matrix, right_hand_side)
    >>> result.is_convergence_certified, result.residual_bound < 1e-12
    (True, True)
    >>> result.solution[0].mid, result.solution[1].mid
    (0.090909090909..., 0.636363636363...)

If the iteration matrix bound is not below one, no iterations are started and
``solution`` is ``None``.

AE uncertainty distributions
----------------------------

Chapter 4 fixes the meaning of an interval system by attaching a quantifier to
every interval parameter. ``AEUncertaintyDistribution`` stores Shary's vectors
``alpha`` and ``beta``; the three equivalent descriptions -- quantifiers, index
partitions and disjoint interval decompositions -- are connected by public
helpers:

    >>> distribution = ip.ae_distribution_from_kind(ip.TOLERANCE_SOLUTION_SET, 1, 1)
    >>> str(distribution), distribution.is_ae_form, distribution.canonical_kind
    ('∀ ∃', True, 'tolerance')

    >>> matrix = [[ip.Interval(1, 2)]]
    >>> right_hand_side = ip.Interval(1, 2)
    >>> pieces = ip.split_ae_parameters(matrix, right_hand_side, distribution)
    >>> float(pieces.a_forall[0, 0].a), float(pieces.a_exists[0, 0].b)
    (1.0, 0.0)
    >>> pieces.reconstructs(matrix, right_hand_side), pieces.is_disjoint
    (True, True)

A distribution whose existential quantifiers precede universal ones is not in
AE form; ``is_ae_form`` records this distinction explicitly.

Interval estimation problems (S, E, M, rho)
-------------------------------------------

Definition 4.3.1 combines a family of solution sets ``S``, a class of
estimating sets ``E``, a relation ``M`` and an error functional ``rho`` into
one problem. ``IntervalEstimationProblem`` makes this quadruple explicit and
``evaluate`` returns a certificate with the checked relation and its error:

    >>> problem = ip.IntervalEstimationProblem(
    ...     'outer approximation', 'united solution set', 'boxes',
    ...     ip.EXTERNAL_ESTIMATION, ip.EXCESS_WIDTH_METRIC)
    >>> problem.description
    'outer approximation: S=united solution set, E=boxes, M=external, rho=excess_width'

    >>> solution = ip.asinterval([ip.Interval(0, 1), ip.Interval(-1, 2)])
    >>> estimate = ip.asinterval([ip.Interval(-1, 2), ip.Interval(-3, 4)])
    >>> certificate = problem.evaluate(solution, estimate)
    >>> certificate.is_satisfied, certificate.error
    (True, 6.0)

The same pair of boxes can be checked against the other relations of §4.3б.
``external`` requires the estimate to cover the solution set, ``internal``
requires inclusion into it, ``weak_external`` requires each coordinate of the
estimate to lie in the corresponding projection, and ``mixed`` chooses the
inclusion direction coordinate-wise:

    >>> ip.estimation_holds(solution, estimate, ip.WEAK_EXTERNAL_ESTIMATION)
    False
    >>> ip.estimation_error(solution, estimate, ip.HAUSDORFF_METRIC)
    2.0

    >>> inner = ip.asinterval([ip.Interval(0.2, 0.8), ip.Interval(-0.5, 1.5)])
    >>> ip.is_not_worse(ip.EXTERNAL_ESTIMATION, inner, estimate)
    True
    >>> ip.external_optimality_certificate(solution, solution)
    OptimalityCertificate(is_optimal=True, error=0.0, tolerance=1e-12)

§4.3в distinguishes three paradigms: ``stepwise`` keeps the guarantee at every
step and therefore needs directed rounding, ``a_posteriori`` adds the guarantee
only at the end, and ``formal_algebraic`` replaces estimation by a formal
solution in Kaucher arithmetic. §4.4 records why optimality is expensive:

    >>> ip.interval_paradigm(ip.STEPWISE_PARADIGM).requires_directed_rounding
    True
    >>> ip.task_complexity(ip.UNITED_ESTIMATION_TASK)
    'NP-hard'

Certified preconditioning of interval systems
---------------------------------------------

Section 7.5 transforms ``Ax = b`` into ``(ΛA)x = Λb``. ``precondition_system``
builds ``Λ`` as the inverse midpoint, the inverse diagonal deviations, the
identity, or an explicitly supplied point matrix, and returns the transformed
system with a certificate. Condition (7.38) is represented by a rational
positive-vector inequality checked exactly by the proof checker; the implication
to ``ρ(|I − ΛA|) < 1`` is the external theorem of §7.5. Optional witness points
can support the inclusion of the original solution set in the transformed one:

    >>> matrix = ip.asinterval([
    ...     [ip.Interval(2, 4), ip.Interval(-2, 1)],
    ...     [ip.Interval(-1, 2), ip.Interval(2, 4)]])
    >>> rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
    >>> result = ip.precondition_system(matrix, rhs)
    >>> round(result.certificate.spectral_radius_bound, 6)
    0.945946
    >>> result.certificate.is_applicable, result.certificate.is_diagonal
    (True, False)
    >>> round(float(result.matrix[0, 0].mid), 6), round(float(result.matrix[0, 0].rad), 6)
    (1.0, 0.405405)

A nonsingular diagonal ``Λ`` preserves the united solution set exactly (7.42),
so the certificate also records the reverse witness check. Here diagonal
deviations give ``ρ = 1``, hence condition (7.38) fails even though the
solution set is preserved:

    >>> diagonal = ip.precondition_system(
    ...     matrix, rhs, ip.DIAGONAL_DEV_PRECONDITIONING)
    >>> round(diagonal.certificate.spectral_radius_bound, 6)
    1.0
    >>> diagonal.certificate.is_applicable, diagonal.certificate.preserves_solution_set
    (False, True)

The returned certificate is proof-carrying. It is an instance of the generic
``Certificate`` envelope with ``claim``, ``proof``, ``checker_version`` and
``inputs_hash`` fields. ``is_certified`` is not a flag written by the solver:
it calls the standard-library-only ``check_preconditioning_proof`` checker,
which recomputes the transformed midpoint/radius data, checks the positive-vector
inequality for (7.38) with exact rational arithmetic and re-enumerates the
vertex witnesses when they are enabled. A changed proof, a stale input hash,
an incompatible checker version or a tampered witness count makes the report
invalid::

    >>> report = result.certificate.check()
    >>> report.is_valid, report.claim_holds
    (True, True)
    >>> result.certificate.is_certified
    True

Disabling witness checks removes only the witness-based facts; it does not
assert inclusion vacuously::

    >>> no_witnesses = ip.precondition_system(
    ...     matrix, rhs, check_witnesses=False).certificate
    >>> no_witnesses.check().claim_holds, no_witnesses.is_inclusion_verified
    (True, False)

All proof-carrying certificates now use one trusted base: ``check()`` and
``is_certified`` resolve the claim through ``check_certificate_by_trusted_base``.
An unregistered claim cannot be accepted, even when it carries a well-formed
proof envelope::

    >>> ip.PRECONDITIONING_CLAIM in ip.trusted_base_claims()
    True
    >>> generic = ip.check_certificate_by_trusted_base(
    ...     result.certificate, result.certificate.inputs_hash)
    >>> generic.is_valid, generic.claim_holds
    (True, True)
    >>> unknown = ip.Certificate(
    ...     'pipeline.unregistered.v1',
    ...     result.certificate.proof,
    ...     result.certificate.checker_version,
    ...     result.certificate.inputs_hash)
    >>> ip.check_certificate_by_trusted_base(unknown).errors
    ('claim has no trusted-base checker',)

``trusted_base_boundary_facts`` states the boundary explicitly: rational
transcendental enclosures and Cython conformance remain external hypotheses; the
compiled kernel is not machine-verified. Legacy witness/result classes still
have locally computed ``is_certified`` summaries, but those flags are not
trusted-base acceptance and do not express a machine-checked theorem.

The proof job is defined in ``.github/workflows/proof.yml``. It uses the same
platform matrix as the wheel builds, installs the package outside the checkout,
installs the pinned Lean toolchain with ``elan`` and runs ``lake build
IntvalpyKernel`` before executing the proof-carrying, theorem-contract and
negative suites with ``unittest``. ``test_proof_ci_workflow_contract`` checks
that the job remains cross-platform, isolated from the source tree and aligned
with the wheel matrix; a local simulation does not replace the real GitHub
Actions run.

The authoritative formal contracts are generated into ``proof_specs`` from
``trusted_base_boundary_facts``, ``solver_theorem_contract_facts``,
``expression_form_spec_facts``, ``end_to_end_pipeline_spec_facts`` and the
declared ``proofs/theorem_manifest.json``. The generated page is checked
byte-for-byte against those live inputs, so a changed hypothesis, checked fact,
proof digest or excluded claim cannot silently leave the docs stale.

The checker reports proof validity and claim satisfaction separately: a proof
can be valid while condition (7.38) fails, and in that case the certificate is
not certified.

Certified Hansen–Bliek–Rohn estimates
-------------------------------------

Theorem 7.7.1 gives an external enclosure when the interval matrix is an
H-matrix; with a diagonal midpoint matrix the enclosure is optimal.
``certified_hbr`` returns the enclosure together with the positive H-matrix
witness, the corrections ``α`` and ``β`` from (7.50)–(7.51), and explicit
applicability and inclusion flags:

    >>> result = ip.certified_hbr(matrix, rhs)
    >>> result.enclosure
    Interval(['[-1.57143, 12.5714]', '[-4.57143, 12.4286]'])
    >>> result.parameters.is_h_matrix_certified, result.is_midpoint_diagonal
    (True, True)
    >>> result.inclusion_witnesses, result.inclusion_failures
    (64, 0)

``hbr_optimality_certificate`` compares the enclosure with the interval hull of
all vertex solutions. For an inverse-midpoint preconditioned system the
midpoint is the identity, so optimality is certified:

    >>> certificate = ip.hbr_optimality_certificate(matrix, rhs, result)
    >>> certificate.is_optimal, round(certificate.excess_width, 12)
    (True, 0.0)

If the midpoint is not diagonal, §7.7 recommends a few interval
Gauss–Seidel steps. ``refine_hbr_enclosure`` reports whether the result is a
subset and still covers the vertex witnesses:

    >>> offdiag = ip.asinterval([
    ...     [ip.Interval(3.8, 4.2), ip.Interval(0.8, 1.2)],
    ...     [ip.Interval(0.8, 1.2), ip.Interval(3.8, 4.2)]])
    >>> raw = ip.certified_hbr(offdiag, rhs, preconditioner=np.eye(2))
    >>> raw.is_midpoint_diagonal, ip.hbr_optimality_certificate(offdiag, rhs, raw).is_optimal
    (False, False)
    >>> refined = ip.refine_hbr_enclosure(raw, steps=2)
    >>> refined.is_subset, refined.is_refinement_certified
    (True, True)

Certified multi-method enclosure scheme
---------------------------------------

At the end of §7.7 the HBR procedure is recommended as the first stage of a
multi-method algorithm: when the midpoint matrix is not diagonal, a few
interval Gauss–Seidel steps improve the enclosure at cost ``O(n**2)``, and
interval Gaussian elimination is a complementary direct stage.  Since neither
refinement is monotone in general, ``certified_multimethod`` accepts a stage
only when it is a subset of the previous box and still covers the vertex
witnesses; otherwise the scheme clips the raw output to the previous box and
checks again.  Every transition carries a ``NotWorseCertificate``:

    >>> result = ip.certified_multimethod(matrix, rhs)
    >>> tuple(step.method for step in result.steps)
    ('hbr', 'gauss_seidel', 'gauss')
    >>> all(step.certificate.is_not_worse for step in result.steps)
    True
    >>> result.is_certified, result.witness_failures
    (True, 0)

For the optimal HBR enclosure from example 7.5.1 the two refinements are
wider than the theorem's answer, so both raw boxes are clipped back and the
final enclosure coincides with the optimal one:

    >>> result.steps[1].used_intersection, result.steps[2].used_intersection
    (True, True)
    >>> ip.multimethod_optimality_certificate(matrix, rhs, result).is_optimal
    True

For a nondiagonal midpoint matrix the Gauss–Seidel stage genuinely tightens
the HBR enclosure while the certificate still says that no stage worsens it:

    >>> chained = ip.certified_multimethod(offdiag, rhs, preconditioner=np.eye(2))
    >>> round(chained.steps[0].width_after, 6), round(chained.steps[1].width_after, 6)
    (1.377542, 0.832339)
    >>> chained.is_certified, round(chained.total_width_reduction, 6)
    (True, 0.545203)

The underlying relation is available separately as ``not_worse_certificate``
(and the Boolean shortcut ``enclosure_is_not_worse``); ``project_not_worse``
returns a never-worse box together with the certificate and a flag showing
whether clipping was needed.

Certified linear Krawczyk iterations
------------------------------------

Section 7.6 defines the Krawczyk iteration for the united solution set,

``x^{k+1} ← (Λb + (I − ΛA) x^k) ∩ x^k``.

With the infinity-norm bound ``η = ‖|I − ΛA|‖∞ < 1``, proposition 5.8.1 gives
the initial box ``[-θ, θ]``, ``θ = ‖Λb‖∞ / (1 − η)``, and theorem 7.6.2 bounds
the limit radius by ``(1 + η)/(1 − η)`` times the radius of the exact hull:

    >>> applicability = ip.krawczyk_applicability(matrix, rhs)
    >>> round(applicability.eta, 6), round(applicability.theta, 6)
    (0.945946, 14.0)
    >>> iterated = ip.certified_linear_krawczyk(matrix, rhs)
    >>> iterated.iterations, iterated.is_converged
    (454, True)
    >>> round(iterated.quality_bound, 6), round(iterated.hull_radius, 6)
    (36.0, 8.5)
    >>> round(iterated.limit_radius, 6), iterated.is_certified
    (12.023166, True)

``KrawczykLinearResult`` also reports vertex-witness failures for both the
initial and final boxes, so an interrupted iteration is still recognisable as
an external enclosure.  The end of §7.7 states that HBR is never worse than
the Krawczyk method; the claim is now checked explicitly with the not-worse
certificate from the previous section:

    >>> comparison = ip.hbr_not_worse_than_krawczyk(matrix, rhs)
    >>> comparison.is_not_worse, comparison.is_certified
    (True, True)
    >>> round(comparison.hbr_width, 6), round(comparison.krawczyk_width, 6)
    (31.142857, 48.054054)

If ``η >= 1`` in the chosen norm, the iteration reports inapplicability with
``enclosure=None`` instead of silently falling back to the midpoint inverse.

Certified subdifferential Newton
--------------------------------

Section 12.5 studies SubDiff2 for the formal equation ``Cx ⊖ d = 0``.
The certificate layer adds the row-homogeneity condition (12.35), the
induced 2n×2n matrix from theorem 12.5.2, the diagonal-dominance
existence condition of theorem 12.4.1, the midpoint initial vector, and a
Kaucher residual certificate:

    >>> system = ip.asinterval([[ip.Interval(2, 4, sortQ=False), ip.Interval(-2, 1, sortQ=False)],
    ...                         [ip.Interval(-1, 2, sortQ=False), ip.Interval(2, 4, sortQ=False)]])
    >>> rhs = ip.Interval([-2, -2], [2, 2])
    >>> ip.row_homogeneity_certificate(system).proper_rows
    (0, 1)
    >>> result = ip.certified_subdiff_newton(system, rhs)
    >>> result.status, result.iterations, result.is_certified
    ('exact convergence', 3, True)
    >>> f'{result.residual.max_abs:.1e}', result.is_uniqueness_certified
    ('4.4e-16', False)

The same API solves SubDiff1 for the external equation ``x = Cx + d`` by
passing ``equation=ip.SUBDIFF1_EXTERNAL``.  Then the residual is
``Cx ⊖ x + d``, the theorem 12.5.1 matrix is ``[[pro(C)^+, pro(C)^-],
[pro(C)^-, pro(C)^+]] - I``, and the special initial vector solves
``(I - (mid C)^e) x = d`` in endpoint coordinates:

    >>> external = ip.asinterval([[ip.Interval(0.1, 0.1), ip.Interval(0.02, 0.02)],
    ...                           [ip.Interval(0.03, 0.03), ip.Interval(0.2, 0.2)]])
    >>> external_rhs = ip.asinterval([ip.Interval(1, 1), ip.Interval(2, 2)])
    >>> external_result = ip.certified_subdiff_newton(
    ...     external, external_rhs, equation=ip.SUBDIFF1_EXTERNAL)
    >>> external_result.status, external_result.equation, external_result.is_certified
    ('exact convergence', 'x = Cx + d', True)
    >>> round(float(external_result.solution[0].a), 3), round(float(external_result.solution[1].a), 3)
    (1.168, 2.544)

Finite convergence at ``τ = 1`` is recognised by a zero Kaucher residual;
``τ < 1`` may instead stop on the step norm.  Divergence is not hidden:
example 12.6.2 returns ``SINGULAR_SUBGRADIENT`` with no formal-solution
certificate.

The narrowness condition (12.59) is checked for the whole interval of
induced matrices, not just for zero-width matrices.  ``narrowness_cone_certificate``
takes the orthant ``K≪`` of (12.38), uses ``c = S0ᵀ s`` as a dual witness and a
Neumann bound around ``S0⁻¹`` to prove that every cone ``S⁻¹K≪`` is strictly
pointed.  The same witness is reported for both equations:

    >>> narrow = ip.narrowness_cone_certificate(external, ip.SUBDIFF1_EXTERNAL)
    >>> narrow.is_cone_certified, narrow.margin > 0
    (True, True)
    >>> applicability = ip.subdiff_applicability(
    ...     external, external_rhs, equation=ip.SUBDIFF1_EXTERNAL)
    >>> applicability.equation_narrowness is applicability.induced_external_narrowness
    True

When the interval is too wide the Neumann factor reaches one or the margin
becomes nonpositive, and theorem-level convergence is honestly withheld even
if the Newton iteration still produces a residual certificate.

Constructive formal solvers from chapter 12
--------------------------------------------

The remaining constructive parts of chapter 12 are exposed as finite
contracts.  The scalar equation from §12.1 uses Kaucher inner division when
the divisor projection excludes zero; the book's zero-divisor counterexample
is reported as inconclusive instead of being assigned a formal solution:

    >>> scalar = ip.scalar_formal_solution(ip.Interval(2, 3), ip.Interval(4, 5))
    >>> scalar.is_solved, scalar.is_unique_certified
    (True, True)
    >>> counterexample = ip.scalar_formal_solution(ip.Interval(-1, 1), ip.Interval(-1, 2))
    >>> counterexample.is_solved, counterexample.reason
    (False, 'inconclusive zero divisor case')

For a point matrix the standard embedding of (12.16) and the sign-block
matrix ``Q^e`` of (12.18) give the exact formal solution of example 12.2.2;
Markov's midpoint/radius equations (12.28)-(12.29) are checked independently:

    >>> matrix = ip.Interval(np.array([[1., 2.], [-3., 4.]]), np.array([[1., 2.], [-3., 4.]]))
    >>> rhs = ip.Interval(np.array([[0., 10.], [10., 20.]]))
    >>> exact = ip.point_matrix_formal_solution(matrix, rhs)
    >>> exact.is_solved, exact.markov_verified
    (True, True)
    >>> [float(v) for v in exact.candidate.a], [float(v) for v in exact.candidate.b]
    ([4.0, -2.0], [-6.0, 8.0])

The point splittings of §12.7 check the distributive decomposition on Kaucher
witnesses and the theorem 12.7.2 condition
``rho(|V| |H|^e) < 1``.  Here ``H = C - G`` is used for the ceil splitting;
the printed (12.90) contains an obvious typo ``H = ⌈C⌉ - G``.  The book's
Bart-Nudinga matrix is honestly refused, while a diagonally dominant system
solves and carries a convergence certificate:

    >>> wide, wide_rhs = (ip.asinterval([
    ...     [ip.Interval(2, 4, sortQ=False), ip.Interval(-2, 1, sortQ=False)],
    ...     [ip.Interval(-1, 2, sortQ=False), ip.Interval(2, 4, sortQ=False)]]),
    ...     ip.Interval([-2, -2], [2, 2]))
    >>> ip.point_splitting_certificate(wide, ip.CEIL_SPLITTING).is_convergence_certified
    False
    >>> system = ip.asinterval([
    ...     [ip.Interval(3, 4, sortQ=False), ip.Interval(0.1, 0.2, sortQ=False)],
    ...     [ip.Interval(-0.2, 0.1, sortQ=False), ip.Interval(3, 4, sortQ=False)]])
    >>> system_rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(-1, 1)])
    >>> split = ip.point_splitting_iteration(system, system_rhs, ip.CEIL_SPLITTING)
    >>> split.converged, split.is_certified
    (True, True)

The mignitude permutation preprocessing of §12.7в is also exposed:

    >>> swapped = ip.diagonal_permutation_certificate(
    ...     ip.Interval(np.array([[0.5, 4.], [3., 0.2]]), np.array([[0.5, 4.], [3., 0.2]])))
    >>> swapped.permutation, swapped.is_preprocessing_certified
    ((1, 0), True)

Local estimation of united solution sets
----------------------------------------

Definition 7.8.1 asks a local estimating procedure to cover ``Xi(A, b) ∩ z``
and to be monotone in the restricting box ``z``. Two constructions from §7.8
are available: ``local_estimation_simple`` intersects a global enclosure with
``z`` at the end, while ``local_estimation_propagated`` intersects every
component of the Gauss back substitution before that component is reused:

    >>> matrix = ip.asinterval([
    ...     [ip.Interval(2, 3), ip.Interval(-1, 0)],
    ...     [ip.Interval(0, 1), ip.Interval(3, 4)]])
    >>> rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(2, 3)])
    >>> box = ip.asinterval([ip.Interval(0.1, 2), ip.Interval(0.3, 0.5)])
    >>> simple = ip.local_estimation_simple(matrix, rhs, box)
    >>> propagated = ip.local_estimation_propagated(matrix, rhs, box)
    >>> float(simple.enclosure[0].b), float(propagated.enclosure[0].b)
    (1.5, 1.25)

``verify_local_estimation`` checks both conditions of the definition: coverage
of sampled solution points inside ``z`` and monotonicity on an enlarged box.
An empty intersection is reported as an ``LocEstResult`` with ``is_empty``:

    >>> certificate = ip.verify_local_estimation(matrix, rhs, box, propagated)
    >>> certificate.is_inclusion_certified, certificate.is_monotone
    (True, True)

For a diagonal interval matrix the exact hull of ``Xi(A, b) ∩ z`` is known in
closed form, so optimality can be certified directly:

    >>> diagonal = ip.asinterval([
    ...     [ip.Interval(2, 3), ip.Interval(0, 0)],
    ...     [ip.Interval(0, 0), ip.Interval(3, 4)]])
    >>> local = ip.local_estimation_propagated(diagonal, rhs, box)
    >>> optimality = ip.local_optimality_certificate(diagonal, rhs, box, local)
    >>> optimality.is_optimal, optimality.excess_width
    (True, 0.0)

Solution-set characterization
-----------------------------

The Oettli predicate tests membership in the united solution set, while Rohn
enumeration splits the set into sign-pattern cells:

    >>> matrix = ip.asinterval([[ip.Interval(2, 3)]])
    >>> right_hand_side = ip.asinterval([ip.Interval(1, 2)])
    >>> ip.is_united_solution(matrix, right_hand_side, [0.5])
    True
    >>> enumeration = ip.enumerate_solution_cells(matrix, right_hand_side)
    >>> positive_cell = next(
    ...     cell for cell in enumeration.cells if cell.sign_pattern == (1,)
    ... )
    >>> positive_cell.enclosure
    Interval(['[0.333333, 1]'])

``jansson_guarantee`` distinguishes a safely interruptible computation from a
completed one. With ``max_cells=1`` the sequential flag stays true, while the
final flag becomes false.

Point membership is proof-carrying. ``oettli_membership_certificate`` returns an
``OettliMembershipCertificate`` with the generic certificate envelope; the
independent ``check_oettli_proof`` checker recomputes the Oettli residuals with
exact rational arithmetic and decides the claim from the exact inequalities::

    >>> membership = ip.oettli_membership_certificate(
    ...     matrix, right_hand_side, [0.5])
    >>> membership.is_member, membership.is_certified
    (True, True)

The checker supports ``united``, ``tolerance`` and ``controlled`` sets. Rohn
cells are proof-carrying too. ``rohn_cell_certificate`` emits either an exact
rational point satisfying the orthant inequalities or a Fourier--Motzkin
elimination trace ending in a contradiction. ``check_rohn_cell_proof`` replays
the trace with ``Fraction`` arithmetic, so neither the floating-point LP solver
nor the enclosure it computes is trusted for the feasibility decision.

``proof_carrying_enumeration`` bundles checked cell certificates with a
``JanssonGuaranteeCertificate``. Its checker verifies that the processed sign
patterns are distinct and in range, that every cell belongs to the same system,
and that the sequential and completion flags follow from the checked witnesses;
no canonical enumeration order or Jansson stop theorem is assumed::

    >>> enumeration = ip.proof_carrying_enumeration(matrix, right_hand_side)
    >>> guarantee = enumeration.guarantee
    >>> guarantee.is_sequentially_guaranteed, guarantee.is_finally_guaranteed
    (True, True)
    >>> guarantee.is_certified
    True
    >>> interrupted = ip.proof_carrying_enumeration(
    ...     matrix, right_hand_side, max_cells=1)
    >>> interrupted.guarantee.is_finally_guaranteed
    False

The interval ``enclosure`` returned by the LP routine is kept for callers, but
it is not part of the machine-checked proof.

Certified subdivision interruption
----------------------------------

Shary §9.8 calls PSS and PPS *sequentially guaranteeing*: an external estimate
remains valid when the subdivision is interrupted at any iteration. The
``certified_pss`` and ``certified_pps`` wrappers make that interruption
inspectable instead of returning only an interval vector:

    >>> matrix, rhs = ip.Shary_system(2)
    >>> certificate = ip.certified_pss(matrix, rhs, maxiter=2)
    >>> certificate.method, certificate.iteration_budget
    ('PSS: solution subdivision', 2)
    >>> tuple(step.iteration_budget for step in certificate.history)
    (1, 2)
    >>> certificate.is_sequentially_guaranteed, certificate.is_finally_guaranteed
    (True, True)
    >>> certificate.enumeration_guarantee.is_finally_guaranteed
    True

Every recorded step is an enclosure that contains the hull of the nonsingular
vertex solutions, and each later step is a subset of the previous one. Final
guarantee additionally requires an exhaustive Rohn/Jansson enumeration whose
optimal hull matches the interrupt within ``optimality_tolerance``; on systems
where PSS has not yet converged the sequential flag stays true while the final
flag is false. Set ``verify_final=False`` to skip enumeration entirely.

The wrappers also have a proof-carrying form. ``proof_carrying_pss`` and
``proof_carrying_pps`` return a ``ProofCarryingSubdivisionGuarantee`` whose
``is_certified`` flag is produced by the independent ``check_subdivision_proof``
checker. The checker serializes every interrupt, recomputes finiteness,
monotonicity, containment in the initial estimator, and containment of a
machine-checked solution hull. That hull is reconstructed by exact Fourier--
Motzkin projection of the constraints of every feasible Rohn cell from the
embedded, separately checked Jansson certificate; the floating-point LP hull is
not trusted::

    >>> proof_carrying = ip.proof_carrying_pss(matrix, rhs, maxiter=2)
    >>> proof_carrying.is_certified
    True
    >>> report = proof_carrying.check()
    >>> report.is_valid, report.claim_holds
    (True, True)

Without final enumeration there is no certified hull, so the proof-carrying
wrapper reports ``is_certified == False`` instead of asserting a guarantee that
it cannot check.

Formal Kaucher solves
---------------------

Kaucher intervals may be improper, and ``formal_gauss_seidel`` uses the inner
operations ``opp`` and ``⊘`` to solve a formal equation and return both the
formal and the projected proper solution:

    >>> matrix = ip.asinterval([[ip.Interval(2, 3)]])
    >>> right_hand_side = ip.asinterval([ip.Interval(1, 2)])
    >>> result = ip.formal_gauss_seidel(matrix, right_hand_side)
    >>> result.is_ae_certified, result.proper_solution
    (True, Interval(['[0.5, 0.75]']))

If the regularity certificate fails, ``is_ae_certified`` is ``False`` and both
solutions are ``None``. ``inner_division`` additionally rejects divisors whose
projection contains zero.

Kaucher lattice operations
--------------------------

``meet`` and ``join`` compute the infimum and supremum in the Kaucher lattice,
and ``kaucher_inclusion`` uses the lattice order rather than naive set
inclusion:

    >>> proper = ip.Interval(1, 2)
    >>> wider = ip.Interval(0, 3)
    >>> ip.kaucher_meet(proper, wider)[0]
    Interval(['[1, 2]'])
    >>> ip.kaucher_join(proper, wider)[0]
    Interval(['[0, 3]'])

``is_kaucher_zero_divisor`` detects products that collapse to the zero interval
even though neither factor is zero, for example ``[0,1] * [1,0]``.

Verified nonlinear solves
-------------------------

``verified_nonlinear_solve`` refines a box with a Krawczyk, Newton or
Hansen-Sengupta iteration and then checks a strict-inclusion existence test:

    >>> import intvalpy as ip
    >>> def f(x): return x[0]**2 - 2
    >>> def J(x): return 2*x[0]
    >>> result = ip.verified_nonlinear_solve(f, J, ip.Interval(1, 2), method='krawczyk')
    >>> result.is_verified, result.certificate.is_unique
    (True, True)

The result carries ``enclosure``, ``certificate``, ``iterations`` and a
``residual_bound``. The direct certificate helpers ``krawczyk_certificate``,
``newton_certificate`` and ``hansen_sengupta_certificate`` are also public.

``miranda`` applies the Miranda cross-face test and returns a ``MirandaResult``
with explicit ``has_zero`` and ``evidence`` fields.

Linear solver contracts
-----------------------

Core interval linear solvers reject invalid input with explicit ``ValueError``
rather than ``assert``, so the checks remain active under ``python -O``:

    >>> import intvalpy as ip
    >>> import numpy as np
    >>> matrix = ip.Interval([[1.0, 2.0, 3.0]], [[1.0, 2.0, 3.0]])
    >>> rhs = ip.Interval([1.0], [2.0])
    >>> try:
    ...     ip.linear.Gauss_Seidel(matrix, rhs)
    ... except ValueError as error:
    ...     print(error)
    Matrix is not square

``Rohn`` preconditioning uses an SVD-based pseudo-inverse instead of the normal
equations, preserving accuracy on ill-conditioned systems.

Kaucher kernel contracts
------------------------

The Cython kernel now enforces the algebraic contracts of ``KR``:

* ``ClassicalArithmetic`` rejects reversed endpoints; improper intervals must be
  built as ``KaucherArithmetic`` (for example via ``sortQ=False``). NaI and the
  empty interval remain allowed special states;
* ``inv`` is the multiplicative inverse in ``KR``. It requires ``0`` outside
  ``pro(self)``, chooses rounding directions from the resulting endpoints, and
  reverses the proper/improper kind, so ``a * a.inv`` is ``[1, 1]``;
* ``opp`` is the additive inverse and likewise flips the kind;
* point membership uses the proper projection for improper intervals, and
  interval membership follows Kaucher inclusion;
* integer powers of improper intervals obey ``(dual a)**n == dual(a**n)``, and
  negative integer powers go through ``inv``.

    >>> import intvalpy as ip
    >>> proper = ip.Interval(2, 3)
    >>> improper = ip.Interval(3, 2, sortQ=False)
    >>> print(proper * proper.inv)
    '[1, 1]'
    >>> print(improper.opp)
    '[-3, -2]'
    >>> print(improper ** 2)
    '[9, 4]'
    >>> print((improper ** 2).dual == improper.dual ** 2)
    True
    >>> try:
    ...     ip.Interval(-1, 2).inv
    ... except ValueError as error:
    ...     print(error)
    inverse is undefined when zero belongs to pro(self)

Decorations and exception flags
-------------------------------

Decorations are ordered ``com > dac > def > trv > ill`` and every bare interval
exposes its default decoration through ``interval.decoration``. A decorated
computation propagates the weakest input decoration (the IEEE 1788 min-rule),
demotes unbounded results to ``dac``, treats the empty interval as absorbing
with ``trv``, and propagates NaI as ``ill``:

    >>> import intvalpy as ip
    >>> weaker = ip.decorate(ip.Interval(1, 2), ip.Decoration.DAC)
    >>> result = weaker + ip.decorate(ip.Interval(3, 4))
    >>> result.decoration.name
    'DAC'
    >>> empty = ip.decorate(ip.Interval(float('inf'), float('-inf'), sortQ=False))
    >>> (empty * ip.decorate(ip.Interval(1, 2))).decoration.name
    'TRV'

Exception flags are thread-local and accrue until cleared. The context manager
``exception_flags`` records the flags raised by a computation and restores the
previous state on exit:

    >>> with ip.exception_flags() as scope:
    ...     _ = ip.decorate(ip.Interval(1, 2)) / ip.decorate(ip.Interval(0, 0))
    >>> scope.flags.division_by_zero
    True

``current_exception_flags``, ``clear_exception_flags`` and
``raise_interval_exception`` provide direct access for code that manages its
own scopes. Note that in this project ``∅`` and ``NaI`` are distinct states:
only NaI means an invalid construction.

Bicentric and Taylor forms
--------------------------

The ``bicentric_form`` evaluates Shary's bicentered mean-value form
(§3.5, Baumann's theorem). It projects ``mid(f')/rad(f')`` onto ``[-1, 1]`` to
obtain two optimal centers and intersects the resulting centered forms. For
monotone functions whose derivative enclosure excludes zero this gives the
exact range:

    >>> import intvalpy as ip
    >>> x_coordinate, y_coordinate = ip.interval_variables('x_coordinate', 'y_coordinate')
    >>> expression = x_coordinate * y_coordinate - x_coordinate + 3
    >>> box = (ip.Interval(0, 1), ip.Interval(1, 2))
    >>> ip.natural_form(expression, box)
    Interval(['[2, 5]'])
    >>> ip.bicentric_form(expression, box)
    Interval(['[3, 4]'])

Passing ``use_slopes=True`` computes the sharper slope-based bicentric form.
Both projected centers are clamped to the box endpoints, so a rounding-sized
overshoot cannot make ``centered_form`` reject a Baumann center.

``univariate_taylor_form`` builds a truncated Taylor polynomial at a center and
encloses the remainder with an interval evaluation of the highest derivative
(Shary §1.2). ``taylor_form`` provides the second-order multivariate analogue
with an interval Hessian; ``hessian_enclosure`` returns that Hessian directly:

    >>> x_coordinate, = ip.interval_variables('x_coordinate')
    >>> result = ip.univariate_taylor_form(x_coordinate.exp(), ip.Interval(0, 1), order=4)
    >>> ip.subset(ip.exp(ip.Interval(0, 1)), result)
    True

Interval Scatterplot
--------------------

A mathematical diagram depicting the values of two variables as boxes (intervals) on a Cartesian plane.
The plot is drawn by the ``scatter`` method of :class:`intvalpy.viz.IPlot`.

**def IPlot.scatter(x, y, color='gray', alpha=0.5, s=10, axindex=None)**

**Parameters**:

* **x** : Interval
    The interval vector for data position on the OX axis.
* **y** : Interval
    The interval vector for data position on the OY axis.
* **color**: str, optional
    The color for displaying the boxes.
* **alpha**: float, optional
    The transparency of the boxes.
* **s**: float, optional
    The size of the vertex points (if any).
* **axindex**: int or tuple, optional
    Index of the axis to draw on when the helper has several subplots.

**Returns**:

* **out**: None
    Draws a scatterplot on the selected axis.

**Examples**:

.. code-block:: python

    >>> x = ip.Interval(np.array([1.06978355, 1.94152571, 1.70930717, 2.94775725, 4.55556349, 6, 6.34679035, 6.62305275]), \
    ...                 np.array([1.1746937 , 2.73256075, 1.95913956, 3.61482169, 5.40818299, 6, 7.06625362, 7.54738552]))
    >>> y = ip.Interval(np.array([0.3715678 , 0.37954135, 0.38124681, 0.39739009, 0.42010472, 0.45, 0.44676075, 0.44823645]), \
    ...                 np.array([0.3756708 , 0.4099036 , 0.3909104 , 0.42261893, 0.45150898, 0.45, 0.47255936, 0.48118948]))
    >>> plot = viz.IPlot(figsize=(10, 5))
    >>> fig, ax = plot.subplots()
    >>> plot.scatter(x, y)


Intersection of Intervals
-------------------------

**def intersection(A, B)**

Computes the intersection of interval data. If arrays are provided as input, a component-wise intersection is performed.

**Parameters**:

* **A, B**: `Interval`
    Operands. If an operand is not an interval type, it is converted by the `asinterval` function.

**Returns**:

* **out**: `Interval`
    An array of intersected intervals. If some intervals do not intersect, their place is filled with an empty interval 
    `Interval(nan, nan)`.

**Examples**:

.. code-block:: python

    >>> import intvalpy as ip
    >>> f = ip.Interval([-3., -6., -2.], [0., 5., 6.])
    >>> s = ip.Interval(-1, 10)
    >>> ip.intersection(f, s)
    interval(['[-1.0, 0.0]', '[-1.0, 5.0]', '[-1.0, 6.0]'])

    >>> f = ip.Interval([-3., -6., -2.], [0., 5., 6.])
    >>> s = -2
    >>> ip.intersection(f, s)
    interval(['[-2.0, -2.0]', '[-2.0, -2.0]', '[-2.0, -2.0]'])

    >>> f = ip.Interval([-3., -6., -2.], [0., 5., 6.])
    >>> s = ip.Interval([ 2., -8., -6.], [6., 7., 0.])
    >>> ip.intersection(f, s)
    interval(['[nan, nan]', '[-6.0, 5.0]', '[-2.0, 0.0]'])


Distance
--------

**def dist(x, y, order=float('inf'))**

To calculate metrics or multimetrics in interval spaces, the `dist` function is provided.
The mathematical formula for distance is given as follows:
dist\ :sub:`order` = (sum\ :sub:`ij` ||x\ :sub:`ij` - y\ :sub:`ij` ||\ :sup:`order` )\ :sup:`1/order`.

It is important to note that this formula involves an algebraic difference, not the usual interval difference.

**Parameters**:

* a, b : Interval
          The intervals between which you need to calculate the distance. In the case of multidimensional
          operands a multimetric is calculated.

* order : int, optional
          The order of the metric is set. By default, setting is Chebyshev distance.


**Returns**:

* out: float
          The distance between the input operands is returned.


**Examples**:

>>> f = ip.Interval([
        [[0, 1], [2, 3]],
        [[4, 5], [6, 7]],
    ])
>>> s = ip.Interval([
        [[1, 2], [3, 4]],
        [[5, 6], [7, 8]],
    ])
>>> ip.dist(f, s)
1.0

The detailed information about various metrics can be found in the referenced `monograph <http://www.nsc.ru/interval/Library/InteBooks/SharyBook.pdf>`_.


Zero intervals
--------------

**def zeros(shape)**

To create an interval array where each element is point and equal to zero, the function `zeros` is provided:

**Parameters**:

* shape : int, tuple
            Shape of the new interval array, e.g., (2, 3) or 4.

**Returns**:

* out : Interval
            An interval array of zeros with a given shape


**Examples**:

>>> ip.zeros((2, 3))
Interval([['[0, 0]', '[0, 0]', '[0, 0]'],
          ['[0, 0]', '[0, 0]', '[0, 0]']])
>>> ip.zeros(4)
Interval(['[0, 0]', '[0, 0]', '[0, 0]', '[0, 0]'])


Identity interval matrix
------------------------

**def eye(N, M=None, k=0)**

Return a 2-D interval array with ones on the diagonal and zeros elsewhere.

**Parameters**:

* N : int
          Shape of the new interval array, e.g., (2, 3) or 4.

* M : int, optional
          Number of columns in the output. By default, M = N.

* k : int, optional
          Index of the diagonal: 0 refers to the main diagonal, a positive value refers
          to an upper diagonal, and a negative value to a lower diagonal. By default, k = 0.


**Returns**:

* out : Interval of shape (N, M)
          An interval array where all elements are equal to zero, except for the k-th diagonal,
          whose values are equal to one.


**Examples**:

>>> ip.eye(3, M=2, k=-1)
Interval([['[0, 0]', '[0, 0]'],
          ['[1, 1]', '[0, 0]'],
          ['[0, 0]', '[1, 1]']])


Diagonal of the interval matrix
-------------------------------

**def diag(v, k=0)**

Extract a diagonal or construct a diagonal interval array.

**Parameters**:

* v : Interval
          If v is a 2-D interval array, return a copy of its k-th diagonal.
          If v is a 1-D interval array, return a 2-D interval array with v on the k-th diagonal.

* k : int, optional
          Diagonal in question. Use k>0 for diagonals above the main diagonal, and k<0 for diagonals
          below the main diagonal. By default, k=0.


**Returns**:

* out : Interval
          The extracted diagonal or constructed diagonal interval array.


**Examples**:

>>> A, b = ip.Shary(3)
>>> ip.diag(A)
Interval(['[2, 3]', '[2, 3]', '[2, 3]'])
>>> ip.diag(b)
Interval([['[-2, 2]', '[0, 0]', '[0, 0]'],
          ['[0, 0]', '[-2, 2]', '[0, 0]'],
          ['[0, 0]', '[0, 0]', '[-2, 2]']])


Elementary mathematical functions
---------------------------------
This section presents the basic elementary mathematical functions that are most commonly encountered
in various kinds of applied problems.


The square root
~~~~~~~~~~~~~~~

**def sqrt(x)**

Interval enclosure of the square root intrinsic over an interval.

**Parameters**:

* x : Interval
        The values whose square-roots are required.


**Returns**:

* out : Interval
        An array of the same shape as x, containing the interval enclosure of the square root
        of each element in x.


**Examples**:

>>> f = ip.Interval([[-3, -1], [-3, 2], [0, 4]])
>>> ip.sqrt(f)
Interval(['[nan, nan]', '[0, 1.41421]', '[0, 2]'])


The exponent
~~~~~~~~~~~~

**def exp(x)**

Interval enclosure of the exponential intrinsic over an interval.

**Parameters**:

* x : Interval
        The values to take the exponent from.


**Returns**:

* out : Interval
        An array of the same shape as x, containing the interval enclosure of the exponential
        of each element in x.


**Examples**:

>>> f = ip.Interval([[-3, -1], [-3, 2], [0, 4]])
>>> ip.exp(f)
Interval(['[0.0497871, 0.367879]', '[0.0497871, 7.38906]', '[1, 54.5982]'])


The natural logarithm
~~~~~~~~~~~~~~~~~~~~~

**def log(x)**

Interval enclosure of the natural logarithm intrinsic over an interval.

**Parameters**:

* x : Interval
        The values to take the natural logarithm from.


**Returns**:

* out : Interval
        An array of the same shape as x, containing the interval enclosure of the natural logarithm
        of each element in x.


**Examples**:

>>> f = ip.Interval([[-3, -1], [-3, 2], [1, 4]])
>>> ip.log(f)
Interval(['[nan, nan]', '[-inf, 0.693147]', '[0, 1.38629]'])


The sine function
~~~~~~~~~~~~~~~~~

**def sin(x)**

Interval enclosure of the sin intrinsic over an interval.

**Parameters**:

* x : Interval
        The values to take the sin from.


**Returns**:

* out : Interval
        An array of the same shape as x, containing the interval enclosure of the sin
        of each element in x.


**Examples**:

>>> f = ip.Interval([[-3, -1], [-3, 2], [0, 4]])
>>> ip.sin(f)
Interval(['[-1, -0.14112]', '[-1, 1]', '[-0.756802, 1]'])


The cosine function
~~~~~~~~~~~~~~~~~~~

**def cos(x)**

Interval enclosure of the cos intrinsic over an interval.

**Parameters**:

* x : Interval
        The values to take the cos from.


**Returns**:

* out : Interval
        An array of the same shape as x, containing the interval enclosure of the cos
        of each element in x.


**Examples**:

>>> f = ip.Interval([[-3, -1], [-3, 2], [0, 4]])
>>> ip.cos(f)
Interval(['[-0.989992, 0.540302]', '[-0.989992, 1]', '[-1, 1]'])



Chapter 1 certificates: full, complex and extended arithmetics
--------------------------------------------------------------

This section records the checkable contracts added for the remaining topics of
chapter 1 of Shary's book.  They are deliberately scoped: a grid or sampled
certificate is reported as such and never presented as a proof of the general
theorem.

Full (Kaucher) interval arithmetic, §1.7
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``kaucher_endpoint_distance`` computes the endpoint metric (1.86).
``kaucher_zero_divisor_certificate`` verifies the zero-divisor identity for a
given pair.  ``kaucher_lattice_laws`` checks the meet and join identities
(1.72)–(1.73), including the reversal for improper left operands.
``kaucher_distributivity_certificate`` reports subdistributivity,
superdistributivity, point and same-sign distributivity separately.
``kaucher_absolute_value_certificate`` checks the modulus inequalities (1.80),
and ``kaucher_minimax_grid_certificate`` checks the minimax representation
(1.68) on a finite grid.  ``kaucher_minimax_structure_certificate`` checks the
single-first-power hypotheses of (1.81)–(1.83).

Complex interval arithmetics, §1.8
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``RectangularComplexInterval`` implements the Cartesian-product model and
``CircularComplexInterval`` implements the disc model.  Both report inclusion
monotonicity certificates.  ``complex_enclosure_certificate`` verifies sampled
point values against an interval extension, while
``complex_associativity_certificate`` reproduces the rectangular
non-associativity and circular associativity facts.
``complex_subdistributivity_certificate`` checks ``u*(v+w) ⊆ u*v + u*w``.

Metric and topological contracts, §1.9
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``interval_metric_properties`` checks the identities (1.95)–(1.100).
``hausdorff_enclosure_certificate`` verifies that the endpoint distance is the
minimal symmetric enclosure radius (1.88).  ``nested_interval_certificate``
checks the nested-interval principle on a finite initial segment, and
``interval_continuity_certificate`` checks sequential continuity on supplied
samples.

Twins, §1.10
~~~~~~~~~~~~

``InclusionTwin`` and ``EndpointOrderTwin`` model the ``⊆``- and ``≤``-twins.
The membership and operation certificates check sampled representatives rather
than claiming that the sample exhausts the twin.

Other arithmetics, §1.11
~~~~~~~~~~~~~~~~~~~~~~~~

``KahanInterval`` models unbounded and open pieces and
``kahan_division_certificate`` checks Kahan's extended division (1.101) on
samples.  ``MultiInterval`` models finite unions; the cancellation
certificate reproduces the loss of disconnectedness under addition.
``Segment`` models open and half-open segments, and
``nested_segment_emptiness_certificate`` demonstrates the metric collision for
nested open segments.  Since the available text names distributive arithmetics
without supplying formulas, ``distributivity_certificate`` checks a caller's
own operations instead of inventing an algebra.

Fuzzy and probabilistic comparisons, §1.12
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``interval_membership`` and ``fuzzy_membership_consistency`` contrast crisp and
fuzzy descriptions, while ``uncertainty_description_cost`` reports the data
volume of interval, fuzzy and probabilistic models.  The Kreinovich-style
certificates check the one-dimensional diameter bound and the sampled convexity
criterion.

Computer implementations, §1.13
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``directed_rounding_certificate`` and ``outward_rounding_certificate`` compare
machine interval operations with exact rational arithmetic.
``decoration_min_rule_certificate`` checks IEEE 1788 decoration propagation,
``non_interval_state_certificate`` separates the empty interval from NaI, and
``rounding_context_restoration_certificate`` verifies that nested rounding
contexts restore the caller's mode.

Chapter 2 certificates: norms, metrics and special matrices
-----------------------------------------------------------

The chapter-2 contracts follow the same convention as chapter 1: every result
is a finite verification on supplied samples, not a proof of the corresponding
general theorem.

Norms of interval vectors and matrices, §2.3
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``interval_vector_norm`` evaluates the standard construction ``N(|a|)`` for
1-, 2-, infinity-, general p- and weighted infinity-norms (2.14)--(2.16).
``interval_matrix_norm`` implements the subordinate column-sum and row-sum
norms of proposition 2.3.1 and the spectral-norm construction of proposition
2.3.2.  ``interval_vector_norm_certificate`` and
``interval_matrix_norm_certificate`` check axioms BN1--BN4 / MN1--MN5 on a
grid.  Supplying a candidate ``norm_function`` exposes the counterexample of
example 2.3.1, where the unweighted endpoint sum is not inclusion-monotone.

Metric and topology, §2.4
~~~~~~~~~~~~~~~~~~~~~~~~~

``interval_multimetric`` computes the componentwise endpoint distances
(2.19) and (2.21).  ``interval_algebraic_metric`` forms ``a ⊖ b`` for the
algebraic metric (2.18); for proper intervals its modulus coincides with the
Hausdorff distance.  ``interval_multimetric_convergence_certificate`` checks
proposition 2.4.1 on a finite initial segment of a nested sequence.
``multimetric_lipschitz_certificate`` and
``multimetric_right_lipschitz_certificate`` verify (2.22)--(2.24) on sampled
products, and ``p_contraction_certificate`` checks the P-contraction bound with
a caller-supplied spectral-radius bound.

Inverse interval matrices, §2.7
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``inverse_interval_matrix_2x2`` computes the exact hull of example 2.7.1 by
rational vertex enumeration.  For larger matrices, ``inverse_matrix_enclosure``
uses the Neumann bound ``||I - C A|| < 1`` and returns an outward-rounded
enclosure; ``inverse_interval_matrix_certificate`` tests it against sampled
point inverses.  ``schultz_interval_iteration`` implements (2.44) and
``schultz_contraction_certificate`` reports residual contraction and sampled
enclosure.

Interval M- and H-matrices, §§2.8--2.9
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``m_matrix_witness`` verifies the Fan criterion for point M-matrices.
``interval_m_matrix_certificate`` checks theorem 2.8.2 on endpoint matrices
and sampled inverses.  ``comparison_matrix_property_certificate`` checks the
comparison-matrix inequalities (2.50)--(2.54) on samples.
``h_matrix_certificate`` verifies proposition 2.9.1 and the inverse bound
(2.55), while ``h_matrix_radius_certificate`` checks the midpoint/radius
condition of theorem 2.9.2.  Sampled enclosures are reported as such; the
book's NP-hardness remark for exact inverse hulls is not overridden.

Chapter 5 certificates: interval linear solution sets
-----------------------------------------------------

The chapter-5 API follows the convention of chapters 1 and 2: a grid, a
finite sample or an explicit witness is reported as such.  No sampled check is
presented as a proof of the corresponding general theorem, and the one-sided
implications of the source are kept explicitly one-sided.

AE characterizations, §5.1
~~~~~~~~~~~~~~~~~~~~~~~~~~

``rachek_chi`` evaluates Rachek's relative narrowness (1.38) with range
``[-1, 1]``; the zero interval has no narrowness and is reported as ``-inf``.
``quantifier_membership_certificate`` checks the quantifier predicate on
sampled adversarial systems using the interval form of theorem 5.2.2.
``extremal_inequality_certificate`` evaluates the inequalities (5.1) and
records whether the existential parameters are separable: only then does the
book's inclusion become equality.

Properties of solution sets, §5.3
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``beck_nickel_vertex_certificate`` enumerates all vertex systems up to order
three and samples vertices beyond that size, reporting the flag
``exhaustive``.  ``jansson_alternative_certificate`` witnesses one branch of
the alternative, and ``unbounded_direction_certificate`` supplies an explicit
null-space witness with sampled scales.  ``connected_solution_samples_certificate``
verifies paths between supplied united-solution points, while
``full_rank_rectangular_bound_certificate`` checks the least-squares bound for
sampled full-rank rectangular systems.

Controlled solution set, §5.4
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``is_controlled_solution`` checks ``A · x ⊇ b`` directly from endpoints.
``lakeev_noskov_decomposition_certificate`` verifies the complementarity
decomposition (5.31).  ``controlled_midpoint_certificate`` implements the
O(mn) sufficient criterion of theorem 5.4.2 with Rachek narrowness: the
condition ``-1 < max chi(a_ij) <= chi(b_i)`` is checked row by row, and the
theorem remains only sufficient.  ``controlled_orthant_emptiness_certificate``
implements theorem 5.4.3 and samples the excluded orthants.
``formal_intersection_certificate`` finds points of the identity (5.36)
through the midpoint system and endpoint equality ``A · x = b``.

Recognizing functionals, §5.5
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``united_recognition_functional`` implements theorem 5.5.1 as the Oettli
margin; ``tolerance_recognition_functional`` and
``controlled_recognition_functional`` give the related margins, and
``ae_recognition_functional`` evaluates (5.18) for a general AE distribution.
``recognition_functional_certificate`` compares signs with sampled membership.
``recognizing_functional_interior_certificate`` uses a positive margin to
certify sampled interior points, and ``grid_inflation_certificate`` inflates
the right-hand side by the largest grid deficit.

Linked parameters, §5.6
~~~~~~~~~~~~~~~~~~~~~~~

``sample_linked_system`` samples symmetric, skew-symmetric, persymmetric and
Toeplitz point systems; ``linked_system_certificate`` checks their solutions
against the unrestricted united set.  ``symmetric_endpoint_rhs_certificate``
witnesses theorem 5.6.3, and ``affine_link_certificate`` verifies an explicit
affine parameterization on sampled parameter vectors.

Axial sections, §5.7
~~~~~~~~~~~~~~~~~~~~

``solve_scalar_interval_inclusion`` solves ``p t ⊆ q`` with the inverse formula
when zero lies outside the projection of ``p`` and with the sign-split endpoint
inequalities otherwise.  ``coordinate_section_certificate`` substitutes a
coordinate line into ``A · x ⊆ b``, intersects the scalar sections and verifies
sampled points of the result in the united solution set.

Preliminary external estimates, §5.8
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``neumann_solution_box_certificate`` builds the infinity-norm box of
proposition 5.8.2, ``h_matrix_solution_box_certificate`` uses the comparison-
matrix inverse bound (2.55), and ``beck_solution_box_certificate`` implements
the centered estimate (5.46).  Each result reports sampled enclosure checks
instead of claiming a general inclusion theorem.

Chapter 6 certificates: tolerance linear systems
-------------------------------------------------

The chapter-6 contracts extend the tolerance-set predicates with explicit,
inspectable witnesses.  All of them use rectangular interval systems and report
the finite checks actually performed; none is presented as a proof of a general
theorem.

Structure and boundedness, §§6.1–6.3
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``is_tolerance_point`` and ``tolerance_membership_certificate`` test the defining
condition ``A · x ⊆ b`` on row vertices and sampled point matrices.
``tolerance_row_vertex_certificate`` checks Shary's row-vertex description (6.12)
against sampled points and counts the inequalities against the ``m·2^n`` bound.
``rohn_tolerance_certificate`` compares the modulus inequality with Rohn's system
(6.13).  ``tolerance_unboundedness_certificate`` requires a verified center; for
linearly dependent point columns it returns a null-vector direction and checks
that scaled centers stay in the tolerance set.

Solvability and correction, §§6.4–6.6
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``coarse_emptiness_certificate`` evaluates theorem 6.4.1's row-wise narrowness
condition via Rachek's ``χ`` and checks sampled points for contradictory
membership.  ``tolerance_functional`` and ``scaled_tolerance_functional`` compute
``Tol`` and its weighted form (6.27).  ``tolerance_functional_certificate``
combines ``ralgb5`` with exhaustive enumeration of the affine pieces for small
dimensions: only an exhaustive negative maximum is reported as empty evidence.
``right_hand_side_correction_certificate`` verifies the shift identity for
``b_i + K v_i [-1, 1]`` or a uniform expansion; ``matrix_correction_certificate``
checks the narrowing (6.29)–(6.30) and the resulting ``Tol`` gain.

Box sizes and enumeration, §§6.7–6.9
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``tolerance_box_radius_certificate`` builds the centered box from (6.31),
compares the Shaidurov/Neumaier ratio (6.35) and checks sampled products of the
box with the interval matrix.  ``gray_code_phi_enumeration`` visits all box
vertices in Gray-code order and verifies the recurrence (6.38)–(6.39).
``branch_and_bound_phi`` implements the incident-component splitting of table
6.6 and reports monotone lower bounds; ``phi_derivative_sign_certificate`` checks
the interval sign of the derivative test (6.45)–(6.46) against sampled finite
differences.  Branch-and-bound is certified only when the lower and upper
envelopes meet.

Modified refinement, table 6.7
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``table6_7_refinement`` adds the four table-6.7 modifications to the table-6.6
scheme: monotonicity contraction from (6.46), an incumbent ``phi`` from box
midpoints, pruning of records with ``Phi(P) > phi``, and an ``epsilon`` stopping
rule.  The result reports both a lower bound (the leading record) and an upper
bound (the incumbent), and the sequential guarantee of §6.9 is explicit:

    >>> result = ip.table6_7_refinement(
    ...     [-1.0, -2.0], [2.0, 3.0], [0.5, -0.25], 1.0, 4.0)
    >>> result.is_sequentially_guaranteed, result.is_certified
    (True, True)
    >>> round(result.lower_bound, 6), round(result.enumerated_minimum, 6)
    (0.4375, 0.4375)
    >>> result.stopped_by_exact_vertex
    True

A resource-limited run is still sequentially guaranteeing although it is not a
final certificate:

    >>> interrupted = ip.table6_7_refinement(
    ...     [-1.0, -2.0], [2.0, 3.0], [0.5, -0.25], 1.0, 4.0, max_steps=0)
    >>> interrupted.is_sequentially_guaranteed, interrupted.is_certified
    (True, False)
    >>> interrupted.lower_bound <= result.enumerated_minimum + 1e-10
    True

``monotonicity_contraction_certificate`` exposes the individual coordinate test:
a nonnegative derivative interval contracts to the left endpoint, a nonpositive
one to the right endpoint, and an undetermined sign leaves the box unchanged.

Test interval systems
---------------------
To check the performance of each implemented algorithm, it is tested on well-studied test systems.
This subsection describes some of these systems, for which the properties of the solution sets are known,
and their analytical characteristics and the complexity of numerical procedures have been previously studied.


The Shary system
~~~~~~~~~~~~~~~~

**def Shary(n, N=None, alpha=0.23, beta=0.35)**

One of the popular test systems is the Shary system. Due to its symmetry, it is quite simple to determine
the structure of its united solution set as well as other solution sets. Changing the values of the system
parameters, you can get an extensive family of interval linear systems for testing the numerical algorithms.
As the parameter beta decreases, the matrix of the system becomes more and more singular, and the united solution
set enlarges  indefinitely.

**Parameters**:

* n : int
            Dimension of the interval system. It may be greater than or equal to two.

* N : float, optional
            A real number not less than (n − 1). By default, N = n.

* alpha : float, optional
            A parameter used for specifying the lower endpoints of the elements in the interval matrix.
            The parameter is limited to 0 < alpha <= beta <= 1. By default, alpha = 0.23.

* beta : float, optional
            A parameter used for specifying the upper endpoints of the elements in the interval matrix.
            The parameter is limited to 0 < alpha <= beta <= 1. By default, beta = 0.35.


**Returns**:

* out: Interval, tuple
            The interval matrix and interval vector of the right side are returned, respectively.


**Examples**:

>>> A, b = ip.Shary(3)
>>> print('A: ', A)
>>> print('b: ', b)
A:  Interval([['[2, 3]', '[-0.77, 0.65]', '[-0.77, 0.65]'],
          ['[-0.77, 0.65]', '[2, 3]', '[-0.77, 0.65]'],
          ['[-0.77, 0.65]', '[-0.77, 0.65]', '[2, 3]']])
b:  Interval(['[-2, 2]', '[-2, 2]', '[-2, 2]'])


The Neumaier-Reichmann system
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**def Neumaier(n, theta, infb=None, supb=None)**

This system is a parametric interval linear system, first proposed by K. Reichmann [2], and then
slightly modified by A. Neumaier. The matrix of the system can be regular, but not strongly regular 
for some values of the diagonal parameter. It is shown that n × n matrices are non-singular 
for theta > n provided that n is even, and, for odd order n, the matrices are non-singular
for theta > sqrt(n^2 - 1).

**Parameters**:

* n : int
            Dimension of the interval system. It may be greater than or equal to two.

* theta : float, optional
            Nonnegative real parameter, which is the number that stands on the main diagonal of the matrix А.

* infb : float, optional
            A real parameter that specifies the lower endpoints of the components of the right-hand
            side vector. By default, infb = -1.

* supb : float, optional
            A real parameter that specifies the upper endpoints of the components of the right-hand
            side vector. By default, supb = 1.


**Returns**:

* out: Interval, tuple
            The interval matrix and interval vector of the right side are returned, respectively.


**Examples**:

>>> A, b = ip.Neumaier(2, 3.5)
>>> print('A: ', A)
>>> print('b: ', b)
A:  Interval([['[3.5, 3.5]', '[0, 2]'],
          ['[0, 2]', '[3.5, 3.5]']])
b:  Interval(['[-1, 1]', '[-1, 1]'])



References
~~~~~~~~~~

[1] S.P. Shary - `On optimal solution of interval linear equations <http://www-sbras.nsc.ru/interval/shary/Papers/SharySINUM.pdf>`_ // SIAM Journal on Numerical Analysis. – 1995. – Vol. 32, No. 2. – P. 68–630.

[2] Reichmann K. Abbruch beim Intervall-Gauß-Algorithmus // Computing. – 1979. – Vol. 22, Issue 4. – P. 355–361.

[3] С.П. Шарый - `Конечномерный интервальный анализ <http://www.nsc.ru/interval/Library/InteBooks/SharyBook.pdf>`_.
