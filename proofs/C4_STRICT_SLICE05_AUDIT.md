# C4-strict slice 5 — narrow audit (negative-normal division)

Дата: 2026-12-08.
Тип: пятый slice строгого пути C4 (negative operands, division).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `13a6407` (slice 4, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64NegativeNormalDivision.lean : new
proofs/lakefile.toml                    : +root kernel.Binary64NegativeNormalDivision
proofs/theorem_registry.json            : +1 теорема (107 → 108)
proofs/toolchain.json                   : +1 allowed claim (102 → 103)
proofs/theorem_manifest.json            : регенерация (108 теорем, 101 файл)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_negative_normal_division_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (78 → 79)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE05_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE05_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия non-claims, изменений stage/status,
freeze-tag, Level 3/4 closure-документов. Slices 3c1–3c4/3d/3e и 1–4
не тронуты. KernelMathlib НЕ тронут.

Non-claims slice 5 (35 токенов) = положительный division-список (31)
плюс явные `binary64_negative_addition`,
`binary64_negative_subtraction`, `binary64_negative_multiplication`,
`mixed_sign_binary64_arithmetic`. Порядок = spec, проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64NegativeNormalDivision`, exit 0,
  4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 108, proof files 101.
- Registry: 108 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (35 токенов, порядок =
  spec).
- Toolchain: 103 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (79) == workflow.
- Live checker'ов/claims: 126 / 126 (125 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64NegativeNormalDivision (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 170 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3798 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +20 тестов
(3777 → 3797) плюс 1 документационный (входит в 3798).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `F + k = 1023`, бит-паттерны (`sign = true` на входах, `sign = false`
  на контейнерах), magnitude/signed декоды, положительное частное,
  output-свидетель, shifted significand-quotient range, контейнеры без
  swap, оба неравенства — точные `Fraction`/`bool`-пересчёты;
  `sign=False` входы и `sign=True` контейнеры отвергаются.
- Алгебра: `(−mL)/(−mR) = mL/mR > 0`; контейнеры — обычные positive
  floor/ceil magnitude-частного, без sign flip. Проверка `hquot`
  в Lean — `ring`, в Python — прямое деление magnitudes.
- Guard на мантиссы (`0 <= m < 2^52`) стоит до построения rational
  частного — иначе нулевой знаменатель падал бы вместо reject.
  Guard `shift ∈ [−3012, 1022]` зеркалит positive core; `shift >= 0`
  остаётся отдельным checked-фактом, как в 3c4.
- GATE-3 strict остаётся `BLOCKER`: mixed-sign (все операции),
  division by zero, improper denominators, cross-binade, zero, связь с
  реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 108
proof files           : 101 (Binary64NegativeNormalDivision.lean)
toolchain claims      : 103 (102 + kernel.binary64_negative_normal_division.v1)
live checkers/claims  : 126 / 126 (125 + 1)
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
CI-оракул на 3 ОС; затем C4-strict slice 6 (zero-difference, mixed-sign
addition или cross-binade). Level 3/4 не объявляется.
