# C4-strict slice 20 — narrow audit (cross-binade mixed-sign subtraction negative)

Дата: 2026-12-08.
Тип: двадцатый slice строгого пути C4 (cross-binade mixed-sign,
negative difference). Симметрия slice 19.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `92a4809` (C4-strict slice 19, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignSubtractionNegative.lean : new (мост slice 11 + ядро slice 10)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignSubtractionNegative
proofs/theorem_registry.json            : +1 теорема (126 → 127)
proofs/toolchain.json                   : +1 allowed claim (121 → 122)
proofs/theorem_manifest.json            : регенерация (127 теорем, 120 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_subtraction_negative_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (97 → 98)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE20_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE20_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15/16/19), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 1–19
не тронуты (включая отремонтированные в slice 19 кортежи 17/18).
KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignSubtractionNegative`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 127, proof files 120.
- Registry: 127 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 122 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (98) == workflow.
- Live checker'ов/claims: 145 / 145 (144 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignSubtractionNegative (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 188 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4162 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 19 тестов
(4142 → 4161 в ядре) плюс 1 документационный (итого 4162).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки (`left.sign = true` через negative shape,
  `right.sign = false` через positive shape, контейнеры — negative
  shape), бит-паттерны, декоды, точная отрицательная разность,
  `scaled_nonneg`/`scaled_le` для magnitude-суммы (рациональные
  `Fraction`-пересчёты), sign-flipped контейнеры, оба неравенства.
  Отрицательность структурна: `−(mL+mR) < 0` при любых валидных входах
  (magnitudes строго положительны) — отдельный positivity-гипотезы в
  Lean нет, её роль играет `scaled`-диапазон magnitude-суммы.
- Мост slice-19 подтверждён повторно: `exact henc.1/2` через proof
  irrelevance без `rw` по магнитудам; сборка с первой попытки.
- По ходу Python: первая версия путала порядок контейнеров (down хранил
  floor вместо ceil — поймано 6 падениями тестов:
  `down_value does not match the recomputed rational`); исправлено на
  именование по содержимому (down_mantissa = ceil — как в Lean-стейтменте,
  где down-контейнер есть `roundUp...`). После фикса — 19/19 OK.
- Тест `test_positive_container_sign_is_rejected` фиксирует границу
  явно: позитивные контейнеры не могут enclose отрицательную разность.
- GATE-3 strict остаётся `BLOCKER`: cross-binade mixed-sign mul/div,
  nonpositive суммы, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 127
proof files           : 120 (Binary64CrossBinadeMixedSignSubtractionNegative.lean)
toolchain claims      : 122 (121 + kernel.binary64_cross_binade_mixed_sign_subtraction_negative.v1)
live checkers/claims  : 145 / 145 (144 + 1)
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
