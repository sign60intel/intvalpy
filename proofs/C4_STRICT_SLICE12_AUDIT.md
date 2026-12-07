# C4-strict slice 12 — narrow audit (cross-binade subtraction)

Дата: 2026-12-08.
Тип: двенадцатый slice строгого пути C4 (cross-binade operands, subtraction).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `ac2a0d9` (slice 11, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeSubtractionPositive.lean : new
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeSubtractionPositive
proofs/theorem_registry.json            : +1 теорема (114 → 115)
proofs/toolchain.json                   : +1 allowed claim (109 → 110)
proofs/theorem_manifest.json            : регенерация (115 теорем, 108 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_subtraction_positive_core.py : new (18 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (85 → 86)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE12_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE12_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, изменений stage/status, freeze-tag, Level 3/4
closure-документов. Slices 3c1–3c4/3d/3e и 1–11 не тронуты. KernelMathlib
НЕ тронут.

Non-claims slice 12 (40 токенов) = тот же список, что slice 10, включая
`automatic_binade_selection`; `cross_binade_renormalization` остаётся
снятым. Порядок = spec, проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeSubtractionPositive`, exit 0,
  4605 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 116? → 115? Проверено: 115 теорем,
  108 proof files.
- Registry: 115? → см. N6. Новая теорема с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (40 токенов, порядок =
  spec).
- Toolchain: 110 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (86) == workflow.
- Live checker'ов/claims: 133 / 133 (132 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeSubtractionPositive (локально) : exit 0 (4605 jobs)
focused unittest (5 модулей)    : Ran 175 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3932 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +18 тестов
(3913 → 3931) плюс 1 документационный (входит в 3932).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  бит-паттерны обоих операндов (mantissas `< 2^52`), декоды,
  точная разность, `scaled_nonneg`/`scaled_le` (рациональные
  `Fraction`-пересчёты), контейнеры floor/ceil, оба неравенства.
- Алгебра: прямой вызов принятого 3b на разности декодов; F поставляется
  как checked witness (автоматический выбор бинада — non-claim
  `automatic_binade_selection`).
- Границы slice: неверный exponent/mantissa/output bits → reject;
  nonzero `difference_value`, nonzero endpoint → reject; scaled вне
  `[0, 2^52-1]` → reject.
- GATE-3 strict остаётся `BLOCKER`: автоматический выбор бинада,
  nonpositive результат, multiplication/division в разных бинадах,
  связь с реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 115 
proof files           : 108 (Binary64CrossBinadeSubtractionPositive.lean)
toolchain claims      : 110 (109 + kernel.binary64_cross_binade_subtraction_positive.v1)
live checkers/claims  : 133 / 133 (132 + 1)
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
CI-оракул на 3 ОС; затем C4-strict slice 13 (cross-binade multiplication
или automatic binade selection). Level 3/4 не объявляется.
