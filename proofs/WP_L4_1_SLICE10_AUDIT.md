# WP-L4-1 slice 10 — narrow audit (registration of the batch core)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 2/5/7 для Oettli-batch.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py  : OETTLI_BATCH_CORE_CLAIM, spec, spec_facts,
                                      checker check_oettli_batch_core_proof,
                                      входы в solver_core_contract_facts,
                                      _TRUSTED_BASE_CHECKERS,
                                      SOLVER_CONTRACT_CORE_CLAIMS, экспорты
intvalpy/kernel/__init__.py        : 3 экспорта
proofs/toolchain.json              : allowed_bound_claims 81 → 82
proofs/theorem_registry.json       : +1 theorem (87)
proofs/theorem_manifest.json       : перегенерация (только новая запись)
doc/src/proof_specs.rst            : перегенерация (новый раздел ядра)
test/test_theorem_manifest.py      : EXPECTED_CLAIMS +1, stage_six +1
test/test_solver_core_contracts.py : перечисления +1 claim/spec/checker
test/test_trusted_base.py          : ожидаемый набор +1
test/test_solver_oettli_batch_core.py : +10 checker-тестов (стало 25)
proofs/WP_L4_1_SLICE10_SPEC.md     : spec (new)
```

Lean-код НЕ менялся (лемма из slice 9, аксиомы — стандартные три, проверено
`lake env lean #print axioms`). НЕТ: `verified`, status/stage, freeze-tag,
fingerprint, non-claims, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.
- По пути: однострочник со swapped `json.dump` args затёр реестр (пустой файл);
  восстановлен из git (`86 записей`), запись добавлена корректно — diff реестра
  ровно +21 строка, manifest/registry/docs согласованы, `--check` зелёный.
  Инцидент разобран, не скрыт.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current; `bound_claim` в `allowed_bound_claims`,
  `external_hypotheses == []`, `proof_file` отслеживается, `proof_sha256`
  совпадает.
- `test_bound_claims_are_registered_in_python_trusted_base`: новый claim —
  105-й checker. Остальные наборы обновлены только перечислениями.
- Контракт CI: без изменений (49 модулей, матрица 2 ОС).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs, slice 9)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_oettli_batch_core                       : Ran 25 tests — OK (было 15)
test_solver_core_contracts                          : Ran 114 tests — OK
test_theorem_manifest / test_trusted_base          : зелёные в полном сьюте
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3266 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность сужения

Сужено: batch-необходимость — была helper-only, стала зарегистрированным
ядром (`solver.core.oettli_united_residual_batch.v1`, theorem 87) с checker'ом
в trusted base. Остаточный зазор назван явно: `candidate_enumeration_completeness`
в excluded нового ядра — список ничего не говорит о точках вне его.

НЕ сужено: `solver.theorem.oettli_membership.v1` — Oettli-характеризация и
сериализация системы остаются external; перепривязка — slice 11.
НЕ заявлены: достаточность, построение возмущения, полнота перечисления,
LP-верификация, допуски, preservation, conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 87 / proof files 81
statement_sha256      : существующие без изменений
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 105 / 105 (было 104)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 10 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Следующий шаг — slice 11 (перепривязка
Oettli-контракта к batch-ядру). Level 4 не объявляется.
