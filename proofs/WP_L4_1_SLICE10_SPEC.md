# WP-L4-1 slice 10 — registration of the batch core (spec)

Дата: 2026-12-01.
Baseline: `5e496c2` (slice 9). Windows закрыт до финализации Level 4.
Настоящий slice регистрирует лемму slice 9 как machine-checked core
`solver.core.oettli_united_residual_batch.v1` (87-й theorem) и вводит её
checker в trusted base (105-й). Статус/стейдж/фриз/финпринт не меняются.

## 1. Что регистрируется

```text
theorem_id / bound_claim : solver.core.oettli_united_residual_batch.v1
theorem_name             : oettli_united_residual_batch
proof_file               : kernel/OettliCore.lean (без изменений кода)
trusted_axioms           : Classical.choice, propext, quot.sound
external_hypotheses      : [] (машинно-проверенным теоремам положен пустой список)
```

Excluded — зеркало one-point Oettli-ядра плюс явно названный остаточный
зазор пакета: проверка списка ничего не говорит о точках вне списка:

```text
full_oettli_equivalence, perturbed_system_witness_constructed,
lp_solver_verification, nonzero_tolerance_membership,
candidate_enumeration_completeness, compiled_kernel_verification
```

Python: `OETTLI_BATCH_CORE_CLAIM`, spec
(`checked_facts`: nonnegative_radii/batch_points/per_point_residuals/batch_flag
recomputed; `conclusion`: batch_residual_inequality_holds_for_every_point),
`check_oettli_batch_core_proof` (envelope + declared fields + kind=='united' +
`oettli_batch_residual_bound` + флаг `batch_residual_holds is True`),
входы в `solver_core_contract_facts`, `_TRUSTED_BASE_CHECKERS`,
`SOLVER_CONTRACT_CORE_CLAIMS`, экспорты.

## 2. Что slice 10 НЕ делает

- НЕ меняет контракт `solver.theorem.oettli_membership.v1` (перепривязка —
  slice 11).
- НЕ заявляет достаточность Oettli, построение возмущения, полноту
  перечисления, LP-верификацию, допуски, preservation, conformance.
- НЕ меняет status (`scoped_only`), stage (`stage6`), freeze-tag, fingerprint,
  `library_sha256`. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 3. Тесты

- `test_theorem_manifest.py`: `EXPECTED_CLAIMS` +1, stage_six-запись.
- `test_solver_core_contracts.py`: перечисления +1 claim/spec/checker.
- `test_trusted_base.py`: ожидаемый набор +1.
- `test_solver_oettli_batch_core.py`: +checker-тесты (валидный сертификат,
  подмены точки/unit-kind/толерантности/флага/хеша/версии/claim).
- Контракт CI: без изменений (49 модулей).
- Ожидаемо: manifest/docs `--check` current после перегенерации;
  полный сьют зелёный; счётчики 87 theorem / 105 checker.
