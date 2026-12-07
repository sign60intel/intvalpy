# C4-strict slice 15 — narrow audit (automatic binade selection)

Дата: 2026-12-08.
Тип: пятнадцатый slice строгого пути C4 (automatic binade selection, addition).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `6c83930` (slice 14, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeSelection.lean : new
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeSelection
proofs/theorem_registry.json            : +1 теорема (118 → 119)
proofs/toolchain.json                   : +1 allowed claim (112 → 113)
proofs/theorem_manifest.json            : регенерация (119 теорем, 111 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_selection_core.py : new (18 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (88 → 89)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE15_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE15_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, изменений stage/status, freeze-tag, Level 3/4
closure-документов. Slices 3c1–3c4/3d/3e и 1–14 не тронуты. KernelMathlib
НЕ тронут.

Non-claims slice 15 (39 токенов) = база + явные negative/mixed маркеры;
`automatic_binade_selection` снят как покрытый, `cross_binade_renormalization`
остаётся снятым. Порядок = spec, проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64AutomaticBinadeSelection`, exit 0,
  4605 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 119, proof files 111.
- Registry: 119 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec).
- Toolchain: 113 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (89) == workflow.
- Live checker'ов/claims: 136 / 136 (135 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeSelection (локально) : exit 0 (4605 jobs)
focused unittest (5 модулей)    : Ran 178 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3989 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +18 тестов
(3970 → 3988) плюс 1 документационный (входит в 3989).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  бит-паттерны обоих операндов (mantissas `< 2^52`), декоды,
  точная сумма, `scaled_nonneg`/`scaled_le` (рациональные
  `Fraction`-пересчёты), контейнеры floor/ceil, оба неравенства.
- Алгебра: прямой вызов принятого 3b на сумме декодов; F выводится из
  `down_bits[0]` и проверяется на согласованность с `up_bits[0]` и
  корректность бинады (scaled range). Автоматическая *политика* выбора
  F остаётся non-claim (`automatic_binade_selection` снят только как
  покрытый enclosure, но политика не заявляется).
- Границы slice: неверный exponent/mantissa/output bits → reject;
  nonzero `sum_value`, nonzero endpoint → reject; scaled вне
  `[0, 2^52-1]` → reject; несогласованный F (up_bits exponent ≠
  down_bits exponent) → reject.
- GATE-3 strict остаётся `BLOCKER`: автоматическая политика выбора F,
  subtraction/multiplication/division с автоматическим F, связь с
  реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 119
proof files           : 111 (Binary64AutomaticBinadeSelection.lean)
toolchain claims      : 113 (112 + kernel.binary64_automatic_binade_selection.v1)
live checkers/claims  : 136 / 136 (135 + 1)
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
CI-оракул на 3 ОС; затем C4-strict slice 16 (automatic binade selection
для subtraction/multiplication/division или IEEE rounding-mode
conformance). Level 3/4 не объявляется.
