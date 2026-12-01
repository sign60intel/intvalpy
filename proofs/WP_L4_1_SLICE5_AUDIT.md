# WP-L4-1 slice 5 — narrow audit (registration of the n-step core)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 2 для Krawczyk.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py  : KRAWCZYK_NSTEP_CORE_CLAIM, spec, spec_facts,
                                      checker check_krawczyk_nstep_core_proof,
                                      входы в solver_core_contract_facts,
                                      _TRUSTED_BASE_CHECKERS,
                                      SOLVER_CONTRACT_CORE_CLAIMS, экспорты
intvalpy/kernel/__init__.py        : 3 экспорта
proofs/toolchain.json              : allowed_bound_claims 79 → 80
proofs/theorem_registry.json       : +1 theorem (85)
proofs/theorem_manifest.json       : перегенерация (только новая запись)
doc/src/proof_specs.rst            : перегенерация (новый раздел ядра)
test/test_theorem_manifest.py      : EXPECTED_CLAIMS +1, stage_six +1
test/test_solver_core_contracts.py : перечисления +1 claim/spec/checker
test/test_trusted_base.py          : ожидаемый набор +1
test/test_solver_krawczyk_nstep_core.py : +10 checker-тестов (стало 23)
proofs/WP_L4_1_SLICE5_SPEC.md      : spec (new)
```

Lean-код НЕ менялся (лемма из slice 4). НЕТ: `verified`, status/stage,
freeze-tag, fingerprint, non-claims, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current; axioms новой теоремы — стандартные три
  (проверено `lake env lean #print axioms`).
- `bound_claim` в `allowed_bound_claims`, `external_hypotheses == []`,
  `proof_file` отслеживается, `proof_sha256` совпадает.
- `test_bound_claims_are_registered_in_python_trusted_base`: новый claim —
  103-й checker. Остальные наборы обновлены только перечислениями.
- Контракт CI: без изменений (47 модулей, матрица 2 ОС).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs, slice 4)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_krawczyk_nstep_core                     : Ran 23 tests — OK (было 13)
test_solver_core_contracts                          : Ran 114 tests — OK
test_theorem_manifest / test_trusted_base          : зелёные в полном сьюте
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3210 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность сужения

Сужено: stepwise nesting `F^(k+1) ⊆ F^k` — было helper-only, стало
зарегистрированным ядром (`solver.core.krawczyk_iteration_nsteps.v1`,
theorem 85) с checker'ом в trusted base. Остаточный зазор назван явно:
`iteration_convergence_rate` в excluded нового ядра рядом с
`fixed_point_existence`.

НЕ сужено: `solver.theorem.krawczyk_uniqueness.v1` — enclosure якобиана и
fixed-point theorem остаются external; перепривязка — slice 6.
НЕ заявлены: fixed-point, скорость, enclosure, compiled conformance,
Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 85 / proof files 81
statement_sha256      : существующие без изменений
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 103 / 103 (было 102)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 5 принят. Следующий шаг — slice 6 (перепривязка Krawczyk-контракта
к n-step ядру, аналог slice 3). Level 4 не объявляется.
