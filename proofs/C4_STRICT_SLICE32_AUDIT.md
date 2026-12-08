# C4-strict slice 32 — narrow audit (same-binade reversed mixed division negative)

Дата: 2026-12-08.
Тип: тридцать второй slice строгого пути C4 (same-binade mixed div,
reversed orientation). Зеркало slice 31. Завершает same-binade mixed
div и всё семейство same-binade mixed mul/div.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `880efe6` (C4-strict slice 31, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64MixedSignDivisionReversedNegative.lean : new (структура slice 31, леммы переставлены; ядро 3c4)
proofs/lakefile.toml                    : +root kernel.Binary64MixedSignDivisionReversedNegative
proofs/theorem_registry.json            : +1 теорема (138 → 139)
proofs/toolchain.json                   : +1 allowed claim (133 → 134)
proofs/theorem_manifest.json            : регенерация (139 теорем, 132 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry + mantissa-guard
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_mixed_sign_division_reversed_negative_core.py : new (21 тест)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (109 → 110)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE32_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE32_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор), изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–31 не тронуты. KernelMathlib НЕ тронут. Дефы Lean названы
`mixedDivRev*` — коллизий со slice 31 (`mixedDiv*`) нет.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64MixedSignDivisionReversedNegative`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 31 скриптом с зеркальными
  знаками; остаток проверен grep'ом (старые имена/знаки — 0).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 139, proof files 132.
- Registry: 139 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 134 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (110) == workflow.
- Live checker'ов/claims: 157 / 157 (156 + 1).
- `conclusion`-токен
  `exact_mixed_sign_reversed_negative_quotient_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64MixedSignDivisionReversedNegative (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 202 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4413 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
21 тест плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `F + k = 1023`, знаки, бит-паттерны, декоды, точное отрицательное
  частное (`mL / −mR = −(mL/mR)`), shifted-quotient диапазон,
  sign-flipped контейнеры, оба неравенства.
- Делитель ненулевой структурно; mantissa-guard сохранён.
- Тесты 21/21 с первого запуска (генерация прошла чисто).
- GATE-3 strict остаётся `BLOCKER`: same-binade reversed addition,
  negative differences позитивов, cross-binade neg/neg, automatic
  policy F, связь с реальным `double`, IEEE/fenv/compiled открыты
  (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 139
proof files           : 132 (Binary64MixedSignDivisionReversedNegative.lean)
toolchain claims      : 134 (133 + kernel.binary64_mixed_sign_division_reversed_negative.v1)
live checkers/claims  : 157 / 157 (156 + 1)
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
