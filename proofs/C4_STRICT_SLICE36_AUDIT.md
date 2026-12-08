# C4-strict slice 36 — narrow audit (cross-binade neg/neg addition)

Дата: 2026-12-08.
Тип: тридцать шестой slice строгого пути C4 (cross-binade negative
addition, оба negative). Первый slice neg/neg подсемейства.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `8796427` (C4-strict slice 35, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeNegativeAddition.lean : new (структура slice 10 + negative контейнеры; rounding-ядро)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeNegativeAddition
proofs/theorem_registry.json            : +1 теорема (142 → 143)
proofs/toolchain.json                   : +1 allowed claim (137 → 138)
proofs/theorem_manifest.json            : регенерация (143 теоремы, 136 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_negative_addition_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (113 → 114)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE36_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE36_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–35 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока slice 10: идентификаторы
  переименованы, non-claims подменены побайтовой копией тела slice 33
  (проверено программно: byte-identical), логика отзеркалена
  (negative шейпы, signed суммы, магнитудная scaled, negative контейнеры).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeNegativeAddition`,
  exit 0, 4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Ядро применяется напрямую к сумме магнитуд (как в slice 10, пара не
  переставляется — магнитуды симметричны): проверено чтением Lean-файла.
- Тестовый модуль сгенерирован из теста slice 10 скриптом; остаток
  проверен grep'ом.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 143, proof files 136.
- Registry: 143 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 138 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (114) == workflow.
- Live checker'ов/claims: 161 / 161 (160 + 1).
- `conclusion`-токен
  `exact_cross_binade_negative_sum_enclosed_by_binary64_negative_floor_ceil`
  уникален (проверено grep'ом: ровно 1 вхождение).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeNegativeAddition (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 204 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4497 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов (18 зеркальных + container-sign) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`true`), бит-паттерны, декоды, точная
  отрицательная сумма (`−mL + −mR = −(mL + mR)`), scaled-диапазон суммы
  магнитуд, negative контейнеры, оба неравенства.
- Входные экспоненты несут только normal-ограничения (как в slice 10);
  вся сила — в checked scaled-диапазоне.
- Отличие от slice 10 — знаки/шейпы и sign-flip контейнеров; сборка с
  первой попытки.
- По ходу генерации Python: в facts() пропущены присваивания sign-фактов
  (в шаблоне slice 10 их не было — поймано NameError до тестов), в
  checker'е остался positive шейп-цикл (поймано 4 падениями); оба
  исправлены до коммита. После фиксов — 19/19.
- GATE-3 strict остаётся `BLOCKER`: cross-binade neg/neg subtraction и
  другие ориентации, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 143
proof files           : 136 (Binary64CrossBinadeNegativeAddition.lean)
toolchain claims      : 138 (137 + kernel.binary64_cross_binade_negative_addition.v1)
live checkers/claims  : 161 / 161 (160 + 1)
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
