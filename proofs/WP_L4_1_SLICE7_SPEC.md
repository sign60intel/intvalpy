# WP-L4-1 slice 7 — registration of the affine core (spec)

Дата: 2026-12-01.
Baseline: `e76f74d` (slice 6). Windows закрыт до финализации Level 4.
Настоящий slice регистрирует лемму slice 6 как machine-checked core
`solver.core.affine_iteration_nsteps.v1` (86-й theorem) и вводит её checker
в trusted base (104-й). Статус/стейдж/фриз/финпринт не меняются.

## 1. Что регистрируется

```text
theorem_id / bound_claim : solver.core.affine_iteration_nsteps.v1
theorem_name             : affine_iteration_nsteps
proof_file               : kernel/SolverContractCore.lean (без изменений кода)
trusted_axioms           : Classical.choice, propext, quot.sound
external_hypotheses      : [] (машинно-проверенным теоремам положен пустой список)
```

Excluded — зеркало Krawczyk-nstep ядра плюс явный остаточный зазор.
Честная фиксация: stepwise nesting аффинных отображений теперь machine-checked,
а неподвижная точка, скорость, enclosure и само применение к оператору
Кравчика остаются за границей:

```text
fixed_point_existence, global_uniqueness_outside_the_box,
true_jacobian_enclosure, iteration_convergence_rate,
krawczyk_operator_instantiation, compiled_kernel_verification
```

(`krawczyk_operator_instantiation` — именует следующий шаг: применение
общего аффинного ядра к конкретному оператору Кравчика, slice 8.)

Python: `AFFINE_NSTEP_CORE_CLAIM`, spec
(`checked_facts`: nonnegative_matrix/box_order/n_step_nesting/chain_flag
recomputed; `conclusion`: affine_iterate_chain_nests_stepwise),
`check_affine_nstep_core_proof` (envelope + declared fields +
`affine_nstep_nesting_bound` + флаг `n_step_nesting is True`),
входы в `solver_core_contract_facts`, `_TRUSTED_BASE_CHECKERS`,
`SOLVER_CONTRACT_CORE_CLAIMS`, экспорты.

## 2. Что slice 7 НЕ делает

- НЕ меняет контракты (Krawczyk-контракт — slice 8).
- НЕ заявляет fixed-point, скорость, enclosure, preservation, conformance,
  instantiation оператора Кравчика.
- НЕ меняет status (`scoped_only`), stage (`stage6`), freeze-tag, fingerprint,
  `library_sha256`. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 3. Тесты

- `test_theorem_manifest.py`: `EXPECTED_CLAIMS` +1, stage_six-запись.
- `test_solver_core_contracts.py`: перечисления +1 claim/spec/checker.
- `test_trusted_base.py`: ожидаемый набор +1.
- `test_solver_affine_nstep_core.py`: +checker-тесты (валидный сертификат,
  подмены бокса/флага/хеша/версии/claim, детерминизм).
- Контракт CI: без изменений (48 модулей).
- Ожидаемо: manifest/docs `--check` current после перегенерации;
  полный сьют зелёный; счётчики 86 theorem / 104 checker.
