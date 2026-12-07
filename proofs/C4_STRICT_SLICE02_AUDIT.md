# C4-strict slice 2 — narrow audit (negative-normal subtraction)

Дата: 2026-12-08.
Тип: второй slice строгого пути C4 (negative operands, subtraction).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `bf4d0b8` (slice 1, LEAN_VERDICT_GREEN).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64NegativeNormalSubtraction.lean : new (subtraction + symmetry)
proofs/lakefile.toml                    : +root kernel.Binary64NegativeNormalSubtraction
proofs/theorem_registry.json            : +1 теорема (104 → 105)
proofs/toolchain.json                   : +1 allowed claim (99 → 100)
proofs/theorem_manifest.json            : регенерация (105 теорем, 98 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_negative_normal_subtraction_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (75 → 76)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE02_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE02_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (32 excluded: 27 формы
3c2 + 5 новых negative/positive-result/mixed токенов), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 3c1–3c4/
3d/3e, slice 1 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64NegativeNormalSubtraction`, exit 0,
  4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 105, proof files 98.
- Registry: 105 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (32 токена, порядок =
  spec, проверено программно).
- Toolchain: 100 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (76) == workflow.
- Live checker'ов/claims: 123 / 123 (122 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64NegativeNormalSubtraction (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 166 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3735 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +19 тестов
(3715 → 3734) плюс 1 документационный (входит в 3735).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  знаковые bit-контейнеры (`sign = true`), magnitude-декоды,
  негированная разность, output-свидетель, shifted range, swapped
  контейнеры, оба неравенства — точные `Fraction`/`bool`-пересчёты;
  `sign=False` входы отвергаются.
- Симметрия знака: `(-mL) − (−mR) = −(mL − mR)`; при `mR ≤ mL`
  результат ≤ 0, контейнеры — негированные positive со swap.
  Тест `test_positive_result_differences_are_rejected` фиксирует границу
  slice (mL < mR — отдельный slice 3).
- Excluded `binary64_positive_result_difference` явно маркирует
  отложенный случай в самом контракте.
- GATE-3 strict остаётся `BLOCKER`: negative mul/div, mixed-sign,
  cross-binade, связь с реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 105
proof files           : 98 (Binary64NegativeNormalSubtraction.lean)
toolchain claims      : 100 (99 + kernel.binary64_negative_normal_subtraction.v1)
live checkers/claims  : 123 / 123 (122 + 1)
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

Slice принят к push. GATE-3 strict НЕ пройден этим slice. Дальше:
CI-оракул на 3 ОС; затем C4-strict slice 3 (positive-result sub или
negative mul). Level 3/4 не объявляется.
