# WP-L4-1 slice 25 — narrow audit (fail-closed builder DAG evaluation)

Дата: 2026-12-01.
Тип: технический replay + измеренная демонстрация дефекта.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6). Первый шаг WP-L4-3.

## 1. Diff под аудитом

```text
intvalpy/kernel/expression_dag_certificates.py : _evaluate_dag — явный whitelist
                                                  binary/unary операций (fail-closed)
intvalpy/kernel/expression_form_certificates.py : _FORM_*_OPERATIONS + проверка
                                                  имён операций в _validate_dyadic_dag
test/test_expression_dag_whitelist_core.py  : new, 11 тестов
.github/workflows/proof.yml                   : +1 модуль (было 54, стало 55 — пересчитано по факту)
test/test_proof_ci_workflow_contract.py           : PROOF_MODULES +1
proofs/WP_L4_1_SLICE25_SPEC.md                    : spec (new)
```

НЕТ: Lean, registry (89), toolchain (84), manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 3/4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет.
- Одно отступление от инструкции "только edit-инструмент": правка
  `proof.yml` сделана через `python - <<EOF` из-за нестыковки пробелов в
  нечётком матчинге edit-инструмента (8 vs 12 пробелов). Изменение
  однострочное, проверено `grep` + контракт-тестом (точное равенство списков).
  Зафиксировано как исключение, не практика.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации (состав 89/107 не менялся).
- Контракт CI — точное равенство (55 модулей, один unittest-вызов, матрица 2 ОС, Windows deferred).

## 4. N4 — replay

```text
lake build IntvalpyKernel      : не требуется (Lean не менялся); manifest --check current
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
test_expression_dag_whitelist_core : Ran 11 tests — OK
test_proof_ci_workflow_contract    : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3382 tests — OK (skipped=4)
```

Дефект доказан измерением ДО правки: hand-crafted `binary/sin` с константой 2
возвращал `(1, 4)` вместо отказа; `unary/exp` возвращал `(-2, -1)` вместо отказа.
После правки оба — `ValueError`. Skip'ы: те же 4 Stage 5 native-attestation.

## 5. N5 — честность

Исправлен именно builder-путь; checker-путь (`_evaluate_rational_expression_dag`)
был fail-closed изначально — расхождение устранено, дублирования логики нет
(валидация на входе builder-вычисления, не второйchecker).
Whitelist дословно совпадает с сериализатором (`_SERIALIZABLE_*`), новых
ограничений не введено — легальные DAG вычисляются бит-в-бит как раньше
(покрыто тестом на все 5 бинарных + negation).
НЕ заявлены: machine-checked isotonicity theorem (нужна Lean-формализация —
за рамками narrow slice), linkage форм к theorem ID (slice 26+),
доказательство mean-value/Baumann (остаются external per spec+docstring),
Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
toolchain claims      : 84 (без изменений)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 107 / 107 (без изменений)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 25 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать пакетно при восстановлении. Дальше по WP-L4-3: isotonicity
per-instance checker и/или привязка форм к theorem ID. Level 4 не объявляется.
