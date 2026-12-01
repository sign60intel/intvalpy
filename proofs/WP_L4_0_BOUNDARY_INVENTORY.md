# WP-L4-0 — boundary inventory (baseline f803dca)

Дата: 2026-12-01.
Baseline: `f803dca7a7a950a837b1fa10f11952fde707653d`
(`Allow scoped Level 3 wording after completion audit pass`).
Статус: инвентаризация, не governance-переход. Manifest, Lean, toolchain,
CI и freeze-tag настоящим файлом не меняются.

## 1. Снимок границы Level 3 (вход Level 4)

```text
manifest stage/status : stage6 / scoped_only
theorems              : 83
proof files           : 81 (.lean на диске: 81)
allowed bound claims  : 78
fingerprint sha256    : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
lean-toolchain        : leanprover/lean4:v4.36.0
lake build            : Build completed successfully (18442 jobs)
manifest --check      : current (exit 0)
docs --check          : current (exit 0)
axioms                : Classical.choice, propext, quot.sound (80×3, 2×propext, 1×propext+quot.sound)
forbidden             : sorry/admit/unsafe/+native — 0; 'axiom' decl — 0
verified IDs          : 0
ORACLE_NON_CLAIMS     : 5
live external_hyp     : 2 scope tokens
global excluded       : 10
WP-6 spec-local       : 9, byte-identical
live checkers/claims  : 101 / 101
library_sha256        : c4b4a2dd... (Tests 46552380834, 3176 OK)
Level 3 wording       : DECLARED_SCOPED (strict NOT CLAIMED)
Windows proof         : DEFERRED UNTIL LEVEL 4
```

## 2. Solver theorem contracts: классификация

8 контрактов `SOLVER_THEOREM_CLAIMS`. Ни один не является machine-checked
theorem на Lean-уровне: каждый держится на `checked_facts` (пересчёт checker'ом)
плюс `external_hypotheses` (аналитика вне trusted base). Это и есть фронт работ
WP-L4-1.

| claim | checked_facts | external_hypotheses | excluded (кратко) |
|---|---|---|---|
| `solver.theorem.preconditioning_section_7_5.v1` | condition_matrix, positive_witness_inequality, applicability_flag — всё recomputed | positive_vector_bound→7.38; 7.38→applicability | solution_set_preservation; optimal_preconditioner; compiled_kernel |
| `solver.theorem.krawczyk_uniqueness.v1` | image_enclosure, nonsingularity, strict_inclusion — recomputed | jacobian_box_encloses_true; krawczyk_fixed_point_theorem | global_uniqueness_outside_box; residual_algorithm; compiled_kernel |
| `solver.theorem.oettli_membership.v1` | sides, tolerance, membership_flag — recomputed | oettli_characterization_matches_solution_set; serialized_data_represents_system | complete_enumeration; lp_solver; compiled_kernel |
| `solver.theorem.oettli_section_9_1_cell_feasibility.v1` | violations, elimination_trace, cell_flags — recomputed/replayed | oettli_matches_orthant; fourier_motzkin_sound | rohn_9_3_1; global_hull_from_one_cell; complete_enumeration; lp_solver; compiled_kernel |
| `solver.theorem.checked_cell_prefix.v1` | witnesses_rechecked, sign_patterns, sequential_guarantee, completion — recomputed | cell_witnesses_sound; sign_patterns_cover_cells | jansson_stop; itertools_order; global_hull_before_full; complete_without_full; lp_solver; compiled_kernel |
| `solver.theorem.pss_pps_bounds_guarantee.v1` | history_bounds, tolerance_bounds, hull_comparison, sequential_guarantee, completion — recomputed | pss_pps_sequentially_guaranteeing; enumeration_supplies_reference | exact_optimal_hull; monotonicity_as_definition; optimality_outside_hull; legacy_pss_pps_correctness; compiled_kernel |
| `solver.theorem.formal_ae_inner.v1` | characteristic_system, quantifiers, max_abs_residual, inner_flag — recomputed | ae_matches_solution_set; kaucher_sound_for_quantifiers | maximality; lp_fe_solver; compiled_kernel |
| `solver.theorem.formal_ae_maximality.v1` | characteristic_system, quantifiers, max_abs_residual, column_conditions, maximality_flags — recomputed | ae_matches_solution_set; thm_11_4_2_column_conditions→maximality | maximality_undeclared_quantifiers; lp_fe_solver; compiled_kernel |

Вывод для WP-L4-1: приоритетный порядок по `LEVEL4_PLAN.md §WP-L4-1`
соответствует списку выше (preconditioning → Krawczyk → Oettli →
Rohn/orthant (через `oettli_section_9_1`) → subdivision PSS/PPS
(через `checked_cell_prefix` + `pss_pps_bounds_guarantee`) → formal AE
inner/maximality). Каждый пункт требует: (а) абстрактную machine-checked spec,
(б) proof связи runtime contract ↔ spec, (в) разделение checked/external
в docs.

## 3. Legacy witness-only вне trusted base

- `hansen_sengupta_certificate` (`intvalpy/nonlinear/existence_certificates.py:32`)
  явно witness-only, не proof-carrying (тест
  `test_hansen_sengupta_is_witness_only_not_proof_carrying`).
- Legacy PSS/PPS, LP/FE hull, floating-point LP, heuristic enumeration —
  исключены в контрактах выше (`lp_solver_verification`,
  `correctness_of_lp_fe_solver`, `correctness_of_the_legacy_pss_pps_implementation`
  и аналоги); остаются честно промаркированными witness-only до WP-L4-1/4.
- Старые witness-only методы не проходят через
  `check_solver_theorem_contract_proof` как Accept point и не выдают
  `is_certified` из proof term'а.

## 4. CI-матрица на baseline

```text
proof.yml        : ubuntu-latest, macos-latest (windows deferred, WINDOWS_PROOF_DEFERRED.md)
build_wheels.yml : ubuntu-latest, windows-latest, macos-latest
unittest calls   : ровно 1
PROOF modules    : 45 (19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5)
contract tests   : Ran 16 tests — OK
remote proof     : 46552385437 (ubuntu+macos success, 1271 OK skipped=4)
remote tests     : 46552380834 (3176 OK)
```

Первая задача Level 4 (WP-L4-5-prep): вернуть `windows-latest` в proof-матрицу
(убрать из `DEFERRED_PROOF_OS`, обновить deferral-документ) и получить зелёный
Windows-лог. До этого Windows не считается проверенным.

## 5. Exit WP-L4-0

Инвентаризация выполнена: граница зафиксирована (§1), solver-контракты
разложены (§2), legacy witness-only перечислены (§3), CI-матрица снята (§4).
Никакой governance-переход настоящим файлом не выполняется. Следующий шаг —
WP-L4-5-prep (Windows-возврат) либо WP-L4-1 slice 1 (preconditioning), по
отдельному решению владельца. Рекомендация: сначала Windows-возврат, чтобы
дальнейшие Level 4 proof-run'ы шли сразу на трёх ОС.
