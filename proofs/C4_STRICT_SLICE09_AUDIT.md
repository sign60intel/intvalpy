# C4-strict slice 9 — narrow audit (mixed-sign subtraction, positive result)

Дата: 2026-12-08.
Тип: девятый slice строгого пути C4 (mixed-sign operands, subtraction,
положительный результат).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `99f7767` (slice 8, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64MixedSignSubtractionPositive.lean : new
proofs/lakefile.toml                    : +root kernel.Binary64MixedSignSubtractionPositive
proofs/theorem_registry.json            : +1 теорема (112 → 113)
proofs/toolchain.json                   : +1 allowed claim (106 → 107)
proofs/theorem_manifest.json            : регенерация (113 теорем, 105 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_mixed_sign_subtraction_positive_core.py : new (17 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (82 → 83)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE09_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE09_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, изменений stage/status, freeze-tag, Level 3/4
closure-документов. Slices 3c1–3c4/3d/3e и 1–8 не тронуты. KernelMathlib
НЕ тронут.

Non-claims slice 9 (39 токенов) = тот же список, что slice 8, включая
`mixed_sign_binary64_subtraction`. Порядок = spec, проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64MixedSignSubtractionPositive`, exit 0,
  4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 113, proof files 105.
- Registry: 113 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec).
- Toolchain: 107 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (83) == workflow.
- Live checker'ов/claims: 130 / 130 (129 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64MixedSignSubtractionPositive (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 171 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3876 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +17 тестов
(3858 → 3875) плюс 1 документационный (входит в 3876).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E`, знаковые
  bit-паттерны (left `sign=false`, right `sign=true`, обе mantissas
  `< 2^52`), magnitude/signed-декоды, положительная разность,
  output-свидетель `E + 1`, среднее масштабированное значение,
  контейнеры (positive floor/ceil), оба неравенства — точные
  `Fraction`/`bool`-пересчёты; `sign`-нарушения и неканонические
  выходные контейнеры отвергаются.
- Алгебра: `a − (−b) = a + b > 0`; переиспользован принятый
  positive-addition core на sign-stripped правом операнде;
  `decodeSigned_of_sign_false/true` связывают знаки;
  `sub_neg_eq_add` переводит разность в сумму.
- Границы slice: неверный exponent/mantissa/sign/output bits → reject;
  nonzero `difference_value`, nonzero endpoint → reject.
- GATE-3 strict остаётся `BLOCKER`: mixed-sign subtraction nonpositive
  результат, mixed-sign multiplication/division, cross-binade, связь с
  реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 113
proof files           : 105 (Binary64MixedSignSubtractionPositive.lean)
toolchain claims      : 107 (106 + kernel.binary64_mixed_sign_subtraction_positive.v1)
live checkers/claims  : 130 / 130 (129 + 1)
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
CI-оракул на 3 ОС; затем C4-strict slice 10 (mixed-sign subtraction
nonpositive или cross-binade). Level 3/4 не объявляется.
