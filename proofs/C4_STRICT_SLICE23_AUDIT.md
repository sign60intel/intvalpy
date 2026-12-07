# C4-strict slice 23 — narrow audit (reversed mixed-sign multiplication negative)

Дата: 2026-12-08.
Тип: двадцать третий slice строгого пути C4 (reversed orientation,
negative product). Зеркало slice 21.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `0c3858c` (C4-strict slice 22, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignMultiplicationReversedNegative.lean : new (мост slice 21, леммы переставлены; ядро slice 13)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignMultiplicationReversedNegative
proofs/theorem_registry.json            : +1 теорема (129 → 130)
proofs/toolchain.json                   : +1 allowed claim (124 → 125)
proofs/theorem_manifest.json            : регенерация (130 теорем, 123 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_multiplication_reversed_negative_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (100 → 101)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE23_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE23_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15/16/19/20/21/22), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 1–22
не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignMultiplicationReversedNegative`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 21 скриптом с assert'ом
  уникальности каждой подстановки (знаки, мутации, non-integer кейс);
  остаток проверен grep'ом (`product` без `quotient`-контекста — 0).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 130, proof files 123.
- Registry: 130 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 125 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (101) == workflow.
- Live checker'ов/claims: 148 / 148 (147 + 1).
- Новое: знаковые факты `left_sign_positive` / `right_sign_negative`
  (первый контракт с такой ориентацией); `conclusion`-токен
  `exact_cross_binade_reversed_mixed_sign_product_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignMultiplicationReversedNegative (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 191 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4222 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки (`left.sign = false` через positive shape,
  `right.sign = true` через negative shape, контейнеры — negative
  shape), бит-паттерны, декоды, точное отрицательное произведение,
  `scaled_nonneg`/`scaled_le` для magnitude-произведения (рациональные
  `Fraction`-пересчёты), sign-flipped контейнеры, оба неравенства.
- Отрицательность структурна: `−(mL*mR) < 0` при любых валидных входах.
- Отличие от slice 21 — ровно две леммы + `ring`-финал; мост
  подтверждён в пятый раз; сборка с первой попытки.
- Тесты 19/19 с первого запуска, без no-op подмен.
- GATE-3 strict остаётся `BLOCKER`: reversed division/subtraction/
  addition, nonpositive суммы, automatic policy F, связь с реальным
  `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 130
proof files           : 123 (Binary64CrossBinadeMixedSignMultiplicationReversedNegative.lean)
toolchain claims      : 125 (124 + kernel.binary64_cross_binade_mixed_sign_multiplication_reversed_negative.v1)
live checkers/claims  : 148 / 148 (147 + 1)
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
