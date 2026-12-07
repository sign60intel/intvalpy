# C4-strict slice 21 — narrow audit (cross-binade mixed-sign multiplication negative)

Дата: 2026-12-08.
Тип: двадцать первый slice строгого пути C4 (cross-binade mixed-sign,
negative product). Симметрия slice 20.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `1848d22` (C4-strict slice 20, LEAN_VERDICT_GREEN на 3 ОС после
двух инфра-перезапусков macOS-джобы по runner-capacity).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignMultiplicationNegative.lean : new (мост slice 20 + ядро slice 13)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignMultiplicationNegative
proofs/theorem_registry.json            : +1 теорема (127 → 128)
proofs/toolchain.json                   : +1 allowed claim (122 → 123)
proofs/theorem_manifest.json            : регенерация (128 теорем, 121 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_multiplication_negative_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (98 → 99)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE21_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE21_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15/16/19/20), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 1–20
не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignMultiplicationNegative`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 128, proof files 121.
- Registry: 128 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 123 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (99) == workflow.
- Live checker'ов/claims: 146 / 146 (145 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignMultiplicationNegative (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 189 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4182 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов плюс 1 документационный.

## 5. N6 — честность (N5 — см. SPEC §3)

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки (`left.sign = true` через negative shape,
  `right.sign = false` через positive shape, контейнеры — negative
  shape), бит-паттерны, декоды, точное отрицательное произведение,
  `scaled_nonneg`/`scaled_le` для magnitude-произведения (рациональные
  `Fraction`-пересчёты), sign-flipped контейнеры, оба неравенства.
- Отрицательность структурна: `−(mL*mR) < 0` при любых валидных входах
  (magnitudes строго положительны) — отдельной positivity-гипотезы в
  Lean нет, её роль играет `scaled`-диапазон magnitude-произведения.
- Мост slice-19/20 подтверждён в третий раз: `exact henc` через proof
  irrelevance без `rw` по магнитудам; сборка с первой попытки.
- Тесты 19/19 с первого запуска (порядок контейнеров сразу верный —
  урок slice 20 учтён: `down_mantissa = ceil`, как в Lean-стейтменте).
- `test_positive_container_sign_is_rejected` фиксирует границу
  явно: позитивные контейнеры не могут enclose отрицательное произведение.
- GATE-3 strict остаётся `BLOCKER`: cross-binade mixed-sign division,
  обратная ориентация произведения, automatic policy F, связь с реальным
  `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 128
proof files           : 121 (Binary64CrossBinadeMixedSignMultiplicationNegative.lean)
toolchain claims      : 123 (122 + kernel.binary64_cross_binade_mixed_sign_multiplication_negative.v1)
live checkers/claims  : 146 / 146 (145 + 1)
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
