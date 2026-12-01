# WP-L4-1 slice 23 — narrow audit (live instantiation proof, embedding ch.1)

Дата: 2026-12-01.
Тип: технический replay + живое инстанцирование всех 8 семейств.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6). WP-L4-2: встраивание, часть 1.

## 1. Diff под аудитом

```text
test/test_theorem_contract_instantiation.py : new (9 тестов, 54-й модуль proof suite)
test/test_proof_ci_workflow_contract.py      : PROOF_MODULES +1 (53 → 54)
.github/workflows/proof.yml                  : +1 модуль (53 → 54)
doc/src/general.rst                           : +1 абзац (единая точка входа + пример,
                                               проверен исполнением)
proofs/WP_L4_1_SLICE23_SPEC.md                : spec (new)
```

НЕТ: production-кода, Lean, registry (89), toolchain (84), manifest,
status/stage, freeze-tag, fingerprint, `library_sha256`, новых claim ID,
`verified`, Windows, Level 3/4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет (slice 22 уже смержен).
- Пример из general.rst проверен реальным выполнением
  (`('solver.theorem.preconditioning_section_7_5.v1', True)`); general.rst
  не гоняется как doctest (существующая практика), но пример — правдивый.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current; состав 89/107 не менялся.
- Контракт CI — точное равенство (54 модуля, один unittest-вызов, матрица
  2 ОС, Windows deferred).

## 4. N4 — replay

```text
test_theorem_contract_instantiation  : Ran 9 tests — OK
  (все 8 семейств живьём → theorem_contract_for → check valid+holds;
  + rejection чужого объекта)
test_proof_ci_workflow_contract      : Ran 16 tests — OK
test_end_to_end_proof_pipeline       : зелёный в полном сьюте
manage_theorem_manifest --check      : current (exit 0)
generate_proof_specs --check         : current (exit 0)
полный unittest (installed wheel, чистый cwd) : Ran 3369 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность встраивания

Встраивание = доказанное единообразие, а не смена сигнатур: каждый живой путь
инстанцирует свой контракт через одну точку входа, entry point только
маршрутизирует (выбор по claim из проверенного маппинга), проверяет только
checker. Опциональные флаги в solver'ах и новые поля в result'ах
сознательно НЕ введены: они меняют вызывающий код ради того, что уже
достижимо без него (записано как решение; пересмотр — отдельным слайсом
при реальной потребности, а не заранее).

НЕ заявлены: новые живые пути, Level 3/4 статусы, Windows, verified,
conformance, расширения claims/non-claims.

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

Slice 23 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать пакетно при восстановлении. WP-L4-2 ядро закрыто: hardening (19),
инвентарь + tripwire (20), диспетчер (21), единая точка + живое доказательство
для всех 8 семейств (22–23). Дальше: WP-L4-3/4 либо Level 4 планирование.
Level 4 не объявляется.
