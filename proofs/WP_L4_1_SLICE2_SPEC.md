# WP-L4-1 slice 2 — registration of the k-step core (spec)

Дата: 2026-12-01.
Baseline: `230caa7` (slice 1). Windows остаётся закрытым до финализации Level 4.
Настоящий slice регистрирует лемму slice 1 как machine-checked core
`solver.core.preconditioning_weighted_iterate.v1` (84-й theorem) и вводит её
checker в trusted base (102-й checker). Статус/стейдж/фриз/финпринт не меняются.

## 1. Что регистрируется

```text
theorem_id / bound_claim : solver.core.preconditioning_weighted_iterate.v1
theorem_name             : preconditioning_weighted_iterate
proof_file               : kernel/SolverContractCore.lean (без изменений кода)
trusted_axioms           : Classical.choice, propext, quot.sound
external_hypotheses      : [] (машинно-проверенным теоремам положен пустой список)
```

Excluded — зеркало one-step core плюс явно названный остаточный аналитический
зазор (Gelfand). Это и есть честная фиксация сужения: k-шаговое сжатие теперь
machine-checked, а спектральный вывод остаётся за границей:

```text
verified_compiled_kernel, IEEE_754_rounding, Cython_extension_conformance,
transcendental_operations, collatz_wielandt_spectral_theorem,
gelfand_spectral_radius_formula, preconditioner_applicability,
solution_set_preservation, compiled_kernel_verification
```

Python-сторона: `PRECONDITIONING_ITERATE_CORE_CLAIM`,
`_PRECONDITIONING_ITERATE_CORE_SPEC` (+`preconditioning_iterate_core_spec_facts`),
`check_preconditioning_iterate_core_proof` (envelope + declared fields +
`collatz_kstep_contraction_bound` + флаг `k_step_contraction is True`),
входы в `solver_core_contract_facts`, `_TRUSTED_BASE_CHECKERS`,
`SOLVER_CONTRACT_CORE_CLAIMS`, экспорты `__init__`.

## 2. Что slice 2 НЕ делает (честная граница)

- НЕ меняет `solver.theorem.preconditioning_section_7_5.v1`: его
  `external_hypotheses` (`positive_vector_bound_implies_condition_7_38`,
  `condition_7_38_implies_preconditioner_applicability`) остаются как есть.
  Их сужение/перепривязка к новому ядру — slice 3.
- НЕ заявляет `ρ(C) ≤ r`, Collatz–Wielandt, применимость, preservation,
  compiled conformance.
- НЕ меняет status (`scoped_only`), stage (`stage6`), freeze-tag, fingerprint,
  toolchain (кроме `allowed_bound_claims` +1 запись), `library_sha256`.
- НЕ трогает Level 3 closure-документы (`SCOPED_COMPLETION_RECORD.md`,
  `GATE5_*`, `D6_*`, `D7_*`, `COMPLETION_AUDIT_*`, `LEVEL3_*`) — они описывают
  границу Level 3 на tagged commit; Level 4 движется в `WP_L4_*` документах.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 3. Тесты

- `test_theorem_manifest.py`: `EXPECTED_CLAIMS` +1, stage_six-запись
  (claim, имя, файл, non-claims).
- `test_solver_core_contracts.py`: перечисления +1 claim/spec/checker.
- `test_solver_preconditioning_iterate_core.py`: checker-тесты (валидный
  сертификат, подмена шагов/флага/хеша/версии/claim, детерминизм).
- Контракт CI: без изменений (модулей по-прежнему 46).
- Ожидаемо: manifest/docs `--check` current после перегенерации;
  полный сьют зелёный; счётчики станут 84 theorem / 102 checker.
