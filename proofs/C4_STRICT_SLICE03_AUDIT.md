# C4-strict slice 3 — narrow audit (negative-normal positive-result subtraction)

Дата: 2026-12-08.
Тип: третий slice строгого пути C4 (negative operands, subtraction,
положительный результат).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `60d4152` (slice 2, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64NegativeNormalSubtractionPositive.lean : new
proofs/lakefile.toml                    : +root kernel.Binary64NegativeNormalSubtractionPositive
proofs/theorem_registry.json            : +1 теорема (105 → 106)
proofs/toolchain.json                   : +1 allowed claim (100 → 101)
proofs/theorem_manifest.json            : регенерация (106 теорем, 99 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_negative_normal_subtraction_positive_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (76 → 77)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE03_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE03_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия non-claims, изменений stage/status,
freeze-tag, Level 3/4 closure-документов. Slices 3c1–3c4/3d/3e и slices
1–2 не тронуты. KernelMathlib НЕ тронут.

Non-claims slice 3 (33 токена) = список slice 2 без
`binary64_positive_result_difference` (этот случай теперь покрыт),
плюс явные `binary64_negative_result_difference` (неположительный
случай — отдельная теорема slice 2, не эта) и
`binary64_zero_difference`. Порядок = spec, проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64NegativeNormalSubtractionPositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 106, proof files 99.
- Registry: 106 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (33 токена, порядок =
  spec).
- Toolchain: 101 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (77) == workflow.
- Live checker'ов/claims: 124 / 124 (123 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64NegativeNormalSubtractionPositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 168 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3756 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +20 тестов
(3735 → 3755) плюс 1 документационный (входит в 3756).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  знаковые bit-контейнеры (`sign = true` на входах, `sign = false` на
  контейнерах), magnitude-декоды, положительная разность, output-свидетель,
  shifted range, контейнеры без swap, оба неравенства — точные
  `Fraction`/`bool`-пересчёты; `sign=False` входы и `sign=True`
  контейнеры отвергаются.
- Арифметика: `(−mL) − (−mR) = mR − mL`; при `mL < mR` результат
  положителен, поэтому контейнеры — обычные positive floor/ceil на
  переставленной паре, без отрицания.
- Тесты `nonpositive_result_differences_are_rejected` и
  `equal_mantissas_are_rejected` фиксируют границу slice (неположительный
  случай — slice 2; zero — вне обоих).
- GATE-3 strict остаётся `BLOCKER`: zero, negative mul/div, mixed-sign,
  cross-binade, связь с реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 106
proof files           : 99 (Binary64NegativeNormalSubtractionPositive.lean)
toolchain claims      : 101 (100 + kernel.binary64_negative_normal_subtraction_positive.v1)
live checkers/claims  : 124 / 124 (123 + 1)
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
CI-оракул на 3 ОС; затем C4-strict slice 4 (negative mul или zero
boundary). Level 3/4 не объявляется.
