# WP-L4-1 slice 5 — registration of the n-step core (spec)

Дата: 2026-12-01.
Baseline: `117033a` (slice 4). Windows закрыт до финализации Level 4.
Настоящий slice регистрирует лемму slice 4 как machine-checked core
`solver.core.krawczyk_iteration_nsteps.v1` (85-й theorem) и вводит её checker
в trusted base (103-й). Статус/стейдж/фриз/финпринт не меняются.

## 1. Что регистрируется

```text
theorem_id / bound_claim : solver.core.krawczyk_iteration_nsteps.v1
theorem_name             : krawczyk_iteration_nsteps
proof_file               : kernel/SolverContractCore.lean (без изменений кода)
trusted_axioms           : Classical.choice, propext, quot.sound
external_hypotheses      : [] (машинно-проверенным теоремам положен пустой список)
```

Excluded — зеркало one-step Krawczyk-ядра плюс явно названный остаточный
зазор (скорость сходимости). Честная фиксация сужения: stepwise nesting теперь
machine-checked, а сходимость/неподвижная точка остаются за границей:

```text
fixed_point_existence, global_uniqueness_outside_the_box,
true_jacobian_enclosure, iteration_convergence_rate,
compiled_kernel_verification, (+ стандартные kernel-исключения реестра)
```

Python: `KRAWCZYK_NSTEP_CORE_CLAIM`, spec
(`checked_facts`: nonnegative_matrix/box_order/n_step_nesting/chain_flag
recomputed; `conclusion`: iterate_chain_nests_stepwise),
`check_krawczyk_nstep_core_proof` (envelope + declared fields +
`krawczyk_nstep_nesting_bound` + флаг `n_step_nesting is True`),
входы в `solver_core_contract_facts`, `_TRUSTED_BASE_CHECKERS`,
`SOLVER_CONTRACT_CORE_CLAIMS`, экспорты.

## 2. Что slice 5 НЕ делает

- НЕ меняет `solver.theorem.krawczyk_uniqueness.v1` (его external hyps —
  enclosure якобиана и fixed-point theorem — остаются; перепривязка — slice 6).
- НЕ заявляет fixed-point, скорость, enclosure, compiled conformance.
- НЕ меняет status (`scoped_only`), stage (`stage6`), freeze-tag, fingerprint,
  `library_sha256`. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 3. Тесты

- `test_theorem_manifest.py`: `EXPECTED_CLAIMS` +1, stage_six-запись.
- `test_solver_core_contracts.py`: перечисления +1 claim/spec/checker.
- `test_trusted_base.py`: ожидаемый набор +1.
- `test_solver_krawczyk_nstep_core.py`: +checker-тесты (валидный сертификат,
  подмены бокса/флага/хеша/версии/claim, детерминизм).
- Контракт CI: без изменений (47 модулей).
- Ожидаемо: manifest/docs `--check` current после перегенерации;
  полный сьют зелёный; счётчики 85 theorem / 103 checker.
