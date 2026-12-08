# C4-strict slice 33 — narrow audit (same-binade reversed addition positive)

Дата: 2026-12-08.
Тип: тридцать третий slice строгого пути C4 (same-binade mixed add,
reversed orientation, positive). Зеркало slice 7.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `078c7d1` (C4-strict slice 32, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64MixedSignAdditionReversedPositive.lean : new (структура slice 7 + ядро на прямой паре; 3c3)
proofs/lakefile.toml                    : +root kernel.Binary64MixedSignAdditionReversedPositive
proofs/theorem_registry.json            : +1 теорема (139 → 140)
proofs/toolchain.json                   : +1 allowed claim (134 → 135)
proofs/theorem_manifest.json            : регенерация (140 теорем, 133 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_mixed_sign_addition_reversed_positive_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (110 → 111)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE33_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE33_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор), изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–32 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64MixedSignAdditionReversedPositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Ядро вызывается на прямой паре `(leftPos, rightPos)` (в slice 7 —
  переставленная): проверено чтением Lean-файла, порядок соответствует
  `mL − mR`.
- Тестовый модуль сгенерирован из теста slice 7 скриптом; остаток
  проверен grep'ом.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 140, proof files 133.
- Registry: 140 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 135 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (111) == workflow.
- Live checker'ов/claims: 158 / 158 (157 + 1).
- `conclusion`-токен
  `exact_reversed_mixed_sign_sum_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64MixedSignAdditionReversedPositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 202 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4434 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + container-sign) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `E = F + k`, знаки, `right.mantissa < left.mantissa`,
  shifted-диапазон `(mL−mR)·2^k`, бит-паттерны, декоды, точная
  положительная сумма (`mL + −mR = mL − mR`), positive контейнеры,
  оба неравенства.
- Положительность НЕ структурна: зависит от `mL > mR` (как в slice 7);
  nonpositive/equal-кейсы явно исключены и покрыты тестами.
- Отличие от slice 7 — знаки/леммы и порядок пары ядра; сборка с первой
  попытки.
- По ходу генерации теста: мутация `right_bits` без явного знака —
  дефолт `sign=True`, т.е. валидный бит (поймано 1 падением);
  исправлено на `sign=False`. После фикса — 20/20.
- GATE-3 strict остаётся `BLOCKER`: reversed addition nonpositive,
  negative differences позитивов, cross-binade neg/neg, automatic
  policy F, связь с реальным `double`, IEEE/fenv/compiled открыты
  (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 140
proof files           : 133 (Binary64MixedSignAdditionReversedPositive.lean)
toolchain claims      : 135 (134 + kernel.binary64_mixed_sign_addition_reversed_positive.v1)
live checkers/claims  : 158 / 158 (157 + 1)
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
