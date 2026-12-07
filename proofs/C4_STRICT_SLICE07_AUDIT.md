# C4-strict slice 7 — narrow audit (mixed-sign addition, positive result)

Дата: 2026-12-08.
Тип: седьмой slice строгого пути C4 (mixed-sign operands, addition,
положительный результат).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `7f55790` (slice 6, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64MixedSignAdditionPositive.lean : new
proofs/lakefile.toml                    : +root kernel.Binary64MixedSignAdditionPositive
proofs/theorem_registry.json            : +1 теорема (109 → 110)
proofs/toolchain.json                   : +1 allowed claim (104 → 105)
proofs/theorem_manifest.json            : регенерация (110 теорем, 103 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_mixed_sign_addition_positive_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (80 → 81)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE07_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE07_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, изменений stage/status, freeze-tag, Level 3/4
closure-документов. Slices 3c1–3c4/3d/3e и 1–6 не тронуты. KernelMathlib
НЕ тронут.

Non-claims slice 7 (39 токенов) = `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS`
(11) + 28 mixed/negative/other markers; `mixed_sign_binary64_addition`
отсутствует (этот случай теперь покрыт). Порядок = spec, проверено
программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64MixedSignAdditionPositive`, exit 0,
  4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 110, proof files 103.
- Registry: 110 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec).
- Toolchain: 105 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (81) == workflow.
- Live checker'ов/claims: 128 / 128 (127 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64MixedSignAdditionPositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 171 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3838 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +19 тестов
(3818 → 3837) плюс 1 документационный (входит в 3838).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `E = F + k`, бит-паттерны (left `sign=true`, right `sign=false`,
  обе mantissas `< 2^52`), magnitude/signed-декоды, положительная сумма,
  output-свидетель, shifted difference range, контейнеры (positive
  floor/ceil), оба неравенства — точные `Fraction`/`bool`-пересчёты;
  `sign`-нарушения и неканонические выходные контейнеры отвергаются.
- Алгебра: `(−mL) + mR = mR − mL > 0` при `mL < mR`; переиспользован
  принятый positive-subtraction core на sign-stripped паре
  `(right, left)`; `decodeSigned_of_sign_true/false` связывают знаки;
  `hdown_eq`/`hup_eq` через `decodeSigned_of_sign_false`.
- Границы slice: `mL ≥ mR` → `sum_positive_holds = false` и reject;
  nonzero `sum_value`, nonzero endpoint, неверный exponent/mantissa/
  output bits → reject.
- GATE-3 strict остаётся `BLOCKER`: mixed-sign nonpositive результат,
  mixed-sign subtraction/multiplication/division, cross-binade, связь с
  реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 110
proof files           : 103 (Binary64MixedSignAdditionPositive.lean)
toolchain claims      : 105 (104 + kernel.binary64_mixed_sign_addition_positive.v1)
live checkers/claims  : 128 / 128 (127 + 1)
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
CI-оракул на 3 ОС; затем C4-strict slice 8 (mixed-sign nonpositive
или cross-binade). Level 3/4 не объявляется.
