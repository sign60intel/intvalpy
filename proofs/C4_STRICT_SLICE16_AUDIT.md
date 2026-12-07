# C4-strict slice 16 — narrow audit (automatic binade selection, subtraction)

Дата: 2026-12-08.
Тип: шестнадцатый slice строгого пути C4 (automatic binade selection,
positive-difference subtraction).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `de88faa` (C3-strict slice 13, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeSelectionSubtraction.lean : new (трансформация slice 15)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeSelectionSubtraction
proofs/theorem_registry.json            : +1 теорема (122 → 123)
proofs/toolchain.json                   : +1 allowed claim (117 → 118)
proofs/theorem_manifest.json            : регенерация (123 теоремы, 116 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_selection_subtraction_core.py : new (18 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (93 → 94)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE16_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE16_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 3c1–3c4/3d/3e и 1–15 не тронуты. KernelMathlib НЕ тронут.

Non-claims slice 16 (39 токенов) = побайтово те же что slice 15;
`automatic_binade_selection` остаётся снятым как покрытый enclosure,
`cross_binade_renormalization` остаётся снятым. Порядок = spec,
проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64AutomaticBinadeSelectionSubtraction`,
  exit 0, 4605 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 123, proof files 116.
- Registry: 123 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec).
- Toolchain: 118 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (94) == workflow.
- Live checker'ов/claims: 141 / 141 (140 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeSelectionSubtraction (локально) : exit 0 (4605 jobs)
focused unittest (5 модулей)    : Ran 183 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4084 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 18 тестов
(4065 → 4083 в ядре) плюс 1 документационный (итого 4084).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  бит-паттерны обоих операндов (mantissas `< 2^52`), декоды,
  точная положительная разность, `scaled_nonneg`/`scaled_le`
  (рациональные `Fraction`-пересчёты), контейнеры floor/ceil, оба
  неравенства. Разность строго положительна через scaled-диапазон
  (отрицательная/нулевая разности дают `scaled` вне `[0, 2^52-1]` →
  reject; отдельный nonpositive-slice не заявляется).
- Алгебра: прямой вызов принятого 3b на разности декодов; F выводится из
  `down_bits[0]` и проверяется на согласованность с `up_bits[0]` и
  корректность бинады (scaled range). Автоматическая *политика* выбора
  F остаётся non-claim.
- По ходу: тест создан трансформацией slice-15 скриптом; два ручных
  фикса зафиксированы честно: (а) `facts['sum_recomputed']` →
  `facts['difference_recomputed']` (скрипт пропустил это вхождение);
  (б) мутации паттернов перенастроены с `(1,2)` на `(2,1)` — мутация
  `bits(2,0)` стала валидной и ложно принималась. После фиксов —
  18/18 OK.
- GATE-3 strict остаётся `BLOCKER`: автоматическая политика выбора F,
  multiplication/division с автоматическим F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 123
proof files           : 116 (Binary64AutomaticBinadeSelectionSubtraction.lean)
toolchain claims      : 118 (117 + kernel.binary64_automatic_binade_selection_subtraction.v1)
live checkers/claims  : 141 / 141 (140 + 1)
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
