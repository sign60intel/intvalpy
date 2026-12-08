# C4-strict slice 34 — narrow audit (same-binade reversed addition nonpositive)

Дата: 2026-12-08.
Тип: тридцать четвёртый slice строгого пути C4 (same-binade mixed add,
reversed orientation, nonpositive result). Зеркало slice 8.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `bca1502` (C4-strict slice 33, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64MixedSignAdditionReversedNonpositive.lean : new (структура slice 8 + ядро на переставленной паре; 3c3)
proofs/lakefile.toml                    : +root kernel.Binary64MixedSignAdditionReversedNonpositive
proofs/theorem_registry.json            : +1 теорема (140 → 141)
proofs/toolchain.json                   : +1 allowed claim (135 → 136)
proofs/theorem_manifest.json            : регенерация (141 теорема, 134 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_mixed_sign_addition_reversed_nonpositive_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (111 → 112)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE34_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE34_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–33 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока slice 8: идентификаторы
  переименованы, non-claims подменены побайтовой копией тела slice 33
  (проверено программно: byte-identical), логика отзеркалена
  (знаки/шейпы/разность `mR − mL`/контейнеры).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64MixedSignAdditionReversedNonpositive`,
  exit 0, 4610 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Ядро вызывается на переставленной паре `(rightPos, leftPos)`
  (в slice 8 — прямая): проверено чтением Lean-файла, порядок соответствует
  `mR − mL`.
- Тестовый модуль сгенерирован из теста slice 8 скриптом; остаток
  проверен grep'ом.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 141, proof files 134.
- Registry: 141 теорема, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 136 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (112) == workflow.
- Live checker'ов/claims: 159 / 159 (158 + 1).
- `conclusion`-токен
  `exact_reversed_mixed_sign_nonpositive_sum_enclosed_by_binary64_floor_ceil`
  уникален (проверено: дублей среди 110+ нет).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64MixedSignAdditionReversedNonpositive (локально) : exit 0 (4610 jobs)
focused unittest (5 модулей)    : Ran 203 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4455 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + container-sign) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `E = F + k`, знаки, `left.mantissa ≤ right.mantissa`,
  shifted-диапазон `(mR−mL)·2^k`, бит-паттерны, декоды, точная
  неположительная сумма (`mL + −mR = −(mR − mL)`), negative контейнеры,
  оба неравенства.
- Неположительность НЕ структурна: зависит от `mL ≤ mR` (как в slice 8);
  positive-кейс явно исключён и покрыт тестом.
- Отличие от slice 8 — знаки/шейпы и порядок пары ядра; сборка с первой
  попытки.
- Ловушка дефолта `sign=True` в мутациях учтена заранее (урок slice 33):
  `right_bits` без явного знака — валидный бит; в скрипте генерации сразу
  поставлен `sign=False`. Положительный container-sign тест добавлен по
  образцу slice 33 (базовый scaled = 0 → мантисса 0, изолирован знак).
- GATE-3 strict остаётся `BLOCKER`: negative differences позитивов,
  cross-binade neg/neg, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 141
proof files           : 134 (Binary64MixedSignAdditionReversedNonpositive.lean)
toolchain claims      : 136 (135 + kernel.binary64_mixed_sign_addition_reversed_nonpositive.v1)
live checkers/claims  : 159 / 159 (158 + 1)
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
