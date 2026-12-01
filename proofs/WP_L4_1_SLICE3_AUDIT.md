# WP-L4-1 slice 3 — narrow audit (theorem-contract k-step linkage)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), адаптирована к Level 4 slice.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py            : _exact_collatz_triple (new, shared);
                                              check_preconditioning_proof — тот же
                                              exact-блок через хелпер, сообщения и
                                              порядок проверок сохранены;
                                              spec PRECONDITIONING_THEOREM_CLAIM
                                              checked_facts 3 → 4;
                                              _verify_preconditioning_kstep_linkage
                                              (new) + вызов только для этого claim
intvalpy/kernel/solver_theorem_certificates.py : internal builder extra_inputs;
                                              wrapper — claim-check, canonical
                                              linkage (x=v, k=1), валидация шагов
test/test_solver_theorem_contracts.py         : +1 факт в существующий тест;
                                              +6 linkage-тестов
doc/src/proof_specs.rst                      : перегенерация (новый факт)
proofs/WP_L4_1_SLICE3_SPEC.md                : spec (new)
```

НЕТ: Lean, registry (84), manifest, toolchain, status/stage, freeze-tag,
fingerprint, `library_sha256`, новые claim ID, `verified`, Windows, Level 4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации manifest (состав не менялся).
- Generic checker для остальных 7 контрактов не тронут (ветка только
  `PRECONDITIONING_THEOREM_CLAIM` после base-верификации).
- Рефакторинг `check_preconditioning_proof`: exact-блок перенесён в хелпер
  дословно; порядок сообщений сохранён (bound → rationality → cert-match
  с компенсацией в None-ветке). Поведение подтверждено: 114 core-тестов,
  все preconditioning-тесты, полный сьют — зелёные без изменения ожиданий.
- Старые сертификаты без linkage-входов новый checker отвергает
  (declared/flag mismatch) — корректная эволюция спеки через хеш входов;
  все живые вызовы идут через обновлённый builder.

## 4. N4 — replay

```text
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_theorem_contracts                      : Ran 27 tests — OK (было 21)
test_solver_preconditioning_iterate_core            : Ran 25 tests — OK
test_solver_core_contracts                          : Ran 114 tests — OK
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3187 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность перепривязки

Что связано: каждый контракт preconditioning теперь несёт проверенный k-step
instance (канонический x=v, k=1 по умолчанию; произвольные x, k — явно),
выведенный из его же base exact данных через общий `_exact_collatz_triple`
и `collatz_kstep_contraction_bound`. Канонический instance тривиален по
содержанию (x=v ⇒ та же Collatz-неравенство), но реален по механизму
(exact rebuild условия → k-step цикл → проверка границы).

Что НЕ связано/заявлено: `external_hypotheses` контракта — те же 2;
спектральный вывод (`positive_vector_bound_implies_condition_7_38`,
`condition_7_38_implies_preconditioner_applicability`) остаётся external;
`ρ(C) ≤ r`, применимость сверх §7.5, preservation, compiled conformance,
Windows, Level 4 — не заявлены. Excluded контракта без изменений.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 84 / proof files 81
toolchain claims      : 79 (без изменений в slice 3)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 102 / 102 (без изменений в slice 3)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 3 принят: перепривязка работает, рефакторинг поведения не меняет,
6 linkage-тестов зелёные. Breakdown остаточного зазора:
(a) k-шаг — machine-checked и проверяется в контракте;
(b) k-шаг ⇒ спектральная граница — external (Gelfand/Collatz–Wielandt).
Следующий шаг — slice 4 (Krawczyk) либо глубокие linkage-instance из
solver-трасс, по отдельному решению. Level 4 не объявляется.
