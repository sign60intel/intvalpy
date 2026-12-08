# C4-strict slice 35 — narrow audit (same-binade positive subtraction, negative result)

Дата: 2026-12-08.
Тип: тридцать пятый slice строгого пути C4 (same-binade positive subtraction,
negative result). Зеркало negative-normal subtraction (slice 2) через ядро 3c3.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `3013452` (C4-strict slice 34, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64PositiveNormalSubtractionNegative.lean : new (структура slice 8/34 + ядро 3c3 на переставленной паре)
proofs/lakefile.toml                    : +root kernel.Binary64PositiveNormalSubtractionNegative
proofs/theorem_registry.json            : +1 теорема (141 → 142)
proofs/toolchain.json                   : +1 allowed claim (136 → 137)
proofs/theorem_manifest.json            : регенерация (142 теоремы, 135 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_positive_normal_subtraction_negative_core.py : new (21 тест)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (112 → 113)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE35_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE35_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–34 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока slice 2: идентификаторы
  переименованы, non-claims подменены побайтовой копией тела slice 33
  (проверено программно: byte-identical), логика отзеркалена
  (positive шейпы операндов, разность `mR − mL`, negative контейнеры).
- Одно двойное применение в `__all__` (скрипт + ручная правка одного
  фрагмента) поймано подсчётом вхождений и устранено до коммита; счётчики
  проверены: claim ×4 / checker ×3 — ровно по схеме.
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64PositiveNormalSubtractionNegative`,
  exit 0, 4610 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Ядро вызывается на переставленной паре `(rightPos, leftPos)`
  (в slice 2 операнды уже negative, пара прямая): проверено чтением
  Lean-файла, порядок соответствует `mR − mL`; цель — разность декодов.
- Тестовый модуль сгенерирован из теста slice 2 скриптом; остаток
  проверен grep'ом.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 142, proof files 135.
- Registry: 142 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 137 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (113) == workflow.
- Live checker'ов/claims: 160 / 160 (159 + 1).
- `conclusion`-токен
  `exact_positive_normal_negative_difference_enclosed_by_binary64_negative_floor_ceil`
  уникален (проверено grep'ом: ровно 1 вхождение).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64PositiveNormalSubtractionNegative (локально) : exit 0 (4610 jobs)
focused unittest (5 модулей)    : Ran 205 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4477 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
21 тест (19 зеркальных + equal-mantissas + container-sign) плюс 1
документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `E = F + k`, знаки (`false`/`false`), `left.mantissa ≤ right.mantissa`,
  shifted-диапазон `(mR−mL)·2^k`, бит-паттерны, декоды, точная
  неположительная разность (`mL − mR = −(mR − mL)`), negative контейнеры,
  оба неравенства.
- Неположительность НЕ структурна: зависит от `mL ≤ mR` (как в slice
  8/34); positive-кейс (ядро 3c3) и ноль (slice 6) явно исключены и покрыты
  тестами.
- Отличие от slice 2 — знаки операндов и мост через ядро 3c3 на
  переставленной паре; сборка с первой попытки.
- По ходу генерации теста: в новом container-тесте мутация `sign=True`
  при новом дефолте `sign=False` оказалась валидным битом (поймано 1
  падением); исправлено на дефолтный `sign=False`. После фикса — 21/21.
- GATE-3 strict остаётся `BLOCKER`: cross-binade neg/neg, automatic
  policy F, связь с реальным `double`, IEEE/fenv/compiled открыты
  (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 142
proof files           : 135 (Binary64PositiveNormalSubtractionNegative.lean)
toolchain claims      : 137 (136 + kernel.binary64_positive_normal_subtraction_negative.v1)
live checkers/claims  : 160 / 160 (159 + 1)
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
