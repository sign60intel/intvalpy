# C4-strict slice 24 — narrow audit (reversed mixed-sign division negative)

Дата: 2026-12-08.
Тип: двадцать четвёртый slice строгого пути C4 (reversed orientation,
negative quotient). Зеркало slice 22. Завершает reversed mul/div
(slices 23–24) и всё mixed-sign mul/div-покрытие обеих ориентаций.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `e141018` (C4-strict slice 23, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignDivisionReversedNegative.lean : new (мост slice 22, леммы переставлены; ядро slice 14)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignDivisionReversedNegative
proofs/theorem_registry.json            : +1 теорема (130 → 131)
proofs/toolchain.json                   : +1 allowed claim (125 → 126)
proofs/theorem_manifest.json            : регенерация (131 теорема, 124 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_division_reversed_negative_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (101 → 102)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE24_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE24_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15/16/19–23), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 1–23
не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignDivisionReversedNegative`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 22 скриптом с assert'ом
  уникальности каждой подстановки; остаток проверен grep'ом
  (`division_negative` без `reversed` — 0).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 131, proof files 124.
- Registry: 131 теорема, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 126 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (102) == workflow.
- Live checker'ов/claims: 149 / 149 (148 + 1).
- `conclusion`-токен
  `exact_cross_binade_reversed_mixed_sign_quotient_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignDivisionReversedNegative (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 192 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4242 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки (`left.sign = false` через positive shape,
  `right.sign = true` через negative shape, контейнеры — negative
  shape), бит-паттерны, декоды, точное отрицательное частное,
  `scaled_nonneg`/`scaled_le` для magnitude-частного (рациональные
  `Fraction`-пересчёты), sign-flipped контейнеры, оба неравенства.
- Делитель ненулевой структурно: правая магнитуда — positive normal
  decode (`> 0` всегда).
- Отрицательность структурна: `−(mL/mR) < 0` при любых валидных входах.
- Отличие от slice 22 — ровно две леммы + `ring`-финал; мост
  подтверждён в шестой раз; сборка с первой попытки.
- Тесты 19/19 с первого запуска: подмены сразу `-1/3` (урок slice 22
  учтён на этапе генерации — базовый кейс даёт частное `-1/2`).
- GATE-3 strict остаётся `BLOCKER`: reversed addition/subtraction,
  nonpositive суммы, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 131
proof files           : 124 (Binary64CrossBinadeMixedSignDivisionReversedNegative.lean)
toolchain claims      : 126 (125 + kernel.binary64_cross_binade_mixed_sign_division_reversed_negative.v1)
live checkers/claims  : 149 / 149 (148 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
GATE-3 strict         : BLOCKER (без изменений)
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС. Level 3/4 не объявляется.
