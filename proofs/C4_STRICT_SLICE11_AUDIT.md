# C4-strict slice 11 — narrow audit (mixed-sign subtraction, negative result)

Дата: 2026-12-08.
Тип: одиннадцатый slice строгого пути C4 (mixed-sign operands, subtraction,
отрицательный результат).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `9a70f75` (slice 10, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64MixedSignSubtractionNegative.lean : new
proofs/lakefile.toml                    : +root kernel.Binary64MixedSignSubtractionNegative
proofs/theorem_registry.json            : +1 теорема (114 → 115)
proofs/toolchain.json                   : +1 allowed claim (108 → 109)
proofs/theorem_manifest.json            : регенерация (115 теорем, 107 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_mixed_sign_subtraction_negative_core.py : new (17 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (84 → 85)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE11_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE11_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, изменений stage/status, freeze-tag, Level 3/4
closure-документов. Slices 3c1–3c4/3d/3e и 1–10 не тронуты. KernelMathlib
НЕ тронут.

Non-claims slice 11 (39 токенов) = тот же список, что slice 10, включая
`mixed_sign_binary64_subtraction`. Порядок = spec, проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64MixedSignSubtractionNegative`, exit 0,
  4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 115, proof files 107.
- Registry: 115 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec).
- Toolchain: 109 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (85) == workflow.
- Live checker'ов/claims: 132 / 132 (131 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64MixedSignSubtractionNegative (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 173 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3913 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +17 тестов
(3895 → 3912) плюс 1 документационный (входит в 3913).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E`, знаковые
  bit-паттерны (left `sign=true`, right `sign=false`, обе mantissas
  `< 2^52`), magnitude/signed-декоды, отрицательная разность,
  output-свидетель `E + 1`, среднее масштабированное значение,
  контейнеры (sign-flipped floor/ceil), оба неравенства — точные
  `Fraction`/`bool`-пересчёты; `sign`-нарушения и неканонические
  выходные контейнеры отвергаются.
- Алгебра: `(-a) − b = -(a + b) < 0`; переиспользован принятый
  positive-addition core на sign-stripped паре; контейнеры = −addUp
  (down) и −addDown (up); финал через `neg_le_neg` и `ring`.
- Границы slice: неверный exponent/mantissa/sign/output bits → reject;
  nonzero `difference_value`, nonzero endpoint → reject.
- GATE-3 strict остаётся `BLOCKER`: mixed-sign subtraction zero
  результат, mixed-sign multiplication/division, cross-binade subtraction,
  связь с реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 115
proof files           : 107 (Binary64MixedSignSubtractionNegative.lean)
toolchain claims      : 109 (108 + kernel.binary64_mixed_sign_subtraction_negative.v1)
live checkers/claims  : 132 / 132 (131 + 1)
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
CI-оракул на 3 ОС; затем C4-strict slice 12 (mixed-sign subtraction
zero или cross-binade subtraction). Level 3/4 не объявляется.
