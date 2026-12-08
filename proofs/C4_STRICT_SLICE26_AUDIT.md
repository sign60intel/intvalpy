# C4-strict slice 26 — narrow audit (reversed mixed-sign addition positive)

Дата: 2026-12-08.
Тип: двадцать шестой slice строгого пути C4 (reversed orientation,
positive sum). Зеркало slice 19. Завершает 8-кейсовый cross-binade
mixed-sign набор (slices 19–26).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `c69a302` (C4-strict slice 25, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignAdditionReversedPositive.lean : new (мост slice 19, леммы переставлены; ядро slice 12)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignAdditionReversedPositive
proofs/theorem_registry.json            : +1 теорема (132 → 133)
proofs/toolchain.json                   : +1 allowed claim (127 → 128)
proofs/theorem_manifest.json            : регенерация (133 теоремы, 126 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_addition_reversed_positive_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (103 → 104)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE26_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE26_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15/16/19–25), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 1–25
не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignAdditionReversedPositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 19 скриптом с assert'ом
  уникальности каждой подстановки; остаток проверен grep'ом
  (`addition_positive` без `reversed` / старые знаковые факты — 0).
- Ядро вызывается на НЕпереставленной паре `(leftPos, rightPos)`
  (в slice 19 — `(rightPos, leftPos)`): проверено чтением Lean-файла,
  порядок соответствует `mL − mR`.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 133, proof files 126.
- Registry: 133 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 128 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (104) == workflow.
- Live checker'ов/claims: 151 / 151 (150 + 1).
- `conclusion`-токен
  `exact_cross_binade_reversed_mixed_sign_sum_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignAdditionReversedPositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 195 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4283 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (nonpositive-тест сохранён — положительность зависит от
порядка; добавлен container-sign тест) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки (`left.sign = false` через positive shape,
  `right.sign = true` через negative shape, контейнеры — positive
  shape), бит-паттерны, декоды, точная положительная сумма,
  `scaled_nonneg`/`scaled_le` для разности магнитуд (рациональные
  `Fraction`-пересчёты), оба неравенства.
- Положительность НЕ структурна: зависит от `mL > mR` (как в slice 19);
  nonpositive-кейсы явно исключены и покрыты тестом
  (`sum_positive_holds is False` → reject).
- Отличие от slice 19 — знаки/леммы и порядок пары ядра; финал закрыт
  `linarith` без ручного `sub_neg_eq_add`; сборка с первой попытки.
- Тесты 20/20 с первого запуска; подмены `Fraction(1, 2)` genuine
  (истинная сумма `2^-503`).
- GATE-3 strict остаётся `BLOCKER`: nonpositive суммы, automatic
  policy F, связь с реальным `double`, IEEE/fenv/compiled открыты
  (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 133
proof files           : 126 (Binary64CrossBinadeMixedSignAdditionReversedPositive.lean)
toolchain claims      : 128 (127 + kernel.binary64_cross_binade_mixed_sign_addition_reversed_positive.v1)
live checkers/claims  : 151 / 151 (150 + 1)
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
