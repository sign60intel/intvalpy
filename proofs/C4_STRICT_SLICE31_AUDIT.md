# C4-strict slice 31 — narrow audit (same-binade mixed-sign division negative)

Дата: 2026-12-08.
Тип: тридцать первый slice строгого пути C4 (same-binade mixed div,
left-negative). Открывает same-binade mixed division.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `bf93d93` (C4-strict slice 30, LEAN_VERDICT_GREEN на 3 ОС после
одного инфра-рерана Tests).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64MixedSignDivisionNegative.lean : new (структура slice 5 + sign flip; ядро 3c4)
proofs/lakefile.toml                    : +root kernel.Binary64MixedSignDivisionNegative
proofs/theorem_registry.json            : +1 теорема (137 → 138; порядок прибран 29/30/31)
proofs/toolchain.json                   : +1 allowed claim (132 → 133)
proofs/theorem_manifest.json            : регенерация (138 теорем, 131 файл)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry + mantissa-guard
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_mixed_sign_division_negative_core.py : new (21 тест)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (108 → 109)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE31_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE31_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор), изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–30 не тронуты (slice 5 НЕ задет — дубли нет). KernelMathlib
НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64MixedSignDivisionNegative`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Дефы Lean названы `mixedDiv*` — коллизий со slice 5 (`negDiv*`) нет.
- Тестовый модуль сгенерирован из теста slice 5 скриптом; остаток
  проверен grep'ом.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 138, proof files 131.
- Registry: 138 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 133 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (109) == workflow.
- Live checker'ов/claims: 156 / 156 (155 + 1).
- Spec: 24 checked facts (23 как slice 5 + `quotient_negative_holds`).
- `conclusion`-токен
  `exact_mixed_sign_negative_quotient_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64MixedSignDivisionNegative (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 201 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4391 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
21 тест плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `F + k = 1023`, знаки (negative/positive шейпы, контейнеры —
  negative shape), бит-паттерны, декоды, точное отрицательное частное
  (`(-mL)/mR = −(mL/mR)`), shifted-quotient диапазон
  (`2^52 ≤ 2^(52+k)·(2^52+mL)/(2^52+mR) ≤ 2^53 − 1`, рациональный
  пересчёт — знаменатель ненулевой: `mR ≥ 0` → `2^52+mR ≥ 2^52`),
  sign-flipped контейнеры, оба неравенства.
- Делитель ненулевой структурно (правая магнитуда — positive normal
  decode); mantissa-guard slice 5 сохранён в facts (защита от crash
  на внедиапазонных мантиссах).
- Scaled-математика сверена с Lean: `scaledMantissa F (mL/mR)` =
  shifted − 2^52 через `division_scaled_mantissa`-леммы ядра 3c4 (по
  образцу slice 5); `scaled_matches_shifted_quotient` — строгое равенство.
- Запрошенный «same-binade neg div» — это существующий slice 5
  (проверено чтением Lean-файла целиком); slice 31 — следующая открытая
  клетка (mixed-sign), дубли нет. Перенаправление зафиксировано в
  SPEC §1.
- По ходу генерации теста: inexact-тест требовал `down < up`, но
  order-swapped контейнеры дают down=ceil=3 > floor=2=up — поймано
  1 падением; исправлено на `assertGreater` с комментарием.
  После фикса — 21/21.
- GATE-3 strict остаётся `BLOCKER`: reversed mixed division,
  same-binade reversed addition, negative differences позитивов,
  cross-binade neg/neg, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 138
proof files           : 131 (Binary64MixedSignDivisionNegative.lean)
toolchain claims      : 133 (132 + kernel.binary64_mixed_sign_division_negative.v1)
live checkers/claims  : 156 / 156 (155 + 1)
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
