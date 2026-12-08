# C4-strict slice 25 — narrow audit (reversed mixed-sign subtraction positive)

Дата: 2026-12-08.
Тип: двадцать пятый slice строгого пути C4 (reversed orientation,
positive difference). Зеркало slice 19.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `b443ab2` (C4-strict slice 24, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignSubtractionReversedPositive.lean : new (мост slice 19, леммы переставлены; ядро slice 10)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignSubtractionReversedPositive
proofs/theorem_registry.json            : +1 теорема (131 → 132)
proofs/toolchain.json                   : +1 allowed claim (126 → 127)
proofs/theorem_manifest.json            : регенерация (132 теоремы, 125 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_subtraction_reversed_positive_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (102 → 103)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE25_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE25_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15/16/19–24), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 1–24
не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignSubtractionReversedPositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 19 скриптом с assert'ом
  уникальности каждой подстановки; остаток проверен grep'ом
  (`addition_positive` / старые знаковые факты / `'sum'` — 0).
  Шейпы проверяют знак строго (`sign is False/True`), дыр для
  контейнеров нет — `test_negative_container_sign_is_rejected`
  фиксирует границу явно.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 132, proof files 125.
- Registry: 132 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 127 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (103) == workflow.
- Live checker'ов/claims: 150 / 150 (149 + 1).
- `conclusion`-токен
  `exact_cross_binade_reversed_mixed_sign_difference_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignSubtractionReversedPositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 193 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4262 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов (nonpositive-тест slice 19 удалён, добавлен container-sign
тест) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки (`left.sign = false` через positive shape,
  `right.sign = true` через negative shape, контейнеры — positive
  shape), бит-паттерны, декоды, точная положительная разность,
  `scaled_nonneg`/`scaled_le` для суммы магнитуд (рациональные
  `Fraction`-пересчёты), оба неравенства.
- Положительность структурна: `mL + mR > 0` при любых валидных входах;
  nonpositive-кейса у этой ориентации нет (в отличие от slice 19).
- Отличие от slice 19 — ровно знаки/леммы + `sub_neg_eq_add`-финал
  (как в slice 9); сборка с первой попытки.
- Тесты 19/19 с первого запуска; подмены `Fraction(1, 2)` genuine
  (истинная разность `3·2^-503`).
- GATE-3 strict остаётся `BLOCKER`: reversed addition, nonpositive
  суммы/разности, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 132
proof files           : 125 (Binary64CrossBinadeMixedSignSubtractionReversedPositive.lean)
toolchain claims      : 127 (126 + kernel.binary64_cross_binade_mixed_sign_subtraction_reversed_positive.v1)
live checkers/claims  : 150 / 150 (149 + 1)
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
